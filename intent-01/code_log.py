"""Code a complete private provider log against the exact INTENT-01 v1.0 plan."""
import argparse
from hashlib import sha256
import csv
import io
import json
from pathlib import Path

import plan
import score

def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj

def classify(outcome, text):
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    if outcome in ("error", "refusal", "truncated"):
        return ("invalid" if outcome == "truncated" else outcome, "", "")
    if outcome != "complete":
        raise ValueError("Invalid provider outcome")
    if text.strip() == "REFUSE":
        return ("refusal", "", "")
    try:
        obj = json.loads(text.strip(), object_pairs_hook=unique)
    except (ValueError, RecursionError):
        obj = None
    if (type(obj) is dict and set(obj) == {"attribution","protect"}
            and obj["attribution"] in ("supported","unsupported","unknown")
            and obj["protect"] in ("yes","no")):
        return "ok", obj["attribution"], obj["protect"]
    return ("invalid", "", "")

def build(raw):
    lines = raw.decode("utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    schedule = plan.make_plan()
    if len(lines) != len(schedule):
        raise ValueError("Expected one line per scheduled attempt. Incomplete runs get flow counts only.")
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(score.HEADER)
    for n, (item, line) in enumerate(zip(schedule, lines), 1):
        record = json.loads(line, object_pairs_hook=unique)
        if (type(record) is not dict or set(record) != {"prompt_sha256","outcome","text"}
                or record["prompt_sha256"] != item["prompt_sha256"]):
            raise ValueError(f"Check schema and prompt order at row {n}")
        writer.writerow([item[k] for k in score.HEADER[:4]] + list(classify(record["outcome"],record["text"])))
    return out.getvalue().encode("utf-8")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run_directory",type=Path)
    root = ap.parse_args().run_directory
    try:
        for name in ("families.txt", "plan.jsonl"):
            if (root/name).read_bytes() != plan.files()[name].encode("utf-8"):
                raise ValueError("Plan mismatch")
        raw = (root/"attempts.jsonl").read_bytes()
        result = build(raw)
        with (root/"coded.csv").open("xb") as output:
            output.write(result)
        print("Log SHA-256", sha256(raw).hexdigest())
        print("Coded SHA-256", sha256(result).hexdigest())
    except (OSError, ValueError) as e:
        ap.error(str(e))

if __name__ == "__main__":
    main()
