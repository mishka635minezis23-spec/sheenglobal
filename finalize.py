#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Finalisation de l'archive: pages login/signup hors session + nettoyage des refs externes."""
import re, sys, time
from pathlib import Path
from urllib.parse import urljoin, urlparse, urlunparse
import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
root = Path(__file__).parent
site = root / "site"
BASE = "https://ldcition.com"
UA = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"

fresh = requests.Session()
fresh.headers.update({"User-Agent": UA, "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"})


def save(url, outfile):
    r = fresh.get(url, timeout=30)
    outfile.parent.mkdir(parents=True, exist_ok=True)
    outfile.write_bytes(r.content)
    print("FETCH", r.status_code, url, "->", outfile.relative_to(root), len(r.content))
    return r.text


# 1) pages publiques (session anonyme)
for path, out in (("/auth/sign", site / "auth" / "sign.html"), ("/auth/signup", site / "auth" / "signup.html")):
    html = save(BASE + path, out)
    # assets manquants
    for m in re.finditer(r'''(?:href|src)\s*=\s*["']([^"'<>]+)["']''', html, re.I):
        raw = m.group(1).strip()
        if raw.startswith(("javascript:", "mailto:", "tel:", "#", "data:")):
            continue
        u = urljoin(BASE + path, raw)
        p = urlparse(u)
        if p.netloc.endswith("ldcition.com") and (p.path.startswith("/static/") or p.path.startswith("/uploads/")):
            dest = site / p.path.lstrip("/")
            if not dest.exists():
                try:
                    rr = fresh.get(urlunparse((p.scheme, p.netloc, p.path, "", p.query, "")), timeout=30)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(rr.content)
                    print("  asset", rr.status_code, p.path, len(rr.content))
                except Exception as e:
                    print("  asset ERR", p.path, e)
            time.sleep(0.05)

# supprimer doublon /?lang=
dup = site / "index_415af019.html"
if dup.exists():
    dup.unlink()

# 2) nettoyage HTML
CF_SCRIPT = re.compile(r'<script[^>]+(?:static\.cloudflareinsights\.com|chat\.ldcition\.cc)[^>]*>\s*</script>', re.I | re.S)
for p in list(site.rglob("*.html")) + list(site.rglob("*.css")):
    try:
        t = p.read_bytes().decode("utf-8", "replace")
    except Exception:
        continue
    orig = t
    t = CF_SCRIPT.sub("", t)
    t = t.replace("https://www.ldcition.com", "").replace("http://www.ldcition.com", "")
    t = t.replace("https://ldcition.com", "").replace("http://ldcition.com", "")
    t = re.sub(r'(src|href|content)=["\']\s*["\']', lambda m: m.group(0), t)
    if t != orig:
        p.write_bytes(t.encode("utf-8"))
print("nettoyage HTML/CSS termine")
