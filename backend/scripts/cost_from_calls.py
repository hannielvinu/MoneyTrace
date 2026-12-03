"""
Cost per request from the measured per-call token log (llm_calls table) for one load-test run.

    PRICE_GEMINI_3_5_FLASH_LITE_IN=0.30 PRICE_GEMINI_3_5_FLASH_LITE_OUT=2.50 PRICES_CHECKED_ON=YYYY-MM-DD \
    USD_TO_INR=<rate> python scripts/cost_from_calls.py results/load/<run_dir>

Only models with a configured price (PRICE_<MODEL>_IN/_OUT, copied from the official pricing page) are costed; tokens
of unpriced models are reported separately, never guessed. Writes <run_dir>/cost.json.
"""
import json
import os
import statistics
import sys

BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BACKEND)
from dotenv import load_dotenv  # noqa: E402
load_dotenv(os.path.join(BACKEND, ".env"))


def main(run_dir):
    from sqlalchemy import select
    from moneytrace.config import get_settings, PRICES_CHECKED_ON
    from moneytrace.db.database import get_engine
    from moneytrace.db import models as m
    s = get_settings()
    rows = [json.loads(l) for l in open(os.path.join(BACKEND, run_dir, "requests.jsonl"), encoding="utf-8")]
    req_ids = [r["server_metrics"]["request_id"] for r in rows if r.get("server_metrics")]
    per_req, unpriced, priced_models = [], {}, {}
    with get_engine().connect() as conn:
        for rid in req_ids:
            calls = conn.execute(select(m.llm_calls.c.model, m.llm_calls.c.input_tokens, m.llm_calls.c.output_tokens)
                                 .where(m.llm_calls.c.request_id == rid)).all()
            usd = 0.0
            for model, tin, tout in calls:
                p = s.price_for(model)
                if p is None:
                    u = unpriced.setdefault(model, {"input_tokens": 0, "output_tokens": 0})
                    u["input_tokens"] += tin or 0
                    u["output_tokens"] += tout or 0
                else:
                    usd += ((tin or 0) * p.input_per_m + (tout or 0) * p.output_per_m) / 1e6
                    priced_models[model] = p.__dict__
            per_req.append(usd)
    n = len(per_req)
    out = {
        "run_dir": run_dir, "requests_costed": n,
        "avg_priced_cost_usd_per_request": round(statistics.mean(per_req), 6) if n else None,
        "avg_priced_cost_inr_per_request": round(statistics.mean(per_req) * s.usd_to_inr, 4) if n else None,
        "priced_models_usd_per_1m": priced_models, "prices_checked_on": PRICES_CHECKED_ON,
        "usd_to_inr": s.usd_to_inr, "usd_to_inr_source": s.usd_to_inr_source,
        "unpriced_tokens_per_request": {k: {kk: round(vv / n, 1) for kk, vv in v.items()} for k, v in unpriced.items()} if n else {},
        "note": "Generation cost only, from measured tokens. Unpriced models are excluded, not estimated. Query-embedding "
                "cost is excluded (the Gemini embedding API does not return token counts).",
    }
    json.dump(out, open(os.path.join(BACKEND, run_dir, "cost.json"), "w"), indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
