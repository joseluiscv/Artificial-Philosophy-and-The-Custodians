import unittest
from score import account

class SyntheticAccounting(unittest.TestCase):
    def setUp(self):
        self.key = {"a":"valid","b":"valid","c":"valid","d":"false","e":"unresolved"}
    def test_new(self):
        x=account(["a"],["b"],["a","b","c"],self.key)
        self.assertEqual((x["new_valid"],x["lost_valid"]),(1,0))
    def test_loss(self):
        x=account(["a"],["b"],["b","c"],self.key)
        self.assertEqual((x["new_valid"],x["lost_valid"]),(1,1))
    def test_duplicate(self):
        x=account(["a","a"],["a","b"],["a","a","b","c","c"],self.key)
        self.assertEqual((x["baseline_valid"],x["final_valid"],x["new_valid"]),(2,3,1))
    def test_false_not_valid(self):
        x=account(["a"],["d"],["a","d"],self.key)
        self.assertEqual((x["new_valid"],x["final_false"],x["baseline_valid"]),(0,1,1))
    def test_unresolved(self):
        x=account([],[],["e","unknown"],self.key)
        self.assertEqual((x["final_unresolved"],x["final_false"],x["new_valid"]),(2,0,0))
    def test_empty_complete(self):
        x=account(["a"],["b"],[],self.key)
        self.assertEqual((x["lost_valid"],x["final_valid"]),(2,0))
    def test_missing(self):
        self.assertIsNone(account([],[],None,self.key,state="missing")["new_valid"])
    def test_incomplete(self):
        self.assertIsNone(account(["a"],["b"],["a"],self.key,state="incomplete")["lost_valid"])
    def test_refused(self):
        self.assertIsNone(account([],[],None,self.key,state="refused")["final_false"])
    def test_withdrawn(self):
        self.assertIsNone(account([],[],None,self.key,state="withdrawn")["final_valid"])
    def test_invalid_adjudication(self):
        with self.assertRaises(ValueError):
            account([],[],[],{"x":"maybe"})
    def test_invalid_state_and_id(self):
        with self.assertRaises(ValueError):
            account([],[],[],{},state="other")
        with self.assertRaises(ValueError):
            account([],[],[" "],{})
        with self.assertRaises(ValueError):
            account([],[],None,{})
if __name__=="__main__":
    unittest.main()
