import re
from pathlib import Path

base = Path(r'C:\Users\Austi\set4lyfe-mock\trends')
duck_files = [base/'duck1.html', base/'duck2.html', base/'duck3.html']

url_lines = []
for f in duck_files:
    text = f.read_text(errors='ignore')
    lines = re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', text, re.S)
    for href, title in lines:
        clean = re.sub(r'<[^>]+>', '', title).strip()
        if clean and href:
            url_lines.append((href, clean))

out = base/'extracted_urls.txt'
out.write_text('\n'.join(f'{u}\t{t}' for u,t in url_lines[:60]))
print('wrote', len(url_lines), 'lines')
