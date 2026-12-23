"""Run a foreground backup or sync under the same lock, without a shell."""

import subprocess
import sys

from common import HOME, atomic, lock, require

if __name__ == "__main__":
    require(len(sys.argv) > 1, "Pass a foreground sync command")
    with lock(HOME):
        marker = HOME / "SYNCING"
        atomic(marker, b"sync pending")
        subprocess.run(sys.argv[1:], check=True)
        marker.unlink()
