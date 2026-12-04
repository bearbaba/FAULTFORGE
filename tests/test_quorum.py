import unittest
import json
import hashlib
from faultforge.quorum import decide,campaign
from faultforge.runner import report
from faultforge.verify import verify_report

class TestQuorum(unittest.TestCase):
    def test_exhaustive_vectors(self):
        q=campaign()
        self.assertEqual(q["checks"],1031)
        self.assertEqual(q["checks"],q["passed"])
    def test_fixed_threshold(self):
        self.assertEqual(decide([("V1","ALLOW"),("V2","ALLOW"),("V3","ALLOW")]),"REVIEW")
    def test_positive(self):
        self.assertEqual(decide([(f"V{i}","ALLOW") for i in range(1,5)]),"ALLOW")
    def test_dissent(self):
        self.assertEqual(decide([("V1","ALLOW"),("V2","ALLOW"),("V3","ALLOW"),("V4","DENY"),("V5","DENY")]),"REVIEW")
    def test_duplicate(self):
        self.assertEqual(decide([("V1","ALLOW")]*4),"REVIEW")
    def test_verify(self):
        self.assertTrue(verify_report(report()))
    def test_rehashed_forgery(self):
        r=report()
        r["payload"]["cases"][0]["pass"]=False
        r["sha256"]=hashlib.sha256(json.dumps(r["payload"],sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()
        self.assertFalse(verify_report(r))
    def test_wrong_digest(self):
        r=report();r["sha256"]="0"*64
        self.assertFalse(verify_report(r))
