import re
from pathlib import Path
from collections import Counter

root = Path(__file__).parent
site = root / "site"
absrefs = Counter()
ext = Counter()
for p in site.rglob("*"):
    if p.is_file() and p.suffix.lower() in (".html", ".css", ".js"):
        t = p.read_bytes().decode("utf-8", "replace")
        for m in re.finditer(r"https?://(?:www\.)?ldcition\.com[^\"'() <>]*", t):
            absrefs[m.group(0)[:100]] += 1
        if p.suffix.lower() == ".html":
            for m in re.finditer(r"https?://([^/\"' <>]+)", t):
                ext[m.group(1)] += 1
print(sum(absrefs.values()), "absolute internal refs")
for k, v in absrefs.most_common(15):
    print("  ", v, k)
print("external hosts:", ext.most_common(12))
