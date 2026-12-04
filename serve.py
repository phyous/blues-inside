#!/usr/bin/env python3
"""Static server with HTTP Range support (audio seeking / iOS Safari). Serves site/ and wraps the artifact
fragment index.html into a full document with <base href="/blues/"> so it works under tailscale serve --set-path /blues."""
import os, re, sys
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

BASE = '/blues/'
HEAD = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        f'<base href="{BASE}"><style>:root{{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}}</style>')

class RangeHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        p = self.path.split('?')[0]
        if p in ('', '/', '/index.html'):
            body = (HEAD + open('index.html', encoding='utf-8').read()).encode()
            self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-cache'); self.end_headers()
            self.wfile.write(body); return
        super().do_GET()

    def send_head(self):
        path = self.translate_path(self.path)
        m = re.match(r'bytes=(\d*)-(\d*)$', self.headers.get('Range', ''))
        if not m or not os.path.isfile(path):
            return super().send_head()
        size = os.path.getsize(path)
        if m.group(1):
            start = int(m.group(1)); end = int(m.group(2)) if m.group(2) else size - 1
        else:
            start = max(0, size - int(m.group(2))); end = size - 1
        end = min(end, size - 1)
        if start > end:
            self.send_response(416); self.send_header('Content-Range', f'bytes */{size}'); self.end_headers(); return None
        f = open(path, 'rb'); f.seek(start); self._remaining = end - start + 1
        self.send_response(206)
        self.send_header('Content-Type', self.guess_type(path))
        self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        self.send_header('Content-Length', str(self._remaining))
        self.send_header('Accept-Ranges', 'bytes')
        self.end_headers()
        return f

    def copyfile(self, src, dst):
        n = getattr(self, '_remaining', None)
        if n is None: return super().copyfile(src, dst)
        while n > 0:
            chunk = src.read(min(65536, n))
            if not chunk: break
            dst.write(chunk); n -= len(chunk)

    def end_headers(self):
        if not self.headers.get('Range'): self.send_header('Accept-Ranges', 'bytes')
        super().end_headers()

    def log_message(self, *a): pass

if __name__ == '__main__':
    port, root = int(sys.argv[1]), sys.argv[2]
    os.chdir(root)
    ThreadingHTTPServer(('127.0.0.1', port), RangeHandler).serve_forever()
