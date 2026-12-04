import unittest
from faultforge.runner import run,report,MUTANTS
from faultforge.oracle import expected
from faultforge.corpus import baseline

class TestLab(unittest.TestCase):
    def test_reference(self):
        failures=[x["id"] for x in run() if not x["pass"]]
        self.assertEqual(failures,[])
    def test_mutants(self):
        for m in MUTANTS:
            with self.subTest(m=m):
                self.assertTrue(any(not x["pass"] for x in run(m)))
    def test_reproducibility(self):
        self.assertEqual(report(),report())
    def test_seed_variation(self):
        self.assertNotEqual(report(1)["sha256"],report(2)["sha256"])
    def test_positive_control(self):
        self.assertEqual(expected(baseline(),("E1","E2"),"case-001",1),"ALLOW")
