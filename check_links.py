import re, json
from pathlib import Path
from urllib.parse import urljoin, urlparse, urlunparse
from collections import Counter

root = Path(__file__).parent
site = root / "site"
m = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
got = {x["url"] for x in m}

# check <base> tags
bases = []
for p in site.rglob("*.html"):
    h = p.read_text(encoding="utf-8", errors="replace")
    mm = re.search(r"<base[^>]*>", h, re.I)
    if mm:
        bases.append((str(p.relative_to(site)), mm.group(0)))

found = Counter()
for p in site.rglob("*.html"):
    h = p.read_text(encoding="utf-8", errors="replace")
    rel = str(p.relative_to(site)).replace("\\", "/")
    page_url = "https://ldcition.com/" + (rel[:-5] if rel.endswith(".html") else rel)
    for mm in re.finditer(r'''(?:href|src|action)\s*=\s*["']([^"'<>]+)["']''', h, re.I):
        u = mm.group(1).strip()
        if not u or u.startswith(("javascript:", "mailto:", "tel:", "#", "data:")):
            continue
        full = urljoin(page_url, u)
        pr = urlparse(full)
        if pr.netloc.endswith("ldcition.com") and not pr.path.startswith("/static/") and not pr.path.startswith("/uploads/"):
            key = urlunparse(("https", "ldcition.com", pr.path, "", "", ""))
            if key.endswith("/") and key != "https://ldcition.com/":
                key = key.rstrip("/")
            found[key] += 1

print("base tags:", bases[:5])
print("links not in manifest:")
miss = [(k, v) for k, v in found.most_common() if k not in got and k != "https://ldcition.com/auth/sign"]
for k, v in miss[:80]:
    print("  ", v, k)
print("count:", len(miss))
