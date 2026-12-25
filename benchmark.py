import json
import os
import platform
import statistics
import tempfile
import time
from pathlib import Path

os.environ["QT_QPA_PLATFORM"] = "offscreen"
t = time.perf_counter()
from store import Store  # noqa: E402
from test_app import UI, app  # noqa: E402


def measure(fn, n=20):
    samples = []
    for _ in range(n):
        start = time.perf_counter()
        fn()
        samples.append((time.perf_counter() - start) * 1000)
    return round(statistics.median(samples), 3)


if __name__ == "__main__":
    u = UI()
    u.setUp()
    h = u.h
    app.processEvents()
    result = {
        "system": platform.platform(),
        "cpu": platform.processor(),
        "init_ms": round((time.perf_counter() - t) * 1000, 2),
    }

    def capture():
        h.capture()
        app.processEvents()
        h.note.hide()

    result["capture_ms"] = measure(capture)
    result["save_ms"] = measure(lambda: h.box.add("hello"))
    before = time.process_time()
    h.timer.start(3000)
    start = time.perf_counter()
    while time.perf_counter() - start < 10:
        app.processEvents()
        time.sleep(0.05)
    result["idle_one_core_percent"] = round(10 * (time.process_time() - before), 3)
    if os.name == "nt":
        import ctypes

        class Counters(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("faults", ctypes.c_ulong),
                ("peak", ctypes.c_size_t),
                ("rss", ctypes.c_size_t),
                ("more", ctypes.c_size_t * 6),
            ]

        stats = Counters()
        if ctypes.windll.psapi.GetProcessMemoryInfo(
            ctypes.c_void_p(-1), ctypes.byref(stats), ctypes.sizeof(stats)
        ):
            result["rss_mib"] = round(stats.rss / 1048576, 2)
    u.tearDown()
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        s = Store(root)
        for n in [10000, 100000]:
            with s.db:
                s.db.executemany(
                    "insert into items(body,created,kind,name,digest) values(?,?,'Note','','')",
                    (
                        ("project research number " + str(i), i)
                        for i in range(0 if n == 10000 else 10000, n)
                    ),
                )
            result[str(n) + "_ms"] = measure(lambda: s.find("project 9876"))
        p = root / "sample"
        p.write_bytes(bytes(32 * 1024 * 1024))
        result["copy_32MiB_ms"] = measure(lambda: s.add("", p), 1)
        s.db.close()
    print(result)
    Path("docs/results.json").write_text(json.dumps(result, indent=2) + "\n")
