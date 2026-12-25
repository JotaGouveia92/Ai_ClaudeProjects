#!/usr/bin/env python3
"""Turn the CAYA .dc.html artboards into a plain multi-page website."""
import os, re, glob, shutil, json

SRC = '/home/claude/caya/web/project'
IMG = '/home/claude/caya/emu/proj/project/img'
FONTS = '/home/claude/caya/render/package/files'
OUT = '/home/claude/caya/site/out'

PAGES = {'Home': 'index.html', 'Sobre': 'sobre.html', 'Viagens': 'viagens.html', 'Contactos': 'contactos.html'}
TITLES = {
    'Home': ('CAYA Travel | Agência de viagens online em Portugal',
             'Viagens à medida, pacotes e circuitos organizados com cuidado. Agência de viagens online, RNAVT 13678.'),
    'Sobre': ('Sobre nós | CAYA Travel', 'Conhece a Inês e o Bruno e a forma como a CAYA Travel cuida de cada viagem.'),
    'Viagens': ('Viagens e ofertas | CAYA Travel', 'Pacotes de viagem e circuitos regulares com partidas de Lisboa e do Porto.'),
    'Contactos': ('Contactos e perguntas frequentes | CAYA Travel', 'Pede a tua proposta de viagem ou esclarece as tuas dúvidas com a CAYA Travel.'),
}

import sys as _s; _s.path.insert(0, '/home/claude/caya/legal')
from content import DOCS as _LEGAL, ORDER as _LORDER
for _k in _LORDER:
    _d = _LEGAL[_k]
    PAGES[_d['file']] = _d['out']
    TITLES[_d['file']] = _d['seo']

imgmap = {os.path.splitext(f)[0]: f for f in os.listdir(IMG)}


def fix(s):
    s = re.sub(r'/_blob/([0-9a-f]{32})', lambda m: 'img/' + imgmap[m.group(1)], s)
    s = re.sub(r"B \+ '([0-9a-f]{32})'", lambda m: "'img/" + imgmap[m.group(1)] + "'", s)
    for k, v in PAGES.items():
        s = s.replace(k + '.dc.html', v)
    return s


def parse(name):
    t = open(f'{SRC}/{name}.dc.html', encoding='utf-8').read()
    body = re.search(r'<x-dc>(.*)</x-dc>', t, re.S).group(1)
    helmet = ''
    m = re.search(r'<helmet>(.*?)</helmet>', body, re.S)
    if m:
        helmet = m.group(1)
        body = body.replace(m.group(0), '')
    helmet = re.sub(r'<link[^>]*fonts\.googleapis[^>]*>', '', helmet)
    sm = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', t, re.S)
    logic = sm.group(1).strip() if sm else 'class Component extends DCLogic { renderVals(){ return {}; } }'
    return fix(helmet), fix(body).strip(), fix(logic)


comps = {}
for n in ['Header', 'Footer']:
    h, b, l = parse(n)
    comps[n] = (h, b, l)

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT + '/img'); os.makedirs(OUT + '/fonts')
for f in os.listdir(IMG):
    shutil.copy(f'{IMG}/{f}', f'{OUT}/img/{f}')
for f in ['instrument-sans-latin-wdth-normal.woff2', 'instrument-sans-latin-wdth-italic.woff2',
          'instrument-sans-latin-ext-wdth-normal.woff2', 'instrument-sans-latin-ext-wdth-italic.woff2']:
    shutil.copy(f'{FONTS}/{f}', f'{OUT}/fonts/{f}')
shutil.copy('/home/claude/caya/site/runtime.js', OUT + '/runtime.js')
shutil.copy('/home/claude/caya/site/navanim.js', OUT + '/navanim.js')
shutil.copy('/home/claude/caya/site/scrollfx.js', OUT + '/scrollfx.js')
shutil.copy('/home/claude/caya/site/og.jpg', OUT + '/og.jpg')
SITE = 'https://cayatravel.pt/'
open(OUT + '/robots.txt', 'w').write('User-agent: *\nAllow: /\n\nSitemap: ' + SITE + 'sitemap.xml\n')
open(OUT + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'  <url><loc>{SITE}{"" if fn == "index.html" else fn}</loc></url>\n' for fn in PAGES.values()) + '</urlset>\n')
ORG = {"@context": "https://schema.org", "@type": "TravelAgency", "name": "CAYA Travel", "url": SITE,
       "logo": SITE + "og.jpg", "image": SITE + "og.jpg",
       "description": "Agência de viagens online portuguesa: viagens à medida, pacotes e circuitos organizados com cuidado.",
       "slogan": "A tua viagem. O nosso cuidado.", "email": "home@cayatravel.pt", "telephone": "+351913105114",
       "address": {"@type": "PostalAddress", "addressCountry": "PT"}, "areaServed": "PT",
       "identifier": {"@type": "PropertyValue", "name": "RNAVT", "value": "13678"},
       "founder": [{"@type": "Person", "name": "Inês"}, {"@type": "Person", "name": "Bruno"}],
       "sameAs": ["https://www.instagram.com/cayatravel/"]}
