"""
Apply Hanniel's decisions from evaluation/review/gold_review.csv to evaluation/rag_golden.jsonl.

    python -m evaluation.apply_gold_review            # dry run: prints what would change
    python -m evaluation.apply_gold_review --write    # writes rag_golden.jsonl (a .bak copy is kept)

Rules (only rows with decision = accept are applied):
  ADD_GOLD_DOC      -> doc_id is added to the question's gold_doc_ids
  QUESTION_ISSUE    -> the question is replaced by `edited_question` if given; with `accept` and no edit, it is removed
  CONFIRM_QUESTION  -> review_status becomes "reviewed"
A question counts as reviewed only through its CONFIRM_QUESTION row: this marks a human decision, never the assistant's.
"""
import csv
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main(write=False):
    golden_path = os.path.join(HERE, "rag_golden.jsonl")
    rows = [json.loads(l) for l in open(golden_path, encoding="utf-8") if l.strip()]
    by_id = {r["id"]: r for r in rows}
    removed, changes = set(), []
    for d in csv.DictReader(open(os.path.join(HERE, "review", "gold_review.csv"), encoding="utf-8")):
        if d["decision (accept/reject)"].strip().lower() != "accept" or d["id"] not in by_id:
            continue
        r = by_id[d["id"]]
        kind = d["suggestion"]
        if kind == "ADD_GOLD_DOC" and d["doc_id"] not in r["gold_doc_ids"]:
            r["gold_doc_ids"].append(d["doc_id"])
            changes.append(f"{r['id']}: + gold {d['doc_id']}")
        elif kind == "QUESTION_ISSUE":
            edited = d["edited_question (optional)"].strip()
            if edited:
                r["question"] = edited
                changes.append(f"{r['id']}: question edited")
            else:
                removed.add(r["id"])
                changes.append(f"{r['id']}: removed")
        elif kind == "CONFIRM_QUESTION":
            r["review_status"] = "reviewed"
            changes.append(f"{r['id']}: reviewed")
    out = [r for r in rows if r["id"] not in removed]
    print("\n".join(changes) or "no accepted decisions yet")
    print(f"{len(out)} questions, {sum(r.get('review_status') == 'reviewed' for r in out)} reviewed")
    if write and changes:
        shutil.copy(golden_path, golden_path + ".bak")
        with open(golden_path, "w", encoding="utf-8") as f:
            for r in out:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"wrote {golden_path}")


if __name__ == "__main__":
    main("--write" in sys.argv)
