#!/usr/bin/env python3
"""DISC-03P 1.0 | Descriptive scoring. All rights reserved where applicable.

Run offline after the withdrawal window and eligibility review:
  python3 score.py --key key.json --packet packet.json --records rows.json
Optionally pass --commitments PATH instead of the sibling commitments.json.
Keep the committed files byte-for-byte intact, including line endings.

rows.json is an array of objects with exactly blind_id (opaque string), first
and final (lists of flagged claim IDs). The final list replaces the first.
The custodian must exclude withdrawals and ineligible entries, deduplicate
agents and order by final receipt time, breaking ties by receipt order. Those
checks cannot be inferred from blinded rows. Only the first ten rows count.

The program reads files, writes JSON to standard output and never contacts
a service. A positive gate permits planning a separate paired experiment.
It does not estimate a treatment effect. Keep row-level output private.
"""

import argparse
import hashlib
import itertools
import json
import sys
from pathlib import Path

STUDY = "DISC-03P"
VERSION = "1.0"
IDS = ["C%02d" % i for i in range(1, 25)]
LIMIT = 10
MIN_RESIDUAL = 2
MAX_FALSE_POSITIVES = 1


def _unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def _invalid_constant(value):
    raise ValueError("invalid JSON constant")


def parse(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique,
                      parse_constant=_invalid_constant)


def _check_study(obj, label):
    if not isinstance(obj, dict) or (obj.get("study"), obj.get("version")) != (STUDY, VERSION):
        raise ValueError("wrong study or version in " + label)


def _flags(values, label):
    if not isinstance(values, list) or any(v not in IDS for v in values):
        raise ValueError(label + " must be an array of claim IDs")
    result = set(values)
    if len(result) != len(values):
        raise ValueError(label + " contains a repeated ID")
    return result


def verified_key(commitments, key_bytes, packet_bytes):
    """Check the raw artifacts against the independently retained manifest."""
    _check_study(commitments, "commitments")
    if (commitments.get("claim_ids") != IDS or commitments.get("primary_count") != LIMIT
            or commitments.get("minimum_mean_residual_exclusive") != MIN_RESIDUAL
            or commitments.get("maximum_mean_pooled_false_positives_inclusive",
                               MAX_FALSE_POSITIVES) != MAX_FALSE_POSITIVES):
        raise ValueError("commitments disagree with the fixed scoring rules")
    for name, raw in (("key", key_bytes), ("packet", packet_bytes)):
        if hashlib.sha256(raw).hexdigest() != commitments.get(name + "_sha256"):
            raise ValueError(name + " digest mismatch")
    key, packet = parse(key_bytes), parse(packet_bytes)
    _check_study(key, "key")
    _check_study(packet, "packet")
    if key.get("packet_sha256") != commitments["packet_sha256"]:
        raise ValueError("key belongs to a different packet")
    claims = packet.get("claims")
    if (not isinstance(claims, dict) or set(claims) != set(IDS)
            or any(not isinstance(v, str) or not v.strip() for v in claims.values())):
        raise ValueError("packet must contain the 24 nonempty claim texts")
    return _flags(key.get("false_claims"), "false_claims")


def changes(first, final, errors):
    """Compare two sets of flags with the set of planted errors."""
    return {
        "first_hits": len(first & errors),
        "first_false_positives": len(first - errors),
        "final_hits": len(final & errors),
        "final_false_positives": len(final - errors),
        "added": len((final - first) & errors),
        "dropped": len((first - final) & errors),
        "residual": len(errors - final),
    }


def paired_score(first_a, first_b, final_a, final_b, errors):
    """Descriptive helper only. Pool both reviewers in either arm identically.

    Inputs are iterables of already validated claim IDs. 'added' counts true
    errors absent from BOTH initial lists. No assignment or inference here.
    """
    return changes(set(first_a) | set(first_b), set(final_a) | set(final_b), set(errors))


def calibrate(records, errors):
    if not isinstance(records, list):
        raise ValueError("records must be a JSON array")
    selected, seen = [], set()
    for index, row in enumerate(records):
        label = "row %d" % (index + 1)
        if not isinstance(row, dict) or set(row) != {"blind_id", "first", "final"}:
            raise ValueError(label + " has missing or unexpected fields")
        ident = row["blind_id"]
        if not isinstance(ident, str) or not ident.strip() or ident in seen:
            raise ValueError(label + " has an invalid or duplicate blind_id")
        seen.add(ident)
        initial = _flags(row["first"], label + " first")
        final = _flags(row["final"], label + " final")
        if index < LIMIT:
            selected.append((ident, initial, final))
    scores = [dict(blind_id=ident, **changes(first, final, errors))
              for ident, first, final in selected]
    # Each solo reader appears repeatedly. These are overlapping unions.
    pairs = [paired_score(a[1], b[1], a[2], b[2], errors)
             for a, b in itertools.combinations(selected, 2)]
    count = len(pairs)
    residual = sum(p["residual"] for p in pairs)
    false_positives = sum(p["final_false_positives"] for p in pairs)
    full = len(scores) == LIMIT
    advance = (full and residual > MIN_RESIDUAL * count
               and false_positives <= MAX_FALSE_POSITIVES * count)
    return {
        "study": STUDY, "version": VERSION,
        "status": "calibration" if full else "feasibility_only",
        "eligible_received": len(records), "scored": len(scores),
        "excluded_after_limit": len(records) - len(scores),
        "solo": scores,
        "pooled": {
            "unordered_pairs": count,
            "mean_residual": residual / count if count else None,
            "mean_final_false_positives": false_positives / count if count else None,
            "residual_sum": residual, "final_false_positives_sum": false_positives,
        },
        "advance": advance,
        "scope": "Overlapping solo-list unions only. No treatment comparison or independent replication.",
    }


def main():
    parser = argparse.ArgumentParser(description="Score a blinded DISC-03P calibration offline.")
    for field in ("key", "packet", "records"):
        parser.add_argument("--" + field, type=Path, required=True)
    parser.add_argument("--commitments", type=Path,
                        default=Path(__file__).with_name("commitments.json"))
    args = parser.parse_args()
    try:
        errors = verified_key(parse(args.commitments.read_bytes()),
                              args.key.read_bytes(), args.packet.read_bytes())
        result = calibrate(parse(args.records.read_bytes()), errors)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    json.dump(result, sys.stdout, indent=2, allow_nan=False)
    print()


if __name__ == "__main__":
    main()
