#!/usr/bin/env python3
"""Minimal drop-ship store backend: HTML + JSON API backed by SQLite."""

from __future__ import annotations

import json
import os
import sqlite3
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import ParseResult, parse_qs, urlparse


class StoreHandler(SimpleHTTPRequestHandler):
    """Serve store/ as static files, and provide JSON APIs for data."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STORE), **kwargs)

    def end_headers(self):  # broad CORS/headers suitable for testing; tighten if needed
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    # ---- routing ----------------------------------------------------------------
    def do_GET(self) -> None:  # noqa: E301
        parsed: ParseResult = urlparse(self.path)
        path: str = parsed.path.rstrip("/") or "/"

        if path == "/":
            self.path = "/index.html"
            return super().do_GET()

        if path == "/api/products":
            self.handle_products(parsed)
            return

        if path == "/api/orders":
            self.handle_orders(parsed)
            return

        if path == "/api/categories":
            self.respond_json([
                {"id": "streetwear", "label": "Streetwear"},
                {"id": "electronics", "label": "Electronics"},
                {"id": "redteam", "label": "Red Team"},
                {"id": "accessories", "label": "Accessories"},
            ])
            return

        # Fallback to static files
        super().do_GET()

    # ---- JSON helpers -----------------------------------------------------------
    def respond_json(self, payload) -> None:
        body = json.dumps(payload, default=str).encode("utf-8")
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    # ---- API handlers ----------------------------------------------------------
    def handle_products(self, parsed: ParseResult) -> None:
        qs = {k: v[0] if v else "" for k, v in parse_qs(parsed.query).items()}
        category = qs.get("category", "")
        search = qs.get("search", "").lower()
        sort = qs.get("sort", "newest")

        with sqlite3.connect(DB) as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, title, price, category, image, description, source_price, created_at FROM products")
            rows = cur.fetchall()

        products = []
        for r in rows:
            product = {
                "id": r[0],
                "title": r[1],
                "price": r[2],
                "category": r[3],
                "image": r[4],
                "description": r[5],
                "source_price": r[6],
                "created_at": r[7],
            }
            if category and product["category"] != category:
                continue
            if search and search not in product["title"].lower() and search not in (product.get("description") or "").lower():
                continue
            products.append(product)

        if sort == "price-asc":
            products = sorted(products, key=lambda x: x["price"])
        elif sort == "price-desc":
            products = sorted(products, key=lambda x: x["price"], reverse=True)
        else:
            products = sorted(products, key=lambda x: x.get("created_at") or "", reverse=True)

        self.respond_json(products)

    def handle_orders(self, parsed: ParseResult) -> None:
        with sqlite3.connect(DB) as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, items, total, status, created_at FROM orders ORDER BY created_at DESC")
            rows = cur.fetchall()

        orders = []
        for r in rows:
            orders.append({
                "id": r[0],
                "items": json.loads(r[1]),
                "total": r[2],
                "status": r[3],
                "created_at": r[4],
            })
        self.respond_json(orders)

    # ---- request body helper ---------------------------------------------------
    def read_json_body(self):
        length = int(self.headers.get("content-length", 0))
        body = self.rfile.read(length).decode("utf-8") if length else "null"
        return json.loads(body)


def init_db() -> None:
    with sqlite3.connect(DB) as conn:
        cur = conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS products (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                price REAL NOT NULL,
                category TEXT,
                image TEXT,
                description TEXT,
                source_price REAL DEFAULT 0,
                created_at TEXT DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS orders (
                id TEXT PRIMARY KEY,
                items TEXT NOT NULL,
                total REAL NOT NULL,
                status TEXT DEFAULT 'unpaid',
                created_at TEXT DEFAULT (datetime('now'))
            )
            """
        )
        # Seed a minimal product set
        cur.execute("SELECT count(*) FROM products")
        count = cur.fetchone()[0]
        if count == 0:
            products = [
                ("default-1", "Flipper Zero — Pentest Multi-Tool", 149.00, "electronics", "Flipper Zero pentest handheld.", 89.00, "/images/approved/dope.jpg"),
                ("default-2", "RFID NFC Research Bundle", 64.50, "electronics", "13.56MHz NFC audit and research tools.", 29.99, "/images/approved/dope2.jpg"),
                ("default-3", "Lockpicking Practice Set", 54.00, "redteam", "Practice lock picks and transparent training locks.", 24.50, "/images/approved/dope3.jpg"),
                ("default-4", "Covert RF Detector", 119.00, "redteam", "Compact RF surveillance detector for sweeps.", 54.25, "/images/approved/dope4.jpg"),
                ("default-5", "USB Rubber Ducky Training Pack", 48.00, "electronics", "HID injection training for red-team labs.", 21.50, "/images/approved/dope5.jpg"),
                ("default-6", "Sith Shit Tarot Tee", 44.99, "streetwear", "Streetwear placeholder using approved assets.", 18.50, "/images/approved/dope6.jpg"),
            ]
            cur.executemany(
                "INSERT OR IGNORE INTO products (id, title, price, category, description, source_price, image) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                products,
            )


BASE = Path(__file__).resolve().parent.parent
STORE = BASE / "store"
DB = BASE / "store" / "data" / "store.sqlite3"
STORE.mkdir(parents=True, exist_ok=True)
(DB.parent).mkdir(parents=True, exist_ok=True)


def build_server() -> HTTPServer:
    init_db()
    return HTTPServer(("127.0.0.1", 8768), StoreHandler)


if __name__ == "__main__":
    print("Store ready at http://127.0.0.1:8768")
    serve_forever = build_server().serve_forever()
