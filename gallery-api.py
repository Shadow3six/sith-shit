#!/usr/bin/env python3
"""Tiny local API for gallery.html."""
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
QUEUE = ROOT / "review-queue.md"
STATUS_FILE = ROOT / ".gallery-status.json"

def load_status():
    if STATUS_FILE.exists():
        return json.loads(STATUS_FILE.read_text(encoding="utf-8"))
    return {}

def save_status(data):
    STATUS_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/status":
            data = load_status()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/api/status":
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length))
            status = load_status()
            status[payload.get("filePath", "")] = payload.get("status", "pending")
            save_status(status)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": True}).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8766), Handler)
    print("Gallery API on http://127.0.0.1:8766")
    server.serve_forever()
