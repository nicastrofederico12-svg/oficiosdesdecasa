#!/usr/bin/env python3
"""Genera el sitio estático de oficiosdesdecasa.com.

Lee los artículos de content/*.md (con un encabezado simple entre líneas ---),
los convierte a HTML y escribe todo en dist/. Para agregar un artículo basta con
crear un nuevo .md en content/ y volver a correr este script.
"""
import datetime as dt
import html
import json
import pathlib
import re
import shutil

import markdown

ROOT = pathlib.Path(__file__).parent
CONTENT = ROOT / "content"
STATIC = ROOT / "static"
DIST = ROOT / "dist"
SITE = "https://oficiosdesdecasa.com"
NAME = "Oficios desde Casa"
MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
          "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def parse(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    meta["body"] = markdown.markdown(m.group(2), extensions=["tables", "toc"])
    meta.setdefault("slug", path.stem)
    meta["date_obj"] = dt.date.fromisoformat(meta["date"])
    return meta


def nice_date(d):
    return f"{d.day} de {MONTHS[d.month - 1]} de {d.year}"


def page(title, description, body, path, extra_head=""):
    canonical = SITE + path
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="website">
<meta name="p:domain_verify" content="7193c24eaeff5d79d48d88c0fb3798be"/>
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/style.css">
{extra_head}
</head>
<body>
<header class="top">
  <div class="wrap top-in">
    <a class="logo" href="/"><span class="logo-mark">✿</span> {NAME}</a>
    <nav>
      <a href="/guias/">Guías</a>
      <a href="/aviso-legal/">Aviso legal</a>
    </nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <p><strong>{NAME}</strong> · Guías prácticas para convertir un oficio en un ingreso desde tu casa.</p>
    <p class="small">Algunos enlaces de este sitio son de afiliado: si compras un curso a través de ellos, recibimos una comisión sin costo extra para ti. Ningún curso garantiza resultados económicos. <a href="/aviso-legal/">Más información</a>.</p>
    <p class="small">© {dt.date.today().year} {NAME}</p>
  </div>
</footer>
</body>
</html>
"""


def card(a):
    return f"""<a class="card" href="/{a['slug']}/">
  <span class="tag">{html.escape(a['category'])}</span>
  <h3>{html.escape(a['title'])}</h3>
  <p>{html.escape(a['description'])}</p>
  <span class="more">Leer la guía →</span>
</a>"""


def write(path, content):
    out = DIST / path.strip("/") / "index.html" if path != "/" else DIST / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(STATIC, DIST)

    articles = sorted((parse(p) for p in CONTENT.glob("*.md")),
                      key=lambda a: a["date_obj"], reverse=True)
    guides = [a for a in articles if a.get("type", "guia") == "guia"]
    pages = [a for a in articles if a.get("type") == "pagina"]

    for a in guides:
        ld = '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "Article", "headline": a["title"],
            "datePublished": a["date"], "dateModified": a.get("updated", a["date"]),
            "author": {"@type": "Organization", "name": NAME}}, ensure_ascii=False) + '</script>'
        related = [r for r in guides if r["slug"] != a["slug"]][:3]
        body = f"""<article class="wrap post">
  <p class="crumbs"><a href="/">Inicio</a> › <a href="/guias/">Guías</a> › {html.escape(a['category'])}</p>
  <h1>{html.escape(a['title'])}</h1>
  <p class="meta">Actualizado el {nice_date(dt.date.fromisoformat(a.get('updated', a['date'])))} · {html.escape(a['category'])}</p>
  <p class="disclosure">Este artículo contiene enlaces de afiliado. Si compras a través de ellos, recibimos una comisión sin costo extra para ti.</p>
  <div class="content">
{a['body']}
  </div>
</article>
<section class="wrap related">
  <h2>Sigue leyendo</h2>
  <div class="grid">{''.join(card(r) for r in related)}</div>
</section>"""
        write(f"/{a['slug']}/", page(a["title"] + " | " + NAME, a["description"], body, f"/{a['slug']}/", ld))

    for p in pages:
        body = f'<article class="wrap post"><h1>{html.escape(p["title"])}</h1><div class="content">{p["body"]}</div></article>'
        write(f"/{p['slug']}/", page(p["title"] + " | " + NAME, p["description"], body, f"/{p['slug']}/"))

    featured = [a for a in guides if a.get("featured") == "si"] or guides[:3]
    home = f"""<section class="hero">
  <div class="wrap">
    <p class="eyebrow">Jabones · Repostería · Oficios para emprender</p>
    <h1>Convierte un oficio en un ingreso desde tu casa</h1>
    <p class="lead">Guías claras y honestas para aprender a hacer jabones, tortas y otros productos artesanales, calcular cuánto cobrar y elegir un buen curso si quieres profundizar.</p>
    <a class="btn" href="/guias/">Ver todas las guías</a>
  </div>
</section>
<section class="wrap">
  <h2>Empieza por aquí</h2>
  <div class="grid">{''.join(card(a) for a in featured)}</div>
</section>
<section class="wrap why">
  <h2>Cómo trabajamos</h2>
  <div class="grid3">
    <div><h3>Información práctica</h3><p>Costos reales, materiales, seguridad y los pasos para empezar, sin vueltas.</p></div>
    <div><h3>Sin promesas mágicas</h3><p>Emprender lleva trabajo. Te contamos lo bueno y lo difícil de cada oficio.</p></div>
    <div><h3>Transparencia</h3><p>Cuando recomendamos un curso lo aclaramos: algunos enlaces son de afiliado.</p></div>
  </div>
</section>"""
    write("/", page(f"{NAME}: guías para emprender con jabones, repostería y más",
                    "Guías prácticas para emprender desde casa con oficios artesanales: jabones, tortas, repostería. Costos, precios, seguridad y los mejores cursos online.",
                    home, "/"))

    listing = f"""<section class="wrap post-list">
  <h1>Todas las guías</h1>
  <div class="grid">{''.join(card(a) for a in guides)}</div>
</section>"""
    write("/guias/", page("Todas las guías | " + NAME, "Todas las guías de Oficios desde Casa.", listing, "/guias/"))

    urls = ["/", "/guias/"] + [f"/{a['slug']}/" for a in guides + pages]
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap += [f"<url><loc>{SITE}{u}</loc></url>" for u in urls]
    sitemap.append("</urlset>")
    (DIST / "sitemap.xml").write_text("\n".join(sitemap), encoding="utf-8")
    print(f"OK: {len(guides)} guías, {len(pages)} páginas -> {DIST}")


if __name__ == "__main__":
    main()
