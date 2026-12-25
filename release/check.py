import hashlib
import msilib as m
import zipfile
from pathlib import Path

dist = Path("dist")
files = list((dist / "Miu").rglob("*"))
manifest = (dist / "SHA256SUMS.txt").read_text().splitlines()
assert len(manifest) == 3
for line in manifest:
    h, name = line.split("  ")
    with (dist / name).open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == h
with zipfile.ZipFile(next(dist.glob("*.zip"))) as z:
    assert z.testzip() is None
    for path in files:
        if path.is_file():
            assert (
                z.getinfo(path.relative_to(dist).as_posix()).file_size
                == path.stat().st_size
            )
db = m.OpenDatabase(str(next(dist.glob("*.msi"))), m.MSIDBOPEN_READONLY)
q = db.OpenView("SELECT `FileSize` FROM `File`")
q.Execute(None)
sizes = []
while rec := q.Fetch():
    sizes.append(rec.GetInteger(1))
assert sorted(sizes) == sorted(p.stat().st_size for p in files if p.is_file())
print("Verified checksums, ZIP CRC and MSI file size inventory", len(sizes))
