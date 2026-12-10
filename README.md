# oficiosdesdecasa.com

Sitio estático de guías sobre oficios para emprender desde casa.

- Artículos: `content/*.md`
- Estilos, redirecciones de afiliado (`_redirects`) y archivos fijos: `static/`
- Generar el sitio: `pip install -r requirements.txt && python3 build.py` → `dist/`

Cloudflare Pages: comando de build `pip install -r requirements.txt && python3 build.py`, carpeta de salida `dist`.
