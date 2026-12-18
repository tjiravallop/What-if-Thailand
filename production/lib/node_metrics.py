"""Whole-node Linux counters for an otherwise idle benchmark VM."""
from contextlib import contextmanager
from pathlib import Path
from threading import Event, Thread


def counters():
    values = list(map(int, Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))
    read = written = 0
    for line in Path('/proc/diskstats').read_text().splitlines():
        fields = line.split()
        device = Path('/sys/block') / fields[2]
        # Count leaf disks only, not partitions or their device-mapper parents.
        if device.exists() and not fields[2].startswith(('loop', 'ram')) and not any((device/'slaves').glob('*')):
            read += int(fields[5])*512
            written += int(fields[9])*512
    return sum(values), sum(values[3:5]), read, written


@contextmanager
def sample_node():
    stats = dict(peak_used_kib=0, peak_swap_kib=0)
    stop = Event()

    def sample():
        mem = {line.split(':')[0]: int(line.split()[1])
               for line in Path('/proc/meminfo').read_text().splitlines()}
        used = mem['MemTotal'] - mem['MemAvailable']
        stats.update(total_kib=mem['MemTotal'], peak_used_kib=max(stats['peak_used_kib'], used),
                     peak_swap_kib=max(stats['peak_swap_kib'], mem['SwapTotal']-mem['SwapFree']))

    def monitor():
        while not stop.wait(0.25):
            sample()

    start, idle, read, written = counters()
    sample()
    thread = Thread(target=monitor, daemon=True)
    thread.start()
    try:
        yield stats
    finally:
        stop.set()
        thread.join()
        sample()
        end, idle_end, read_end, written_end = counters()
        stats.update(cpu_busy_pct=round(100*(1-(idle_end-idle)/max(1, end-start)), 2),
                     read_bytes=read_end-read, written_bytes=written_end-written)
