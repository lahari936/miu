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
        self.h.note.hide()
        self.h.voice.abort()
        self.h.voice.tmp.cleanup()
        self.h.box.store.db.close()
        self.h.pet.hide()
        self.h.hide()
        self.h.deleteLater()
        app.sendPostedEvents(None, 52)
        self.tmp.cleanup()

    def test_composer(self):
        box = self.h.box
        box.text.setPlainText("an idea")
        box.send.click()
        self.assertEqual(box.list.count(), 1)
        self.assertTrue(box.list.accessibleName())
        box.list.setCurrentRow(0)
        box.action("Trash")
        self.assertEqual(box.list.count(), 0)
        box.flag.setCurrentText("Trash")
        box.list.setCurrentRow(0)
        box.action("Restore")
        self.assertEqual(len(box.store.find()), 1)

    def test_click_keyboard_draft(self):
        from PySide6.QtTest import QTest

        h = self.h
        h.pet.show()
        QTest.mouseClick(h.pet, Qt.MouseButton.LeftButton)
        app.processEvents()
        self.assertTrue(h.note.isVisible())
        self.assertFalse(h.isVisible())
        self.assertLess(h.note.width(), 350)
        h.note.editor.setPlainText("a little thought")
        QTest.keyClick(h.note.editor, Qt.Key.Key_Escape)
        self.assertFalse(h.note.isVisible())
        self.assertEqual(h.note.draft(), "a little thought")
        h.shortcut("capture")
        app.processEvents()
        QTest.keyClick(
            h.note.editor, Qt.Key.Key_Return, Qt.KeyboardModifier.ControlModifier
        )
        self.assertFalse(h.note.isVisible())
        self.assertEqual(h.box.store.find()[0]["body"], "a little thought")
        self.assertFalse(h.note.draft())

    def test_size_and_position(self):
        from PySide6.QtCore import QPoint, QRect, QSize

        from sticky import fit

        self.assertEqual(
            fit(QPoint(-5, 2000), QSize(342, 310), QRect(-1200, 0, 1200, 800)),
            QPoint(-342, 490),
        )
        h = self.h
        h.pet.show()
        h.note.settings()
        h.note.scale.setValue(224)
        self.assertEqual(h.pet.width(), 224)
        self.assertEqual(h.cfg.value("size"), 224)
        h.note.palette_box.setCurrentIndex(4)
        self.assertEqual(h.appearance.theme.currentText(), "Midnight Bloom")
        h.note.hide()
        h.capture()
        self.assertTrue(h.pet.screen().availableGeometry().contains(h.note.geometry()))
        self.assertFalse(h.note.geometry().intersects(h.pet.geometry()))

    def test_pinned_and_recent(self):
        h = self.h
        h.capture()
        n = h.note
        n.pin.click()
        n.editor.setPlainText("study the moon")
        n.save.click()
        self.assertTrue(n.isVisible())
        n.editor.setPlainText("unfinished draft")
        n.history()
        n.search.setText("moon")
        n.open_first()
        self.assertEqual(n.editor.toPlainText(), "study the moon")
        n.editor.setPlainText("watch the moon")
        n.commit()
        self.assertEqual(n.editor.toPlainText(), "unfinished draft")
        self.assertEqual(h.box.store.find()[0]["body"], "watch the moon")

    def test_voice_checklist(self):
        h = self.h
        h.capture()
        h.note.editor.setPlainText("This draft must stay")
        voice = h.voice
        voice.action = 0
        voice.item = h.box.add(
            "", Path(__file__).parent / "site" / "sample.wav", "Voice"
        )
        words = "I need to buy milk, call Maya and send the report tomorrow."
        voice.accept_transcript(words)
        self.assertEqual(h.note.editor.toPlainText(), "This draft must stay")
        self.assertEqual(h.note.tasks.count(), 3)
        self.assertEqual(h.planner.list.count(), 3)
        self.assertTrue(h.note.tasks.isVisible())
        self.assertEqual(h.box.store.find(kind="Voice")[0]["body"], words)
        h.note.tasks.item(0).setCheckState(Qt.CheckState.Checked)
        app.processEvents()
        voice.accept_transcript(words)
        self.assertEqual(h.note.tasks.count(), 2)
        self.assertEqual(h.planner.list.count(), 2)
        self.assertEqual(len(h.box.store.find(kind="Task")), 3)
        self.assertEqual(h.note.tasks.item(0).text(), "Call Maya")

    def test_spoken_thought(self):
        h = self.h
        h.voice.action = 1
        h.voice.accept_transcript("The sky looks beautiful.")
        self.assertEqual(h.note.tasks.count(), 0)
        h.voice.accept_transcript("Remember to finish the assignment.")
        self.assertEqual(h.note.tasks.count(), 1)

    def test_pet(self):
        self.assertTrue(self.h.pet.windowFlags() & Qt.WindowType.FramelessWindowHint)
        for i in range(5):
            self.h.appearance.theme.setCurrentIndex(i)
        self.h.pet.pose("celebrating")
        self.h.capture()
        self.assertTrue(self.h.note.isVisible())
        self.assertFalse(self.h.isVisible())
