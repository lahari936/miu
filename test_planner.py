import datetime
import tempfile
import unittest
from pathlib import Path

from planner import due, parse
from store import Store


class Schedule(unittest.TestCase):
    def test_restart(self):
        with tempfile.TemporaryDirectory() as d:
            s = Store(Path(d))
            s.add("stretch", due=100, period=60)
            s.db.close()
            s = Store(Path(d))
            self.assertEqual(len(due(s.db, 225)), 1)
            self.assertFalse(due(s.db, 225))
            self.assertEqual(s.find()[0]["due"], 280)
            s.db.close()

    def test_commands(self):
        n = datetime.datetime(2025, 1, 1)
        self.assertEqual(
            parse("Remind me tomorrow at 10 AM to apply.", n)[1],
            datetime.datetime(2025, 1, 2, 10).timestamp(),
        )
        self.assertEqual(parse("Remind me every two hours to drink water.", n)[2], 7200)
        self.assertIsNone(parse("Remind me tomorrow at 10", n))
