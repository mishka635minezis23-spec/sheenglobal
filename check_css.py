import re
from pathlib import Path
from urllib.parse import urljoin, urlparse

root = Path(__file__).parent / "site"
css = list(root.rglob("*.css"))
refs = 0
seen = set()
missing = set()
for c in css:
    t = c.read_bytes().decode("utf-8", "replace")
    rel = "/" + str(c.relative_to(root)).replace("\\", "/")
    for m in re.finditer(r"url\(\s*['\"]?([^)'\"]+)['\"]?\s*\)", t, re.I):
        u = m.group(1).strip()
        if u.startswith(("data:", "http:", "https:", "//", "#")):
            continue
        refs += 1
        p = urlparse(urljoin(rel, u)).path
        f = root / p.lstrip("/")
        seen.add(p)
        if not f.exists():
            missing.add(p)
print("CSS files:", len(css), "| url() refs:", refs, "| distinct local targets:", len(seen), "| missing:", len(missing))
for m in sorted(missing):
    print("  MISSING", m)
