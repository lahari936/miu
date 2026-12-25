import unittest
from datetime import datetime

import native
from spoken_tasks import actions


class Extraction(unittest.TestCase):
    def test_speech(self):
        now = datetime(2026, 1, 3, 11)
        self.assertEqual(
            actions("Remind me tomorrow at 10 a.m. to apply.", now),
            [["Apply", datetime(2026, 1, 4, 10).timestamp(), 0]],
        )
        self.assertEqual(
            actions("Buy milk and eggs. Call Dad. Call Dad.", now),
            [["Buy milk and eggs", 0, 0], ["Call Dad", 0, 0]],
        )
        self.assertEqual(
            actions("Don't buy coffee or tea. I already sent the report.", now), []
        )
        self.assertEqual(
            actions("Remember to send the project report tomorrow morning.", now),
            [["Send the project report tomorrow morning", 0, 0]],
        )


class Safety(unittest.TestCase):
    def test_no_target(self):
        self.assertFalse(native.insert(0, "must not type"))
