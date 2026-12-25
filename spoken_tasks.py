"""Conservative English task recognition for the local voice inbox."""

import json
import re
import time
from datetime import datetime

from planner import parse

VERBS = set(
    """add apply attend book bring build buy call cancel check clean collect complete contact cook create delete deliver do download draft drop email exercise file fill finish fix follow get go grab hand help install join learn leave look make meet message order organize pack pay pick plan practice prepare print purchase put read register renew reply research return review run save schedule send set share shop sign start study submit take tell text update upload visit walk wash watch water work write""".split()
)
CUE = re.compile(
    r"^(?:(?:i|we) (?:need|have|want|ought|plan) to|i must|i should|i'll|i will|remember to|don't forget to|remind me to|make sure (?:i |to )?|add (?:a )?task(?: to)?|to[- ]?do(?: list)?|(?:my )?tasks? (?:are|for today))\b[ :,\-]*",
    re.I,
)
NEGATIVE = re.compile(
    r"^(?:don't|do not|never|no need|not |skip |cancel (?:the )?reminder|i already|i (?:did|don't|do not))",
    re.I,
)


def actions(text, now):
    seen = set()
    tasks: list[list] = []
    # Keep clock abbreviations intact before splitting sentences.
    text = re.sub(
        r"\b([ap])\.?\s*m\b\.?(?=\s+to\b)", r"\1m", text.replace("’", "'"), flags=re.I
    )
    text = re.sub(r"(\d)([ap]m)\b", r"\1 \2", text, flags=re.I)
    text = re.sub(r"\b([ap])\.m\b", r"\1m", text, flags=re.I)
    for sentence in re.split(r"[.!?;\n]+(?:\s+|$)", text):
        active = False
        if NEGATIVE.match(sentence.strip()):
            continue
        for part in re.split(
            r"\s*,\s*(?:and\s+)?|\s+(?:and(?: then)?|then)\s+", sentence, flags=re.I
        ):
            part = re.sub(
                r"^(?:(?:please|first|second|third|next|finally|also|and|then|okay|um)\s+)+",
                "",
                part.strip(" .,"),
                flags=re.I,
            )
            if not part:
                continue
            scheduled = parse(part, now)
            if scheduled and part.lower().startswith("remind me "):
                body, due, period = scheduled
                active = False
            else:
                cue = CUE.match(part)
                if cue:
                    part = part[cue.end() :].strip()
                if NEGATIVE.match(part):
                    active = False
                    continue
                words = part.split()
                if not words:
                    continue
                if (
                    not cue
                    and words[0].lower() not in VERBS
                    and not part.lower().startswith("remind me ")
                ):
                    if (
                        active
                        and len(words) <= 4
                        and not re.search(
                            r"\b(i|we|you|he|she|it|they|is|was|will|can|that's)\b",
                            part,
                            re.I,
                        )
                    ):
                        tasks[-1][0] += " and " + part
                    continue
                if len(words) < 2 and not cue:
                    continue
                body, due, period = part, 0, 0
                active = True
            key = body.casefold(), due, period
            if key in seen:
                active = False
                continue
            seen.add(key)
            tasks.append([body[:1].upper() + body[1:], due, period])
    return tasks


def save_transcript(store, source_id, text):
    """Store the original text and its derived tasks once per source recording."""
    db = store.db
    row = db.execute(
        "SELECT * FROM items WHERE id=? AND kind IN ('Voice','Note')", (source_id,)
    ).fetchone()
    if not row:
        return 0
    meta = json.loads(row["meta"])
    tasks = (
        actions(text, datetime.fromtimestamp(row["created"]))
        if row["flag"] == "Inbox"
        else []
    )
    with db:
        if meta.get("voice_tasks_created"):
            tasks = []
        if tasks:
            meta["voice_tasks_created"] = True
        db.execute(
            "UPDATE items SET body=?,meta=? WHERE id=?",
            (text, json.dumps(meta, ensure_ascii=False), source_id),
        )
        for body, due, period in tasks:
            db.execute(
                """INSERT INTO items(body,kind,created,digest,name,meta,due,period,status)
                VALUES(?,'Task',?,'','',?,?,?,'Normal')""",
                (
                    body,
                    time.time(),
                    json.dumps({"voice_source": source_id}),
                    due,
                    period,
                ),
            )
    return len(tasks)
