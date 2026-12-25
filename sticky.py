"""Bunny-attached, keyboard-first quick capture."""

import sqlite3
from datetime import datetime

from PySide6 import QtCore as C
from PySide6 import QtGui as G
from PySide6 import QtWidgets as W
from PySide6.QtSvg import QSvgRenderer

from planner import parse
from style import themes

Qt = C.Qt

paths = {
    "close": "M6 6l12 12M18 6L6 18",
    "pin": "M8 3h8M9 3v7l-4 5h14l-4-5V3M12 15v6",
    "settings": "M3 7h4m4 0h10M3 17h10m4 0h4M7 7a2 2 0 1 0 4 0a2 2 0 1 0-4 0m6 10a2 2 0 1 0 4 0a2 2 0 1 0-4 0",
    "back": "M19 12H5m6-6-6 6 6 6",
    "clip": "M20 11l-9 9A5.66 5.66 0 0 1 3 12l9-9a4 4 0 0 1 6 6l-9 9a2 2 0 0 1-3-3l9-9",
    "mic": "M9 5a3 3 0 1 1 6 0v6a3 3 0 1 1-6 0ZM5 10v1a7 7 0 0 0 14 0v-1M12 18v4",
    "stop": "M6 6h12v12H6Z",
    "notes": "M4 4h16v12l-4 4H4ZM15 20v-5h5M8 9h8M8 13h3",
    "check": "M4 12l5 5L20 6",
}


def icon(name, color):
    data = f'<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="{paths[name]}" stroke="{color}" stroke-width="1.9" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    pix = G.QPixmap(40, 40)
    pix.fill(Qt.GlobalColor.transparent)
    p = G.QPainter(pix)
    QSvgRenderer(C.QByteArray(data.encode())).render(p)
    p.end()
    pix.setDevicePixelRatio(2)
    return G.QIcon(pix)


def fit(point, size, rect):
    return C.QPoint(
        max(rect.left(), min(point.x(), rect.right() - size.width() + 1)),
        max(rect.top(), min(point.y(), rect.bottom() - size.height() + 1)),
    )


class Handle(W.QLabel):
    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.delta = e.globalPosition().toPoint() - self.window().pos()

    def mouseMoveEvent(self, e):
        if e.buttons() & Qt.MouseButton.LeftButton:
            p = e.globalPosition().toPoint()
            screen = W.QApplication.screenAt(p) or self.screen()
            self.window().move(
                fit(p - self.delta, self.window().size(), screen.availableGeometry())
            )


class Editor(W.QPlainTextEdit):
    def __init__(self, panel):
        super().__init__()
        self.panel = panel

    def insertFromMimeData(self, m):
        if m.hasImage() or (m.hasUrls() and any(u.isLocalFile() for u in m.urls())):
            self.panel.host.box.paste(m)
            self.panel.flash("Saved attachment")
        else:
            super().insertFromMimeData(m)


