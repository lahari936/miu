import msilib as m
from msilib import schema, sequence
from pathlib import Path

root = Path("dist/Miu").resolve()
assert (root / "Miu.exe").is_file()
db = m.init_database(
    "dist/Miu-0.1.0-x64-unsigned.msi",
    schema,
    "Miu Preview",
    "{98098E1B-18B5-41A4-B573-80B857860A64}",
    "0.1.0",
    "Miu Contributors",
)
for table in sequence.tables:
    m.add_data(db, table, [entry for entry in getattr(sequence, table) if entry[2] > 0])
m.add_data(db, "Property", [("INSTALLLEVEL", "1"), ("ARPNOMODIFY", "1")])
cab = m.CAB("miu.cab")
feature = m.Feature(db, "Core", "Miu", "Miu desktop companion", 1)
feature.set_current()
target = m.Directory(db, cab, None, str(root), "TARGETDIR", "SourceDir")
local = m.Directory(db, cab, target, ".", "LocalAppDataFolder", ".")
menu = m.Directory(db, cab, target, ".", "ProgramMenuFolder", ".")
folder = m.Directory(db, cab, local, ".", "INSTALLDIR", "MiuApp")
dirs = {root: folder}
for n, p in enumerate(sorted(root.rglob("*"))):
    parent = dirs[p.parent]
    if p.is_dir():
        dirs[p] = m.Directory(
            db,
            cab,
            parent,
            p.name,
            "D" + str(n),
            parent.make_short(p.name) + "|" + p.name,
        )
    else:
        component = "C" + str(n)
        parent.start_component(component, feature, keyfile=p.name)
        key = parent.add_file(p.name)
        if p == root / "Miu.exe":
            m.add_data(
                db,
                "Shortcut",
                [
                    (
                        "StartMiu",
                        "ProgramMenuFolder",
                        "Miu",
                        component,
                        "[#" + key + "]",
                        None,
                        "Miu Preview",
                        None,
                        None,
                        None,
                        1,
                        "INSTALLDIR",
                    )
                ],
            )
cab.commit(db)
db.Commit()
print("MSI files", cab.index)
