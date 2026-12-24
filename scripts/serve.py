#!/usr/bin/env python3
"""Build and preview the website without installing any dependencies."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from build import build


class SiteHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        # The local preview should reflect CSS, content, and JS edits on reload.
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def send_error(self, code, message=None, explain=None):
        if code == 404:
            content = (Path(self.directory) / '404.html').read_bytes()
            self.send_response(404)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        else:
            super().send_error(code, message, explain)


class PreviewServer(ThreadingHTTPServer):
    request_queue_size = 64


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=4173)
    args = parser.parse_args()
    build()
    directory = Path(__file__).resolve().parents[1] / 'dist'
    server = PreviewServer(('127.0.0.1', args.port), partial(SiteHandler, directory=str(directory)))
    print(f'Preview: http://127.0.0.1:{args.port}/', flush=True)
    print('Press Ctrl+C to stop. After editing content, run python3 scripts/build.py and reload.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nPreview stopped.')
    finally:
        server.server_close()
