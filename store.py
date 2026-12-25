import hashlib
import json
import re
import sqlite3
import tempfile
import time
import zipfile
from pathlib import Path


class Store:
    def __init__(self, root):
        self.media = root / "media"
        self.media.mkdir(exist_ok=True)
        self.db = sqlite3.connect(root / "miu.db")
        self.db.row_factory = sqlite3.Row
        self.db.execute("pragma journal_mode=WAL")
        if not self.db.execute("pragma user_version").fetchone()[0]:
            self.db.executescript("""
   BEGIN;
   CREATE TABLE items(id INTEGER PRIMARY KEY,body TEXT,kind TEXT,created REAL,digest TEXT,name TEXT,meta TEXT DEFAULT '{}',flag TEXT DEFAULT 'Inbox',pin INTEGER DEFAULT 0,star INTEGER DEFAULT 0,due REAL DEFAULT 0,period INTEGER DEFAULT 0,status TEXT DEFAULT '');
   CREATE INDEX deadlines ON items(due);
   CREATE INDEX timeline ON items(flag,pin,created);
   CREATE VIRTUAL TABLE idx USING fts5(content);
   CREATE TRIGGER ai AFTER INSERT ON items BEGIN INSERT INTO idx(rowid,content) VALUES(new.id,new.body||' '||new.name||' '||new.meta);END;
   CREATE TRIGGER au AFTER UPDATE ON items BEGIN UPDATE idx SET content=new.body||' '||new.name||' '||new.meta WHERE rowid=new.id;END;
   CREATE TRIGGER ad AFTER DELETE ON items BEGIN DELETE FROM idx WHERE rowid=old.id;END;
   PRAGMA user_version=1;
   COMMIT;""")

    def copy(self, stream, expected=""):
        h = hashlib.sha256()
        with tempfile.NamedTemporaryFile(dir=self.media, delete=False) as f:
            path = Path(f.name)
            while chunk := stream.read(1024**2):
                h.update(chunk)
                f.write(chunk)
        key = h.hexdigest()
        if expected and expected != key:
            path.unlink()
            raise ValueError("Damaged media")
        if (self.media / key).exists():
            path.unlink()
        else:
            path.replace(self.media / key)
        return key

    def add(self, body, path=None, kind="", **kw):
        name = digest = ""
        if path:
            name = Path(path).name
            with open(path, "rb") as f:
                digest = self.copy(f)
        kind = kind or (
            "File" if path else "Link" if re.search(r"https?://", body) else "Note"
        )
        with self.db:
            i = self.db.execute(
                "insert into items(body,kind,created,digest,name) values(?,?,?,?,?)",
                (body, kind, time.time(), digest, name),
            ).lastrowid
            if kw:
                self.update(i, **kw)
        return i

    def update(self, i, **kw):
        if not set(kw) <= frozenset(
            [
                "body",
                "kind",
                "meta",
                "flag",
                "pin",
                "star",
                "due",
                "period",
                "status",
                "created",
            ]
        ):
            raise ValueError("Unknown column")
        with self.db:
            self.db.execute(
                "update items set " + ",".join(k + "=?" for k in kw) + " where id=?",
                (*kw.values(), i),
            )

    def find(self, q="", flag="Inbox", kind=""):
        from memory import plan

        kind, filters, values, terms = plan(q, kind)
        sql = "select * from items where " + (
            "star=1 and flag!='Trash'" if flag == "Favorites" else "flag=?"
        )
        args = [] if flag == "Favorites" else [flag]
        if kind:
            sql += " and kind=?"
            args.append(kind)
        if filters:
            sql += " and " + " and ".join(filters)
            args.extend(values)
        if terms:
            sql += " and id in (select rowid from idx where idx match ?)"
            args.append(terms)
        return self.db.execute(
            sql + " order by pin desc,created desc limit 500", args
        ).fetchall()[::-1]

    def backup(self, path):
        with zipfile.ZipFile(path, "w") as z:
            rows = [dict(r) for r in self.db.execute("select * from items")]
            z.writestr("items.json", json.dumps(rows, ensure_ascii=False))
            for d in {r["digest"] for r in rows if r["digest"]}:
                z.write(self.media / d, d)

    def restore(self, path):
        with zipfile.ZipFile(path) as z, self.db:
            if (
                sum(f.file_size for f in z.infolist()) > 2**31
                or z.getinfo("items.json").file_size > 32 * 1024**2
            ):
                raise ValueError("Backup too large")
            for r in json.loads(z.read("items.json")):
                d = r["digest"]
                if not isinstance(d, str) or not isinstance(r["meta"], str):
                    raise ValueError("Invalid record")
                if d and not r["name"]:
                    raise ValueError("Missing file name")
                if d:
                    if not re.fullmatch("[a-f0-9]{64}", d):
                        raise ValueError("Invalid digest")
                    with z.open(d) as f:
                        self.copy(f, d)
                if not isinstance(json.loads(r["meta"]), dict) or not all(
                    isinstance(r[k], str)
                    for k in ("body", "name", "kind", "flag", "status")
                ):
                    raise ValueError("Bad item")
                if not all(
                    type(r[k]) in (int, float) and 0 <= r[k] < 32503680000
                    for k in ("due", "period", "created", "pin", "star")
                ):
                    raise ValueError("Bad date")
                if not self.db.execute(
                    "select 1 from items where created=? and body=? and digest=?",
                    (r["created"], r["body"], d),
                ).fetchone():
                    cols = [
                        "body",
                        "kind",
                        "created",
                        "digest",
                        "name",
                        "meta",
                        "flag",
                        "pin",
                        "star",
                        "due",
                        "period",
                        "status",
                    ]
                    self.db.execute(
                        "insert into items("
                        + ",".join(cols)
                        + ") values("
                        + ",".join("?" for _ in cols)
                        + ")",
                        [r[k] for k in cols],
                    )

    def purge(self):
        with self.db:
            self.db.execute("delete from items where flag='Trash'")
        used = {r[0] for r in self.db.execute("select digest from items")}
        for p in self.media.iterdir():
            if p.is_file() and p.name not in used:
                p.unlink()
