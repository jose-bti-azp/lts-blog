#!/usr/bin/env python3
"""Genera la web publicable a partir d'index.html (l'única font).

Ús: python3 tools/build.py <carpeta_sortida>

- Copia els fitxers de la web a la carpeta de sortida.
- Per a cada article de POSTS crea /<id>/index.html: la mateixa pàgina amb
  el títol, la descripció, l'adreça canònica i les dades estructurades de
  l'article, i amb el text de l'article ja escrit dins l'HTML (perquè Google
  el llegeixi sense executar JavaScript).
- Escriu a la portada la llista d'articles com a enllaços reals.
- Genera sitemap.xml amb la portada i tots els articles.
"""
import html, json, os, re, shutil, sys

SITE = 'https://latevaestrella.cat'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {'.git', '.github', 'tools', 'README.md', 'sitemap.xml'}


def posts_from(src):
    a = src.index('const POSTS = [') + len('const POSTS = [')
    b = src.index('\n];', a)
    items = [l.strip().rstrip(',') for l in src[a:b].splitlines() if l.strip()]
    posts = [json.loads(l) for l in items]
    posts.sort(key=lambda p: p['iso'], reverse=True)
    return posts


def esc(t):
    return html.escape(t, quote=True)


def short(t, n=155):
    t = re.sub(r'\s+', ' ', t).strip()
    if len(t) <= n:
        return t
    return t[:n].rsplit(' ', 1)[0].rstrip(',;:') + '…'


def cards(posts):
    out = []
    for p in posts:
        out.append(
            f'<a class="card card-item" href="/{p["id"]}/" data-cat="{esc(p["cat"])}">'
            f'<div class="body"><h3>{esc(p["title"])}</h3><p>{esc(p["excerpt"])}</p>'
            f'<div class="meta">{esc(p["date"])} · {p["min"]} min</div></div></a>')
    return ''.join(out)


def article_head(p):
    url = f'{SITE}/{p["id"]}/'
    desc = short(p['excerpt'])
    ld = {
        '@context': 'https://schema.org',
        '@type': 'BlogPosting',
        'headline': p['title'],
        'description': desc,
        'datePublished': p['iso'],
        'dateModified': p['iso'],
        'inLanguage': 'ca',
        'url': url,
        'mainEntityOfPage': url,
        'image': f'{SITE}/og.jpg',
        'articleSection': p['cat'],
        'author': {'@type': 'Person', 'name': 'Cristina', 'url': f'{SITE}/#sobre-mi',
                   'sameAs': ['https://www.instagram.com/latevaestrella_cat/']},
        'publisher': {'@type': 'Organization', 'name': 'La Teva Estrella', 'url': f'{SITE}/',
                      'logo': {'@type': 'ImageObject', 'url': f'{SITE}/logo-sm.png'}},
        'isPartOf': {'@type': 'Blog', 'name': 'La Teva Estrella', 'url': f'{SITE}/'},
    }
    return f'''<!-- seo:start -->
<base href="/">
<title>{esc(p["title"])} · La Teva Estrella</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(p["title"])}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="article:published_time" content="{p["iso"]}">
<meta property="article:author" content="Cristina">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<!-- seo:end -->'''


def replace_once(s, old, new):
    assert s.count(old) == 1, f'no trobo una sola vegada: {old[:60]}'
    return s.replace(old, new)


def main(out):
    src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    posts = posts_from(src)

    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    for name in os.listdir(ROOT):
        if name in SKIP or name == os.path.basename(os.path.abspath(out)):
            continue
        path = os.path.join(ROOT, name)
        if os.path.isfile(path):
            shutil.copy2(path, out)

    grid_old = '<div class="grid" id="grid"></div>'
    home = replace_once(src, grid_old, f'<div class="grid" id="grid">{cards(posts)}</div>')
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(home)

    for p in posts:
        h = home
        ha, hb = h.index('<!-- seo:start'), h.index('<!-- seo:end -->') + len('<!-- seo:end -->')
        h = h[:ha] + article_head(p) + h[hb:]
        h = replace_once(h, '<html lang="ca">', f'<html lang="ca" data-post="{p["id"]}">')
        h = replace_once(h, '<div class="reader" id="reader"', '<div class="reader open" id="reader"')
        h = replace_once(h, '<span class="badge" id="r-cat"></span>', f'<span class="badge" id="r-cat" style="display:none">{esc(p["cat"])}</span>')
        h = replace_once(h, '<h1 id="r-title"></h1>', f'<h1 id="r-title">{esc(p["title"])}</h1>')
        h = replace_once(h, '<span id="r-meta"></span>', f'<span id="r-meta">Per Cristina · {esc(p["date"])} · {p["min"]} min de lectura</span>')
        h = replace_once(h, '<div id="r-body"></div>', f'<div id="r-body">{p["body"]}</div>')
        # A la portada el títol principal és h1; aquí l'h1 ha de ser el de l'article
        h = replace_once(h, '<h1>Coneix-te des d', '<p class="h1">Coneix-te des d')
        h = h.replace('<em>diferent</em>.</h1>', '<em>diferent</em>.</p>', 1)
        d = os.path.join(out, p['id'])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(h)

    urls = [f'  <url><loc>{SITE}/</loc><lastmod>{posts[0]["iso"] if posts else ""}</lastmod></url>']
    urls += [f'  <url><loc>{SITE}/{p["id"]}/</loc><lastmod>{p["iso"]}</lastmod></url>' for p in posts]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(urls) + '\n</urlset>\n'
    open(os.path.join(out, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
    print(f'OK · {len(posts)} articles · {out}')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '_site')
