"""Local Linux render node. Locks are advisory and stay on stable inodes."""
from contextlib import contextmanager
from pathlib import Path
import fcntl
import tempfile


@contextmanager
def exclusive(target: Path, *, wait=True):
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.with_name('.' + target.name + '.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | (0 if wait else fcntl.LOCK_NB))
        except BlockingIOError as exc:
            raise RuntimeError(f'Output already in use: {target}') from exc
        yield


@contextmanager
def staged(target: Path):
    """Preserve extension for FFmpeg and publish only a completed file."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent, prefix='.partial-') as folder:
        temp = Path(folder) / target.name
        yield temp
        temp.replace(target)


def publish_bytes(path, data):
    with staged(path) as temp:
        temp.write_bytes(data)
