"""F3 Asset Factory V1.1. Default backend is always offline."""

import argparse
import re
from pathlib import Path

import workflows as wf
from assets import METHODS, cleared, plan
from common import HOME, atomic, lock, require
from queue_store import (
    audit,
    complete,
    connect,
    enqueue,
    export,
    generate,
    recover_moves,
    sheet,
)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "command",
        choices=[
            "plan",
            "generate",
            "resume",
            "qc",
            "contact-sheet",
            "export",
            "review",
            "check",
        ],
    )
    p.add_argument("--input", type=Path)
    p.add_argument("--batch", default="smoke")
    p.add_argument("--method", choices=METHODS)
    p.add_argument("--smoke", action="store_true")
    p.add_argument("--gpu", action="store_true")
    p.add_argument("--confirm", action="store_true")
    p.add_argument("--max-jobs", type=int, default=12)
    p.add_argument("--minutes", type=float, default=30)
    p.add_argument("--hourly", type=float, default=0.0)
    p.add_argument("--budget", type=float, default=0.0)
    p.add_argument("--retry", action="store_true")
    p.add_argument("--release-regen", action="store_true")
    p.add_argument("--lan", metavar="PRIVATE_IP")
    p.add_argument("--port", type=int, default=8765)
    args = p.parse_args()
    require(re.fullmatch("[a-zA-Z0-9_-]+", args.batch), "Invalid batch")
    root = HOME / ("gpu" if args.gpu else "mock") / args.batch
    print(root, flush=True)
    if args.command == "check":
        require(args.gpu, "Use check --gpu on the VM")
        with lock(HOME):
            wf.check()
        return
    if args.command in ("plan", "generate"):
        require(args.input, "Missing --input")
        smoke = args.smoke or args.input.name == "smoke.csv"
        require(not smoke or not args.method, "Both methods required for smoke")
        require(smoke or not args.gpu or args.method, "Choose one method after smoke")
        jobs = plan(args.input, (args.method,) if args.method else METHODS, smoke)
        if args.batch == "phaseB_02":
            from r2 import select

            require(smoke, "R2 requires smoke mode")
            jobs = select(jobs, root.parent / "phaseB_01" if args.gpu else None)
        print(
            "Jobs",
            len(jobs),
            [(j["row"]["asset_id"], j["method"], j["key"][:8]) for j in jobs],
        )
        pending = sorted({j["row"]["asset_id"] for j in jobs if not cleared(j)})
        if pending:
            print("GPU INPUT BLOCKED: pending rights", pending)
        if args.gpu and (args.command == "generate" or args.batch == "phaseB_02"):
            require(not pending, "Pending rights")
        if args.command == "plan":
            return
    else:
        require((root / "queue.sqlite").exists(), "Batch not found")
    if args.command == "review":
        from reviewer import serve

        return serve(root, args.lan, args.port)
    with lock(HOME):
        marker = root / "complete.json"
        atomic(marker, b"{}")
        db = connect(root)
        try:
            recover_moves(db, root)
            if args.command in ("generate", "resume"):
                require(not args.gpu or args.confirm, "GPU submission needs --confirm")
                if args.command == "generate":
                    enqueue(db, jobs, smoke)
                generate(
                    db,
                    root,
                    args.gpu,
                    args.max_jobs,
                    args.minutes * 60,
                    args.hourly,
                    args.budget,
                    args.retry,
                    args.release_regen,
                )
                if db.execute(
                    "select count(*) from jobs where state='done'"
                ).fetchone()[0]:
                    sheet(db, root)
            elif args.command == "qc":
                require(not audit(db, root), "QC failures")
            elif args.command == "contact-sheet":
                sheet(db, root)
            else:
                export(db, root)
            complete(root)
            pending = dict(db.execute("select state,count(*) from jobs group by state"))
            print("Batch state", pending)
            if (
                args.gpu
                and args.command in ("generate", "resume")
                and set(pending) != {"done"}
            ):
                raise SystemExit(2)
        finally:
            db.close()


if __name__ == "__main__":
    main()
