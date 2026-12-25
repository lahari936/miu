import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from store import Store


class Safety(unittest.TestCase):
    def test_rollback_and_schema(self):
        with tempfile.TemporaryDirectory() as d:
            s = Store(Path(d))
            self.assertEqual(s.db.execute("pragma user_version").fetchone()[0], 1)
            s.add("keep")
            s.db.execute("delete from items")
            s.db.close()
            s = Store(Path(d))
            self.assertEqual(s.find()[0]["body"], "keep")
            s.db.close()

    def test_invalid_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            s = Store(Path(d))
            s.add("keep")
            r = dict(s.find()[0])
            r["body"] = "must rollback"
            for invalid in ("../outside", "f" * 64):
                with zipfile.ZipFile(Path(d) / "b.zip", "w") as z:
                    z.writestr("items.json", json.dumps([r, dict(r, digest=invalid)]))
                    z.writestr(invalid, b"incorrect")
                with self.assertRaises(ValueError):
                    s.restore(Path(d) / "b.zip")
                self.assertEqual(len(s.find()), 1)
            s.db.close()
