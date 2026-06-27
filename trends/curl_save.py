import urllib.request, sys
url = sys.argv[1]
out = sys.argv[2]
req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=30) as resp, open(out, "wb") as f:
    f.write(resp.read())
print("saved", out)