class Sticky(W.QWidget):
    def __init__(self, h):
        super().__init__(
            h,
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint,
        )
        self.host = h
        self.setWindowTitle("Miu · Quick note")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(342, 310)
        self.buttons = []
        self.edit_id = None
        self.db = h.box.store.db
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS scratch(id INTEGER PRIMARY KEY, body TEXT NOT NULL)"
        )
        outer = W.QVBoxLayout(self)
        outer.setContentsMargins(7, 6, 7, 10)
        self.paper = W.QFrame()
        self.paper.setObjectName("paper")
        outer.addWidget(self.paper)
        shadow = W.QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(13)
        shadow.setOffset(0, 3)
        shadow.setColor(G.QColor(60, 34, 45, 48))
        self.paper.setGraphicsEffect(shadow)
        self.layout_ = W.QVBoxLayout(self.paper)
        self.layout_.setSpacing(0)
        self.layout_.setContentsMargins(1, 1, 1, 1)
        bar = W.QFrame()
        bar.setObjectName("bar")
        top = W.QHBoxLayout(bar)
        top.setContentsMargins(10, 5, 7, 5)
        top.setSpacing(1)
        self.back = self.tool(top, "back", "Back to note", self.escape)
        self.title = Handle("Quick note")
        self.title.setObjectName("title")
        self.title.setCursor(Qt.CursorShape.SizeAllCursor)
        top.addWidget(self.title, 1)
        self.pin = self.tool(top, "pin", "Keep open after saving", lambda: None)
        self.pin.setCheckable(True)
        self.pin.setChecked(bool(h.cfg.value("keepOpen", False, bool)))
        self.pin.toggled.connect(lambda v: h.cfg.setValue("keepOpen", v))
        self.gear = self.tool(top, "settings", "Settings", self.settings)
        self.tool(top, "close", "Close · Esc", self.hide)
        self.layout_.addWidget(bar)
        self.pages = W.QStackedWidget()
        self.layout_.addWidget(self.pages, 1)
        body = self.page()
        self.editor = Editor(self)
        self.editor.setAccessibleName("Quick note text")
        self.editor.setPlaceholderText("What’s on your mind?")
        self.editor.setTabChangesFocus(True)
        self.editor.setFrameShape(W.QFrame.Shape.NoFrame)
        self.editor.setMinimumHeight(42)
        body.addWidget(self.editor, 1)
        self.tasks = W.QListWidget()
        self.tasks.setAccessibleName("Tasks from recordings")
        self.tasks.setObjectName("spoken")
        self.tasks.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.tasks.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.tasks.itemChanged.connect(self.task_changed)
        body.addWidget(self.tasks)
        self.refresh_tasks()
        self.status = W.QLabel()
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setObjectName("status")
        self.status.setWordWrap(True)
        body.addWidget(self.status)
        self.message = C.QTimer(self)
        self.message.setSingleShot(True)
        self.message.timeout.connect(self.status.clear)
        bottom = W.QHBoxLayout()
        body.addLayout(bottom)
        bottom.setSpacing(4)
        self.recent_button = self.tool(
            bottom, "notes", "Recent notes · Ctrl+K", self.history
        )
        self.tool(bottom, "clip", "Attach files", self.attach)
        self.mic = self.tool(
            bottom, "mic", "Record a note and extract tasks", self.record
        )
        bottom.addStretch()
        self.save = W.QPushButton("Save")
        self.save.setObjectName("save")
        self.save.setToolTip("Save · Ctrl+Enter")
        self.save.clicked.connect(self.commit)
        bottom.addWidget(self.save)
        recent = self.page()
        self.search = W.QLineEdit()
        self.search.setPlaceholderText("Find a memory")
        self.search.setAccessibleName("Search inbox")
        recent.addWidget(self.search)
        self.list = W.QListWidget()
        self.list.setAccessibleName("Recent captures")
        recent.addWidget(self.list)
        self.search.textChanged.connect(self.reload)
        self.search.returnPressed.connect(self.open_first)
        self.list.itemClicked.connect(self.open_item)
        self.list.itemActivated.connect(self.open_item)
        self.link(recent, "Open workspace", h.workspace)
        opts = self.page()
        head = W.QHBoxLayout()
        opts.addLayout(head)
        self.readout = W.QLabel()
        head.addWidget(self.readout, 1)
        self.link(head, "Reset", lambda: h.appearance.size.setValue(128))
        self.scale = W.QSlider(Qt.Orientation.Horizontal)
        self.scale.setAccessibleName("Pet size in pixels")
        self.scale.setRange(52, 256)
        self.scale.setPageStep(16)
        self.scale.setMinimumHeight(28)
        opts.addWidget(self.scale)
        self.scale.valueChanged.connect(h.appearance.size.setValue)
        opts.addWidget(W.QLabel("Theme"))
        self.palette_box = W.QComboBox()
        self.palette_box.addItems(list(themes))
        self.palette_box.setAccessibleName("Theme")
        opts.addWidget(self.palette_box)
        self.palette_box.currentIndexChanged.connect(h.appearance.theme.setCurrentIndex)
        opts.addStretch()
        self.link(opts, "All settings", lambda: h.workspace(3))
        self.delay = C.QTimer(self)
        self.delay.setSingleShot(True)
        self.delay.timeout.connect(self.flush)
        self.editor.textChanged.connect(self.changed)
        self.editor.setPlainText(self.draft())
        self.changed()
        for key, fn in [
            ("Escape", self.escape),
            ("Ctrl+Return", self.commit),
            ("Ctrl+Enter", self.commit),
            ("Ctrl+K", self.history),
            ("Ctrl+,", self.settings),
        ]:
            G.QShortcut(G.QKeySequence(key), self, fn)
        self.theme()
        self.compose()

    def page(self):
        panel = W.QWidget()
        self.pages.addWidget(panel)
        layout = W.QVBoxLayout(panel)
        layout.setContentsMargins(14, 11, 14, 12)
        layout.setSpacing(6)
        return layout

    def link(self, layout, label, fn):
        b = W.QPushButton(label)
        b.clicked.connect(lambda: fn())
        layout.addWidget(b)

    def tool(self, layout, name, label, fn):
        b = W.QPushButton()
        b.setFixedSize(34, 34)
        b.setIconSize(C.QSize(19, 19))
        b.setToolTip(label)
        b.setAccessibleName(label)
        b.clicked.connect(lambda: fn())
        layout.addWidget(b)
        self.buttons.append((b, name))
        return b

    def theme(self):
        a = self.host.appearance
        name = a.theme.currentText()
        bg, soft, accent = themes[name]
        dark = name == "Midnight Bloom"
        ink = "#fff1fc" if dark else "#382f38"
        chosen = G.QColor(str(self.host.cfg.value("accent", accent)))
        if chosen.isValid() and (
            chosen.lightness() > 170 if dark else chosen.lightness() < 125
        ):
            accent = chosen.name()
        self.scale.setValue(a.size.value())
        self.readout.setText(f"Pet size    {a.size.value()} px")
        self.palette_box.setCurrentText(name)
        for b, k in self.buttons:
            b.setIcon(icon(k, ink))
        self.save_icon = icon("check", bg)
        self.save.setIcon(self.save_icon if self.save.isEnabled() else G.QIcon())
        if self.host.voice.recording:
            self.voice_state("Recording…")
        self.setStyleSheet(f"""
  QWidget {{font:14px "Segoe UI";color:{ink};background:transparent}}
  #paper {{border:1px solid {soft};background:{bg};border-radius:17px}}
  #bar {{background:{soft};border-top-left-radius:16px;border-top-right-radius:16px}}
  #title {{font-weight:600;padding-left:6px}}
  QPlainTextEdit {{font:17px "Segoe UI";selection-background-color:{soft};selection-color:{ink};border:0}}
  QPushButton,QComboBox,QLineEdit {{border:1px solid transparent;border-radius:9px;padding:6px;color:{accent};font-weight:600}}
  QLineEdit,QComboBox {{border:1px solid {soft};color:{ink}}}
  QComboBox QAbstractItemView,QToolTip {{background:{bg};color:{ink}}}
  QPushButton:hover,QListWidget::item:selected {{background:{soft};color:{ink}}}
  #bar QPushButton:hover,#bar QPushButton:checked {{background:{bg}}}
  QPushButton:focus,QLineEdit:focus,QComboBox:focus,QListWidget:focus {{border:1px solid {accent}}}
  #save {{background:{accent};color:{bg};padding:7px 15px}}
  #save:disabled {{background:{soft};color:{ink}}}
  #save:focus {{border:2px solid {ink}}}
  #status {{font-size:12px;color:{accent}}}
  QListWidget {{border:0}} QListWidget::item {{padding:7px}}
  #spoken::item {{margin:0px;padding:4px;border:0;background:transparent;color:{ink}}}
  #spoken::item:selected {{background:{soft};color:{ink}}}
  #spoken::indicator {{width:15px;height:15px;border:1px solid {accent};border-radius:5px;background:{bg}}}
  #spoken::indicator:checked {{background:{accent}}}
  QSlider:focus {{background:{soft};border-radius:10px;padding:0 5px}}
  QSlider::groove:horizontal {{height:6px;background:{soft};border-radius:3px}}
  QSlider::sub-page:horizontal {{background:{accent};border-radius:3px}}
  QSlider::handle:horizontal {{width:18px;margin:-6px 0;border-radius:9px;background:{accent}}}
  """)
        palette = self.editor.palette()
        palette.setColor(
            G.QPalette.ColorRole.PlaceholderText,
            G.QColor("#cebcca" if dark else "#776473"),
        )
        self.editor.setPalette(palette)

    def anchor(self):
        pet = self.host.pet
        g = pet.geometry()
        rect = pet.screen().availableGeometry().adjusted(6, 6, -6, -6)
        x = (
            g.right() + 5
            if g.right() + self.width() + 5 < rect.right()
            else g.left() - self.width() - 5
        )
        self.move(fit(C.QPoint(x, g.bottom() - self.height() + 6), self.size(), rect))

    def reveal(self):
        if not self.isVisible():
            self.anchor()
            if not self.host.voice.recording:
                self.status.clear()
        self.show()
        self.raise_()
        self.activateWindow()

    def compose(self):
        self.recent_button.setDisabled(bool(self.edit_id))
        self.refresh_tasks()
        self.pages.setCurrentIndex(0)
        self.title.setText("Edit note" if self.edit_id else "Quick note")
        self.back.setVisible(bool(self.edit_id))
        self.gear.show()
        self.pin.show()
        self.editor.setFocus()

    def settings(self):
        self.reveal()
        self.pages.setCurrentIndex(2)
        self.title.setText("Settings")
        self.back.show()
        self.gear.hide()
        self.pin.hide()
        self.scale.setFocus()

    def refresh_tasks(self):
        with C.QSignalBlocker(self.tasks):
            self.tasks.clear()
            rows = self.db.execute("""SELECT * FROM items WHERE kind='Task' AND flag='Inbox'
              AND status!='Done' AND json_extract(meta,'$.voice_source') IS NOT NULL
              ORDER BY id DESC LIMIT 100""").fetchall()
            for r in reversed(rows):
                item = W.QListWidgetItem(r["body"])
                item.setToolTip(r["body"].replace("<", "&lt;"))
                item.setData(256, r["id"])
                item.setCheckState(Qt.CheckState.Unchecked)
                item.setSizeHint(C.QSize(0, 28))
                self.tasks.addItem(item)
            self.tasks.setVisible(bool(rows) and not self.edit_id)
            if rows:
                self.tasks.setFixedHeight(
                    min(3, len(rows)) * self.tasks.sizeHintForRow(0) + 4
                )
                self.tasks.scrollToBottom()

    def task_changed(self, item):
        if item.checkState() != Qt.CheckState.Checked:
            return
        task_id = item.data(256)
        self.host.planner.complete(task_id)
        self.flash("Task complete")
        C.QTimer.singleShot(0, self.refresh_tasks)

    def history(self):
        if self.edit_id:
            self.flash("Save or go back before opening another note")
            return
        self.reveal()
        self.pages.setCurrentIndex(1)
        self.title.setText("Recent")
        self.back.show()
        self.gear.show()
        self.pin.hide()
        self.reload()
        self.search.setFocus()
        self.search.selectAll()

    def reload(self):
        self.list.clear()
        for r in reversed(self.host.box.store.find(self.search.text())):
            label = (r["name"] or r["body"] or r["kind"]).splitlines()[0][:140]
            if r["kind"] == "Task":
                label = ("Done · " if r["status"] == "Done" else "Task · ") + label
            item = W.QListWidgetItem(label)
            item.setData(256, dict(r))
            self.list.addItem(item)

    def open_first(self):
        if self.list.count():
            self.open_item(self.list.item(0))

    def open_item(self, it):
        if self.pages.currentIndex() != 1:
            return
        r = it.data(256)
        if r["kind"] not in ("Note", "Link", "Task"):
            self.host.box.preview(it)
            return
        self.flush()
        self.edit_id = r["id"]
        self.editor.setPlainText(r["body"])
        self.compose()

    def escape(self):
        if self.pages.currentIndex():
            self.compose()
        elif self.edit_id:
            self.cancel_edit()
        else:
            self.hide()

    def cancel_edit(self):
        self.edit_id = None
        self.editor.setPlainText(self.draft())
        self.compose()

    def draft(self):
        row = self.db.execute("SELECT body FROM scratch WHERE id=1").fetchone()
        return row[0] if row else ""

    def changed(self):
        self.save.setEnabled(bool(self.editor.toPlainText().strip()))
        if hasattr(self, "save_icon"):
            self.save.setIcon(self.save_icon if self.save.isEnabled() else G.QIcon())
        if not self.edit_id:
            self.delay.start(350)

    def flush(self):
        if not self.delay.isActive():
            return
        self.delay.stop()
        if not self.edit_id:
            with self.db:
                self.db.execute(
                    "INSERT OR REPLACE INTO scratch VALUES(1,?)",
                    (self.editor.toPlainText(),),
                )

    def hideEvent(self, e):
        self.flush()
        if self.host.voice.recording:
            self.host.voice.recorder.stop()
        super().hideEvent(e)

    def flash(self, text):
        self.status.setText(text)
        self.message.start(3000)

    def attach(self):
        files = W.QFileDialog.getOpenFileNames(self, "Attach")[0]
        for path in files:
            self.host.box.add("", path)
        if files:
            self.flash(f"Saved {len(files)} attachment(s)")

    def record(self):
        voice = self.host.voice
        if voice.busy:
            self.flash("Transcribing…")
            return
        if not voice.recording:
            voice.mode.setCurrentIndex(0)
        voice.toggle()

    def voice_state(self, text):
        active = self.host.voice.recording
        self.mic.setIcon(
            icon(
                "stop" if active else "mic",
                "#cc3147" if active else self.editor.palette().text().color().name(),
            )
        )
        self.mic.setAccessibleName(
            "Stop recording" if active else "Record a note and extract tasks"
        )
        self.mic.setToolTip(self.mic.accessibleName())
        if active:
            self.message.stop()
            self.status.setText(text)
        else:
            self.flash(text)

    def commit(self):
        text = self.editor.toPlainText().strip()
        if self.pages.currentIndex() or not text:
            return
        try:
            if self.edit_id:
                self.host.box.store.update(self.edit_id, body=text)
                self.host.planner.refresh()
                self.host.box.refresh()
                self.cancel_edit()
            else:
                cmd = parse(text, datetime.now())
                if cmd:
                    self.host.planner.add(*cmd)
                else:
                    self.host.box.add(text)
                self.editor.clear()
                self.flush()
            self.flash("Saved")
            if not self.pin.isChecked() and not self.host.voice.recording:
                self.hide()
            else:
                self.editor.setFocus()
        except (sqlite3.Error, OSError):
            self.flash("Couldn’t save. Your text is still here.")
