"""One SQLite ledger per batch. Caller holds the cross-process factory lock for writes."""

import json
import math
import shutil
import sqlite3
import time
import uuid

from PIL import Image, ImageDraw, ImageOps

import workflows as wf
from assets import (
    cleared,
    diagnostics,
    finish,
    inputs,
    inventory,
    make_job,
    mock,
    png,
    proofs,
    qc,
)
from common import LOCK, atomic, digest, require, save, sha


def connect(root):
    root.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(root / "queue.sqlite")
    db.row_factory = sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS jobs(
      key TEXT PRIMARY KEY, spec TEXT NOT NULL, state TEXT DEFAULT 'queued',
      attempts INTEGER DEFAULT 0, ticket TEXT, hash TEXT, checks TEXT,
      choice TEXT DEFAULT 'Generated', minutes REAL DEFAULT 0, leakage TEXT DEFAULT '', parent TEXT);
    CREATE TABLE IF NOT EXISTS attempts(
      ticket TEXT PRIMARY KEY,key TEXT,start REAL,seconds REAL,rate REAL,
      vram_mib INTEGER,ram_mib INTEGER,error TEXT);
    CREATE TABLE IF NOT EXISTS history(key TEXT,previous TEXT,child TEXT);
    CREATE TABLE IF NOT EXISTS config(name TEXT PRIMARY KEY,value TEXT);
    """)
    return db


def recover_moves(db, root):
    # SQLite rolls back uncommitted decisions. Reconcile interrupted directory moves.
    for rec in db.execute(
        "select key,choice from jobs where state in ('done','invalid')"
    ):
        dest = root / rec["choice"] / rec["key"]
        if dest.exists():
            continue
        others = [
            root / c / rec["key"]
            for c in ("Generated", "Approved", "Rejected")
            if (root / c / rec["key"]).is_dir()
        ]
        if len(others) == 1:
            dest.parent.mkdir(exist_ok=True)
            others[0].rename(dest)


def complete(root):
    files = ("cost.json", "decisions.json", "contact.png", "Approved/registry.json")
    if all((root / f).is_file() for f in files):
        save(root / "complete.json", {f: sha(root / f) for f in files})


def enqueue(db, jobs, smoke):
    signature = digest([smoke, [j["key"] for j in jobs]])
    with db:
        db.execute("insert or ignore into config values('signature',?)", (signature,))
        require(
            db.execute("select value from config where name='signature'").fetchone()[0]
            == signature,
            "Different manifest: use a new --batch",
        )
        db.execute("insert or ignore into config values('smoke',?)", (str(int(smoke)),))
        db.executemany(
            "insert or ignore into jobs(key,spec) values(?,?)",
            [(j["key"], json.dumps(j)) for j in jobs],
        )


def validate(path, job, known):
    result = qc(path / "image.png", job, path / "reference.png")
    h = sha(path / "image.png") if (path / "image.png").exists() else ""
    if h in known:
        result["errors"].append("duplicate hash")
    return h, result


def generate(db, root, paid, limit, seconds, rate, budget, retry=False, regen=False):
    require(
        1 <= limit <= 100 and 0 < seconds <= 14400 and math.isfinite(seconds),
        "Unsafe run limits",
    )
    require(
        not paid
        or (math.isfinite(rate) and rate > 0 and math.isfinite(budget) and budget > 0),
        "Specify positive hourly rate and cap",
    )
    smoke = db.execute("select value from config where name='smoke'").fetchone()
    require(smoke, "No batch to resume")
    smoke = smoke[0] == "1"
    require(not smoke or not (retry or regen), "Smoke has no retries or regeneration")
    started = time.monotonic()
    known = set(inventory()[1])
    jobs = list(db.execute("select * from jobs order by state='running' desc,rowid"))
    if paid:
        require(
            all(cleared(json.loads(r["spec"])) for r in jobs),
            "Pending model input rights",
        )
        current = next((r["ticket"] for r in jobs if r["state"] == "running"), None)
        wf.check(current)
    for rec in jobs:
        if rec["state"] == "done":
            image = root / rec["choice"] / rec["key"] / "image.png"
            require(
                image.exists() and sha(image) == rec["hash"],
                "Cached image changed: run qc",
            )
            known.add(rec["hash"])
    sent = 0
    for rec in jobs:
        key = rec["key"]
        mode = rec["state"]
        if mode in ("done", "invalid", "cancelled") or (mode == "held" and not regen):
            continue
        if mode == "failed" and (not retry or rec["attempts"] >= 2):
            continue
        job = json.loads(rec["spec"])
        require(
            job["models"] == LOCK
            and key == digest({k: v for k, v in job.items() if k != "key"}),
            "Queue specification or model version changed",
        )
        recovering = mode == "running"
        spent = db.execute(
            "select coalesce(sum(seconds*rate/3600),0) from attempts"
        ).fetchone()[0]
        remaining = seconds - (time.monotonic() - started)
        if paid:
            remaining = min(remaining, (budget - spent) * 3600 / rate)
        if sent >= limit or remaining <= 0:
            print("Stopped at cap")
            break
        if paid:
            require(shutil.disk_usage(root).free > 5 * 2**30, "Low disk")
            if not recovering:
                require(wf.empty(), "Comfy busy")
        source = inputs(job)
        remaining = min(remaining, seconds - (time.monotonic() - started))
        if remaining <= 0:
            break
        path = root / "Generated" / key
        path.mkdir(parents=True, exist_ok=True)
        save(path / "workflow.json", job["graph"])
        atomic(path / "reference.png", source[job["sources"]["reference"]["name"]])
        begin = time.time()
        ticket = rec["ticket"] if recovering else str(uuid.uuid4())
        if recovering:
            prev = db.execute(
                "select * from attempts where ticket=?", (ticket,)
            ).fetchone()
            begin = prev["start"]
            if paid:
                remaining = min(
                    remaining,
                    (budget - spent) * 3600 / prev["rate"] - (time.time() - begin),
                )
        else:
            with db:
                db.execute(
                    "insert into attempts(ticket,key,start,rate) values(?,?,?,?)",
                    (ticket, key, begin, rate if paid else 0),
                )
                db.execute(
                    "update jobs set state='running',attempts=attempts+1,ticket=? where key=?",
                    (ticket, key),
                )
        sent += 1
        stats = {"vram_mib": 0, "ram_mib": 0}
        error = None
        state = "failed"
        h = None
        checks = {}
        try:
            if paid:
                im = wf.run(
                    job,
                    ticket,
                    source,
                    time.monotonic() + max(0, remaining),
                    stats,
                    recovering,
                )
            else:
                im = mock(job)
            out = finish(im, job["row"])
            atomic(path / "image.png", png(out))
            proofs(out, path)
            h, checks = validate(path, job, known)
            diagnostics(path, im, out, checks)
            state = "invalid" if checks["errors"] else "done"
            save(
                path / "record.json",
                {
                    "job": job,
                    "sha256": h,
                    "qc": checks,
                    "mock": not paid,
                    "ticket": ticket,
                },
            )
            known.add(h)
        except Exception as exc:  # noqa: BLE001 - persist every failed attempt before exiting
            error = str(exc) or type(exc).__name__
            print("ERROR", key, error)
            if paid:
                # Never submit another prompt when the remote outcome is unknown.
                try:
                    if not wf.empty():
                        wf.cancel(ticket)
                except (OSError, ValueError) as cancel_error:
                    print("Cancel request failed", cancel_error)
        elapsed = max(0, time.time() - begin)
        with db:
            db.execute(
                "update attempts set seconds=?,vram_mib=?,ram_mib=?,error=? where ticket=?",
                (elapsed, stats["vram_mib"], stats["ram_mib"], error, ticket),
            )
            db.execute(
                "update jobs set state=?,hash=?,checks=? where key=?",
                (state, h, json.dumps(checks), key),
            )
        print(
            job["row"]["asset_id"], job["method"], state, round(elapsed, 2), flush=True
        )
        if paid:
            wf.api("free", {"unload_models": True, "free_memory": True})
        if error:
            export(db, root)
            raise RuntimeError(error)
    export(db, root)


def records(db):
    data = []
    for r in db.execute("select * from jobs order by rowid"):
        j = json.loads(r["spec"])
        data.append(
            {
                "key": r["key"],
                "asset_id": j["row"]["asset_id"],
                "method": j["method"],
                "version": j["version"],
                "variant": j["variant"],
                "description": j["row"]["description"],
                "seed": j["seed"],
                "sha256": r["hash"],
                "state": r["state"],
                "choice": r["choice"],
                "minutes": r["minutes"],
                "leakage": r["leakage"],
                "qc": json.loads(r["checks"] or "{}"),
            }
        )
    return data


def export(db, root):
    items = records(db)
    save(root / "decisions.json", items)
    attempts = [dict(x) for x in db.execute("select * from attempts")]
    total = sum((x["seconds"] or 0) * x["rate"] / 3600 for x in attempts)
    approved = [x for x in items if x["choice"] == "Approved" and x["state"] == "done"]
    n = len(approved)
    initial = [x for x in items if x["version"] == 1]
    unique = {(x["asset_id"], x["method"], x["variant"]) for x in approved}
    passed = len(unique)
    completed = all(x["state"] == "done" for x in initial)
    count = db.execute("select count(*) from jobs where parent is null").fetchone()[0]
    result = {
        "attempts": attempts,
        "estimated_cost": total,
        "approved": n,
        "initial_count": count,
        "pass_rate": passed / count if count else 0,
        "cost_per_approved": total / n if n else None,
        "unsettled": sum(x["seconds"] is None for x in attempts),
        "human_minutes": sum(x["minutes"] for x in items),
        "gate": (
            "STOP"
            if not n
            else "OWNER_REVIEW"
            if count == 30 and passed >= 24 and completed
            else "SELECT_METHOD"
            if count == 12
            else "HOLD"
        ),
    }
    save(root / "cost.json", result)
    registry = []
    for x in approved:
        record = json.loads((root / "Approved" / x["key"] / "record.json").read_text())
        registry.append(
            dict(
                **x,
                provenance=record["job"]["sources"],
                models=record["job"]["models"],
                mock=record["mock"],
            )
        )
    save(root / "Approved" / "registry.json", registry)
    print({k: v for k, v in result.items() if k != "attempts"})
    return result


def decide(db, root, key, action, minutes=0, leakage=""):
    r = db.execute("select * from jobs where key=?", (key,)).fetchone()
    require(r and r["state"] in ("done", "invalid"), "Unavailable")
    require(action in ("Approve", "Reject", "Regen", "Undo"), "Invalid action")
    require(
        0 <= minutes <= 10000 and isinstance(leakage, str) and len(leakage) <= 500,
        "Invalid review",
    )
    recover_moves(db, root)
    src = root / r["choice"] / key
    if action == "Undo" and r["state"] != "done":
        raise ValueError("Invalid image cannot be restored by Undo")
    previous = {"choice": r["choice"], "minutes": r["minutes"], "leakage": r["leakage"]}
    job = json.loads(r["spec"])
    child = None
    if action == "Approve":
        require(
            r["state"] == "done" and sha(src / "image.png") == r["hash"],
            "QC or hash failure",
        )
    with db:
        if action == "Undo":
            last = db.execute(
                "select rowid,* from history where key=? order by rowid desc limit 1",
                (key,),
            ).fetchone()
            require(last, "No action to undo")
            if last["child"]:
                require(
                    db.execute(
                        "delete from jobs where key=? and state='held'",
                        (last["child"],),
                    ).rowcount,
                    "Regen already processed",
                )
            choice, minutes, leakage = json.loads(last["previous"]).values()
            db.execute("delete from history where rowid=?", (last["rowid"],))
        else:
            choice = "Approved" if action == "Approve" else "Rejected"
            if action == "Regen":
                new = make_job(
                    job["row"],
                    job["sources"],
                    job["method"],
                    job["variant"],
                    job["version"] + 1,
                )
                child = new["key"]
                db.execute(
                    "insert into jobs(key,spec,state,parent) values(?,?,'held',?)",
                    (child, json.dumps(new), key),
                )
            db.execute(
                "insert into history values(?,?,?)", (key, json.dumps(previous), child)
            )
        dest = root / choice / key
        if dest != src:
            dest.parent.mkdir(exist_ok=True)
            src.rename(dest)
        db.execute(
            "update jobs set choice=?,minutes=?,leakage=? where key=?",
            (choice, minutes, leakage, key),
        )
    export(db, root)
    complete(root)


def audit(db, root):
    known = set(inventory()[1])
    bad = 0
    for r in db.execute(
        "select * from jobs where state in ('done','invalid')"
    ).fetchall():
        job = json.loads(r["spec"])
        path = root / r["choice"] / r["key"]
        h, report = validate(path, job, known)
        if h != r["hash"]:
            report["errors"].append("hash changed")
        known.add(h)
        state = "invalid" if report["errors"] else "done"
        bad += int(state == "invalid")
        with db:
            db.execute(
                "update jobs set checks=?,state=? where key=?",
                (json.dumps(report), state, r["key"]),
            )
    export(db, root)
    return bad


def sheet(db, root):
    rows = [r for r in records(db) if r["state"] == "done"]
    require(rows, "No completed images")
    canvas = Image.new("RGB", (3 * 340, math.ceil(len(rows) / 3) * 310), "#202630")
    draw = ImageDraw.Draw(canvas)
    for i, r in enumerate(rows):
        x, y = i % 3 * 340, i // 3 * 310
        with Image.open(root / r["choice"] / r["key"] / "image.png") as im:
            thumb = ImageOps.contain(im.convert("RGBA"), (320, 260))
            canvas.paste(thumb, (x + 10, y + 10), thumb)
        draw.text(
            (x + 10, y + 275),
            f"{r['asset_id'][:24]} / {r['method']} v{r['version']} #{r['key'][:6]}",
            fill="white",
            font_size=13,
        )
    atomic(root / "contact.png", png(canvas))
