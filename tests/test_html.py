import unittest
from faultforge.runner import report
from faultforge.html_report import render

class TestHTML(unittest.TestCase):
    def test_verified_report(self):
        r=report();h=render(r)
        self.assertIn(r["sha256"],h)
        self.assertIn("1031/1031",h)
        self.assertIn("133/133",h)
        self.assertIn("7/7",h)
        self.assertIn("Not live consensus",h)
        self.assertNotIn("<script",h)
    def test_tampered_report(self):
        r=report();r["payload"]["summary"]["passed"]=999
        with self.assertRaises(ValueError):render(r)
