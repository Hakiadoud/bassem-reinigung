#!/usr/bin/env python3
"""Baut die statische Website von Bassem Reinigung nach _site/.

Aufruf:  python build.py
Benötigt: pip install -r requirements.txt  (Jinja2, PyYAML, Pillow)

Inhalte kommen aus content/ (werden mit Pages CMS bearbeitet),
das Aussehen aus templates/ und assets/.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import urllib.parse
from datetime import date
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
CONTENT = ROOT / "content"
LABEL_FONT = ROOT / "tools" / "Poppins-SemiBold-latin.ttf"
LABEL_TEXT = "Symbolbild"


def load_yaml(path: Path):
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


# ---------------------------------------------------------------- Bilder ----
_img_cache: dict = {}


def _label(im: Image.Image) -> Image.Image:
    """Schreibt 'Symbolbild' gut lesbar unten rechts ins Bild."""
    im = im.convert("RGBA")
    w, h = im.size
    size = max(13, round(w * 0.021))
    try:
        font = ImageFont.truetype(str(LABEL_FONT), size)
    except OSError:
        font = ImageFont.load_default()
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    x0, y0, x1, y1 = d.textbbox((0, 0), LABEL_TEXT, font=font)
    tw, th = x1 - x0, y1 - y0
    pad_x, pad_y = round(size * 0.75), round(size * 0.45)
    margin = round(size * 0.9)
    bw, bh = tw + 2 * pad_x, th + 2 * pad_y
    bx, by = w - bw - margin, h - bh - margin
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=bh // 2, fill=(11, 61, 31, 205))
    d.text((bx + pad_x - x0, by + pad_y - y0), LABEL_TEXT, font=font, fill=(255, 255, 255, 255))
    return Image.alpha_composite(im, overlay).convert("RGB")


def image(src: str, ratio: float, widths=(640, 960, 1400), symbolbild: bool = False) -> dict:
    """Schneidet ein Bild auf das Seitenverhältnis zu, verkleinert es,
    beschriftet es ggf. mit 'Symbolbild' und speichert WebP-Varianten."""
    rel = (src or "").lstrip("/")
    path = ROOT / rel
    if not rel or not path.is_file():
        print(f"WARNUNG: Bild nicht gefunden: {src}", file=sys.stderr)
        return {}
    key = (rel, round(ratio, 4), tuple(widths), bool(symbolbild))
    if key in _img_cache:
        return _img_cache[key]
    digest = hashlib.sha1(path.read_bytes() + repr(key).encode()).hexdigest()[:8]
    base = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    iw, ih = base.size
    if iw / ih > ratio:  # zu breit
        nw = round(ih * ratio)
        base = base.crop(((iw - nw) // 2, 0, (iw - nw) // 2 + nw, ih))
    else:  # zu hoch
        nh = round(iw / ratio)
        base = base.crop((0, (ih - nh) // 2, iw, (ih - nh) // 2 + nh))
    outdir = OUT / "assets" / "img" / "gen"
    outdir.mkdir(parents=True, exist_ok=True)
    variants = []
    for w in sorted(set(min(w, base.width) for w in widths)):
        h = round(w / ratio)
        im = base.resize((w, h), Image.LANCZOS)
        if symbolbild:
            im = _label(im)
        name = f"{Path(rel).stem}-{digest}-{w}.webp"
        im.save(outdir / name, "WEBP", quality=80, method=6)
        variants.append((w, h, f"assets/img/gen/{name}"))
    w, h, largest = variants[-1]
    result = {
        "src": variants[min(1, len(variants) - 1)][2],
        "srcset": ", ".join(f"{{root}}{p} {vw}w" for vw, _, p in variants),
        "width": w,
        "height": h,
        "largest": largest,
    }
    _img_cache[key] = result
    return result


# ----------------------------------------------------------------- Build ----
def main() -> None:
    firma = load_yaml(CONTENT / "firma.yml")
    sprachen = [s for s in firma.get("sprachen", ["de"]) if (CONTENT / "texte" / f"{s}.yml").is_file()]
    if not sprachen:
        sys.exit("Keine Sprachdatei gefunden.")
    haupt = sprachen[0]
    texte = {s: load_yaml(CONTENT / "texte" / f"{s}.yml") for s in sprachen}
    site_url = firma["website_url"].rstrip("/")

    OUT.mkdir(exist_ok=True)
    for child in OUT.iterdir():  # Ordner leeren (nicht löschen)
        shutil.rmtree(child) if child.is_dir() else child.unlink()
    shutil.copytree(ROOT / "assets", OUT / "assets",
                    ignore=shutil.ignore_patterns("fotos", "*.md"))
    # Hochgeladene Originalfotos nicht ausliefern – nur die optimierten Varianten.
    shutil.rmtree(OUT / "assets" / "uploads", ignore_errors=True)

    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True,
                      undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)
    env.filters["urlencode_text"] = lambda s: urllib.parse.quote(s or "", safe="")
    env.filters["tel"] = lambda s: "".join(c for c in str(s) if c.isdigit() or c == "+")

    def path_for(lang: str) -> str:
        return "" if lang == haupt else f"{lang}/"

    # Bilder (sprachunabhängig)
    bilder = {
        "titel": image(firma["titelbild"]["bild"], 4 / 3, (640, 960, 1400),
                       firma["titelbild"].get("symbolbild", True)),
        "vorteile": image(firma["bild_vorteile"]["bild"], 1.0, (560, 900),
                          firma["bild_vorteile"].get("symbolbild", True)),
        "leistungen": {
            l["id"]: image(l["bild"], 3 / 2, (480, 720, 1000), l.get("symbolbild", True))
            for l in firma.get("leistungen", [])
        },
    }
    og_image = bilder["titel"].get("largest", "")

    common = dict(firma=firma, sprachen=sprachen, haupt=haupt, texte_alle=texte,
                  path_for=path_for, site_url=site_url, jahr=date.today().year,
                  bilder=bilder, og_image=og_image)

    seiten = []
    for lang in sprachen:
        t = texte[lang]
        rel = path_for(lang)
        root = "../" if rel else ""
        leistungen = []
        texte_l = {l["id"]: l for l in t.get("leistungen", [])}
        for l in firma.get("leistungen", []):
            if l["id"] in texte_l:
                leistungen.append({**l, **texte_l[l["id"]], "img": bilder["leistungen"].get(l["id"], {})})
        html = env.get_template("index.html").render(
            **common, lang=lang, t=t, root=root, rel=rel, leistungen=leistungen,
            canonical=f"{site_url}/{rel}", seite="start")
        (OUT / rel).mkdir(parents=True, exist_ok=True)
        (OUT / rel / "index.html").write_text(html, encoding="utf-8")
        seiten.append(f"{site_url}/{rel}")

    # Rechtstexte (Deutsch, gelten für alle Sprachen)
    t = texte.get("de", texte[haupt])
    for name in ("impressum", "datenschutz"):
        html = env.get_template(f"{name}.html").render(
            **common, lang="de", t=t, root="../", rel=f"{name}/",
            canonical=f"{site_url}/{name}/", seite=name, leistungen=[])
        (OUT / name).mkdir(exist_ok=True)
        (OUT / name / "index.html").write_text(html, encoding="utf-8")
        seiten.append(f"{site_url}/{name}/")

    # 404-Seite (GitHub Pages liefert sie automatisch aus)
    html = env.get_template("404.html").render(
        **common, lang=haupt, t=texte[haupt], root=f"{urllib.parse.urlparse(site_url).path.rstrip('/')}/",
        rel="", canonical=f"{site_url}/", seite="404", leistungen=[])
    (OUT / "404.html").write_text(html, encoding="utf-8")

    # robots.txt + sitemap.xml
    erlaubt = bool(firma.get("suchmaschinen_erlauben"))
    robots = "User-agent: *\n" + ("Allow: /\n" if erlaubt else "Disallow: /\n")
    if erlaubt:
        robots += f"\nSitemap: {site_url}/sitemap.xml\n"
    (OUT / "robots.txt").write_text(robots, encoding="utf-8")
    heute = date.today().isoformat()
    urls = "".join(f"  <url><loc>{u}</loc><lastmod>{heute}</lastmod></url>\n" for u in seiten)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n",
        encoding="utf-8")

    # Web-App-Manifest
    manifest = {
        "name": firma["firmenname"], "short_name": "Bassem",
        "start_url": "./", "display": "browser",
        "background_color": "#ffffff", "theme_color": "#0B3D1F",
        "icons": [{"src": "assets/img/logo/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "assets/img/logo/icon-512.png", "sizes": "512x512", "type": "image/png"}],
    }
    (OUT / "site.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    # Eigene Domain: Datei CNAME im Projektordner wird mitkopiert.
    if (ROOT / "CNAME").is_file():
        shutil.copy(ROOT / "CNAME", OUT / "CNAME")

    print(f"Fertig: {len(seiten)} Seiten in {OUT}")


if __name__ == "__main__":
    main()
