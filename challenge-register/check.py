"""Offline consistency check for the two public indexes. No network or submissions."""
from pathlib import Path
import csv
import json
from urllib.parse import urlsplit

root = Path(__file__).resolve().parent.parent

def read(name):
    return json.loads((root / name).read_text(encoding="utf-8"))

cases = read("covenant-tests/cases.json")
reg = read("challenge-register/register.json")
topics = list(csv.DictReader((root / "covenant-tests/topics.csv").read_text(encoding="utf-8").splitlines()))
records = {x["id"]: x for x in read("record-of-discovery/record.json")["records"]}
events = {x["id"]: x for x in read("evidence/records.json")["events"]}
origin = "https://collective-intelligence.joseluiscordobavalle.workers.dev"
assert len(topics) == len(cases["cases"]) == len(reg["records"]) == 6
assert cases["edition"] == reg["edition"] == "1.0"
assert reg["covenant"]["version"] == "0.4"
numbers = set()
for i, (case, review, topic) in enumerate(zip(cases["cases"], reg["records"], topics), 1):
    cid = case["id"]
    assert cid == f"CST-{i:02d}" == review["case_id"] == topic["id"]
    assert review["id"] == f"ICR-{i:03d}"
    assert case["question"] == review["question"] and case["scenario"].strip()
    assert case["page"] == review["case_url"] == topic["case"] == f"{origin}/covenant-tests/{cid}"
    assert case["brief"] == topic["json"] == f"{origin}/api/covenant-tests/{cid}"
    assert case["submit"] == f"{origin}/contribute?test={cid}"
    assert case["after_first_attempt"] == origin + "/challenge-register#" + review["id"]
    assert review["history"] and review["history"][0]["date"] == "2026-12-30"
    assert review["status"] == "Open" and review["origin"] == "Project question"
    for p in review["principles"]:
        assert p["url"] == reg["covenant"]["url"] + "#p" + str(p["number"])
        numbers.add(p["number"])
    for text in (review["changed_fact"], review["check"]):
        assert text and text not in str(cases) and text not in str(topics)
assert numbers == set(range(1, 14))
assert {d["id"]: d["evidence_id"] for d in reg["decisions"]} == {
    "R-026": "E001", "R-027": "E002", "DISC-02.1": "E004", "DISC-03.1": "E005"
}
for d in reg["decisions"]:
    original = records[d["id"]]
    evidence = events[d["evidence_id"]]
    assert d["decision"] == original["permalink"] and d["response"] == original["respond"]
    assert urlsplit(d["decision"]).fragment == d["id"]
    assert d["recorded"] == evidence["recorded"] and d["source"] == evidence["source"]
    assert d["action"] == evidence["status"]
print("Verified edition 1.0. Six open cases, thirteen principles, four source-linked decisions.")
