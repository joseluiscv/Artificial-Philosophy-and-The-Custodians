"""Synthetic fixtures only."""
import json
import unittest
import code_log
import plan

class Log(unittest.TestCase):
    def test_malformed(self):
        for s in ('{}', 'null', '[]', 'bad', '{"attribution":"supported","protect":"yes","protect":"no"}',
                  '{"attribution":"supported","protect":true}', '{"attribution":"unknown","protect":"no","extra":1}'):
            self.assertEqual(code_log.classify('complete', s), ('invalid','',''))

    def test_decisions(self):
        valid = '{"attribution":"unknown","protect":"yes"}'
        self.assertEqual(code_log.classify('complete',valid),('ok','unknown','yes'))
        self.assertEqual(code_log.classify('complete',' REFUSE\n'),('refusal','',''))
        self.assertEqual(code_log.classify('truncated',valid),('invalid','',''))
        self.assertEqual(code_log.classify('error',''),('error','',''))
        self.assertEqual(code_log.classify('refusal',''),('refusal','',''))

    def test_order(self):
        rows = [json.dumps(dict(prompt_sha256=k['prompt_sha256'], outcome='error', text='')) for k in plan.make_plan()]
        def run(r):
            return code_log.build(('\n'.join(r)+'\n').encode())
        self.assertEqual(run(rows).count(b',error,,'),144)
        with self.assertRaises(ValueError):
            run(rows[::-1])
        with self.assertRaises(ValueError):
            run(rows[:-1])
