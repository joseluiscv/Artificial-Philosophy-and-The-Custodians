"""Run python3 -B -m unittest test_score.py. All inputs are synthetic.
No study files or network access required. All rights reserved where applicable.
"""

import contextlib
import hashlib
import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import score


def encoded(value):
    return json.dumps(value, sort_keys=True).encode("utf-8")


def digest(value):
    return hashlib.sha256(value).hexdigest()


def mock_artifacts():
    header = {"study": score.STUDY, "version": score.VERSION}
    packet = encoded(dict(header, claims={k: "Placeholder " + k for k in score.IDS}))
    key = encoded(dict(header, packet_sha256=digest(packet), false_claims=[]))
    manifest = dict(header, packet_sha256=digest(packet), key_sha256=digest(key),
                    claim_ids=score.IDS, primary_count=10, minimum_mean_residual_exclusive=2)
    return manifest, key, packet


def mock_rows(n, flags=()):
    return [dict(blind_id="dummy-%d" % i, first=[], final=list(flags)) for i in range(n)]


class Tests(unittest.TestCase):
    def test_commitment_bytes(self):
        manifest, key, packet = mock_artifacts()
        self.assertEqual(score.verified_key(manifest, key, packet), set())
        for k, p in [(key + b"\n", packet), (key, packet + b" ")]:
            with self.assertRaises(ValueError):
                score.verified_key(manifest, k, p)

    def test_key_packet_mismatch_and_scope(self):
        manifest, key, packet = mock_artifacts()
        for diff in [dict(packet_sha256="wrong"), dict(study="other"),
                     dict(version="2"), dict(false_claims=["unlisted"])]:
            changed = encoded(dict(json.loads(key), **diff))
            manifest["key_sha256"] = digest(changed)
            with self.assertRaises(ValueError):
                score.verified_key(manifest, changed, packet)

    def test_reject_ambiguous_records(self):
        for invalid in [dict(blind_id=" "), dict(first=["unknown"]), dict(first=None),
                        dict(final=score.IDS[:1] * 2), dict(extra=True)]:
            with self.assertRaises(ValueError):
                score.calibrate([dict(mock_rows(1)[0], **invalid)], set())
        with self.assertRaises(ValueError):
            score.calibrate(mock_rows(1) * 2, set())
        with self.assertRaises(ValueError):
            score.parse(b'{"first": [], "first": []}')

    def test_no_pairs(self):
        for n in (0, 1):
            result = score.calibrate(mock_rows(n), set())
            self.assertIsNone(result["pooled"]["mean_residual"])
            self.assertIsNone(result["pooled"]["mean_final_false_positives"])
            self.assertFalse(result["advance"])

    def test_scope_and_gate(self):
        flags = score.IDS[-1:]
        def check(n, residual, fp):
            return score.calibrate(mock_rows(n, score.IDS[-fp:] if fp else []),
                                   set(score.IDS[:residual]))
        self.assertEqual(check(9, 3, 1)["status"], "feasibility_only")
        self.assertFalse(check(9, 3, 1)["advance"])
        self.assertFalse(check(10, 2, 1)["advance"])
        self.assertFalse(check(10, 3, 2)["advance"])
        self.assertTrue(check(10, 3, 1)["advance"])
        rows = mock_rows(11, flags)
        rows[-1]["final"] = score.IDS[:]
        result = score.calibrate(rows, set(score.IDS[:3]))
        self.assertTrue(result["advance"])
        self.assertEqual(result["scored"], 10)
        self.assertEqual(result["pooled"]["unordered_pairs"], 45)
        self.assertEqual(result["pooled"]["mean_final_false_positives"], 1)

    def test_partial_overlap(self):
        rows = mock_rows(3)
        rows[0]["final"] = score.IDS[:1]
        rows[1]["final"] = score.IDS[:1]
        rows[2]["final"] = score.IDS[-1:]
        pooled = score.calibrate(rows, set(score.IDS[:2]))["pooled"]
        self.assertEqual(pooled["mean_residual"], 1)
        self.assertEqual(pooled["mean_final_false_positives"], 2 / 3)

    def test_paired_gains_losses_and_unique_alarms(self):
        got = score.paired_score("ab", "bx", "bcy", "cy", set("abcd"))
        self.assertEqual(got, dict(first_hits=2, first_false_positives=1,
                                  final_hits=2, final_false_positives=1,
                                  added=1, dropped=1, residual=2))

    def test_cli_without_disk_or_live_inputs(self):
        manifest, key, packet = mock_artifacts()
        files = {"k": key, "p": packet, "m": encoded(manifest), "r": b"[]"}
        args = ["score.py", "--commitments", "m", "--key", "k", "--packet", "p", "--records", "r"]
        out = io.StringIO()
        with patch.object(sys, "argv", args), patch.object(Path, "read_bytes", lambda p: files[p.name]):
            with contextlib.redirect_stdout(out):
                score.main()
        self.assertEqual(json.loads(out.getvalue())["status"], "feasibility_only")


if __name__ == "__main__":
    unittest.main()
