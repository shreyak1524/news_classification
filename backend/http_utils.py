"""Shared JSON request handling for the Vercel functions and the local dev server."""

import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.service import ROUTES, ApiError  # noqa: E402
from src.data_preprocessing import DataError  # noqa: E402
from src.predict import ModelNotFoundError  # noqa: E402


def dispatch(route, method, raw_body=b""):
    """Run one API route. Returns (status, payload, cacheable)."""
    allowed, func, cacheable = ROUTES[route]
    if method != allowed:
        return 405, {"error": f"Use {allowed} for this endpoint.", "code": "method_not_allowed"}, False
    try:
        body = None
        if method == "POST":
            try:
                body = json.loads(raw_body.decode("utf-8") or "{}")
            except (ValueError, UnicodeDecodeError):
                raise ApiError(400, "Request body must be valid JSON.", "bad_json")
        return 200, func(body), cacheable
    except ApiError as e:
        return e.status, {"error": e.message, "code": e.code}, False
    except ModelNotFoundError as e:
        return 503, {"error": str(e), "code": "model_unavailable"}, False
    except DataError as e:
        return 500, {"error": str(e), "code": "data_unavailable"}, False
    except Exception:  # never leak internals to the browser
        return 500, {"error": "Unexpected server error. Please try again.", "code": "server_error"}, False


class JsonHandler(BaseHTTPRequestHandler):
    route = ""

    def _run(self, method):
        length = min(int(self.headers.get("Content-Length") or 0), 100_000)
        raw = self.rfile.read(length) if length else b""
        status, payload, cacheable = dispatch(self.route, method, raw)
        out = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "public, s-maxage=600" if cacheable and status == 200 else "no-store")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def do_GET(self):
        self._run("GET")

    def do_POST(self):
        self._run("POST")

    def log_message(self, *args):
        pass
