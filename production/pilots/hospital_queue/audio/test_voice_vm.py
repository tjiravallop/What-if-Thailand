"""Offline mock of the VM handoff, including cache reuse without payment."""
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
import voice_vm as vm
from test_tts import MockGeminiState

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    transport = MockGeminiState()
    run = vm.p.tts.run_tts

    def offline(*args, **kw):
        kw.setdefault('cache_dir',root/'cache')
        kw.update(transport=transport.transport,rpm=6000)
        return run(*args,**kw)

    for name in ('first','resume'):
        out = root/name
        with patch.object(vm.p.tts,'run_tts',offline), patch.dict(vm.os.environ,GEMINI_API_KEY='mock'), \
             patch.object(sys,'argv',['voice_vm.py',str(out),'--execute']):
            assert vm.main()==0
        assert len(transport.requests)==7
        with ZipFile(out/'Hospital-Charon.zip') as z:
            assert z.testzip() is None
            assert set(z.namelist())=={'pilot.srt','durations.json',*(f'H{i:02}.wav' for i in range(1,8))}
print('PASS mock + resume')
