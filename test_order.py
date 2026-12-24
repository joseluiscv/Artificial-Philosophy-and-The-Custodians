import unittest
from pathlib import Path
from check_order import check

class OrderTests(unittest.TestCase):
    def test_snapshots(self):
        for name, coverage, boundary_count in [("mock-allocation-v0.1",6,0),("alternative-v1",30,1)]:
            result = check(Path(__file__).parent / ("symbiosis-"+name+".csv"))
            self.assertTrue(all(result["margins"].values()))
            self.assertEqual(result["task_pairs_covered"],coverage)
            self.assertEqual(result["minimum_distinct_boundaries_per_pair"],boundary_count)
            self.assertEqual(sum(result["task_transitions"].values()),120)
            self.assertEqual(result["arm_transitions"],dict.fromkeys(["AB","AC","BA","BC","CA","CB"],20))
            self.assertFalse(result["extension_met"])

if __name__=="__main__":
    unittest.main()
