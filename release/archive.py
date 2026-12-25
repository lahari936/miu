import hashlib
import json
import shutil
import sys
from importlib.metadata import distributions
from pathlib import Path

dist = Path("dist")
if "prepare" in sys.argv:
    base = dist / "Miu"
    notices = base / "licenses"
    notices.mkdir(exist_ok=True)
    components = []
    for pkg in distributions():
        name = pkg.metadata["Name"]
        components.append(dict(type="library", name=name, version=pkg.version))
        for file in pkg.files or []:
            if ".dist-info/" in str(file) and (
                "license" in file.name.lower() or "copying" in file.name.lower()
            ):
                target = notices / name / file.name
                target.parent.mkdir(exist_ok=True)
                shutil.copyfile(pkg.locate_file(file), target)
    (base / "build-sbom.json").write_text(
        json.dumps(
            dict(
                bomFormat="CycloneDX",
                specVersion="1.5",
                version=1,
                components=components,
            ),
            indent=2,
        )
    )
    for f in ("LICENSE", "NOTICE.md"):
        shutil.copy(f, base)
    shutil.make_archive("dist/Miu-0.1.0-win-x64-unsigned", "zip", "dist", "Miu")
else:
    with (dist / "SHA256SUMS.txt").open("w") as f:
        for path in sorted(dist.iterdir()):
            if path.is_file() and path.suffix in (".exe", ".msi", ".zip"):
                with path.open("rb") as stream:
                    print(
                        hashlib.file_digest(stream, "sha256").hexdigest(),
                        path.name,
                        sep="  ",
                        file=f,
                    )
