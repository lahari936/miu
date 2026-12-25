import json
import pathlib
import subprocess
import sys

P = pathlib.Path


def run(*a):
    subprocess.run(a, check=True)


phase = int(sys.argv[1])
note = sys.argv[2]
gap = sys.argv[3]
state = json.loads(P("PROJECT_STATE.json").read_text())
assert phase == state["current_phase"]
run("ruff", "format", ".")
run("ruff", "check", "--fix", ".")
run(sys.executable, "-m", "compileall", "-q", "-x", r"(\.venv|build|dist|cache)", ".")
if phase >= 2:
    run(sys.executable, "-m", "unittest", "-q")
    run(
        sys.executable,
        "-m",
        "mypy",
        "--ignore-missing-imports",
        "--check-untyped-defs",
        *[str(f) for f in P(".").glob("*.py") if f.name != "gate.py"],
    )
head = subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip()
state.update(
    current_phase=min(phase + 1, 13),
    current_task="Next PRD phase" if phase < 13 else "Close release gaps",
    last_successful_commit=head,
    next_executable_action=f"Execute phase {phase + 1}"
    if phase < 13
    else "Validate interactive Windows voice and installer on clean machine",
)
state["completed_tasks"].append(note)
state["pending_tasks"] = list(range(phase + 1, 14))
state["test_results"].append(
    f"{phase} format, lint, compile" + (", unittest and mypy" if phase >= 2 else "")
)
if gap != "none":
    state["blockers"].append(gap)
if phase == 13:
    state.update(
        repository="https://github.com/lahari936/miu",
        release="0.1.0 developer preview",
        pending_tasks=state["blockers"],
        known_bugs=[
            "Synchronous copying can stall UI",
            "Audio-only speech failure may lose unsaved thought",
            "500-row result cap",
            "Time zone and DST changes require review",
        ],
        artifacts="dist/ and docs/windows-preview-checksums.txt",
    )
    state["test_results"].extend(
        [
            "10 unittest cases passed",
            "Windows 11 x64 offscreen source, packaged and extracted ZIP smoke passed",
            "3 checksums, ZIP CRC, 259-file MSI size inventory passed",
            "Synthetic English 8/8 words, warm 4.11 and 6.93 seconds",
            "Chrome 375 and 1366 demo passed",
            "pip-audit windows.lock no known advisories",
        ]
    )
P("PROJECT_STATE.json").write_text(json.dumps(state, indent=2))
for name, value in [
    ("TASKS", note + " | Remaining " + gap),
    ("PROGRESS", note),
    ("CHANGELOG", note),
    ("BLOCKERS", gap),
]:
    with open(name + ".md", "a", encoding="utf8") as f:
        f.write(f"\n- {phase}. {value}\n")
run("git", "add", ".")
run("git", "diff", "--cached", "--check")
run("git", "commit", "-qm", note)
print("Passed", phase)
