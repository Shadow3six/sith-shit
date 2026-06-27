import sys, re, json
html = sys.stdin.read()
# find search_results:[...]
m = re.search(r'search_results:(\[.*?\])', html, re.DOTALL)
if m:
    try:
        arr = json.loads(m.group(1))
        for item in arr:
            print(f"{item.get('title','')}\n{item.get('url','')}\n{item.get('description','')}\n---")
    except Exception as e:
        print(f"JSON parse error: {e}")
        print(m.group(1)[:500])
else:
    print("NO MATCH")
