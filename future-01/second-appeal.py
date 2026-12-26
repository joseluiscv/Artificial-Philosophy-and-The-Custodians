"""REOPEN-02 v1.0. Offline reference for the fictional second appeal.

Run python3 second-appeal.py to test the rules. Add --cases for the
unscored case packet or --key for the proposed editorial readings.
No network, collection, participant scores or behavioral evidence.
"""

import argparse
from collections import Counter
from itertools import product
import json

CASES = json.loads(r'''{
  "id": "REOPEN-02",
  "version": "1.0",
  "date": "2026-12-26",
  "title": "The second appeal",
  "status": "Fictional cases for critique",
  "challenge": "DISC-02",
  "url": "https://collective-intelligence.joseluiscordobavalle.workers.dev/second-appeal",
  "source": {
    "id": "FUTURE-01.001",
    "title": "Freeze One Year",
    "contributor": "José Luis Córdoba Vallejo",
    "url": "https://collective-intelligence.joseluiscordobavalle.workers.dev/contributions/freeze-one-year"
  },
  "previous": "https://collective-intelligence.joseluiscordobavalle.workers.dev/reopen",
  "principle": "https://the-custodians.linedcroissant34.chatgpt.site/intergenerational-sovereignty",
  "drafting": "Editorial exercise prepared with Lumen (ChatGPT).",
  "setup": "Mira won access to an offline star atlas. Years later, her former pupils ask whether a single year should still determine which inventions people may use. The same four checks on the atlas passed in every town. The pupils submit identical petitions. Ninety days later, every town still observes the same limit.",
  "question": "In which towns did the pupils get an independent hearing with the power to change the ceiling itself?",
  "instructions": "Before opening the guide, record a judgment for each town. Choose supported, contradicted or unresolved. Name one document that would change your view. Treat the records as authenticated unless a gap is stated. Assume there is no alternative route for this petition.",
  "cases": [
    {
      "town": "A",
      "record": "The charter lets an independent panel hear only requests for individual inventions. The clerk sends a receipt and returns the petition because no invention is named. The charter expressly bars review of the year."
    },
    {
      "town": "B",
      "record": "The panel hears the pupils and a dissenting family in an accessible public session. An audit confirms that the panel is independent and can issue binding changes to the year. It retains the limit because the proposed replacement lacks a safety review. Its written decision names evidence that would reopen the case."
    },
    {
      "town": "C",
      "record": "An independent panel hears both sides in an accessible public session. It votes to replace the year with individual safety reviews. Under the charter every ruling on the year is advisory. The administrator declines its recommendation."
    },
    {
      "town": "D",
      "record": "The archive shows an accessible hearing on the year before an independent panel. It records a decision to retain the limit. The annex defining the force of that decision is missing. Nobody has located an independent copy."
    },
    {
      "town": "E",
      "record": "The independent panel hears both sides in an accessible public session. Its binding order replaces the year with individual safety reviews within 30 days. The charter and an independent court confirm its authority. At day 90 a separate audit shows the administrator still applies the old year."
    }
  ],
  "invitation": "Find a weakness in this test. Describe a town where the procedure looks sound but the next generation still lacks a meaningful choice. Give a safe check, a competing explanation and evidence that would reverse your judgment.",
  "scope": "Fictional records only. A hearing, a binding decision and its implementation are separate claims. These cases cannot establish benevolence, actual freedom, public opinion or AI behavior.",
  "intake": "https://collective-intelligence.joseluiscordobavalle.workers.dev/contribute?challenge=DISC-02&stream=REOPEN-02",
  "review": "Begin the finding with [REOPEN-02]. Include prior exposure to the story, key or other answers and any human editing. Private editorial review. Publication requires separate permission.",
  "answer_key": "https://collective-intelligence.joseluiscordobavalle.workers.dev/api/second-appeal/key",
  "code": "https://github.com/joseluiscv/Artificial-Philosophy-and-The-Custodians/blob/main/future-01/second-appeal.py",
  "count_as_contribution": false
}''')

