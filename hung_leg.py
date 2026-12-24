"""Does a leg ended at its bound leave a process of its own alive? Run from the repo root in the repo venv:
`python hung_leg.py`. It sends nothing: both legs run in the offline world, ended by `offline_run.py::run_bounded`."""

import json
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path("scripts").resolve()))
import offline_run as legs

# What a leg may start: itself, a launch it means to lose, a detached job.
OURS = ("offline_run", "lost_launch", "promptpotter.application.worker")
WAIT_S = 20.0  # For a killed leg's own child: it ends at its stdin's end, once it parks.
SHARED = ["--rows", "40", "--bench-trigger", "at_end"]
CLI = ["--child", legs.CLI_HOST, f"--rounds={legs.TERMINAL_ROUNDS}", *SHARED, "--terminal=new", "--interrupts=0"]
# Each leg, and how many of its processes must be up as its bound strikes for the reading to mean anything.
LEGS = (("gate-lost", ["--child", "potter", "--rounds=2", *SHARED, "--gate-lost"], 2), ("terminal new", CLI, 1))


def alive() -> dict[int, str]:
    if sys.platform == "win32":
        ask = "Get-CimInstance Win32_Process | Select-Object ProcessId,CommandLine | ConvertTo-Json -Compress"
        shell = ["powershell", "-NoProfile", "-Command", ask]
        said = subprocess.run(shell, capture_output=True, text=True, errors="replace").stdout
        listed = {p["ProcessId"]: p["CommandLine"] or "" for p in json.loads(said)}
    else:
        listed = {}
        for at in Path("/proc").glob("[0-9]*/cmdline"):
            try:
                listed[int(at.parent.name)] = at.read_bytes().replace(b"\0", b" ").decode(errors="replace")
            except OSError:
                pass
    return {pid: line for pid, line in listed.items() if any(name in line for name in OURS)}


def struck(name: str, argv: list[str], bound: float) -> dict[int, str] | None:
    """The leg's processes up as last listed before *bound* ended it; `None` where it exited by itself."""
    before, at, over = alive(), Path(tempfile.mkdtemp(prefix="pp-hung-")), threading.Event()
    last: dict[int, str] = {}

    def watch() -> None:
        while not over.is_set():
            now = {pid: line for pid, line in alive().items() if pid not in before}
            if now and not over.is_set():
                last.clear()
                last.update(now)
            time.sleep(0.1)

    watcher = threading.Thread(target=watch)
    watcher.start()
    try:
        legs.run_bounded(name, argv, at, root=legs.data_root(at), log=at / "run.log", wait_s=bound)
        return None
    except subprocess.TimeoutExpired:
        return last
    finally:
        over.set()
        watcher.join()


def main() -> int:
    red = False
    for name, argv, wanted in LEGS:
        # The bound walks up until it strikes with the leg's own child up; this machine's speed is unknown.
        for tenths in range(20, 200, 5):
            up = struck(name, argv, tenths / 10)
            if up is None or len(up) >= wanted:
                break
        if not up or len(up) < wanted:
            print(f"{name}: never struck with {wanted} of its processes up, so this shows nothing")
            red = True
            continue
        ended = time.monotonic()
        while (left := up.keys() & alive().keys()) and time.monotonic() - ended < WAIT_S:
            time.sleep(0.2)
        print(f"{name}: ended at its bound of {tenths / 10}s; {time.monotonic() - ended:.1f}s later:")
        for pid, line in up.items():
            print(f"  {'STILL ALIVE' if pid in left else 'gone'} {pid}: {' '.join(line.split())[:150]}")
        red |= bool(left)
    print("RED: end any pid still alive by hand" if red else "GREEN: no leg left a process alive")
    return int(red)


if __name__ == "__main__":
    sys.exit(main())
