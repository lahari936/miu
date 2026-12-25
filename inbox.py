import json
import shutil
import sqlite3
import tempfile
import time
import zipfile
from pathlib import Path

from PySide6 import QtCore as C
from PySide6 import QtGui as G
from PySide6 import QtWidgets as W

from store import Store


class Drop(C.QObject):
    def __init__(self, host):
        super().__init__(host)
        self.host = host

    def eventFilter(self, obj, e):
        if e.type() in (C.QEvent.Type.DragEnter, C.QEvent.Type.Drop):
            e.acceptProposedAction()
            self.host.pet.pose("drag")
            if e.type() == C.QEvent.Type.Drop:
                self.host.box.paste(e.mimeData())
            return True
        return False


class Composer(W.QPlainTextEdit):
    box: "Inbox"

    def insertFromMimeData(self, m):
        if m.hasImage() or m.hasUrls():
            self.box.paste(m)
        else:
            super().insertFromMimeData(m)


class Inbox:
    def __init__(self, h, button, row):
        self.h = h
        self.store = Store(h.root)
        self.editing = None
        self.query = W.QLineEdit()
        self.query.setPlaceholderText("Search your memories    Ctrl + K")
        self.flag = W.QComboBox()
        self.flag.addItems(["Inbox", "Favorites", "Archive", "Trash"])
        self.kind = W.QComboBox()
        self.kind.addItems(
            ["Everything", "Note", "File", "Link", "Voice", "Task", "Opportunity"]
        )
        row(h.inbox, self.query, self.kind, self.flag)
        self.list = W.QListWidget()
        self.list.setWordWrap(True)
        self.list.setSelectionMode(W.QAbstractItemView.SelectionMode.ExtendedSelection)
        h.inbox.addWidget(self.list)
        self.list.itemDoubleClicked.connect(self.preview)
        self.actions = [
            button(x, lambda x=x: self.action(x))
            for x in [
                "Edit",
                "Pin",
                "Favorite",
                "Archive",
                "Trash",
                "Restore",
                "Save file",
            ]
        ]
        row(h.inbox, *self.actions)
        self.text = Composer()
        self.text.box = self
        self.text.setMaximumHeight(95)
        self.text.setPlaceholderText("What’s on your mind?   Markdown supported")
        h.inbox.addWidget(self.text)
        self.tags = W.QLineEdit()
        self.tags.setPlaceholderText("Folder / tags")
        self.send = button("Save  ↵", self.save)
        self.send.setObjectName("primary")
        self.tools = [
            button("Attach", self.pick),
            button("Paste", lambda: self.paste(W.QApplication.clipboard().mimeData())),
            self.tags,
            self.send,
        ]
        row(h.inbox, *self.tools)
        self.info = W.QLabel("Double-click to preview   •   Ctrl + Enter saves")
        from memory import index, related

        row(
            h.inbox,
            self.info,
            button("Index file", lambda: index(self)),
            button("Related", lambda: related(self)),
        )
        for sig in (
            self.query.textChanged,
            self.kind.currentIndexChanged,
            self.flag.currentIndexChanged,
        ):
            sig.connect(self.refresh)
        for key, fn in [("Ctrl+Return", self.save), ("Ctrl+K", self.query.setFocus)]:
            G.QShortcut(
                G.QKeySequence(key),
                h,
                fn,
                context=C.Qt.ShortcutContext.WindowShortcut,
            )
        row(
            h.settings,
            button("Export ZIP", self.export),
            button("Import ZIP", self.load),
            button("Storage", self.cleanup),
        )
        self.drop = Drop(h)
        h.pet.setAcceptDrops(True)
        h.pet.installEventFilter(self.drop)
        self.refresh()

    def cleanup(self):
        size = sum(f.stat().st_size for f in self.store.media.iterdir())
        if (
            W.QMessageBox.question(
                self.h,
                "Storage",
                f"{size / 1048576:.2f} MiB of media. Permanently empty Trash and remove unused media?",
            )
            == W.QMessageBox.StandardButton.Yes
        ):
            self.store.purge()
            self.refresh()

    def export(self):
        p = W.QFileDialog.getSaveFileName(self.h, "Export including Trash", "Miu.zip")[
            0
        ]
        if p:
            self.store.backup(p)

    def load(self):
        p = W.QFileDialog.getOpenFileName(self.h, "Import", "", "Backup (*.zip)")[0]
        if p:
            try:
                self.store.restore(p)
                self.refresh()
            except (
                OSError,
                ValueError,
                TypeError,
                KeyError,
                RuntimeError,
                zipfile.BadZipFile,
                sqlite3.Error,
            ) as err:
                W.QMessageBox.warning(self.h, "Import failed", str(err))

    def pick(self):
        for p in W.QFileDialog.getOpenFileNames(self.h, "Attach")[0]:
            self.add("", p)

    def paste(self, m):
        if m.hasUrls():
            for u in m.urls():
                if u.isLocalFile() and Path(u.toLocalFile()).is_file():
                    self.add("", u.toLocalFile())
                elif u.scheme() in ("http", "https"):
                    self.add(u.toString())
        elif m.hasImage():
            with tempfile.TemporaryDirectory() as d:
                p = d + "/Clipboard.png"
                if m.imageData().save(p):
                    self.add("", p)
        elif m.text():
            self.add(m.text())

    def add(self, body, path=None, kind="", **kw):
        from memory import classify

        meta = json.loads(kw.get("meta", "{}"))
        meta["topics"] = classify(body)
        kw["meta"] = json.dumps(meta, ensure_ascii=False)
        i = self.store.add(body, path, kind, **kw)
        self.h.pet.pose("saving")
        self.refresh()
        self.info.setText(f"Saved   ·   #{i}")
        return i

    def save(self):
        text = self.text.toPlainText().strip()
        if not text:
            return
        if not self.editing:
            import datetime

            from planner import parse

            cmd = parse(text, datetime.datetime.now())
            if cmd:
                self.h.planner.add(*cmd)
                self.text.clear()
                return
        if self.editing:
            meta = json.loads(self.editing["meta"])
            meta["tags"] = self.tags.text()
            self.store.update(
                self.editing["id"], body=text, meta=json.dumps(meta, ensure_ascii=False)
            )
            self.editing = None
            self.send.setText("Save")
            self.refresh()
        else:
            self.add(
                text, meta=json.dumps({"tags": self.tags.text()}, ensure_ascii=False)
            )
        self.text.clear()
        self.tags.clear()

    def refresh(self):
        self.list.clear()
        for r in self.store.find(
            self.query.text(),
            self.flag.currentText(),
            self.kind.currentText() if self.kind.currentIndex() else "",
        ):
            line = (
                f"#{r['id']}   "
                + str(json.loads(r["meta"]).get("topics", ""))
                + "   "
                + (
                    ("★ " if r["star"] else "")
                    + ("◆ " if r["pin"] else "")
                    + r["kind"]
                    + "    "
                    + time.strftime("%d %b   %H:%M", time.localtime(r["created"]))
                    + "    "
                    + str(json.loads(r["meta"]).get("tags", ""))
                )
            )
            item = W.QListWidgetItem(line + "\n" + (r["name"] + "  " + r["body"])[:600])
            item.setData(256, dict(r))
            self.list.addItem(item)
        self.list.scrollToBottom()

    def action(self, op):
        for item in self.list.selectedItems():
            r = item.data(256)
            if op == "Edit":
                self.editing = r
                self.text.setPlainText(r["body"])
                self.tags.setText(str(json.loads(r["meta"]).get("tags", "")))
                self.send.setText("Update")
                return
            if op == "Save file":
                if r["digest"]:
                    p = W.QFileDialog.getSaveFileName(
                        self.h, "Save attachment", Path(r["name"]).name
                    )[0]
                    if p:
                        shutil.copyfile(self.store.media / r["digest"], p)
            elif op in ("Pin", "Favorite"):
                k = "pin" if op == "Pin" else "star"
                self.store.update(r["id"], **{k: 1 - r[k]})
            else:
                self.store.update(r["id"], flag="Inbox" if op == "Restore" else op)
        self.refresh()

    def preview(self, item):
        from PySide6 import QtMultimedia as M
        from PySide6 import QtMultimediaWidgets as V

        r = item.data(256)
        dialog = W.QDialog(self.h)
        dialog.resize(540, 420)
        dialog.setWindowTitle(r["name"] or r["kind"])
        layout = W.QVBoxLayout(dialog)
        view = W.QTextBrowser()
        view.setOpenLinks(False)
        view.setOpenExternalLinks(False)
        doc = G.QTextDocument(view)
        doc.setMarkdown(
            r["body"].replace("!", "#").replace("<", "&lt;"),
            G.QTextDocument.MarkdownFeature.MarkdownNoHTML,
        )
        view.setDocument(doc)
        layout.addWidget(view)
        if r["digest"]:
            p = str(self.store.media / r["digest"])
            ext = Path(r["name"]).suffix.lower()
            if ext in (".jpeg", ".jpg", ".png", ".webp", ".gif"):
                label = W.QLabel()
                label.setPixmap(G.QPixmap(p).scaledToWidth(480))
                layout.addWidget(label)
            elif ext in (
                ".mp4",
                ".mkv",
                ".wav",
                ".mp3",
                ".webm",
                ".m4a",
                ".ogg",
                ".mov",
            ):
                player = M.QMediaPlayer(dialog)
                video = V.QVideoWidget()
                layout.addWidget(video)
                audio = M.QAudioOutput(dialog)
                player.setAudioOutput(audio)
                player.setVideoOutput(video)
                player.setSource(C.QUrl.fromLocalFile(p))
                player.play()
                dialog.finished.connect(player.stop)
        dialog.exec()
