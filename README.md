# La Teva Estrella · Blog d'Astrologia Psicològica

Web estàtica de [latevaestrella.cat](https://latevaestrella.cat), publicada amb GitHub Pages.

- `index.html`: tota la web (estils, articles i portades). Els articles són a la llista `POSTS`. És l'única font: no cal tocar res més per publicar un article.
- `tools/build.py`: genera la web publicable a partir d'`index.html`: una pàgina pròpia per a cada article (`/id-de-l-article/`, amb títol, descripció, adreça canònica i dades estructurades per a Google), la llista d'articles com a enllaços reals i el `sitemap.xml` amb totes les adreces.
- `.github/workflows/pages.yml`: a cada push a `main` executa `tools/build.py` i publica el resultat a GitHub Pages (Settings → Pages → Source: «GitHub Actions»).
- `CNAME`: domini propi per a GitHub Pages.
- Imatges: `logo.webp`, `logo-sm.png`, `sobre-mi.jpg`, `cristina.jpg`, `og.jpg` (imatge per compartir), icones.

Provar en local: `python3 tools/build.py _site && cd _site && python3 -m http.server`.
