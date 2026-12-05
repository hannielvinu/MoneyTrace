"""
Readable, BLIND review packet for the 20 hand-checked answers of a RAG eval run.

    python -m evaluation.human_check_packet [results/rag_eval/<run>]

Writes docs/review/HUMAN_CHECK_20.md: each question, each final guidance step with the full text of the passage it
cites. The judge's verdict is deliberately NOT shown (no anchoring). Record your verdict in the run's
human_check.csv column `human_fully_grounded (1/0)`, then run `python -m evaluation.judge_agreement <run>`.
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.dirname(HERE)
ROOT = os.path.dirname(BACKEND)
sys.path.insert(0, BACKEND)
from dotenv import load_dotenv  # noqa: E402
load_dotenv(os.path.join(BACKEND, ".env"))


def resample(run_dir, rows, n=20, seed=20):
    """Re-draw the hand-check sample among answers that produced cited guidance (errors / safe fallbacks are 0 by
    definition and tell nothing about judge agreement). Only allowed while no human label has been entered."""
    import random
    path = os.path.join(BACKEND, run_dir, "human_check.csv")
    old = list(csv.DictReader(open(path, encoding="utf-8")))
    if any(r["human_fully_grounded (1/0)"].strip() for r in old):
        sys.exit("human labels already present - refusing to resample")
    pool = sorted(qid for qid, r in rows.items() if r.get("answer") and not r["answer"].get("error")
                  and not r["answer"]["grounding"].get("fallback_used"))
    pick = random.Random(seed).sample(pool, min(n, len(pool)))
    from moneytrace.agents.guidance import load_chunks
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "question", "final_steps_with_citations", "cited_passages", "judge_fully_grounded",
                    "human_fully_grounded (1/0)", "human_notes"])
        for qid in pick:
            a = rows[qid]["answer"]
            steps = "\n".join(f"{i}. {s['text']} {s.get('citations')}" for i, s in enumerate(a["steps"], 1))
            ch = load_chunks([c for s in a["steps"] for c in s.get("citations", [])])
            passages = "\n\n".join(f"[{k}] {v['title']}: {v['text'][:800]}" for k, v in ch.items())
            w.writerow([qid, rows[qid]["question"], steps, passages, int(bool(a.get("eval_judge_grounded"))), "", ""])
    note = os.path.join(BACKEND, run_dir, "human_check_SAMPLING.md")
    open(note, "w").write(f"human_check.csv was re-drawn (seed {seed}) from the {len(pool)} answers that produced cited "
                          "guidance, because the original random sample contained answers that failed on the Gemini "
                          "free-tier quota (those are 'not grounded' by definition and carry no information about judge "
                          "agreement). Re-drawn before any human label was entered.\n")
    return pick


def main(run_dir=None):
    run_dir = run_dir or json.load(open(os.path.join(BACKEND, "results", "rag_eval", "latest.json")))["run_dir"]
    rows = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(BACKEND, run_dir, "per_question.jsonl"), encoding="utf-8")}
    if "--resample" in sys.argv:
        resample(run_dir, rows)
    ids = [r["id"] for r in csv.DictReader(open(os.path.join(BACKEND, run_dir, "human_check.csv"), encoding="utf-8"))]
    from moneytrace.agents.guidance import load_chunks
    L = ["# Hand check: 20 guidance answers (blind)", "",
         f"Run: `backend/{run_dir}`. For each answer decide: is **every** step supported by the passage(s) it cites?",
         "Paraphrase and translation are fine; any action, number, website or claim the passage does not state makes it **0**.",
         "Write 1 or 0 in `human_fully_grounded (1/0)` in "
         f"`backend/{run_dir}/human_check.csv` (same order as below). The automatic judge's verdict is hidden on purpose.",
         "When done: `cd backend && python -m evaluation.judge_agreement " + run_dir + "`", ""]
    for n, qid in enumerate(ids, 1):
        r = rows[qid]
        a = r.get("answer") or {}
        steps = a.get("steps") or []
        chunks = load_chunks([c for s in steps for c in s.get("citations", [])])
        L += [f"---", "", f"## {n}. `{qid}` ({r['language']}, {r['fraud_type']})", "", f"**Question:** {r['question']}", ""]
        if a.get("error"):
            L += [f"_The pipeline failed on this question ({a['error'][:80].splitlines()[0]}); label it 0._", ""]
        if a.get("grounding", {}).get("fallback_used"):
            L += ["_The answer is the safe fallback message (no cited steps); label it 0._", ""]
        for i, s in enumerate(steps, 1):
            L += [f"**Step {i}.** {s['text']}", ""]
            if not s.get("citations"):
                L += ["> _(no citation)_", ""]
            for c in s.get("citations", []):
                ch = chunks.get(c)
                if ch:
                    body = ch["text"].replace("\n", " ")
                    L += [f"> **[{c}] {ch['title']}** — {ch['issuer']} — {ch['url']}", ">", f"> {body}", ""]
        L += ["Your verdict (also enter it in the CSV): ☐ 1 fully grounded   ☐ 0 not", ""]
    out = os.path.join(ROOT, "docs", "review")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "HUMAN_CHECK_20.md")
    open(path, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"wrote {path} ({len(ids)} answers)")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0] if args else None)
