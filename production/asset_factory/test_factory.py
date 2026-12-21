import base64
import json
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path
from unittest.mock import patch

from PIL import Image

import assets
import queue_store as store
import reviewer
import watchdog
import workflows as wf
from common import HERE, WEIGHTS, atomic, lock, save, sha

SMOKE = HERE / "mock/smoke.csv"


class Offline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.jobs = assets.plan(SMOKE, smoke=True)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.root = self.home / "gpu" / "test"
        self.db = store.connect(self.root)
        self.addCleanup(self.db.close)
        self.patch = patch("queue_store.inventory", return_value=(set(), set()))
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.one = self.jobs[3]

    def produce(self, limit=12, **kw):
        store.generate(self.db, self.root, False, limit, 100, 0, 0, **kw)

    def test_manifest(self):
        self.assertEqual(len(self.jobs), 12)
        self.assertEqual(len({j["key"] for j in self.jobs}), 12)
        for a, b in zip(self.jobs[:6], self.jobs[6:]):
            self.assertEqual(a["seed"], b["seed"])
            types = lambda job: {n["class_type"] for n in job["graph"].values()}
            self.assertTrue({"SetUnionControlNetType", "IPAdapterAdvanced"} <= types(a))
            self.assertIn("HiDreamO1ReferenceImages", types(b))
            self.assertEqual(
                "RemoveBackground" in types(a), a["row"]["category"] in assets.CUT
            )
        for w in WEIGHTS.values():
            self.assertRegex(w["sha256"], "^[0-9a-f]{64}$")

    def test_csv(self):
        rows = SMOKE.read_text().splitlines()
        save(self.home / "rights.json", assets.read(SMOKE.parent / "rights.json"))
        f = self.home / "x.csv"
        with patch("assets.inventory", return_value=({"t14"}, set())):
            for invalid in [
                ["asset_id"],
                [rows[0], rows[1], rows[1]],
                [rows[0], rows[1], rows[1].replace("DEMO1", "other")],
                [rows[0], rows[1].replace("DEMO1", "T14")],
                [rows[0], rows[1].replace("1600", "1")],
                [rows[0], rows[1].replace("ref0.svg", "bad")],
            ]:
                f.write_text("\n".join(invalid))
                with self.assertRaises((ValueError, OSError)):
                    assets.plan(f)

    def test_file_qc(self):
        p = self.home / "bad.png"
        p.write_bytes(b"bad")
        self.assertTrue(assets.qc(p, self.one, p)["errors"])
        Image.new("RGBA", (960, 640), "white").save(p)
        self.assertEqual(set(assets.qc(p, self.one, p)["errors"]), {"blank", "alpha"})
        Image.new("RGB", (40, 20)).save(p)
        self.assertIn("format/size", assets.qc(p, self.one, p)["errors"])

    def test_resume_cache_and_tamper(self):
        store.enqueue(self.db, self.jobs[3:5], True)
        self.produce(1)
        self.assertEqual(
            [r["state"] for r in store.records(self.db)], ["done", "queued"]
        )
        self.db.close()
        self.db = store.connect(self.root)
        self.addCleanup(self.db.close)
        self.produce()
        self.produce()
        self.assertEqual(
            self.db.execute("select count(*) from attempts").fetchone()[0], 2
        )
        store.sheet(self.db, self.root)
        self.assertTrue((self.root / "contact.png").exists())
        p = self.root / "Generated" / self.one["key"]
        self.assertIn(
            "duplicate hash",
            store.validate(p, self.one, {sha(p / "image.png")})[1]["errors"],
        )
        (p / "image.png").write_bytes(b"invalid")
        self.assertEqual(store.audit(self.db, self.root), 1)
        with self.assertRaises(ValueError):
            store.decide(self.db, self.root, self.one["key"], "Approve")

    def test_retry_cap(self):
        store.enqueue(self.db, [self.one], False)
        with patch("queue_store.mock", side_effect=OSError("fixture")):
            for retry in (False, True):
                with self.assertRaises(RuntimeError):
                    self.produce(retry=retry)
            self.produce(retry=True)
        self.assertEqual(self.db.execute("select attempts from jobs").fetchone()[0], 2)

    def test_review(self):
        store.enqueue(self.db, [self.one], True)
        self.produce()
        for action, choice in [
            ("Approve", "Approved"),
            ("Reject", "Rejected"),
            ("Undo", "Approved"),
            ("Regen", "Rejected"),
            ("Undo", "Approved"),
        ]:
            store.decide(self.db, self.root, self.one["key"], action, 2, "check")
            self.assertEqual(store.records(self.db)[0]["choice"], choice)
            if action == "Regen":
                self.assertEqual(store.records(self.db)[1]["state"], "held")
        self.assertEqual(len(store.records(self.db)), 1)
        with self.assertRaises(ValueError):
            self.produce(retry=True)
        with self.assertRaises(ValueError):
            self.produce(regen=True)

    def test_credit(self):
        store.enqueue(self.db, [self.one], True)
        with self.assertRaises(ValueError):
            store.generate(self.db, self.root, True, 1, 30, 0, 0)
        with patch.object(wf, "check"), patch.object(wf, "run") as send:
            self.db.execute(
                "insert into attempts(ticket,start,seconds,rate) values('past',1,3600,1)"
            )
            store.generate(self.db, self.root, True, 1, 30, 1, 1)
            send.assert_not_called()
            result = store.export(self.db, self.root)
            self.assertEqual(result["estimated_cost"], 1)
            self.assertIsNone(result["cost_per_approved"])
            self.assertEqual(result["gate"], "STOP")

    def test_watchdog(self):
        with lock(self.home), self.assertRaises(BlockingIOError), lock(self.home):
            pass
        for t, busy, empty, saved, ready in [
            (1199, False, True, True, False),
            (1200, False, True, True, True),
            (1201, True, True, True, False),
            (1201, False, False, True, False),
            (1201, False, True, False, False),
        ]:
            self.assertEqual(
                watchdog.tick(self.home, t, 0, busy, empty, saved)[1], ready
            )
        store.enqueue(self.db, [self.one], True)
        self.produce()
        save(self.root / "complete.json", {"cost.json": sha(self.root / "cost.json")})
        self.assertTrue(watchdog.saved(self.home))
        atomic(self.home / "SYNCING", b"1")
        self.assertFalse(watchdog.saved(self.home))
        (self.home / "SYNCING").unlink()
        self.db.execute("update jobs set state='running'")
        self.db.commit()
        self.assertFalse(watchdog.saved(self.home))

    def test_recover_remote_no_resubmit(self):
        ticket = "pending"
        im = assets.png(Image.new("RGB", (16, 16)))

        def api(path, *args, **kwargs):
            if path.startswith("view?"):
                return im
            self.assertEqual(path, "history/" + ticket)
            return {
                ticket: {
                    "status": {"status_str": "success"},
                    "outputs": {
                        str(len(self.one["graph"])): {
                            "images": [{"filename": "mock.png"}]
                        }
                    },
                }
            }

        with (
            patch.object(wf, "api", api),
            patch.object(wf, "gpu", return_value=(0, 100, 1000)),
        ):
            self.assertEqual(
                wf.run(
                    self.one,
                    ticket,
                    {},
                    float("inf"),
                    {"vram_mib": 0, "ram_mib": 0},
                    True,
                ).size,
                (16, 16),
            )

    def test_auth(self):
        password = "abcdef1234567890"
        with reviewer.server(self.root, "127.0.0.1", 0, password) as http:
            t = threading.Thread(target=http.serve_forever, daemon=True)
            t.start()
            try:
                url = "http://127.0.0.1:" + str(http.server_port) + "/decisions.json"
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    urllib.request.urlopen(url)
                self.assertEqual(ctx.exception.code, 401)
                req = urllib.request.Request(
                    url,
                    headers={
                        "Authorization": "Basic "
                        + base64.b64encode(("owner:" + password).encode()).decode()
                    },
                )
                with urllib.request.urlopen(req) as response:
                    self.assertEqual(json.load(response), [])
            finally:
                http.shutdown()

    def test_submit_one_uuid(self):
        calls = []
        ticket = "22222222-2222-4222-8222-222222222222"

        def api(path, data=None, raw=False):
            calls.append(path)
            if path == "queue":
                return {"queue_pending": [], "queue_running": []}
            if path == "prompt":
                self.assertEqual(data["prompt_id"], ticket)
                self.assertEqual(
                    data["prompt"][str(len(data["prompt"]))]["inputs"][
                        "filename_prefix"
                    ],
                    "F3/" + ticket,
                )
                return {"prompt_id": ticket}
            if path.startswith("view?"):
                return assets.png(Image.new("RGBA", (17, 18)))
            self.assertEqual(path, "history/" + ticket)
            return {
                ticket: {
                    "status": {"status_str": "success"},
                    "outputs": {
                        str(len(self.one["graph"])): {
                            "images": [{"filename": "mock.png"}]
                        }
                    },
                }
            }

        with (
            patch.object(wf, "COMFY", self.home),
            patch.object(wf, "api", api),
            patch.object(wf, "gpu", return_value=(0, 100, 1000)),
        ):
            image = wf.run(
                self.one,
                ticket,
                assets.inputs(self.one),
                float("inf"),
                {"vram_mib": 0, "ram_mib": 0},
            )
        self.assertEqual(image.size, (17, 18))
        self.assertEqual(calls.count("prompt"), 1)

    def test_rights_block(self):
        job = json.loads(json.dumps(self.one))
        job["sources"]["reference"]["rights"]["allowed"] = False
        store.enqueue(self.db, [job], True)
        with (
            patch.object(wf, "check") as check,
            self.assertRaisesRegex(ValueError, "rights"),
        ):
            store.generate(self.db, self.root, True, 1, 60, 1, 1)
        check.assert_not_called()

    def test_30_gate(self):
        jobs = [
            assets.make_job(self.one["row"], self.one["sources"], "sdxl", i, 1)
            for i in range(30)
        ]
        store.enqueue(self.db, jobs, False)
        for i, j in enumerate(jobs):
            choice = "Approved" if i < 24 else "Rejected"
            self.db.execute(
                "update jobs set choice=?, state='done' where key=?", (choice, j["key"])
            )
            save(
                self.root / choice / j["key"] / "record.json", {"job": j, "mock": True}
            )
        self.db.execute(
            "insert into attempts(ticket,start,rate,seconds) values('success',1,12,3600)"
        )
        self.db.execute(
            "insert into attempts(ticket,start,rate,seconds,error) values('fail',1,12,3600,'fail')"
        )
        report = store.export(self.db, self.root)
        self.assertEqual(report["gate"], "OWNER_REVIEW")
        self.assertEqual(report["cost_per_approved"], 1)
        self.db.execute(
            "update jobs set choice='Rejected' where key=?", (jobs[0]["key"],)
        )
        self.assertEqual(store.export(self.db, self.root)["gate"], "HOLD")
