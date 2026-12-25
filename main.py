import subprocess
import sys
from pathlib import Path

from PySide6 import QtCore as C
from PySide6 import QtGui as G
from PySide6 import QtWidgets as W

import native

Qt = C.Qt
art = Path(__file__).with_name("bunny.svg")


def button(label, fn):
    b = W.QPushButton(label)
    b.clicked.connect(lambda: fn())
    return b


def row(layout, *widgets):
    line = W.QHBoxLayout()
    layout.addLayout(line)
    for widget in widgets:
        line.addWidget(widget)


class Pet(W.QLabel):
    def __init__(self, host):
        super().__init__(
            None,
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint,
        )
        self.host = host
        self.setWindowTitle("Miu bunny")
        self.setToolTip(
            "Click for a note · Drag to move · Ctrl + scroll to resize · Right-click for settings"
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(128, 158)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setAccessibleName("Miu, click to capture or drag to move")
        self.anim = C.QPropertyAnimation(self, b"pos")
        self.anim.setDuration(430)
        self.reset = C.QTimer(self)
        self.reset.setSingleShot(True)
        self.reset.timeout.connect(lambda: self.pose("idle"))
        self.pose("idle")
        p = host.cfg.value(
            "position",
            W.QApplication.primaryScreen().availableGeometry().bottomRight()
            - C.QPoint(165, 210),
        )
        screen = W.QApplication.screenAt(p) or W.QApplication.primaryScreen()
        rect = screen.availableGeometry()
        self.move(
            max(rect.left(), min(p.x(), rect.right() - self.width())),
            max(rect.top(), min(p.y(), rect.bottom() - self.height())),
        )

    def pose(self, state):
        self.state = state
        self.reset.stop()
        self.anim.stop()
        glyph, dy = {
            "idle": ("", -2),
            "sleeping": ("z Z", 3),
            "listening": ("♪", -3),
            "recording": ("● REC", -4),
            "thinking": ("•••", -2),
            "saving": ("✓", -5),
            "celebrating": ("★", -14),
            "reminding": ("!", -8),
            "error": ("?", 4),
            "drag": ("＋", -6),
        }[state]
        pix = G.QPixmap(self.size() * 2)
        pix.fill(Qt.GlobalColor.transparent)
        painter = G.QPainter(pix)
        painter.scale(2, 2)
        painter.setPen(G.QColor("#ac2851"))
        painter.setFont(G.QFont("Segoe UI", 11, 700))
        painter.drawText(0, 0, self.width(), 25, Qt.AlignmentFlag.AlignCenter, glyph)
        from style import draw

        draw(painter, self, art)
        painter.end()
        pix.setDevicePixelRatio(2)
        self.setPixmap(pix)
        if self.isVisible() and not self.host.cfg.value("still", False, bool):
            self.anim.setStartValue(self.pos())
            self.anim.setKeyValueAt(0.5, self.pos() + C.QPoint(0, dy))
            self.anim.setEndValue(self.pos())
            self.anim.start()
        if state in ("saving", "celebrating", "error", "reminding"):
            self.reset.start(1600)

    def wheelEvent(self, e):
        if e.modifiers() & Qt.KeyboardModifier.ControlModifier:
            size = self.host.appearance.size
            size.setValue(size.value() + (8 if e.angleDelta().y() > 0 else -8))
            e.accept()
        else:
            e.ignore()

    def mousePressEvent(self, e):
        self.anim.stop()
        self.origin = e.globalPosition().toPoint()
        self.start = self.pos()

    def mouseMoveEvent(self, e):
        self.move(self.start + e.globalPosition().toPoint() - self.origin)

    def mouseReleaseEvent(self, e):
        from sticky import fit

        self.move(fit(self.pos(), self.size(), self.screen().availableGeometry()))
        self.host.cfg.setValue("position", self.pos())
        if (
            self.pos() - self.start
        ).manhattanLength() >= 5 and self.host.note.isVisible():
            self.host.note.anchor()
        if e.button() == Qt.MouseButton.RightButton:
            self.host.menu.popup(e.globalPosition().toPoint())
        elif (self.pos() - self.start).manhattanLength() < 5:
            if self.host.note.isVisible():
                self.host.note.hide()
            else:
                self.host.capture()


class Home(W.QWidget):
    hot = C.Signal(str)

    def __init__(self, root, live=True):
        super().__init__()
        self.root = root
        root.mkdir(exist_ok=True, parents=True)
        self.cfg = C.QSettings(str(root / "prefs.ini"), C.QSettings.Format.IniFormat)
        self.setWindowTitle("Miu   •   Your little second brain")
        self.resize(820, 740)
        self.pet = Pet(self)
        self.menu = W.QMenu(self)
        self.tray = W.QSystemTrayIcon(G.QIcon(str(art)), self)
        self.tray.setContextMenu(self.menu)
        self.menu.addAction("Capture   Ctrl+Alt+M", self.capture)
        self.focus = self.menu.addAction("Focus mode")
        self.focus.setCheckable(True)
        self.focus.toggled.connect(self.visibility)
        self.menu.addAction("Restart", self.restart)
        self.menu.addAction("Quit", W.QApplication.quit)
        self.tray.activated.connect(
            lambda why: (
                self.capture()
                if why == W.QSystemTrayIcon.ActivationReason.Trigger
                else None
            )
        )
        outer = W.QVBoxLayout(self)
        self.tabs = W.QTabWidget()
        outer.addWidget(self.tabs)
        self.inbox = self.page("Inbox")
        self.settings = self.page("Settings")
        if sys.platform in ("win32", "linux", "darwin"):
            self.toggle("Start at login", "startup", native.startup)
        from inbox import Inbox

        self.box = Inbox(self, button, row)
        from voice import Voice

        self.voice = Voice(self, button, row)
        from planner import Planner

        self.planner = Planner(self, button, row)
        self.tabs.currentChanged.connect(lambda _: self.planner.refresh())
        from board import Board

        self.board = Board(self, button, row)
        from style import Style

        self.appearance = Style(self, button, row)
        self.settings.addStretch()
        from sticky import Sticky

        self.note = Sticky(self)
        for label, fn in [
            ("Recent notes", self.note.history),
            ("Pet settings", self.note.settings),
            ("Workspace", self.workspace),
        ]:
            action = G.QAction(label, self)
            action.triggered.connect(lambda checked=False, cb=fn: cb())
            self.menu.insertAction(self.focus, action)
        self.timer = C.QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.hot.connect(self.shortcut)
        if live:
            self.tray.show()
            self.visibility()
            self.timer.start(3000)
            if sys.platform == "win32":
                self.register_windows_keys()
                return
            try:
                from pynput.keyboard import GlobalHotKeys

                self.keys = GlobalHotKeys(
                    {
                        "<ctrl>+<alt>+d": lambda: self.hot.emit("dictate"),
                        "<ctrl>+<alt>+m": lambda: self.hot.emit("capture"),
                    }
                )
                self.keys.start()
            except (ImportError, OSError, RuntimeError):
                self.tray.showMessage("Miu", "Global shortcuts unavailable")

    def register_windows_keys(self):
        self.bindings = native.register_keys(int(self.winId()))
        app = C.QCoreApplication.instance()
        if app:
            app.aboutToQuit.connect(self.release_keys)
        if len(self.bindings) != 2:
            self.tray.showMessage(
                "Miu", "A shortcut is already in use. Click the bunny to capture."
            )

    def release_keys(self):
        if hasattr(self, "bindings"):
            native.unregister_keys(int(self.winId()), self.bindings)
            self.bindings.clear()

    def nativeEvent(self, event_type, message):
        if sys.platform == "win32" and hasattr(self, "bindings"):
            key = native.key_message(message, self.bindings)
            if key:
                self.hot.emit(key)
                return True, 0
        return super().nativeEvent(event_type, message)

    def page(self, name):
        panel = W.QWidget()
        self.tabs.addTab(panel, name)
        return W.QVBoxLayout(panel)

    def toggle(self, label, key, fn):
        box = W.QCheckBox(label)
        box.setChecked(bool(self.cfg.value(key, False, bool)))
        box.toggled.connect(fn)
        box.toggled.connect(lambda on: self.cfg.setValue(key, on))
        self.settings.addWidget(box)
        return box

    def restart(self):
        self.release_keys()
        subprocess.Popen(native.command())
        W.QApplication.quit()

    def visibility(self):
        self.pet.setVisible(not self.focus.isChecked() and not native.fullscreen())

    def tick(self):
        self.planner.tick()
        self.visibility()

    def shortcut(self, key):
        if key == "dictate":
            self.voice.toggle(True)
            return
        self.capture()

    def capture(self):
        self.note.reveal()
        self.note.compose()

    def workspace(self, index=0):
        self.note.hide()
        self.tabs.setCurrentIndex(index)
        self.showNormal()
        self.raise_()
        self.activateWindow()
        if index == 0:
            self.box.text.setFocus()

    def closeEvent(self, e):
        if W.QSystemTrayIcon.isSystemTrayAvailable():
            self.hide()
            e.ignore()
        else:
            W.QApplication.quit()


if __name__ == "__main__":
    app = W.QApplication(sys.argv)
    if "--smoke" in sys.argv:
        import tempfile

        with tempfile.TemporaryDirectory() as folder:
            check = Home(Path(folder), False)
            check.note.editor.setPlainText("offline smoke")
            check.note.commit()
            check.pet.show()
            check.capture()
            app.processEvents()
            ok = bool(check.box.store.find("smoke")) and not check.pet.pixmap().isNull()
            if "--voice-test" in sys.argv:
                import shutil

                v = check.voice
                v.action = 0
                shutil.copyfile(Path("site") / "sample.wav", v.path)
                v.recording = True
                v.changed(v.recorder.RecorderState.StoppedState)
                loop = C.QEventLoop()
                timer = C.QTimer()
                timer.timeout.connect(lambda: loop.quit() if not v.busy else None)
                timer.start(150)
                C.QTimer.singleShot(120000, loop.quit)
                loop.exec()
                ok = (
                    ok
                    and check.note.tasks.count() == 1
                    and "report" in check.note.tasks.item(0).text().lower()
                )
            check.note.hide()
            check.voice.abort()
            check.box.store.db.close()
            check.cfg.sync()
            sys.exit(0 if ok else 1)
    app.setApplicationName("Miu")
    app.setWindowIcon(G.QIcon(str(art)))
    app.setQuitOnLastWindowClosed(False)
    home = Home(
        Path(
            C.QStandardPaths.writableLocation(
                C.QStandardPaths.StandardLocation.AppLocalDataLocation
            )
        )
    )
    app.aboutToQuit.connect(home.note.flush)
    if "--note" in sys.argv:
        home.capture()
    sys.exit(app.exec())
