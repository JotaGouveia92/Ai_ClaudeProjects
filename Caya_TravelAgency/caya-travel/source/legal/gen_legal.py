#!/usr/bin/env python3
"""Gera as páginas legais da CAYA a partir do template 'Página legal' do design system."""
import re, html, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import DOCS, ORDER

OUT = '/home/claude/caya/web/project'
MARK = re.compile(r'^((?:[ivx]+[.)])|(?:[a-e]\))|(?:\d+\.\d+\.)|(?:\d+\.)|•|-)\s+(.*)$')

def inline(t):
    t = html.escape(t, quote=False)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)',
                  lambda m: f'<a href="{m.group(2)}"' + ('' if m.group(2).startswith('mailto:') else ' target="_blank" rel="noopener"') + f'>{m.group(1)}</a>', t)

def blocks(text):
    out, items = [], []
    def flush():
        if items:
            out.append('<ul class="lg-list">' + ''.join(items) + '</ul>'); items.clear()
    for line in text.strip().split('\n'):
        line = line.strip()
        if not line: continue
        m = MARK.match(line)
        if m:
            mk, body = m.group(1), m.group(2)
            sub = ' lg-sub' if re.fullmatch(r'[a-e]\)|-', mk) else ''
            items.append(f'<li class="lg-item{sub}"><span class="lg-mk" aria-hidden="true">{"–" if mk == "-" else html.escape(mk)}</span><span>{inline(body)}</span></li>')
        else:
            flush(); out.append(f'<p>{inline(line)}</p>')
    flush()
    return '\n'.join(out)

def slug(s):
    s = s.lower()
    for a, b in zip('áàâãéêíóôõúç', 'aaaaeeiooouc'): s = s.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:48]

CSS = '''
body{margin:0}
a{color:inherit}
@media (max-width: 900px){.c-nav,.c-head-cta{display:none!important}.c-burger{display:flex!important}}
input::placeholder{color:#6B6455}
.lg-wrap{max-width:1440px;margin:0 auto;box-sizing:border-box;padding:0 clamp(20px,4vw,56px)}
.lg-head{padding-top:clamp(32px,6vw,96px);padding-bottom:clamp(40px,5vw,72px);border-bottom:1px solid #D9CDA9}
.lg-head h1{margin:0;max-width:16ch;font-size:clamp(40px,5.4vw,80px);font-weight:600;line-height:1;letter-spacing:-0.03em;color:#123B1B;text-wrap:balance}
.lg-meta{margin:28px 0 0;display:flex;flex-wrap:wrap;gap:8px 32px;font-size:16px;line-height:1.5;color:#3B4A3E}
.lg-meta span{max-width:62ch}
.lg-body{display:grid;grid-template-columns:minmax(220px,300px) minmax(0,1fr);gap:clamp(40px,7vw,120px);padding-top:clamp(40px,5vw,72px);padding-bottom:clamp(64px,8vw,120px)}
.lg-toc{position:sticky;top:24px;align-self:start;max-height:calc(100vh - 48px);overflow:auto}
.lg-toc ol,.lg-tocm ol{list-style:none;margin:0;padding:0;display:flex;flex-direction:column}
.lg-toc a,.lg-tocm a{display:grid;grid-template-columns:28px 1fr;gap:4px;padding:7px 0;font-size:15px;line-height:1.35;text-decoration:none;color:#3B4A3E;border-radius:6px}
.lg-toc a:hover,.lg-tocm a:hover{color:#123B1B;text-decoration:underline;text-underline-offset:3px}
.lg-toc a span:first-child,.lg-tocm a span:first-child{color:#6E5410;font-variant-numeric:tabular-nums}
.lg-toc-title{margin:0 0 12px;font-size:15px;font-weight:600;color:#123B1B}
.lg-tocm{display:none;margin-bottom:8px;border:1px solid #D9CDA9;border-radius:20px;padding:4px 20px}
.lg-tocm summary{cursor:pointer;padding:14px 0;font-size:16px;font-weight:600;color:#123B1B}
.lg-tocm ol{padding-bottom:12px}
.lg-text{max-width:760px;font-size:17px;line-height:1.7;color:#1F3021}
.lg-text p{margin:0 0 16px}
.lg-text a{color:#123B1B;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px}
.lg-text a:hover{text-decoration-color:#FCAE1A;text-decoration-thickness:2px}
.lg-intro{font-size:19px;line-height:1.65;margin-bottom:8px}
.lg-sec{padding-top:40px;margin-top:40px;border-top:1px solid #D9CDA9;scroll-margin-top:24px}
.lg-sec h2{margin:0 0 20px;display:flex;gap:12px;align-items:baseline;font-size:clamp(22px,2vw,26px);font-weight:600;line-height:1.25;letter-spacing:-0.01em;color:#123B1B}
.lg-sec h2 span{flex:none;font-size:0.75em;font-weight:500;color:#6E5410}
.lg-list{list-style:none;margin:0 0 16px;padding:0;display:flex;flex-direction:column;gap:12px}
.lg-item{display:grid;grid-template-columns:40px 1fr;gap:4px}
.lg-item.lg-sub{margin-left:40px;grid-template-columns:28px 1fr}
.lg-mk{color:#6E5410;font-variant-numeric:tabular-nums}
.lg-date{margin-top:40px;padding-top:24px;border-top:1px solid #D9CDA9;font-size:16px;color:#3B4A3E}
.lg-more{border-top:1px solid #D9CDA9;padding-top:clamp(40px,5vw,64px);padding-bottom:clamp(56px,7vw,96px)}
.lg-more h2{margin:0 0 24px;font-size:clamp(24px,2.4vw,32px);font-weight:600;letter-spacing:-0.02em;color:#123B1B}
.lg-more ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:16px}
.lg-more a{display:flex;justify-content:space-between;align-items:center;gap:16px;min-height:96px;box-sizing:border-box;padding:24px 28px;border-radius:24px;background:#EDE3C6;text-decoration:none;font-size:18px;font-weight:600;line-height:1.3;color:#123B1B;transition:background 300ms ease}
.lg-more a:hover{background:#E3D7B3}
.lg-more a span:last-child{flex:none;width:40px;height:40px;border-radius:50%;background:#123B1B;color:#FBF4E4;display:flex;align-items:center;justify-content:center;transition:transform 300ms cubic-bezier(.16,1,.3,1)}
.lg-more a:hover span:last-child{transform:translateX(4px)}
@media (max-width: 1000px){.lg-body{grid-template-columns:1fr;gap:24px}.lg-toc{display:none}.lg-tocm{display:block}}
@media (max-width: 640px){.lg-text{font-size:16px}.lg-intro{font-size:17px}.lg-item.lg-sub{margin-left:20px}}
'''

