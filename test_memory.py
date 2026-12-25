import tempfile
import time
import unittest
from pathlib import Path

from store import Store


class Memory(unittest.TestCase):
    def test_evidence(self):
        with tempfile.TemporaryDirectory() as t:
            s = Store(Path(t))
            i = s.add("placement https://example.org")
            s.add("https://example.com")
            self.assertEqual(
                [r["id"] for r in s.find("Find the internship link I saved today")], [i]
            )
            s.add("field notes", kind="Voice", created=time.time() - 86400)
            self.assertEqual(
                s.find("What did I say in yesterday's voice note?")[0]["body"],
                "field notes",
            )
            self.assertEqual(s.find("absent"), [])
            s.db.close()
