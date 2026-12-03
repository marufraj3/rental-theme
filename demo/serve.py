#!/usr/bin/env python3
"""Demo server with no-cache headers.

python3 -m http.server lets browsers heuristically cache the preview, which
can show stale builds after a rebuild. This variant sends Cache-Control:
no-store so the preview pane always renders the latest demo/index.html.

Usage:  python3 demo/serve.py   (serves demo/ on 0.0.0.0:4173)
"""
import functools
import http.server
import pathlib


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, max-age=0")
        self.send_header("Pragma", "no-cache")
        super().end_headers()

    def log_message(self, fmt, *args):  # keep the log quiet
        pass


if __name__ == "__main__":
    directory = str(pathlib.Path(__file__).resolve().parent)
    handler = functools.partial(NoCacheHandler, directory=directory)
    httpd = http.server.ThreadingHTTPServer(("0.0.0.0", 4173), handler)
    print(f"serving {directory} on 0.0.0.0:4173 (no-cache)")
    httpd.serve_forever()