# -*- coding: utf-8 -*-
"""Extrait le contenu texte lisible de chaque page archivee -> contenu-pages.md"""
import re, sys, html
from pathlib import Path
from html.parser import HTMLParser

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
root = Path(__file__).parent
site = root / "site"

SKIP = {"auth/sign.html", "auth/signup.html", "app/xxx.mobileprovision.html", "index/wallet/editbank.html", "me/1.html", "me/18082063342.html"}

class TextExtract(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.skip = 0
        self.in_title = False
        self.title = ""
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "svg", "noscript"):
            self.skip += 1
        if tag == "title":
            self.in_title = True
        if tag in ("br", "p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "form", "label", "button", "a"):
            self.out.append("\n")
        if tag in ("input", "select", "textarea"):
            d = dict(attrs)
            if d.get("name"):
                ph = d.get("placeholder") or d.get("value") or d.get("type") or ""
                self.out.append(f" [{d['name']}: {ph}] ")
    def handle_endtag(self, tag):
        if tag in ("script", "style", "svg", "noscript") and self.skip:
            self.skip -= 1
        if tag == "title":
            self.in_title = False
        if tag in ("p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "form", "button"):
            self.out.append("\n")
    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.skip:
            return
        t = data.strip()
        if t:
            self.out.append(t + " ")

def clean(text):
    lines = []
    for ln in text.splitlines():
        ln = re.sub(r"\s+", " ", ln).strip()
        if ln and (not lines or lines[-1] != ln):
            lines.append(ln)
    return "\n".join(lines)

md = ["# Contenu des pages LDCI (extrait de l'archive)\n"]
for p in sorted(site.rglob("*.html")):
    rel = str(p.relative_to(site)).replace("\\", "/")
    if rel in SKIP:
        continue
    h = p.read_text(encoding="utf-8", errors="replace")
    te = TextExtract()
    te.feed(h)
    text = clean("\n".join(te.out))
    # liens internes
    links = []
    for m in re.finditer(r'href\s*=\s*["\'](/[^"\'#?]*)["\']', h, re.I):
        u = m.group(1)
        if not u.startswith(("/static/", "/uploads/")) and u not in links:
            links.append(u)
    md.append(f"\n---\n\n## `/{rel[:-5]}` — {clean(te.title)}\n")
    if links:
        md.append("**Liens :** " + ", ".join(f"`{l}`" for l in links) + "\n")
    md.append("```text\n" + text[:3500] + ("\n…" if len(text) > 3500 else "") + "\n```\n")

(root / "contenu-pages.md").write_text("\n".join(md), encoding="utf-8")
print("ok:", len(md), "blocs ->", root / "contenu-pages.md")
