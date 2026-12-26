"""Check the public snapshot. --write updates only the embedded JSON locally."""
import argparse
import datetime
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKER = HERE.parent / "observatory" / "worker.mjs"
START, END = "/* EVIDENCE START */", "/* EVIDENCE END */"

def validate(d):
    seen = set()
    previous = ""
    for event in d["events"]:
        for key in ("id","claim","status","question","observation","limit","next","source","recorded"):
            if not event[key].strip():
                raise ValueError("Missing " + key)
        date = datetime.date.fromisoformat(event["recorded"]).isoformat()
        if date < previous or date > d["as_of"]:
            raise ValueError("Check event chronology")
        previous = date
        if event["id"] in seen or (event["supersedes"] is not None and event["supersedes"] not in seen):
            raise ValueError("Duplicate ID or missing earlier decision")
        if not event["source"].startswith("https://"):
            raise ValueError("Absolute HTTPS source required")
        seen.add(event["id"])
    design = d["intent"]["design"]
    if design["assigned_per_configuration"] != (design["scenarios"] * design["editor_labels"] *
                                                design["evidence_conditions"] * design["instructions"]):
        raise ValueError("Design count mismatch")
    if d["intent"]["model_calls"] == 0 and d["intent"]["results"] is not None:
        raise ValueError("Cannot have empirical results without model calls")
    for check in d["checks"]:
        if any(type(check[k]) is not int or check[k] < 0 for k in ("failed","passed")):
            raise ValueError("Invalid test totals")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = json.loads((HERE / "records.json").read_text(encoding="utf8"))
    validate(data)
    text = WORKER.read_text(encoding="utf8")
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError("Expected one pair of markers")
    left, right = text.split(START)
    _, right = right.split(END)
    serialized = json.dumps(data, ensure_ascii=False, separators=(",",":"))
    result = left + START + "\nconst progress=" + serialized + ";\n" + END + right
    if text != result:
        if not args.write:
            raise SystemExit("Snapshot drift. Review before running --write.")
        WORKER.write_text(result, encoding="utf8")
    print(len(data["events"]), "events checked. Worker snapshot matches.")

if __name__ == "__main__":
    main()