def page(key):
    d = DOCS[key]
    secs = []
    for mk, title, text in d['sections']:
        secs.append((mk, title, 's-' + slug(title), text))
    toc_items = ''.join(f'<li><a href="#{sid}"><span>{html.escape(mk)}</span><span>{html.escape(t)}</span></a></li>' for mk, t, sid, _ in secs)
    show_toc = len(secs) >= 3
    toc = (f'<nav class="lg-toc" aria-label="Índice"><p class="lg-toc-title">Índice</p><ol>{toc_items}</ol></nav>') if show_toc else '<div aria-hidden="true"></div>'
    tocm = f'<details class="lg-tocm"><summary>Índice</summary><nav aria-label="Índice"><ol>{toc_items}</ol></nav></details>' if show_toc else ''
    sec_html = '\n'.join(f'<section class="lg-sec" id="{sid}" aria-labelledby="{sid}-t"><h2 id="{sid}-t">' + (f'<span>{html.escape(mk)}</span>' if mk else '') + f'{html.escape(t)}</h2>\n{blocks(text)}\n</section>' for mk, t, sid, text in secs)
    intro = blocks(d['intro']).replace('<p>', '<p class="lg-intro">', 1)
    meta = ''.join(f'<span>{html.escape(x)}</span>' for x in [d['basis'], 'CAYA Travel · RNAVT 13678'] if x)
    date = f'<p class="lg-date">{html.escape(d["date"])}</p>' if d['date'] else ''
    others = ''.join(f'<li><a href="{DOCS[k]["file"]}.dc.html"><span>{html.escape(DOCS[k]["nav"])}</span><span aria-hidden="true">→</span></a></li>' for k in ORDER if k != key)
    return f'''<!doctype html>
<html lang="pt">
<head>
<meta charset="utf-8">
<title>CAYA Travel — {html.escape(d['nav'])}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Sans:ital,wdth,wght@0,75..100,400..700;1,75..100,400..700&amp;display=swap">
<style>{CSS}</style>
</helmet>
<main id="conteudo" tabindex="-1" style="background: #FBF4E4; font-family: 'Instrument Sans', sans-serif; color: #1F3021">
  <dc-import name="Header" theme="light" active="none" hint-size="100%,104px"></dc-import>
  <article aria-labelledby="titulo">
    <header class="lg-wrap"><div class="lg-head">
      <h1 id="titulo">{html.escape(d['title'])}</h1>
      <p class="lg-meta">{meta}</p>
    </div></header>
    <div class="lg-wrap lg-body">
      {toc}
      <div class="lg-text">
        {tocm}
        {intro}
        {sec_html}
        {date}
      </div>
    </div>
  </article>
  <section class="lg-wrap" aria-labelledby="outros"><div class="lg-more">
    <h2 id="outros">Outros documentos</h2>
    <ul>{others}</ul>
  </div></section>
  <dc-import name="Footer" hint-size="100%,900px"></dc-import>
</main>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1440,"height":4000}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''

if __name__ == '__main__':
    for k in ORDER:
        open(f'{OUT}/{DOCS[k]["file"]}.dc.html', 'w', encoding='utf-8').write(page(k))
        print(DOCS[k]['file'])
