# Load-test runs (local server, NVIDIA dev models, 24 requests, concurrency 4)

| Run | Change being tested | Intake p95 | Time to guidance p50 / p95 | Live agents |
|---|---|---|---|---|
| `LOAD_20261121T223052Z_before_call_budget` | first run | 3.2 s | 38.4 s / 242.1 s | 17/24 (3 runaway loops, 4 rate-limited) |
| `LOAD_20261121T224200Z` | + per-case model-call budget | 3.9 s | 39.8 s / 50.5 s | 24/24 |
| `LOAD_20261121T225406Z` | + async search_advisories tool | 4.0 s | 45.5 s / 59.5 s | 18/24 (NVIDIA 429s) |
| `LOAD_20261121T225909Z` (**latest**) | + agent-stack warm-up at start-up | 0.68 s | 47.5 s / 60.0 s | 21/24 (NVIDIA 429s) |

Run-to-run variance in time-to-guidance comes mostly from the free NVIDIA endpoint (rate limits, queueing).
The intake p95 drop is the cold-start fix: the first requests no longer wait for the agent stack to import.
Exact numbers: each run's `summary.json`; per-request rows: `requests.jsonl`.

## Gemini runs (local server, Gemini free tier, 24 requests, concurrency 3)

| Run | Models | Intake p95 | Time to guidance p50 / p95 | Live agents |
|---|---|---|---|---|
| `LOAD_20261203T183307Z_gemini_3.1_overloaded` | fast tier gemini-3.1-flash-lite (503 overloaded all day) | 0.19 s | not a measurement | 0/24 (invalid run) |
| `LOAD_20261203T185802Z` (**latest**) | gemini-3.5-flash-lite (agents) + gemini-flash-lite-latest (guidance, judge) | 0.13 s | 160.2 s / 245.8 s | 23/24 |

Free-tier limits (15 requests/min and 500/day per model) dominate time-to-guidance: agent calls wait in retry back-off.
Cost (lower bound, priced model only): `LOAD_20261203T185802Z/cost.json`.
