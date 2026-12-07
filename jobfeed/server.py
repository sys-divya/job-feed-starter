"""HTTP endpoint (stdlib only): GET /jobs?city=Pune&q=analyst[&fresher=false]

Run:  python -m jobfeed.server   (PORT env var, default 8000)
"""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

from .feed import load, search

DATA_PATH = os.environ.get("JOBS_PATH", "data/jobs.json")
BOOLS = {"true": True, "1": True, "yes": True, "false": False, "0": False, "no": False}

def handle(path, jobs=None):
    """Pure request logic: returns (status, payload). Easy to test without a socket."""
    parts = urlsplit(path)
    if parts.path.rstrip("/") != "/jobs":
        return 404, {"error": "not found"}
    qs = parse_qs(parts.query)
    unknown = sorted(set(qs) - {"city", "q", "fresher"})
    if unknown:
        return 400, {"error": "unknown parameter(s): " + ", ".join(unknown)}
    fresher = BOOLS.get(qs.get("fresher", ["true"])[0].strip().lower())
    if fresher is None:
        return 400, {"error": "fresher must be true or false"}
    try:
        data = jobs if jobs is not None else load(DATA_PATH)
    except (OSError, ValueError):
        return 500, {"error": "job data could not be loaded"}
    results = search(data, city=qs.get("city", [None])[0],
                     role_contains=qs.get("q", [None])[0], fresher_only=fresher)
    return 200, {"count": len(results), "jobs": results}

class Handler(BaseHTTPRequestHandler):
    def _send(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._send(*handle(self.path))

    def _not_allowed(self):
        self._send(405, {"error": "method not allowed"})
    do_POST = do_PUT = do_DELETE = do_PATCH = _not_allowed

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Serving on http://localhost:{port}/jobs")
    ThreadingHTTPServer(("", port), Handler).serve_forever()
