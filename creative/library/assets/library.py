"""Search from the terminal or browse a read-only loopback gallery."""
import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = (HERE/'assets.jsonl').read_bytes()
ROWS = [json.loads(line) for line in DATA.splitlines()]
PREVIEWS = {r['previewBlob']:r['preview'] for r in ROWS if r['preview']}
ORDER = ['READY','ADAPT','MISSING']


def preview(oid):
    path = (ROOT/PREVIEWS[oid]).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError('outside repo')
    data = path.read_bytes()
    if hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()!=oid:
        raise ValueError('source changed')
    return data, mimetypes.guess_type(path.name)[0] or 'application/octet-stream'


class Gallery(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=='/':
            data, mime = (HERE/'gallery.html').read_bytes(), 'text/html; charset=utf-8'
        elif self.path=='/data':
            data, mime = DATA, 'application/x-ndjson'
        elif self.path.startswith('/image/') and self.path[7:] in PREVIEWS:
            try:
                data, mime = preview(self.path[7:])
            except (OSError,ValueError):
                self.send_error(404)
                return
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('X-Content-Type-Options','nosniff')
        if self.path.startswith('/image/'):
            self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; sandbox")
            self.send_header('Cache-Control','private, max-age=3600')
        self.end_headers()
        self.wfile.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('words',nargs='*')
    parser.add_argument('--id')
    parser.add_argument('--kind')
    parser.add_argument('--status',choices=ORDER)
    parser.add_argument('--limit',type=int,default=12)
    parser.add_argument('--serve',type=int,metavar='PORT')
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    if args.serve:
        with ThreadingHTTPServer(('127.0.0.1',args.serve),Gallery) as server:
            print(f'http://127.0.0.1:{args.serve}/',flush=True)
            server.serve_forever()
        return
    if args.check:
        summary = json.loads((HERE/'summary.json').read_text())
        assert len(ROWS)==len({r['id'] for r in ROWS})==summary['records']
        assert len(PREVIEWS)==summary['uniqueBlobs']
        groups = json.loads((HERE/'duplicates.json').read_text())
        assert len(groups)==summary['duplicateGroups']
        assert sum(len(v)-1 for v in groups.values())+len(PREVIEWS)==summary['files']
        for oid in PREVIEWS:
            preview(oid)
        for r in ROWS:
            assert r['status'] in ORDER
            assert (r['path'] is None)==(r['status']=='MISSING')
            if r['status']!='MISSING':
                assert r['preview'] or r.get('swatch'),r['id']
            if r.get('duplicateGroup'):
                assert r['path'] in groups[r['duplicateGroup']]
            if r['id'].startswith('actor:'):
                k,h = r['use']['pair'].split('/')
                assert h in next(o for o in ROWS if o['id']=='outfit:'+k)['heads']
            if r.get('crop'):
                x,y,w,h = r['crop']
                assert x>=0 and y>=0 and w>0 and h>0
        print(len(ROWS),'IDs,',len(PREVIEWS),'original previews verified')
        return
    if args.id:
        item = next((r for r in ROWS if r['id']==args.id),None)
        if not item:
            parser.error('unknown ID')
        if item.get('duplicateGroup'):
            item['sameBytes'] = json.loads((HERE/'duplicates.json').read_text())[item['duplicateGroup']]
        print(json.dumps(item,ensure_ascii=False,indent=2))
        return
    results = [r for r in ROWS if (not args.kind or r['id'].startswith(args.kind+':'))
               and (not args.status or args.status==r['status'])
               and all(w.casefold() in json.dumps(r,ensure_ascii=False).casefold() for w in args.words)]
    results.sort(key=lambda r:(ORDER.index(r['status']),r['id'].startswith('file:'),r['id']))
    print(len(results),'matches')
    for r in results[:args.limit]:
        print(r['status'],r['id'],r['name'],r['rights'])


if __name__=='__main__':
    main()
