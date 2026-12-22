# -*- coding: utf-8 -*-
"""Extrait la carte logique de l'archive: pages, liens, formulaires, endpoints JS."""
import re, json, sys
from pathlib import Path
from urllib.parse import urljoin, urlparse
from collections import defaultdict, Counter

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
root = Path(__file__).parent
site = root / "site"
BASE = "https://ldcition.com/"

def html_to_url(p):
    rel = str(p.relative_to(site)).replace("\\", "/")
    if rel == "index.html":
        return ""
    if rel.endswith(".html"):
        rel = rel[:-5]
    return rel

pages = sorted(site.rglob("*.html"))
graph = {}
forms_all = {}
ajax_all = {}
titles = {}

for p in pages:
    key = "/" + html_to_url(p)
    h = p.read_text(encoding="utf-8", errors="replace")
    tm = re.search(r"<title>(.*?)</title>", h, re.S | re.I)
    titles[key] = (tm.group(1).strip() if tm else "")
    base = BASE + html_to_url(p)

    links = set()
    for m in re.finditer(r'''href\s*=\s*["']([^"'<>]+)["']''', h, re.I):
        u = m.group(1).strip()
        if not u or u.startswith(("javascript:", "mailto:", "tel:", "#", "data:")):
            continue
        fu = urljoin(base, u)
        pr = urlparse(fu)
        if pr.netloc.endswith("ldcition.com") and not pr.path.startswith(("/static/", "/uploads/")):
            k = pr.path or "/"
            if k.endswith("/"):
                k = k.rstrip("/") or "/"
            links.add(k)
    graph[key] = sorted(links)

    forms = []
    for fm in re.finditer(r"<form\b([^>]*)>(.*?)</form>", h, re.I | re.S):
        attrs, inner = fm.group(1), fm.group(2)
        act = re.search(r'action\s*=\s*["\']([^"\']*)["\']', attrs)
        meth = re.search(r'method\s*=\s*["\']([^"\']*)["\']', attrs)
        fid = re.search(r'id\s*=\s*["\']([^"\']*)["\']', attrs)
        names = re.findall(r'<(?:input|select|textarea)\b[^>]*\bname\s*=\s*["\']([^"\']+)["\']', inner, re.I)
        forms.append({"id": fid.group(1) if fid else "", "action": act.group(1) if act else "(même URL)", "method": (meth.group(1) if meth else "GET").upper(), "fields": names})
    forms_all[key] = forms

    ajs = []
    for m in re.finditer(r'''(?:\$\.(?:post|get|ajax)\s*\(|fetch\s*\(|\.open\s*\(|url\s*[:=]\s*)["']([^"']+)["']''', h):
        u = m.group(1)
        if u.startswith(("data:", "javascript:")):
            continue
        ajs.append(u)
    # onclick handlers / TokenSubmit
    ajax_all[key] = sorted(set(ajs))

print("=" * 70)
for k in sorted(forms_all):
    if forms_all[k] or ajax_all[k]:
        print(f"\n## {k}  [{titles.get(k,'')}]")
        for f in forms_all[k]:
            print(f"  FORM#{f['id']} {f['method']} {f['action']} fields={f['fields']}")
        if ajax_all[k]:
            print("  JS endpoints:", ajax_all[k])

print("\n" + "=" * 70)
print("NAVIGATION GRAPH")
for k in sorted(graph):
    print(f"{k} -> {', '.join(graph[k])}")
