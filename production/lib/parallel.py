"""Process-local Playwright, HTTP sink and Chromium, reused across queued shots."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack, contextmanager
import multiprocessing
from multiprocessing.util import Finalize

from .shots import produce, shot_report
from .utils import REPO_ROOT, find_chromium


@contextmanager
def renderer(delay_rules=None):
    from playwright.sync_api import sync_playwright
    from production.p8 import _LocalRepoServer

    with _LocalRepoServer(REPO_ROOT, delay_rules=delay_rules) as server, sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, executable_path=find_chromium(),
                                     args=['--disable-gpu'])
        try:
            yield browser, server
        finally:
            browser.close()


def _start_worker(manifest, codec, delay_rules):
    global _manifest, _codec, _delay, _resources, _renderer
    _manifest, _codec, _delay = manifest, codec, delay_rules
    _resources = ExitStack()
    _renderer = None
    Finalize(None, _resources.close, exitpriority=10)


def _run(item):
    global _renderer
    if _renderer is None and item['shot']['producer'] != 'media_asset':
        _renderer = _resources.enter_context(renderer(_delay))
    return produce(item, _manifest, _codec, *(_renderer or (None, None)))


def render_parallel(plan, manifest, codec, jobs, delay_rules):
    missing = [item for item in plan if not item['hit']]
    if not missing:
        return [shot_report(item) for item in plan]
    with ProcessPoolExecutor(max_workers=min(jobs, len(missing)),
                             mp_context=multiprocessing.get_context('spawn'),
                             initializer=_start_worker,
                             initargs=(manifest, codec, delay_rules)) as pool:
        # map preserves plan order. Stop before assembly on any worker exception.
        results = pool.map(_run, missing)
        return [shot_report(item) if item['hit'] else next(results) for item in plan]
