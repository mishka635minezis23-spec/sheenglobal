import re
from pathlib import Path
from collections import Counter

root = Path(__file__).parent / "site"
hits = Counter()
by_file = {}
for p in root.rglob("*.html"):
    t = p.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r'(/index/[A-Za-z0-9_/\-]+(?:\.html)?|/api/[A-Za-z0-9_/\-]+|https?://(?:api|chat)\.ldcition\.cc[^"\' )<>]*)', t):
        hits[m.group(1)] += 1
        by_file.setdefault(str(p.relative_to(root)), set()).add(m.group(1))
for p in root.rglob("*.js"):
    t = p.read_bytes().decode("utf-8", "replace")
    for m in re.finditer(r'(/index/[A-Za-z0-9_/\-]+(?:\.html)?|/api/[A-Za-z0-9_/\-]+)', t):
        hits[m.group(1)] += 1
        by_file.setdefault(str(p.relative_to(root)), set()).add(m.group(1))
print("== endpoints /index, /api, api.* ==")
for k, v in sorted(hits.items()):
    print(f"  {v:2d}  {k}")
print("\n== par fichier (extraits) ==")
for f, s in sorted(by_file.items()):
    if any(x.startswith("/index/") or "api." in x or "chat." in x for x in s):
        print(f"  {f}: {sorted(s)[:12]}")
