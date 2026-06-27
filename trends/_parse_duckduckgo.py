import re
from pathlib import Path

base = Path(r'C:\Users\Austi\set4lyfe-mock\trends')
files = [base/'duck1.html', base/'duck2.html', base/'duck3.html']

results = []
for f in files:
    html = f.read_text(errors='ignore')
    # Try multiple patterns to find result links
    pattern1 = re.findall(r'<a[^>]+class="[^"]*result__a[^"]*"[^>]+href="([^"]+)"[^>]*>(.*?)</a>', html, re.S)
    pattern2 = re.findall(r'<a[^>]+href="(//duckduckgo.com/l/\?uddg=[^"]+)"[^>]*>(.*?)</a>', html, re.S)
    pattern3 = re.findall(r'<a[^>]+href="(/l/\?uddg=[^"]+)"[^>]*>(.*?)</a>', html, re.S)
    best = pattern1 or pattern2 or pattern3
    for href, title in best[:10]:
        title_clean = re.sub(r'<[^>]+>', '', title).strip()
        if href.startswith('//'):
            href = 'https:' + href
        elif href.startswith('/'):
            href = 'https://duckduckgo.com' + href
        # extract url parameter from uddg
        m = re.search(r'uddg=([^&"]+)', href)
        if m:
            from urllib.parse import unquote
            href = unquote(m.group(1))
        results.append((href, title_clean))

out = base/'extracted_urls.txt'
out.write_text('\n'.join(f'{u}\t{t}' for u,t in results))
print(f'extracted {len(results)}')
for u,t in results[:20]:
    print(f'{u}\n  {t}\n')
