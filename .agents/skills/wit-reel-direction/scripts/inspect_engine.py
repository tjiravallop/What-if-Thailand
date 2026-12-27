"""Read-only inventory for a local checkout, including working files outside HEAD."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


def inventory(root):
    def git(*args):
        proc = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
        return proc.stdout.rstrip("\n") if proc.returncode == 0 else None

    def relative(p):
        return p.relative_to(root).as_posix()

    def relevant(p):
        return re.search(r"2[._-]?5d|render|director|camera|world[_-]?motion|parallax|diorama|compositor|stage|studio|billboard|occlu", p, re.I)

    paths = set()
    scope = (".agents/skills/wit-production", "docs", "production", "creative", "tools", "engine", "episodes", "src")
    for base in scope:
        for p in (root / base).rglob("*"):
            if p.suffix.lower() not in {".js",".mjs",".cjs",".ts",".py",".md",".json"}:
                continue
            if set(p.parts) & {"node_modules", "vendor", "output", "dist", ".venv"}:
                continue
            if (p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root)
                    and not relative(p).startswith(".agents/skills/wit-reel-direction/")
                    and relevant(relative(p))):
                paths.add(p)
    status = git("-c", "core.quotePath=false", "status", "--porcelain=v1", "-uall", "--", *scope)
    return dict(root=str(root), branch=git("branch", "--show-current"), head=git("rev-parse", "HEAD"),
                scope=scope, git_status_available=status is not None,
                changes=[line for line in status.splitlines() if relevant(line)
                         and ".agents/skills/wit-reel-direction/" not in line] if status is not None else None,
                candidates={relative(p): hashlib.sha256(p.read_bytes()).hexdigest()[:16]
                            for p in sorted(paths)},
                note="File inventory only. Check actual renderer dispatch, tests, supported shots and project gates.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=Path.cwd())
    root = parser.parse_args().root.resolve()
    if not root.is_dir():
        parser.error("expected a checkout directory")
    print(json.dumps(inventory(root), ensure_ascii=False, indent=2))
