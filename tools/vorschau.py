#!/usr/bin/env python3
"""Erzeugt _vorschau/: eine Kopie von _site, die man direkt per Doppelklick
auf index.html im Browser öffnen kann (ohne Server). Nur zum Anschauen."""
import re, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
src, dst = ROOT / "_site", ROOT / "_vorschau"
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(src, dst)
pat = re.compile(r'href="((?:\.\./)*(?:[a-z]{2}/|impressum/|datenschutz/)?)(#[^"]*)?"')
for f in dst.rglob("*.html"):
    html = f.read_text(encoding="utf-8")
    html = pat.sub(lambda m: f'href="{m.group(1)}index.html{m.group(2) or ""}"', html)
    f.write_text(html, encoding="utf-8")
print("Vorschau:", dst / "index.html")
