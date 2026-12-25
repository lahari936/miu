import datetime as dt
import json
import re
import shutil
import subprocess
from pathlib import Path

from PySide6 import QtWidgets as W

topics = {
    "job": ["career", "vacancy", "hiring"],
    "internship": ["intern", "placement"],
    "research": ["study", "paper"],
    "idea": ["concept", "ideas"],
    "deadline": ["due", "deadlines"],
    "project": ["projects"],
    "certification": ["certifications", "certificate"],
}


def plan(q, kind, now=None):
    now = now or dt.datetime.now()
    day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    filters = []
    values = []
    s = q.lower().strip()
    if s.startswith(("find ", "show ", "what ", "when ")):
        for key, label in [
            ("voice note", "Voice"),
            ("screenshot", "File"),
            ("link", "Link"),
            ("deadlines", "Task"),
        ]:
            if key in s:
                kind = kind or label
                s = s.replace(key, "")
        if "upcoming" in s or "this week" in s:
            filters.append("due>=?")
            values.append(now.timestamp())
            if "this week" in s:
                filters.append("due<?")
                values.append((day + dt.timedelta(days=7 - day.weekday())).timestamp())
                s = s.replace("this week", "")
        for n, name in enumerate(
            "monday tuesday wednesday thursday friday saturday sunday yesterday today".split()
        ):
            token = "last " + name if n < 7 else name
            if token in s:
                start = day - dt.timedelta(
                    days=((day.weekday() - n) % 7 or 7) if n < 7 else 8 - n
                )
                filters.append("created>=? and created<?")
                values.extend(
                    [start.timestamp(), (start + dt.timedelta(days=1)).timestamp()]
                )
                s = s.replace(token, "")
                break
        s = re.sub(
            r"\b(find|all|show|me|what|when|are|is|the|my|about|i|saved|did|say|in|s|upcoming|for)\b",
            "",
            s,
        )
    terms = []
    for word in re.findall(r"\w+", s)[:20]:
        group = next(([k, *v] for k, v in topics.items() if word in [k, *v]), [word])
        terms.append("(" + " OR ".join('"' + w + '"*' for w in group) + ")")
    return kind, filters, values, " AND ".join(terms)


def classify(s):
    words = set(re.findall(r"\w+", s.lower()))
    return " ".join("#" + k for k, v in topics.items() if words.intersection([k, *v]))


def index(box):
    item = box.list.currentItem()
    if not item:
        return
    r = item.data(256)
    p = box.store.media / r["digest"]
    ext = Path(r["name"]).suffix.lower()
    if not p.is_file() or p.stat().st_size > 12 * 1024**2:
        box.info.setText("Select a file under 12 MiB")
        return
    try:
        if ext == ".pdf":
            from pypdf import PdfReader

            text = " ".join(page.extract_text() for page in PdfReader(p).pages[:30])
        elif ext in (".txt", ".md", ".csv"):
            text = p.read_text(encoding="utf8")
        elif ext in (".jpg", ".jpeg", ".png") and (exe := shutil.which("tesseract")):
            text = subprocess.check_output([exe, str(p), "stdout"], timeout=30).decode()
        else:
            box.info.setText("Choose PDF, text or image with Tesseract installed")
            return
        meta = json.loads(r["meta"])
        meta["excerpt"] = text[:80000]
        box.store.update(r["id"], meta=json.dumps(meta, ensure_ascii=False))
        box.refresh()
        box.info.setText("Indexed locally")
    except Exception as err:
        W.QMessageBox.warning(box.h, "Indexing failed", str(err))


def related(box):
    if item := box.list.currentItem():
        words = re.findall(r"\w{5,}", item.data(256)["body"])
        if words:
            box.query.setText(max(words, key=len))
