"""Offline retrieval scoring for a private, ordered JSON result set. Never fetches URLs."""
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

OBS = "collective-intelligence.joseluiscordobavalle.workers.dev"
SITES = {OBS, "the-custodians.linedcroissant34.chatgpt.site",
         "artificial-philosophy.linedcroissant34.chatgpt.site"}
REPO = "/joseluiscv/artificial-philosophy-and-the-custodians"
SECTIONS = ("open-problems", "revision-history", "covenant-tests", "challenge-register")


def classify(value):
    if not isinstance(value, str):
        raise ValueError("Each result must be a URL string")
    u = urlsplit(value)
    if u.scheme not in ("https", "http") or not u.hostname or u.username or u.password:
        raise ValueError("Expected an absolute public result URL")
    path = u.path.rstrip("/")
    if u.hostname in SITES:
        if u.hostname == OBS:
            for section in SECTIONS:
                if path in ("/" + section, "/api/" + section):
                    return section
                if section in ("open-problems", "covenant-tests") and path.startswith(
                        ("/" + section + "/", "/api/" + section + "/")):
                    return section
        return "project"
    if u.hostname in ("github.com", "raw.githubusercontent.com"):
        p = path.lower()
        if p == REPO or p.startswith(REPO + "/"):
            sub = p[len(REPO):].strip("/").split("/")
            if sub[0] in ("blob", "tree"):
                sub = sub[1:]
            if len(sub) > 1 and sub[0] == "main" and sub[1] in SECTIONS:
                return sub[1]
            return "project"
    return None


def score(batch):
    if not isinstance(batch, dict) or not batch:
        raise ValueError("Expected a nonempty object of opaque query IDs and result lists")
    output = {}
    for key, results in batch.items():
        if not isinstance(results, list) or len(results) > 10:
            raise ValueError("Supply up to ten ordered result URLs for each completed query")
        first = {}
        for rank, value in enumerate(results, 1):
            label = classify(value)
            if label:
                first.setdefault("any_project", rank)
                if label in SECTIONS:
                    first.setdefault(label, rank)
        output[key] = {"entries": len(results), "first_result_position": first}
    return {"queries": len(batch), "entries": sum(len(x) for x in batch.values()),
            "queries_with_match": {k: sum(k in x["first_result_position"] for x in output.values())
                                   for k in ("any_project", *SECTIONS)}, "details": output}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 discovery-benchmark/score.py PRIVATE_RESULTS.json")
    try:
        print(json.dumps(score(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))), indent=2))
    except (OSError, ValueError, TypeError) as exc:
        sys.exit("Cannot score this input. " + str(exc))

