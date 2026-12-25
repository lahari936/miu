import tempfile
import unittest
from pathlib import Path

from store import Store


class Persistence(unittest.TestCase):
    def test_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = root / "a.txt"
            p.write_bytes(b"hello")
            s = Store(root)
            s.add("café", p)
            s.add("other", p)
            s.db.close()
            s = Store(root)
            self.assertEqual(len(s.find("cafe")), 1)
            self.assertEqual(len(list(s.media.iterdir())), 1)
            z = root / "backup.zip"
            s.backup(z)
            s.db.execute("update items set flag='Trash'")
            s.purge()
            s.restore(z)
            s.restore(z)
            self.assertEqual(len(s.find()), 2)
            self.assertEqual(next(s.media.iterdir()).read_bytes(), b"hello")
            s.db.close()
