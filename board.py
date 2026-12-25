import csv
import datetime as dt
import json
from urllib.parse import urlsplit

from PySide6 import QtCore as C
from PySide6 import QtWidgets as W

states = [
    "Saved",
    "Interested",
    "Preparing",
    "Applied",
    "Interview",
    "Offer",
    "Rejected",
    "Archived",
]
fields = [
    "URL",
    "Title",
    "Organization",
    "Type",
    "Location",
    "Eligibility",
    "Compensation",
    "Deadline",
    "Applied",
    "Follow-up",
    "Priority",
    "Notes",
]


def host(url):
    try:
        u = urlsplit(url)
        return u.hostname if u.scheme in ("http", "https") else ""
    except ValueError:
        return ""


def stamp(s):
    return dt.datetime.strptime(s, "%Y-%m-%d %H:%M").timestamp() if s else 0


def safe(s):
    s = str(s)
    return "'" + s if s.lstrip().startswith(("=", "+", "-", "@")) else s


def export(rows, path):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Status", "Saved", *fields])
        for r in rows:
            meta = json.loads(r["meta"])
            w.writerow(
                [
                    safe(r["status"]),
                    dt.datetime.fromtimestamp(r["created"]),
                    *[safe(meta.get(k, "")) for k in fields],
                ]
            )


class Board:
    def __init__(self, h, button, row):
        self.h = h
        self.page = h.page("Opportunities")
        self.db = h.box.store.db
        self.search = W.QLineEdit()
        self.search.setPlaceholderText("Search opportunities")
        self.switch = W.QCheckBox("Board")
        self.status = W.QComboBox()
        self.status.addItems(["All", *states])
        row(
            self.page,
            self.search,
            self.status,
            self.switch,
            button("+ Add", self.new),
            button("Export CSV", self.csv),
        )
        self.table = W.QTableWidget()
        self.table.setEditTriggers(W.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.cellDoubleClicked.connect(self.open)
        self.page.addWidget(self.table)
        self.page.addWidget(
            W.QLabel("Double-click a card to edit   •   Deadlines also appear in Today")
        )
        self.search.textChanged.connect(self.refresh)
        self.status.currentIndexChanged.connect(self.refresh)
        self.switch.toggled.connect(self.refresh)
        h.tabs.currentChanged.connect(self.refresh)
        self.refresh()

    def rows(self):
        return [
            dict(r)
            for r in self.db.execute(
                "select * from items where kind='Opportunity' and flag='Inbox' order by due=0,due,created desc"
            )
            if (
                not self.status.currentIndex()
                or r["status"] == self.status.currentText()
            )
            and self.search.text().casefold() in (r["body"] + r["meta"]).casefold()
        ]

    def refresh(self):
        board = self.switch.isChecked()
        rows = self.rows()
        self.table.clear()
        headers = states if board else ["Opportunity", "Stage", "Deadline", "Follow-up"]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.setRowCount(len(rows))
        counts = [0] * len(states)
        for i, r in enumerate(rows):
            m = json.loads(r["meta"])
            summary = (
                str(m.get("Title") or r["body"]) + "  " + str(m.get("Organization", ""))
            )
            deadline = str(m.get("Deadline", ""))
            col = states.index(r["status"]) if board and r["status"] in states else 0
            for j, value in enumerate(
                [summary + "\n" + deadline]
                if board
                else [summary, r["status"], deadline, m.get("Follow-up", "")]
            ):
                item = W.QTableWidgetItem(str(value))
                item.setData(256, r)
                self.table.setItem(counts[col] if board else i, col + j, item)
            counts[col] += 1
        if board:
            self.table.setRowCount(max(counts))
        for i in range(len(headers)):
            self.table.setColumnWidth(i, 205 if board or not i else 145)
        self.table.resizeRowsToContents()

    def open(self, i, j):
        if it := self.table.item(i, j):
            self.form(it.data(256))

    def new(self):
        item = self.h.box.list.currentItem()
        url = ""
        if item and item.data(256)["kind"] == "Link":
            url = item.data(256)["body"]
        self.form(None, url)

    def form(self, r, url=""):
        d = W.QDialog(self.h)
        d.setWindowTitle("Opportunity")
        d.setMinimumWidth(450)
        f = W.QFormLayout(d)
        stage = W.QComboBox()
        stage.addItems(states)
        m = json.loads(r["meta"]) if r else {"URL": url}
        stage.setCurrentText(r["status"] if r else "Saved")
        f.addRow("Stage", stage)
        inputs = {}
        for k in fields:
            w = W.QLineEdit(str(m.get(k, "")))
            f.addRow(k, w)
            inputs[k] = w
            if k in ("Deadline", "Follow-up"):
                w.setPlaceholderText("YYYY-MM-DD HH:MM   local")
        domain = W.QLabel()
        domain.setTextFormat(C.Qt.TextFormat.PlainText)
        inputs["URL"].textChanged.connect(lambda v: domain.setText(host(v) or ""))
        domain.setText(host(url or inputs["URL"].text()) or "")
        f.addRow("Website", domain)
        file = W.QPushButton("Attach file")
        file.clicked.connect(
            lambda: file.setToolTip(W.QFileDialog.getOpenFileName(d, "Attach")[0])
        )
        if not r:
            f.addRow(file)
        save = W.QPushButton("Save")
        save.clicked.connect(d.accept)
        f.addRow(save)
        while d.exec():
            data = {k: w.text().strip() for k, w in inputs.items()}
            url = data["URL"]
            status = stage.currentText()
            if not (url or data["Title"]) or (url and not host(url)):
                W.QMessageBox.warning(
                    self.h, "Check details", "Enter a title or valid HTTP(S) link."
                )
                continue
            if url and any(
                json.loads(a["meta"]).get("URL") == url
                and (not r or a["id"] != r["id"])
                for a in self.db.execute(
                    "select id,meta from items where kind='Opportunity' and flag!='Trash'"
                )
            ):
                W.QMessageBox.warning(
                    self.h, "Already saved", "This URL is already tracked."
                )
                continue
            try:
                deadline = stamp(data["Deadline"])
                follow = stamp(data["Follow-up"])
            except ValueError:
                W.QMessageBox.warning(self.h, "Date", "Use YYYY-MM-DD HH:MM")
                continue
            if status == "Applied" and not data["Applied"]:
                data["Applied"] = dt.date.today().isoformat()
            title = data["Title"] or url
            body = title + " " + data["Organization"] + " " + url
            meta = json.dumps(data, ensure_ascii=False)
            if r:
                self.h.box.store.update(
                    r["id"], body=body, meta=meta, due=deadline, status=status
                )
                i = r["id"]
            else:
                i = self.h.box.add(
                    body,
                    file.toolTip() or None,
                    "Opportunity",
                    meta=meta,
                    due=deadline,
                    status=status,
                )
            key = f"Follow up #{i} • "
            with self.db:
                self.db.execute(
                    "update items set flag='Trash' where kind='Task' and body like ? and status!='Done'",
                    (key + "%",),
                )
            if follow and status not in ("Archived", "Rejected"):
                self.h.box.add(key + title, kind="Task", due=follow)
            self.refresh()
            self.h.box.refresh()
            break

    def csv(self):
        p = W.QFileDialog.getSaveFileName(
            self.h, "Export filtered results", "Opportunities.csv"
        )[0]
        if p:
            export(self.rows(), p)
