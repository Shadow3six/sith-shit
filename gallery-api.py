#!/usr/bin/env python3
"""Tiny local API + gallery server. Serves gallery.html and the clothing image folder."""
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import json
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parent
STATUS_FILE = ROOT / ".gallery-status.json"
GALLERY_FILE = ROOT / "gallery.html"
IMAGES_DIR = Path(r"C:\Users\Austi\OneDrive\Desktop\clothing")

EXTENSIONS = {".png", ".jpg", ".jpeg", ".JPG", ".PNG", ".JPEG"}

def load_status():
    if STATUS_FILE.exists():
        return json.loads(STATUS_FILE.read_text(encoding="utf-8"))
    return {}

def save_status(data):
    STATUS_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")

def image_entries():
    if not IMAGES_DIR.exists():
        return []
    return sorted(
        p.name
        for p in IMAGES_DIR.iterdir()
        if p.is_file() and p.suffix in EXTENSIONS
    )

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/status":
            data = load_status()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode("utf-8"))
            return

        if parsed.path in ("/", "/gallery.html", "/index.html"):
            if GALLERY_FILE.exists():
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(GALLERY_FILE.read_bytes())
                return

        if parsed.path == "/api/images":
            names = image_entries()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(names).encode("utf-8"))
            return

        if parsed.path == "/img":
            qs = parse_qs(parsed.query)
            name = (qs.get("file") or [""])[0] or ""
            target = IMAGES_DIR / name
            if name and target.exists() and target.is_file():
                ctype = {
                    ".png": "image/png",
                    ".jpg": "image/jpeg",
                    ".jpeg": "image/jpeg",
                    ".JPG": "image/jpeg",
                    ".PNG": "image/png",
                }.get(target.suffix, "application/octet-stream")
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.end_headers()
                self.wfile.write(target.read_bytes())
                return
            self.send_response(404)
            self.end_headers()
            return

        if parsed.path.startswith("/assets/"):
            # Avoid leaking missing local asset paths; keep behaviour flat.
            self.send_response(404)
            self.end_headers()
            return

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
            return
        self.send_response(404)
        self.end_headers()

if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8766), Handler)
    print("Gallery + API on http://127.0.0.1:8766")
    server.serve_forever()
