# MoneyTrace v2 — measured results

_Generated 2026-12-03 19:22 UTC by `python backend/scripts/make_results.py` from the raw result files listed in each section. Do not edit numbers by hand: re-run the command._

> **Read this first.** Every number below comes from a script that was actually run; the command, date and raw
> output file are given for each. Where a run used development substitutes (NVIDIA-hosted models instead of
> Gemini, a local server instead of Cloud Run, a draft eval set not yet reviewed by Hanniel) that is stated next
> to the number. Those numbers must be re-measured with the production setup before they go on a resume.

## 1. Advisory corpus

| Metric | Value |
|---|---|
| Documents ingested | **49** |
| Chunks ingested | **1106** |
| Embedding model | gemini / `gemini-embedding-001` (768-d) |
| Date | 2026-11-28T17:54:50.461467+00:00 |
| Command | `cd backend && python -m rag.ingest` |
| Raw output | `backend/results/ingest/ingest_20261128T175450Z.json`, `backend/rag/STATS.md` |

Sources: official RBI, NPCI, CERT-In, PIB, DoT (Sanchar Saathi), SEBI and Income Tax pages listed in `backend/rag/sources.yaml`. Sites that refused the cloud sandbox (PIB press releases, NPCI, I4C, cybercrime.gov.in, RBI PDF host) are listed as `unfetched` and can be ingested from a laptop (`python -m rag.ingest --refetch`).

## 2. RAG evaluation

| Metric | Value |
|---|---|
| Eval set | `evaluation/rag_golden.jsonl`, **100 questions**, status: draft |
| recall@5 | **0.65** (65/100) |
| recall@5 by language | en: 0.66, ta: 0.52, hi: 0.76 |
| recall@5 without query translation (ablation) | 0.64 |
| Fully grounded answers (independent auditor `nvidia/minimaxai/minimax-m3.1-flash`, quote-verified) | **82.0 %** (82/100) |
| Pipeline self-check grounded (optimistic, for reference) | 83.0 % |
| First drafts fully grounded (before self-check) | 63.0 % |
| Safe-fallback answers | 13 |
| Answers with errors | 11 |
| Mean guidance latency | 55769.0 ms |
| Judge vs human agreement | pending: Hanniel fills `human_check.csv`, then `python -m evaluation.judge_agreement <run_dir>` |
| Embedding / guidance / judge models | `gemini-embedding-001` / `gemini-3.5-flash-lite` / `gemini-flash-lite-latest` (gemini) |
| Corpus at eval time | 49 documents, 1106 chunks |
| Date | 2026-11-28T18:49:35.516388+00:00 |
| Command | `cd backend && python -m evaluation.rag_eval --concurrency 3 --ablation` |
| Raw output | `backend/results/rag_eval/RAG_20261128T182948Z/per_question.jsonl`, `summary.json`, `human_check.csv` |

Caveat: the questions were drafted by an LLM from corpus passages (gold = the source passage's document) and are awaiting Hanniel's review of the gold labels; drafting from a passage makes retrieval easier than organic questions.

## 3. Latency, throughput and cost

| Metric | Value |
|---|---|
| Target | http://127.0.0.1:8000 |
| Requests | 24 (24 completed, 0 errors), concurrency 3 |
| Intake API latency p50 / p95 / mean | 15.2 / 130.2 / 27.7 ms |
| Time to guidance p50 / p95 / mean (full agent pipeline) | 160209.7 / 245836.2 / 161053.4 ms |
| Agent status per request | GEMINI LIVE: 23, AGENTS FAILED (rules fallback): 1 |
| Avg output tokens/sec (model wall time) | 9.47 |
| Avg tokens per request (in / out) | 18388.6 / 1421.5 over 17.54 model calls |
| Avg cost per request (generation, **lower bound**) | **₹0.3934** ($0.004231) for `gemini-3.5-flash-lite` ($0.3 in / $2.5 out per 1M); prices checked 2026-12-03 (aistudio.google.com/docs/pricing, paid tier Standard); USD→INR 92.97 (ECB reference rate 2026-12-03 via api.frankfurter.dev). Not included: `gemini-flash-lite-latest`: 8312.9 in / 938.2 out tokens per request, no published price; query embeddings. Source: `backend/results/load/LOAD_20261203T185802Z/cost.json` (`scripts/cost_from_calls.py`) |
| Models | gemini-3.5-flash-lite, gemini-flash-lite-latest |
| Date | 2026-12-03T19:20:19.370170+00:00 |
| Command | `cd backend && python scripts/load_test.py --base-url http://127.0.0.1:8000 --n 24 --concurrency 3 --poll-timeout 900` |
| Raw output | `backend/results/load/LOAD_20261203T185802Z/requests.jsonl`, `summary.json`; all runs: `backend/results/load/README.md` |

Caveat: run against a **local server** (not Cloud Run) on the **Gemini free tier** (15 requests/minute per model). Time-to-guidance and tokens/sec are dominated by waiting under that rate limit (model-call timing includes retry back-off), so they are not representative of a paid-tier or Cloud Run deployment. Re-run against the live Cloud Run URL for the resume numbers.

## 4. Tracing

OpenTelemetry spans for FastAPI, the pipeline (`moneytrace.pipeline`, `coordinator`, `guard`, `grounding_check`) and ADK's own agent / LLM / tool spans. Exporter `OTEL_EXPORTER=gcp` sends them to Cloud Trace in production.
Sample traces from local runs: `backend/results/traces/sample_trace_gemini.md` (Gemini) and `backend/results/traces/sample_trace.md` (NVIDIA dev models).

## 5. Existing classifier benchmark (re-run, unchanged)

| Metric | Value |
|---|---|
| Test rows | 400 of 2000 (synthetic, seed 42) |
| Accuracy | 0.865 |
| Macro-F1 | 0.8737 |
| Binary fraud F1 | 0.9483 |
| Run | `RUN_20261121_184701_f1229c` at 2026-11-21T18:47:01.128698Z |
| Command | `cd backend && python evaluation/generate_dataset.py && python evaluation/evaluator.py` |
| Raw output | `backend/results/baseline/classifier_eval.log`, `backend/evaluation/runs/<run_id>/` |

## 6. Tests

- Unit tests: `cd backend && python -m pytest -q` (SQLite) and with `TEST_DATABASE_URL=postgresql+psycopg://...` (Postgres + pgvector).
- Acceptance test against the local v2 stack: `backend/results/acceptance_v2_local.log`.
- CI: `.github/workflows/ci.yml` (unit tests on SQLite + pgvector Postgres; RAG gate once the secrets are added).

## 7. Deployment

- Live URL: _not deployed yet_ (see `docs/HANNIEL_TODO.md` §C).
- Sample Cloud Trace link: _after deployment_.
- GitHub Actions run: _after the first pull request_.

