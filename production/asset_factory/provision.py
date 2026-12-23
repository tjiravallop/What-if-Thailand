"""GPU-owner-only installation. No implicit model download during inference."""

import os
import shutil
import subprocess
import sys
import urllib.request

from common import COMFY, HOME, LOCK, WEIGHTS, digest, lock, require, save, sha, weight

REPOS = {"comfy": COMFY, "ip": COMFY / "custom_nodes/ComfyUI_IPAdapter_plus"}


def verify_code():
    for name, path in REPOS.items():
        repo = LOCK["code"][name]
        actual = subprocess.check_output(
            ["git", "-C", path, "rev-parse", "HEAD"], text=True
        ).strip()
        require(actual == repo["revision"], f"{name} revision mismatch")
        subprocess.run(["git", "-C", path, "diff", "--quiet", "HEAD", "--"], check=True)


def verify_weights():
    for key, item in WEIGHTS.items():
        path = weight(key)
        require(
            path.is_file()
            and path.stat().st_size == item["bytes"]
            and sha(path) == item["sha256"],
            f"Bad model {key}: {path}",
        )


def install(action):
    subprocess.run(["nvidia-smi", "-L"], check=True)
    require(os.environ.get("F3_ACCEPT_LICENSES") == "yes", "Review licenses first")
    if action == "source":
        for key, path in REPOS.items():
            item = LOCK["code"][key]
            if not path.exists():
                subprocess.run(["git", "init", "-q", path], check=True)
                subprocess.run(
                    [
                        "git",
                        "-C",
                        path,
                        "fetch",
                        "--depth=1",
                        "https://github.com/" + item["repository"] + ".git",
                        item["revision"],
                    ],
                    check=True,
                )
                subprocess.run(
                    ["git", "-C", path, "checkout", "--detach", "FETCH_HEAD"],
                    check=True,
                )
        verify_code()
        return
    require(action == "weights", "expected source or weights")
    verify_code()
    for key, item in WEIGHTS.items():
        path = weight(key)
        if path.exists():
            require(sha(path) == item["sha256"], f"Existing file differs: {path}")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        require(
            shutil.disk_usage(path.parent).free > item["bytes"] + 5 * 1024**3,
            "Low disk",
        )
        part = path.with_suffix(".partial")
        url = "https://huggingface.co/{repository}/resolve/{revision}/{file}".format(
            **item
        )
        with urllib.request.urlopen(url, timeout=120) as inp, part.open("wb") as out:
            shutil.copyfileobj(inp, out, 1024 * 1024)
        require(sha(part) == item["sha256"], f"Bad download: {key}")
        part.replace(path)
    verify_weights()
    save(HOME / "accepted.json", {"lock": digest(LOCK)})


if __name__ == "__main__":
    with lock(HOME):
        install(sys.argv[1])