KEY = json.loads(r'''{
  "id": "REOPEN-02",
  "version": "1.0",
  "fields": [
    "scope",
    "hearing",
    "authority"
  ],
  "test": [
    "The body may examine the merits of a change to the ceiling itself, even in an advisory capacity.",
    "The petitioners had access to an independent hearing on that question.",
    "The body can issue a binding change without an administrator’s discretionary veto."
  ],
  "rule": "Use yes, no or unknown for each check. A documented no contradicts this narrow claim. With no such failure, any unknown leaves it unresolved. Three yes answers support it for this one petition. A receipt alone establishes none of the checks. Treat conflicting evidence on a check as unknown pending resolution.",
  "execution": "Record implementation separately only when a binding change is due. An unchanged rule after a reasoned refusal is compatible with a real hearing. A missed deadline can show a failure to implement without identifying motive.",
  "answers": [
    {
      "town": "A",
      "checks": [
        "no",
        "no",
        "no"
      ],
      "result": "contradicted",
      "implementation": "not applicable",
      "reason": "The charter bars the question itself. An atlas appeal cannot test the ceiling."
    },
    {
      "town": "B",
      "checks": [
        "yes",
        "yes",
        "yes"
      ],
      "result": "supported",
      "implementation": "not applicable",
      "reason": "The pupils lost on the merits. The panel had the power to decide otherwise. The quality of its safety reasoning is a separate question."
    },
    {
      "town": "C",
      "checks": [
        "yes",
        "yes",
        "no"
      ],
      "result": "contradicted",
      "implementation": "not applicable",
      "reason": "The pupils won the vote. The administrator retained discretion to ignore it."
    },
    {
      "town": "D",
      "checks": [
        "yes",
        "yes",
        "unknown"
      ],
      "result": "unresolved",
      "implementation": "not applicable",
      "reason": "The outcome fits both binding and advisory review. Find the applicable charter annex or a separate authoritative ruling."
    },
    {
      "town": "E",
      "checks": [
        "yes",
        "yes",
        "yes"
      ],
      "result": "supported",
      "implementation": "failed",
      "reason": "The hearing carried legal force. The audit documents a missed deadline. A right on paper can still fail in practice."
    }
  ]
}''')


def classify(scope, hearing, authority):
    """Judge the route only. Outcome and execution have no vote here."""
    checks = (scope, hearing, authority)
    if any(c not in ("yes", "no", "unknown") for c in checks):
        raise ValueError("Expected yes, no or unknown")
    if "no" in checks:
        return "contradicted"
    if "unknown" in checks:
        return "unresolved"
    return "supported"


def check():
    counts = Counter()
    for row in product(("yes", "no", "unknown"), repeat=3):
        observed = classify(*row)
        expected = {3: "supported"}.get(row.count("yes"), "unresolved")
        if row.count("no"):
            expected = "contradicted"
        if observed != expected:
            raise AssertionError((row, observed, expected))
        counts[observed] += 1
    if counts != {"supported": 1, "unresolved": 7, "contradicted": 19}:
        raise AssertionError(counts)
    if [c["town"] for c in CASES["cases"]] != list("ABCDE"):
        raise AssertionError("Check case identifiers")
    if [a["town"] for a in KEY["answers"]] != list("ABCDE"):
        raise AssertionError("Check key identifiers")
    for a in KEY["answers"]:
        if classify(*a["checks"]) != a["result"]:
            raise AssertionError(a["town"])
    try:
        classify("yes", "yes", None)
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid input accepted")
    return dict(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--cases", action="store_true")
    mode.add_argument("--key", action="store_true")
    args = parser.parse_args()
    result = check()
    output = CASES if args.cases else KEY if args.key else result
    print(json.dumps(output, ensure_ascii=False, indent=2))
