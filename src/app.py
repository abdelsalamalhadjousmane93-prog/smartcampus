import json
import os
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer

from login_service import LoginService

PORT = int(os.environ.get("PORT", "8080"))
VERSION = os.environ.get("APP_VERSION", "v1")
service = LoginService()


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"status": "ok"})
        elif self.path == "/":
            self._send(200, {"app": "SmartCampus", "version": VERSION,
                             "pod": socket.gethostname()})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/login":
            self._send(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            self._send(400, {"error": "invalid json"})
            return
        valid = service.validate(data.get("username"), data.get("password"))
        self._send(200, {"valid": valid})


if __name__ == "__main__":
    print(f"SmartCampus {VERSION} listening on port {PORT}", flush=True)
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()