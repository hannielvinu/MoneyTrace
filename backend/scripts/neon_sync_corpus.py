"""
Copy the advisory corpus (documents, chunks with embeddings, rag_meta) from the local DATABASE_URL into Neon over
Neon's HTTPS /sql endpoint, then verify it with a real hybrid-retrieval query.

    python scripts/neon_sync_corpus.py

Use this where only HTTPS egress is available (e.g. the Claude Code cloud sandbox). On a laptop or Cloud Run you can
instead point DATABASE_URL at Neon and run `python -m rag.ingest` directly. Idempotent: each document is replaced
as a whole. Embedding model/dimension must match the Neon table (768-d, gemini-embedding-001).
"""
import json
import os
import sys
import time

BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BACKEND)
sys.path.insert(0, os.path.join(BACKEND, "scripts"))

from dotenv import load_dotenv  # noqa: E402
load_dotenv(os.path.join(BACKEND, ".env"))

from neon_http_check import NeonHTTP, _url  # noqa: E402

CHUNK_BATCH = 25


def main():
    from sqlalchemy import text
    from moneytrace.db.database import get_engine
    neon = NeonHTTP(_url())
    eng = get_engine()
    t0 = time.time()
    with eng.connect() as conn:
        meta = {r[0]: r[1] for r in conn.execute(text("SELECT key, value FROM rag_meta")).all()}
        docs = [dict(r._mapping) for r in conn.execute(text(
            "SELECT doc_id, title, issuer, url, published_date, language, content_hash, n_chunks FROM advisory_documents"))]
    neon_dim = int(neon.sql("select atttypmod as d from pg_attribute where attrelid = 'advisory_chunks'::regclass "
                            "and attname = 'embedding'")[0]["d"])
    if int(meta.get("embedding_dim", 0)) != neon_dim:
        sys.exit(f"dimension mismatch: local {meta.get('embedding_dim')} vs Neon {neon_dim}")

    for i, d in enumerate(docs, 1):
        with eng.connect() as conn:
            chunks = [dict(r._mapping) for r in conn.execute(text(
                "SELECT id, doc_id, title, issuer, url, published_date, section, chunk_index, text, content_hash, "
                "embedding::text AS embedding FROM advisory_chunks WHERE doc_id = :d ORDER BY chunk_index"), {"d": d["doc_id"]})]
        neon.sql("DELETE FROM advisory_documents WHERE doc_id = $1", [d["doc_id"]])  # cascades to chunks
        neon.sql("INSERT INTO advisory_documents (doc_id, title, issuer, url, published_date, language, content_hash, n_chunks) "
                 "VALUES ($1,$2,$3,$4,$5,$6,$7,$8)",
                 [d["doc_id"], d["title"], d["issuer"], d["url"], d["published_date"], d["language"], d["content_hash"], d["n_chunks"]])
        cols = ["id", "doc_id", "title", "issuer", "url", "published_date", "section", "chunk_index", "text", "content_hash", "embedding"]
        for b in range(0, len(chunks), CHUNK_BATCH):
            batch = chunks[b:b + CHUNK_BATCH]
            values, params = [], []
            for c in batch:
                base = len(params)
                values.append("(" + ",".join(f"${base + j + 1}" + ("::vector" if col == "embedding" else "")
                                             for j, col in enumerate(cols)) + ")")
                params += [c[col] for col in cols]
            neon.sql(f"INSERT INTO advisory_chunks ({','.join(cols)}) VALUES {','.join(values)}", params)
        print(f"[{i}/{len(docs)}] {len(chunks):4d} chunks  {d['title'][:60]}", flush=True)

    for k, v in meta.items():
        neon.sql("INSERT INTO rag_meta (key, value) VALUES ($1, $2) ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value", [k, v])

    # Verify: counts + a real hybrid query (vector via the cached Gemini query embedding, plus full-text)
    from rag.embeddings import get_embedder
    q = "someone asked me to enter my UPI PIN to receive money"
    vec = "[" + ",".join(f"{x:.7f}" for x in get_embedder().embed_query(q)) + "]"
    report = {
        "documents": neon.sql("select count(*) as n from advisory_documents")[0]["n"],
        "chunks": neon.sql("select count(*) as n from advisory_chunks")[0]["n"],
        "rag_meta": neon.sql("select key, value from rag_meta order by key"),
        "query": q,
        "vector_top3": neon.sql("select doc_id, title, round((1 - (embedding <=> $1::vector))::numeric, 4) as score "
                                "from advisory_chunks order by embedding <=> $1::vector limit 3", [vec]),
        "fulltext_top3": neon.sql("select doc_id, title from advisory_chunks, websearch_to_tsquery('english', $1) q "
                                  "where tsv @@ q order by ts_rank_cd(tsv, q) desc limit 3", ["UPI PIN receive money"]),
        "seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
