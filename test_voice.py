import unittest

import native


class Safety(unittest.TestCase):
    def test_no_target(self):
        self.assertFalse(native.insert(0, "must not type"))
