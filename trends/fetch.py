import urllib.request
from html.parser import HTMLParser
import os

class MLStripper(HTMLParser):
    def __init__(self):
        super().__init__()
        self.reset()
        self.fed = []
    def handle_data(self, d):
        self.fed.append(d)
    def get_data(self):
        return ' '.join(self.fed)

def strip_tags(html):
    s = MLStripper()
    s.feed(html)
    return s.get_data()

urls = [
    ("Printify Streetwear Trends", "https://printify.com/blog/streetwear-fashion-trends/"),
    ("Printify Shirt Designs", "https://printify.com/blog/popular-shirt-designs/"),
    ("Printful Streetwear Design Ideas", "https://www.printful.com/blog/streetwear-design-ideas"),
    ("Printful Best-Selling T-Shirt Designs", "https://www.printful.com/blog/best-selling-t-shirt-designs"),
    ("Vogue SS26 Menswear Trends", "https://www.vogue.com/article/6-menswear-trend-predictions-for-spring-summer-2026"),
]

out_path = os.path.join(os.path.dirname(__file__), "fetched.txt")
with open(out_path, "w", encoding="utf-8") as f:
    for name, url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                html = resp.read().decode("utf-8", errors="ignore")
            text = strip_tags(html)
            f.write(f"=== {name} ({url}) ===\n")
            f.write(text[:2000])
            f.write("\n\n")
        except Exception as e:
            f.write(f"=== {name} FAILED: {e} ===\n\n")

print("Done")
