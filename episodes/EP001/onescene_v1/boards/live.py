"""Internal EP001 scrubber. Serve only the viewer, shot index and rendered frames."""
from pathlib import Path
import base64
import json
import subprocess
import tempfile
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
import queue
import re
import threading
import traceback

HERE = Path(__file__).resolve().parent



def decode(folder, shot, start, count, source):
    """Use the actual edited frames for locked shots, whip, reverse and hold."""
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(start/24), '-i', source,
                    '-frames:v', str(count), '-q:v', '2', '-threads', '2', '-start_number',
                    '0', folder/f'{shot}-%d.jpg'], check=True)
    paths = [folder/f'{shot}-{i}.jpg' for i in range(count)]
    if not all(p.is_file() for p in paths):
        raise ValueError(f'Short edit S{shot:02}')
    return paths


def renderer(page, dest, script, rows, locked, refs, folder):
    from motion import phone_feed
    from stills import src
    edits = {}
    for n, row in enumerate(rows, 1):
        start, count = row['f0'], row['frames']
        if n in locked:
            paths = decode(folder, n, start, count, src/'orig.mp4')
        elif n in (1, 2, 47):
            offset = 24 if n == 1 else 0
            start += offset
            paths = decode(folder, n, offset, count-offset, dest/f'S{n:02}.mp4')
        else:
            continue
        edits.update(enumerate(paths, start))
    for n in (22, 27):
        if not phone_feed(page, n, dest, review=True):
            raise ValueError(f'Missing phone source S{n:02}')
    # Retain the production closure, but invalidate its plate across the S12 cut.
    # S08 keeps a Three scene alive for the moving train until leaving the shot.
    page.evaluate("""script => {
      window.castSeen = {};
      window.liveFrame = Function(script + `
        // Inspect the projected pose at paint time, after grip/IK overrides.
        const paint=drawRigPart, seen=new Set()
        drawRigPart=(ctx,outfit,p,layer)=>{
          if(ctx===g && !seen.has(outfit.pair)){
            seen.add(outfit.pair)
            const id=outfit.pair==='05/Z05'?'Z':outfit.pair.split('/')[0]
            inspectPose(p,id,outfit)
          }
          return paint(ctx,outfit,p,layer)
        }
        return (i, f, r) => {
          issues.clear();seen.clear();poses=[];joints=0
          if (loaded === 8 && i !== 8) {
            sc.traverse(o => {
              o.geometry?.dispose();
              for (const m of [o.material].flat()) m?.dispose();
            });
            dispose.forEach(m => m.dispose());
            dispose = [];
          }
          if (i === 12 && loaded === 12 && (cue.frame < 624) !== (f < 624)) loaded = 0;
          const image=movieFrame(i,f,r)
          inspectFrame()
          return [image,{frame:f,joints,issues:Array.from(issues.values())}]
        }`)();
    }""", script)
    indices = [n for n, r in enumerate(rows, 1) for _ in range(r['frames'])]
    if len(indices) != 3240 or any(not rows[n-1]['f0'] <= f <= rows[n-1]['f1']
                                   for f, n in enumerate(indices)):
        raise ValueError('Invalid EP001 timeline')

    @lru_cache(maxsize=240)
    def frame(f):
        if f in edits:
            return edits[f].read_bytes(), dict(frame=f, joints=0, issues=[], source='clip')
        n = indices[f]
        data, report = page.evaluate('args => liveFrame(...args)', [n, f, refs[n-1]])
        return base64.b64decode(data, validate=True), report

    return frame


def serve(page, dest, script, rows, locked, refs):
    # All Playwright calls stay on the owner thread. Requests carry frame IDs only.
    jobs = queue.Queue(maxsize=8)
    timeline = json.dumps([dict(id=r['id'], start=r['f0'], end=r['f1'],
                                title=r['visual'], locked=n in locked)
                           for n, r in enumerate(rows, 1)], ensure_ascii=False).encode()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            report = None
            path = self.path.partition('?')[0]
            if path == '/':
                mime, data = 'text/html; charset=utf-8', (HERE/'live.html').read_bytes()
            elif path == '/shots':
                mime, data = 'application/json', timeline
            elif (m := re.fullmatch(r'/frame/([0-9]{1,4})', path)) and int(m[1]) < 3240:
                reply = queue.Queue(1)
                try:
                    jobs.put_nowait((int(m[1]), reply))
                    mime, data = 'image/jpeg', reply.get(timeout=30)
                except (queue.Full, queue.Empty):
                    return self.send_error(503)
                if data is None:
                    return self.send_error(500)
                data, report = data
            else:
                return self.send_error(404)
            self.send_response(200)
            if report is not None:
                self.send_header('X-Rig-Check', json.dumps(report))
            self.send_header('Content-Type', mime)
            self.send_header('Cache-Control', 'private, no-store')
            self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass

    address = ('0.0.0.0', 3000) if os.getenv('WIT_CLOUD_PREVIEW') == '1' else ('127.0.0.1', 0)
    with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(address, Handler) as server:
        frame = renderer(page, dest, script, rows, locked, refs, Path(tmp))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        print(f'EP001 live http://127.0.0.1:{server.server_port}/', flush=True)
        try:
            while True:
                f, reply = jobs.get()
                try:
                    reply.put(frame(f))
                except Exception:
                    traceback.print_exc()
                    reply.put(None)
        finally:
            server.shutdown()