FAQ = [
    ('Com quanta antecedência devo reservar a minha viagem?', 'Recomendamos reservar entre 6 a 9 meses antes, para garantir as melhores tarifas.'),
    ('Posso personalizar o meu pacote de viagem?', 'Claro! Somos especializados em criar roteiros adaptados às tuas necessidades.'),
    ('Os vossos pacotes de viagem incluem seguro?', 'Sempre!'),
    ('Se quiser reservar apenas alojamento, posso?', 'Podes! Todos os nossos serviços podem ser reservados individualmente, com exceção do seguro de viagem — que tem de estar associado a pelo menos um dos serviços.'),
    ('Qual é a vossa política de cancelamento?', 'As políticas de cancelamento variam de serviço para serviço. Informamos-te sempre de acordo com o teu caso específico.')]
A11YCSS = '''<style>
.skip-link{position:absolute;left:16px;top:-80px;z-index:100;background:#123B1B;color:#FBF4E4;padding:12px 18px;border-radius:999px;font:600 15px 'Instrument Sans',system-ui,sans-serif;text-decoration:none;transition:top .2s}
.skip-link:focus{top:16px}
a:focus-visible,button:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible,summary:focus-visible,[tabindex]:focus-visible{outline:3px solid #FCAE1A;outline-offset:3px;box-shadow:0 0 0 6px rgba(18,59,27,.9)}
</style>'''

FONTCSS = '''<style>
@font-face{font-family:'Instrument Sans';font-style:normal;font-weight:400 700;font-stretch:75% 100%;font-display:swap;src:url(fonts/instrument-sans-latin-wdth-normal.woff2) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:'Instrument Sans';font-style:italic;font-weight:400 700;font-stretch:75% 100%;font-display:swap;src:url(fonts/instrument-sans-latin-wdth-italic.woff2) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:'Instrument Sans';font-style:normal;font-weight:400 700;font-stretch:75% 100%;font-display:swap;src:url(fonts/instrument-sans-latin-ext-wdth-normal.woff2) format('woff2');unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
html{scroll-behavior:smooth}
@media (prefers-reduced-motion: reduce){html{scroll-behavior:auto}}
</style>'''


def tpl(name, body, logic):
    return (f'<template id="tpl-{name}">{body}</template>\n'
            f'<script type="text/x-logic" id="logic-{name}">{logic}</script>\n')


for name, fn in PAGES.items():
    h, b, l = parse(name)
    title, desc = TITLES[name]
    faq_ld = ''
    if name == 'Contactos':
        faq_ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}, ensure_ascii=False) + '</script>'
    head_extra = h + comps['Header'][0] + comps['Footer'][0]
    html = f'''<!doctype html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="Website da CAYA Travel, uma agência de viagens online portuguesa. Tem homepage, página de viagens com filtros, página sobre a equipa e contactos com formulário e perguntas frequentes. Visual verde floresta, areia e amarelo sol, com fotografia de viagem e tipografia Instrument Sans.">
<meta name="color-scheme" content="light">
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}{'' if fn == 'index.html' else fn}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#123B1B">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_PT">
<meta property="og:site_name" content="CAYA Travel">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}{'' if fn == 'index.html' else fn}">
<meta property="og:image" content="{SITE}og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="CAYA Travel, agência de viagens online">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ORG, ensure_ascii=False)}</script>
{faq_ld}
<link rel="icon" href="img/{imgmap['e5f8799a8848e0864b427108afd6ad81'] if 'e5f8799a8848e0864b427108afd6ad81' in imgmap else imgmap['046592293c07d3f8a5d3174cff6bf322']}">
{FONTCSS}
{A11YCSS}
{head_extra}
</head>
<body>
<a class="skip-link" href="#conteudo">Saltar para o conteúdo</a>
<div id="app"></div>
{tpl(name, b, l)}{tpl('Header', comps['Header'][1], comps['Header'][2])}{tpl('Footer', comps['Footer'][1], comps['Footer'][2])}
<script src="runtime.js"></script>
<script>CAYA.mount('{name}', document.getElementById('app'));</script>
<script src="navanim.js"></script>
<script src="scrollfx.js"></script>
</body>
</html>
'''
    open(f'{OUT}/{fn}', 'w', encoding='utf-8').write(html)
print('ok', os.listdir(OUT))
