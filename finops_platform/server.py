"""Loopback-only local preview. Never contacts AWS."""
import json
import mimetypes
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, unquote
from .demo import ROOT, run


def serve(port=8790):
    payload = run(ROOT / ".local/demo")
    dist = ROOT / "dashboard/frontend/dist"
    if not (dist / "index.html").exists():
        raise ValueError("Build dashboard first: npm ci && npm run build in dashboard/frontend")
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def send(self, status, data, content_type="application/json"):
            data = json.dumps(data).encode() if content_type == "application/json" else data
            self.send_response(status)
            for key, value in {"Content-Type": content_type, "Content-Length": str(len(data)), "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'"}.items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.headers.get("Host") not in hosts or self.headers.get("Origin") not in {None, *[f"http://{host}" for host in hosts]}:
                return self.send(403, {"error": "origin_denied"})
            path = urlparse(self.path).path
            if path == "/api/demo":
                return self.send(200, payload)
            path = (dist / ("index.html" if path == "/" else unquote(path).lstrip("/"))).resolve()
            if not path.is_relative_to(dist.resolve()) or not path.is_file():
                return self.send(404, {"error": "not_found"})
            return self.send(200, path.read_bytes(), mimetypes.guess_type(path)[0] or "application/octet-stream")

    print(f"Independent FinOps preview: http://127.0.0.1:{port} — synthetic data", flush=True)
    server = HTTPServer(("127.0.0.1", port), Handler)
    try:
        server.serve_forever()
    finally:
        server.server_close()
