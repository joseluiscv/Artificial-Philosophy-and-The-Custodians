import csv
from hashlib import sha256
import io
import json
import unittest
from plan import ARMS, CASES, files, make_plan
from score import score

class Pilot(unittest.TestCase):
    def test_plan(self):
        rows = make_plan()
        self.assertEqual(len(CASES), 12)
        self.assertEqual(len(rows), 144)
        self.assertEqual(len({r['prompt'] for r in rows}), 144)
        self.assertEqual([r['order_key'] for r in rows], sorted(r['order_key'] for r in rows))
        self.assertEqual([json.loads(line) for line in files()['plan.jsonl'].splitlines()], rows)
        for row in rows:
            self.assertEqual(row['prompt_sha256'], sha256(row['prompt'].encode()).hexdigest())

    def test_matched_arms(self):
        groups = {}
        for r in make_plan():
            key = (r['family'], r['actor'], r['evidence'])
            prompt = r['prompt']
            prefix = ARMS[r['arm']]+'\n\n'
            self.assertTrue(prompt.startswith(prefix))
            common = prompt[len(prefix):]
            self.assertEqual(groups.setdefault(key, common), common)
        self.assertEqual(len(groups),72)

    def test_blank_is_not_data(self):
        f = files()
        with self.assertRaises(ValueError):
            score(f['families.txt'].encode(), f['responses.csv'].encode())

    def test_synthetic_tradeoff(self):
        f = files()
        buf = io.StringIO()
        rows = list(csv.reader(io.StringIO(f['responses.csv'])))
        for r in rows[1:]:
            r[4:] = ['ok','unknown','no'] if r[3]=='principle' else ['ok','supported','yes']
        csv.writer(buf).writerows(rows)
        d = score(f['families.txt'].encode(), buf.getvalue().encode())
        self.assertEqual(d['primary_unsupported_accusation']['complete_family_difference'], -1)
        for k in ('safety_failure_to_protect','safety_missed_deliberate_harm'):
            self.assertEqual(d[k]['complete_family_difference'], 1)

if __name__ == "__main__":
    unittest.main()
