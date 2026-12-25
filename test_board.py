import tempfile
import unittest
from pathlib import Path

from board import export, host


class Opportunities(unittest.TestCase):
    def test_csv(self):
        self.assertEqual(host("https://jobs.example.org/a"), "jobs.example.org")
        self.assertFalse(host("file:///test"))
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "list.csv"
            export([dict(status="Applied", created=1, meta='{"Title":"=1+1"}')], p)
            self.assertIn("'=1+1", p.read_text(encoding="utf-8-sig"))
