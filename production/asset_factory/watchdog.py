"""Separate opt-in monitor. Never delete a VM or volume. Unknown status blocks shutdown."""

import argparse
import json
import os
import sqlite3
import subprocess
import time
from contextlib import closing

import workflows as wf
from common import HOME, lock, require, sha


def saved(home):
    if (home / "SYNCING").exists() or (home / "WRITING").exists():
        return False
    files = list((home / "gpu").glob("*/queue.sqlite"))
    if not files:
        return False
    for path in files:
        root = path.parent
        if not (root / "complete.json").exists():
            return False
        marker = json.loads((root / "complete.json").read_text())
        if not marker or any(sha(root / k) != v for k, v in marker.items()):
            return False
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            if db.execute("select count(*) from jobs where state!='done'").fetchone()[
                0
            ]:
                return False
            if db.execute(
                "select count(*) from attempts where seconds is null"
            ).fetchone()[0]:
                return False
            for key, choice, value in db.execute("select key,choice,hash from jobs"):
                if sha(root / choice / key / "image.png") != value:
                    return False
    return True


def tick(home, now, since, busy, queue_empty, complete):
    if busy or not queue_empty or not complete:
        return None, False
    start = now if since is None else since
    return start, now - start >= 1200


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--arm", action="store_true")
    p.add_argument("--simulate", action="store_true")
    args = p.parse_args()
    if args.simulate:
        require(not args.arm, "Simulation cannot arm")
        print([tick(HOME, t, 0, False, True, True) for t in (1199, 1200)])
        return
    if args.arm:
        require(
            os.environ.get("F3_ALLOW_POWEROFF") == "OWNER_GPU_VM"
            and (HOME / "accepted.json").is_file(),
            "Owner opt-in required",
        )
    since = last = None
    while True:
        try:
            with lock(HOME):
                now = time.monotonic()
                if last is not None and now - last > 90:
                    since = None
                last = now
                since, ready = tick(
                    HOME, now, since, wf.gpu()[0] > 0, wf.empty(), saved(HOME)
                )
                print(
                    "idle since", since, "ready", ready, "armed", args.arm, flush=True
                )
                if ready:
                    if args.arm and saved(HOME) and wf.empty() and wf.gpu()[0] == 0:
                        subprocess.run(["systemctl", "poweroff"], check=True)
                    return
        except Exception as exc:  # noqa: BLE001 - any monitor error must inhibit shutdown
            since = None
            print("Shutdown inhibited:", exc, flush=True)
        time.sleep(30)


if __name__ == "__main__":
    main()
