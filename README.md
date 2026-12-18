# The Roof Bar — Playa del Carmen

Sitio estático publicado con GitHub Pages en https://theroofplaya.com

- `index.html` — página en español (fuente principal)
- `en/index.html` — versión en inglés, **generada**: no editar a mano
- `i18n/en.json` — traducciones al inglés (texto en español → inglés)

Después de editar `index.html`, regenerar la versión en inglés:

    python3 tools/build_en.py
