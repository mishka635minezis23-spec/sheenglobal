#!/usr/bin/env python3
"""Petit serveur local pour consulter la copie hors-ligne de ldcition.com.
Lance: python serve.py  -> http://127.0.0.1:8099
Les URLs d'origine (/me/friends, /wallet/withdraw, ...) sont resolues vers les .html sauvegardes.
"""
import os, sys, webbrowser, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "site")
PORT = 8099


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        clean = path.split("?", 1)[0].split("#", 1)[0]
        p = super().translate_path(clean)
        if os.path.isdir(p):
            idx = os.path.join(p, "index.html")
            if os.path.exists(idx):
                return idx
            return p
        if not os.path.exists(p):
            for cand in (p + ".html", p + ".htm"):
                if os.path.exists(cand):
                    return cand
            low = p.lower()
            if os.path.exists(low + ".html"):
                return low + ".html"
        return p

    def log_message(self, fmt, *args):
        pass


def main():
    os.chdir(SITE)
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}/"
    print(f"Copie LDCI hors-ligne: {url}  (Ctrl+C pour arreter)")
    if not os.environ.get("NO_BROWSER"):
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
