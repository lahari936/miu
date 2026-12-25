import tempfile
import unittest
from pathlib import Path

from main import Home, Qt, W

app = W.QApplication([])


class UI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.h = Home(Path(self.tmp.name), False)

    def tearDown(self):
        self.h.voice.abort()
        self.h.voice.tmp.cleanup()
        self.h.box.store.db.close()
        self.h.pet.hide()
        self.h.hide()
        self.h.deleteLater()
        app.sendPostedEvents(None, 52)
        self.tmp.cleanup()

    def test_pet(self):
        self.assertTrue(self.h.pet.windowFlags() & Qt.WindowType.FramelessWindowHint)
        for i in range(5):
            self.h.appearance.theme.setCurrentIndex(i)
        self.h.pet.pose("celebrating")
        self.h.capture()
        self.assertTrue(self.h.isVisible())
