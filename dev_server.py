"""
dev_server.py
-------------
Local-only API server for development (the same code the Vercel functions run).
Start it with:  python dev_server.py     (listens on http://127.0.0.1:8000)
The Vite dev server proxies /api/* to it. Not used in production.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from backend.http_utils import dispatch
from backend.service import ROUTES


class DevHandler(BaseHTTPRequestHandler):
    def _run(self, method):
        route = urlparse(self.path).path.strip("/").removeprefix("api/")
        if route not in ROUTES:
            status, payload = 404, {"error": "Unknown API route.", "code": "not_found"}
        else:
            length = int(self.headers.get("Content-Length") or 0)
            status, payload, _ = dispatch(route, method, self.rfile.read(length) if length else b"")
        out = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    do_GET = lambda self: self._run("GET")
    do_POST = lambda self: self._run("POST")

    def log_message(self, fmt, *args):
        print(f"{self.command} {self.path} -> {args[1] if len(args) > 1 else ''}")


if __name__ == "__main__":
    print("API dev server running at http://127.0.0.1:8000  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", 8000), DevHandler).serve_forever()
