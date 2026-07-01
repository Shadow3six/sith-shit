"""Seed store products from the arbitrage export."""

import json
import os
import shutil
import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ARBITRAGE_PATH = BASE / 'set4lyfe-mock' / 'arbitrage' / 'sources.json'


def main():
    if not ARBITRAGE_PATH.exists():
        raise SystemExit(f'arbitrage source file not found: {ARBITRAGE_PATH}')

    payload = json.loads(ARBITRAGE_PATH.read_text())
    items = payload.get('products') if isinstance(payload, dict) else payload
    if not isinstance(items, list):
        raise SystemExit('unexpected arbitrage format')

    images_src = BASE / 'set4lyfe-mock' / 'arbitrage' / 'images'
    images_dst = BASE / 'store' / 'images'
    images_dst.mkdir(parents=True, exist_ok=True)

    db = sqlite3.connect(BASE / 'store' / 'data' / 'store.sqlite3')
    cur = db.cursor()
    added = 0

    for item in items:
        source = item.get('source') or item.get('name') or item.get('title') or 'product'
        filename = ''.join(ch if ch.isalnum() or ch in '._-' else '_' for ch in source)
        image_name = f'{filename}.png'
        src_image = images_src / image_name
        dst_image = images_dst / image_name
        rel_image = f'/images/{image_name}'

        if src_image.exists():
            shutil.copy2(src_image, dst_image)
        else:
            rel_image = ''

        cur.execute(
            'INSERT OR IGNORE INTO products (id, title, price, category, image, description, source_price) VALUES (?,?,?,?,?,?,?)',
            (
                item.get('id') or source,
                item.get('title') or source,
                float(item.get('price') or 0),
                item.get('category') or 'streetwear',
                rel_image,
                item.get('description') or '',
                float(item.get('source_price') or 0),
            ),
        )
        added += 1

    db.commit()
    db.close()
    print(f'seeded {added} products')


if __name__ == '__main__':
    main()
