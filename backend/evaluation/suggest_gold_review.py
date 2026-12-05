"""
Assist (not replace) the human review of evaluation/rag_golden.jsonl.

For every question, an LLM reviewer (default: NVIDIA-hosted MiniMax, so the Gemini quota is untouched) looks at
  - the question itself: is it coherent and realistic for a scam victim? (garbled machine-drafted text is flagged)
  - each document retrieved in the top 5 that is NOT already a gold document: does its passage answer the question?
and writes evaluation/review/gold_review.csv with one row per suggestion. Nothing is changed in the golden set:
Hanniel sets the `decision` column to `accept` / `reject` (or edits the question text), then runs
`python -m evaluation.apply_gold_review`, which applies only accepted rows and marks reviewed questions.

    python -m evaluation.suggest_gold_review [--run-dir results/rag_eval/<run>]
"""
import argparse
import csv
import glob
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.dirname(HERE)
sys.path.insert(0, BACKEND)
from dotenv import load_dotenv  # noqa: E402
load_dotenv(os.path.join(BACKEND, ".env"))

PROMPT = """You help review an evaluation set for a scam-victim help desk in India.

QUESTION ({language}): {question}

Task 1: Is the question coherent, natural and realistic for a scam victim (or someone about to be scammed)?
Garbled words, wrong script mixing or meaningless phrases make it NOT ok.

Task 2: For each CANDIDATE passage below, does it contain information that directly answers the question
(what to do / how to report / how the scam works / rights)? Loosely related background is NOT an answer.

{candidates}

Return ONLY JSON: {{"question_ok": true, "question_issue": "<empty or short reason>",
"candidates": [{{"doc_id": "...", "answers": true, "reason": "<one short sentence>"}}]}}"""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default=None, help="RAG eval run whose top-5 retrieval is used (default: latest full run)")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    run_dir = a.run_dir or json.load(open(os.path.join(BACKEND, "results", "rag_eval", "latest.json")))["run_dir"]
    rows = [json.loads(l) for l in open(os.path.join(BACKEND, run_dir, "per_question.jsonl"), encoding="utf-8")]

    from moneytrace.agents.guidance import load_chunks
    from moneytrace.llm import generate_json
    reviewer_provider = os.environ.get("REVIEW_PROVIDER", "nvidia")
    reviewer_model = os.environ.get("REVIEW_MODEL", "minimaxai/minimax-m3.1-flash")

    def review(r):
        gold = set(r["gold_doc_ids"])
        chunk_ids = r["retrieval"]["retrieved_chunk_ids"]
        chunks = load_chunks(chunk_ids)
        cands, seen = [], set()
        for cid in chunk_ids:
            c = chunks.get(cid)
            if c and c["doc_id"] not in gold and c["doc_id"] not in seen:
                seen.add(c["doc_id"])
                cands.append(c)
        block = "\n\n".join(f"CANDIDATE doc_id={c['doc_id']} ({c['title']}, {c['issuer']}):\n{c['text'][:1500]}"
                            for c in cands) or "(no candidates)"
        try:
            out = generate_json(PROMPT.format(language=r["language"], question=r["question"], candidates=block),
                                model=reviewer_model, provider_override=reviewer_provider, agent="gold_reviewer",
                                max_tokens=8000)
        except Exception as e:
            out = {"question_ok": None, "question_issue": f"reviewer failed: {type(e).__name__}", "candidates": []}
        by_doc = {x.get("doc_id"): x for x in out.get("candidates", []) if isinstance(x, dict)}
        titles = {c["doc_id"]: c["title"] for c in cands}
        return r, out, by_doc, titles, cands

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        results = list(ex.map(review, rows))

    out_dir = os.path.join(HERE, "review")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "gold_review.csv")
    n_add = n_flag = 0
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "language", "question", "current_gold_doc_ids", "suggestion", "doc_id", "doc_title",
                    "reviewer_reason", "decision (accept/reject)", "edited_question (optional)"])
        for r, out, by_doc, titles, cands in results:
            if out.get("question_ok") is False or out.get("question_ok") is None:
                n_flag += 1
                w.writerow([r["id"], r["language"], r["question"], " ".join(r["gold_doc_ids"]), "QUESTION_ISSUE", "", "",
                            out.get("question_issue", ""), "", ""])
            for c in cands:
                v = by_doc.get(c["doc_id"]) or {}
                if v.get("answers"):
                    n_add += 1
                    w.writerow([r["id"], r["language"], r["question"], " ".join(r["gold_doc_ids"]), "ADD_GOLD_DOC",
                                c["doc_id"], titles[c["doc_id"]], v.get("reason", ""), "", ""])
            w.writerow([r["id"], r["language"], r["question"], " ".join(r["gold_doc_ids"]), "CONFIRM_QUESTION", "", "",
                        "Mark accept once you have checked this question and its gold documents", "", ""])
    summary = {"questions": len(results), "suggested_extra_gold_docs": n_add, "flagged_questions": n_flag,
               "reviewer": f"{reviewer_provider}/{reviewer_model}", "file": os.path.relpath(path, BACKEND),
               "source_run": run_dir}
    json.dump(summary, open(os.path.join(out_dir, "gold_review_summary.json"), "w"), indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
