import datetime as dt
import re
import time

from PySide6 import QtCore as C
from PySide6 import QtWidgets as W


def parse(text, now):
    text = text.lower().strip(" .").replace("two hours", "2 hours")
    if m := re.fullmatch(
        r"remind me tomorrow at (\d{1,2})(?::(\d\d))? ([ap]m) to (.+)", text
    ):
        hour, minute = int(m[1]), int(m[2] or 0)
        if 1 <= hour <= 12 and minute < 60:
            return (
                m[4],
                (now + dt.timedelta(days=1))
                .replace(
                    hour=hour % 12 + 12 * (m[3] == "pm"),
                    minute=minute,
                    second=0,
                    microsecond=0,
                )
                .timestamp(),
                0,
            )
    if m := re.fullmatch(r"remind me every (\d{1,4}) (hour|minute)s? to (.+)", text):
        interval = int(m[1]) * (3600 if m[2] == "hour" else 60)
        if interval:
            return m[3], now.timestamp() + interval, interval
    if m := re.fullmatch(r"start a (\d{1,3})[- ]minute focus session", text):
        return "Focus finished", now.timestamp() + int(m[1]) * 60, 0
    return None


def due(db, now):
    out = []
    with db:
        for r in db.execute(
            "select * from items where due>0 and due<=? and flag='Inbox' and status not in ('Done','Archived','Rejected')",
            (now,),
        ).fetchall():
            p = r["period"]
            t = r["due"]
            next_due = t + ((now - t) // p + 1) * p if p else 0
            if db.execute(
                "update items set due=? where id=? and due=?", (next_due, r["id"], t)
            ).rowcount:
                out.append(r)
    return out


class Planner:
    def __init__(self, h, button, row):
        self.h = h
        self.store = h.box.store
        layout = h.page("Today")
        self.summary = W.QLabel()
        layout.addWidget(self.summary)
        self.text = W.QLineEdit()
        self.text.setPlaceholderText(
            "New task or “Remind me tomorrow at 10 AM to apply”"
        )
        self.when = W.QDateTimeEdit(C.QDateTime.currentDateTime().addSecs(3600))
        self.when.setCalendarPopup(True)
        self.every = W.QSpinBox()
        self.every.setRange(0, 525600)
        self.every.setSuffix(" min repeat")
        self.every.setSpecialValueText("Once")
        self.priority = W.QComboBox()
        self.priority.addItems(["Normal", "High", "Low"])
        layout.addWidget(self.text)
        row(
            layout,
            self.when,
            self.every,
            self.priority,
            button("Schedule", self.schedule),
        )
        self.list = W.QListWidget()
        layout.addWidget(self.list)
        row(
            layout,
            *[
                button(k, lambda k=k: self.action(k))
                for k in ("Complete", "Snooze 10 min", "Reschedule", "This week", "All")
            ],
        )
        self.amount = W.QSpinBox()
        self.amount.setRange(1, 2000)
        self.amount.setValue(250)
        self.amount.setSuffix(" ml")
        row(
            layout,
            self.amount,
            button("Log water", self.water),
            button(
                "25 min focus",
                lambda: self.add("Focus finished", time.time() + 1500, 0),
            ),
        )
        row(
            layout,
            *[
                button("Set " + s, lambda s=s: self.text.setText(s))
                for s in ("Hydration", "Stretch", "Eye rest")
            ],
        )
        self.dnd = h.toggle("Do not disturb", "dnd", lambda _: None)
        self.start = W.QTimeEdit(
            C.QTime.fromString(str(h.cfg.value("from", "00:00")), "HH:mm")
        )
        self.end = W.QTimeEdit(
            C.QTime.fromString(str(h.cfg.value("until", "00:00")), "HH:mm")
        )
        row(
            h.settings,
            W.QLabel("Quiet hours • equal times disable"),
            self.start,
            self.end,
        )
        self.start.timeChanged.connect(
            lambda t: h.cfg.setValue("from", t.toString("HH:mm"))
        )
        self.end.timeChanged.connect(
            lambda t: h.cfg.setValue("until", t.toString("HH:mm"))
        )
        self.week = False
        self.refresh()

    def water(self):
        self.store.add(str(self.amount.value()), kind="Water")
        self.refresh()

    def schedule(self):
        s = self.text.text().strip()
        if not s:
            return
        parsed = parse(s, dt.datetime.now())
        if (
            not parsed
            and s.lower().startswith("remind")
            and W.QMessageBox.question(
                self.h, "Review schedule", "Use the date and repeat interval shown?"
            )
            != W.QMessageBox.StandardButton.Yes
        ):
            return
        self.add(
            *(
                parsed
                or (s, self.when.dateTime().toSecsSinceEpoch(), self.every.value() * 60)
            )
        )
        self.text.clear()

    def add(self, s, t, p):
        if not self.store.db.execute(
            "select 1 from items where body=? and due=? and flag='Inbox'", (s, t)
        ).fetchone():
            self.h.box.add(
                s, kind="Task", due=t, period=p, status=self.priority.currentText()
            )
        self.refresh()

    def refresh(self):
        self.list.clear()
        now = dt.datetime.now()
        day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week = day - dt.timedelta(days=day.weekday())
        water = today = total = 0
        for r in self.store.db.execute(
            "select * from items where flag='Inbox' and kind in ('Task','Water','Opportunity') order by due"
        ):
            if r["kind"] == "Water":
                if r["created"] >= day.timestamp() and re.fullmatch(
                    "[0-9]{1,5}", r["body"]
                ):
                    water += int(r["body"])
                continue
            if r["status"] == "Done":
                today += r["created"] >= day.timestamp()
                total += r["created"] >= week.timestamp()
                continue
            if r["kind"] == "Opportunity" and not r["due"]:
                continue
            if (
                self.week
                and not week.timestamp()
                <= r["due"]
                < (week + dt.timedelta(days=7)).timestamp()
            ):
                continue
            label = (
                time.strftime("%a %d %b   %H:%M", time.localtime(r["due"]))
                if r["due"]
                else ("No deadline" if '"voice_source"' in r["meta"] else "Due now")
            )
            item = W.QListWidgetItem(
                label + "    •    " + r["status"] + "     " + r["body"]
            )
            item.setData(256, dict(r))
            self.list.addItem(item)
        self.summary.setText(
            f"Today    {water} ml logged     •     {today} completed today     •     {total} this week"
        )

    def complete(self, task_id):
        self.store.update(task_id, status="Done", due=0, created=time.time())
        self.h.pet.pose("celebrating")
        self.refresh()
        self.h.box.refresh()

    def action(self, k):
        if k in ("This week", "All"):
            self.week = k == "This week"
        elif it := self.list.currentItem():
            r = it.data(256)
            if k == "Complete":
                if r["kind"] == "Opportunity":
                    self.store.update(r["id"], due=0)
                else:
                    self.complete(r["id"])
                    self.h.note.refresh_tasks()
                    return
                self.h.pet.pose("celebrating")
            else:
                self.store.update(
                    r["id"],
                    due=time.time() + 600
                    if k.startswith("Snooze")
                    else self.when.dateTime().toSecsSinceEpoch(),
                )
        self.refresh()

    def tick(self):
        a, b, t = self.start.time(), self.end.time(), C.QTime.currentTime()
        if (
            self.dnd.isChecked()
            or self.h.focus.isChecked()
            or (a <= t < b if a <= b else t >= a or t < b)
        ):
            return
        rows = due(self.store.db, time.time())
        if rows:
            msg = " • ".join(r["body"][:100] for r in rows[:3])
            self.h.tray.showMessage("Miu", msg)
            self.h.pet.pose("reminding")
            W.QToolTip.showText(self.h.pet.pos(), msg.replace("<", "&lt;"), self.h.pet)
            self.refresh()
