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

    def mousePressEvent(self, e):
        self.anim.stop()
        self.origin = e.globalPosition().toPoint()
        self.start = self.pos()

    def mouseMoveEvent(self, e):
        self.move(self.start + e.globalPosition().toPoint() - self.origin)

    def mouseReleaseEvent(self, e):
        self.host.cfg.setValue("position", self.pos())
        if e.button() == Qt.MouseButton.RightButton:
            self.host.menu.popup(e.globalPosition().toPoint())
        elif (self.pos() - self.start).manhattanLength() < 5:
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
        self.timer = C.QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.hot.connect(self.shortcut)
        if live:
            self.tray.show()
            self.visibility()
            self.timer.start(3000)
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
        self.tabs.setCurrentIndex(0)
        self.showNormal()
        self.raise_()
        self.activateWindow()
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
            check.box.text.setPlainText("offline smoke")
            check.box.save()
            check.pet.show()
            check.capture()
            app.processEvents()
            ok = bool(check.box.store.find("smoke")) and not check.pet.pixmap().isNull()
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
    if (
        not home.cfg.contains("position")
        or not W.QSystemTrayIcon.isSystemTrayAvailable()
    ):
        home.capture()
    sys.exit(app.exec())
