#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Archive authentifiée du front-end de ldcition.com (pages + assets)."""
import re, os, sys, time, json, hashlib
from pathlib import Path
from urllib.parse import urljoin, urlparse, urldefrag, urlunparse
from http.cookiejar import MozillaCookieJar

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = "https://ldcition.com"
HOSTS = {"ldcition.com", "www.ldcition.com"}
ARCH = Path(r"C:\Users\Thal\Desktop\ldcition-archive")
OUT = ARCH / "site"
OUT.mkdir(parents=True, exist_ok=True)
MANIFEST = []
SKIP_RE = re.compile(r"(logout|login|signout|exit|/auth/(?!sign$)|delete|del\b|withdraw(?=/submit)|captcha)", re.I)

session = requests.Session()
jar = MozillaCookieJar(str(ARCH / "cookies.txt"))
jar.load(ignore_discard=True, ignore_expires=True)
for c in jar:
    if not c.expires:
        c.expires = None
    session.cookies.set_cookie(c)
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
})

seen_urls = set()
asset_urls = set()
page_queue = []
queued = set()

def norm(url, base=BASE):
    url = urljoin(base, url)
    url, _ = urldefrag(url)
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return None
    if p.netloc.lower() not in HOSTS:
        return None
    return urlunparse((p.scheme, p.netloc, p.path or "/", "", p.query, ""))

def local_path(path, query=""):
    """URL path -> fichier local dans OUT (sans slash initial)."""
    path = path.lstrip("/")
    low = path.lower()
    has_ext = bool(re.search(r"\.[a-z0-9]{1,5}$", low.split("/")[-1])) if low else False
    if not path:
        return OUT / "index.html"
    if path.endswith("/"):
        return OUT / path / "index.html"
    # pages sans extension -> .html
    if not has_ext:
        return OUT / (path + ".html")
    return OUT / path

def save_bytes(url, content, ctype=""):
    p = urlparse(url)
    lp = local_path(p.path, p.query)
    if p.query and (lp.suffix.lower() in (".html", ".htm", "") or not lp.suffix):
        h = hashlib.md5(p.query.encode()).hexdigest()[:8]
        lp = lp.with_name(lp.stem + "_" + h + lp.suffix)
    lp.parent.mkdir(parents=True, exist_ok=True)
    lp.write_bytes(content)
    return lp

def add_page(url):
    if url not in seen_urls and url not in queued:
        if SKIP_RE.search(url):
            return
        queued.add(url)
        page_queue.append(url)

def is_asset(path):
    low = path.lower()
    return low.startswith("/static/") or low.startswith("/uploads/") or low.startswith("/assets/") or \
           bool(re.search(r"\.(css|js|png|jpe?g|gif|svg|webp|ico|woff2?|ttf|eot|mp4|webm|mp3|json|map)$", low))

def extract(html, base_url):
    """Retourne (liens pages internes, urls d'assets)."""
    pages, assets = set(), set()
    # attributs href/src/action/poster/data-src/data-url
    for m in re.finditer(r'''(?:href|src|action|poster|data-src|data-url)\s*=\s*["']([^"'<>]+)["']''', html, re.I):
        raw = m.group(1).strip()
        if not raw or raw.startswith(("javascript:", "mailto:", "tel:", "#", "data:")):
            continue
        if raw.startswith("//"):
            raw = "https:" + raw
        u = norm(raw, base_url)
        if not u:
            continue
        p = urlparse(u)
        if is_asset(p.path):
            assets.add(u)
        else:
            # seules les pages HTML sans extension sont suivies (les .php etc. aussi)
            pages.add(u)
    # url(...) inline dans styles
    for m in re.finditer(r'''url\(\s*["']?([^)"']+)["']?\s*\)''', html, re.I):
        raw = m.group(1).strip()
        if raw.startswith(("data:", "javascript:")):
            continue
        u = norm(raw, base_url)
        if u:
            assets.add(u)
    return pages, assets

def crawl():
    add_page(BASE + "/")
    add_page(BASE + "/auth/sign")
    add_page(BASE + "/auth/signup")
    # liens connus du dashboard
    for p in ["/me/index", "/me/friends", "/me/gift", "/me/team", "/pay/index", "/product/index",
              "/wallet/withdraw", "/message/article/170"]:
        add_page(BASE + p)

    processed_pages = 0
    processed_assets = 0
    while page_queue or asset_urls:
        # priorité aux pages d'abord
        if page_queue:
            url = page_queue.pop(0)
            if url in seen_urls:
                continue
            seen_urls.add(url)
            try:
                r = session.get(url, timeout=30, allow_redirects=True)
            except Exception as e:
                MANIFEST.append({"url": url, "type": "page", "status": None, "error": str(e)})
                print("ERR page", url, e)
                continue
            ctype = r.headers.get("content-type", "")
            final = r.url
            # si redirigé vers login -> session morte
            if r.status_code == 200 and "text/html" in ctype:
                html = r.text
                lp = save_bytes(final, r.content, ctype)
                processed_pages += 1
                MANIFEST.append({"url": url, "final": final, "type": "page", "status": r.status_code, "bytes": len(r.content), "file": str(lp.relative_to(OUT))})
                print(f"PAGE {r.status_code} {url} -> {lp.relative_to(OUT)} ({len(r.content)} o)")
                pages, assets = extract(html, final)
                for p in pages:
                    add_page(p)
                for a in assets:
                    if a not in asset_urls:
                        asset_urls.add(a)
            else:
                # pas du HTML : on le traite comme un asset
                lp = save_bytes(final, r.content, ctype)
                MANIFEST.append({"url": url, "final": final, "type": "other", "status": r.status_code, "bytes": len(r.content), "file": str(lp.relative_to(OUT)), "ctype": ctype})
                print(f"OTHER {r.status_code} {url} -> {lp.relative_to(OUT)} ({ctype})")
            time.sleep(0.15)
        else:
            url = asset_urls.pop()
            if url in seen_urls:
                continue
            seen_urls.add(url)
            try:
                r = session.get(url, timeout=40, allow_redirects=True, headers={"Referer": BASE + "/"})
            except Exception as e:
                MANIFEST.append({"url": url, "type": "asset", "status": None, "error": str(e)})
                print("ERR asset", url, e)
                continue
            ctype = r.headers.get("content-type", "")
            if r.status_code != 200:
                MANIFEST.append({"url": url, "type": "asset", "status": r.status_code, "error": "http"})
                print(f"ASSET {r.status_code} {url}")
                continue
            lp = save_bytes(r.url, r.content, ctype)
            processed_assets += 1
            MANIFEST.append({"url": url, "final": r.url, "type": "asset", "status": 200, "bytes": len(r.content), "file": str(lp.relative_to(OUT)), "ctype": ctype})
            print(f"ASSET 200 {url} -> {lp.relative_to(OUT)} ({len(r.content)} o)")
            # CSS -> url() internes
            if urlparse(url).path.lower().endswith(".css") or "text/css" in ctype:
                try:
                    css = r.content.decode("utf-8", "replace")
                    for m in re.finditer(r'''url\(\s*["']?([^)"']+)["']?\s*\)''', css, re.I):
                        raw = m.group(1).strip()
                        if raw.startswith(("data:", "javascript:", "#")):
                            continue
                        u = norm(raw, url)
                        if u and u not in asset_urls and u not in seen_urls:
                            asset_urls.add(u)
                except Exception:
                    pass
            time.sleep(0.05)

    # Manifest
    (ARCH / "manifest.json").write_text(json.dumps(MANIFEST, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nTerminé: {processed_pages} pages, {processed_assets} assets")

if __name__ == "__main__":
    crawl()
