#!/usr/bin/env python3
"""Copy card-N.jpg into deploy/public/og/ and write the /cards/ comparison page."""
import os, shutil, html
HERE = os.path.dirname(os.path.abspath(__file__)); DEP = os.path.join(os.path.dirname(HERE), 'deploy', 'public')
ORIGIN = 'https://already-there.agent-alpha.workers.dev'
CARDS = [
 (1, 'Glow columns', 'cx-1', 'Five rows, colour changing in aligned columns.'),
 (2, 'Ribbons', 'cx-2', 'Five ribbons of light, same colour changes, no grid.'),
 (3, 'Close-up', 'cx-3', 'The moment the colour changes, shallow focus.'),
 (4, 'Risograph', 'cx-4', 'Black, red and cobalt ink on paper.'),
 (5, 'Neon glass', 'cx-5', 'Neon tubes on black glass with reflections.'),
]
os.makedirs(os.path.join(DEP, 'og', 'v4'), exist_ok=True); os.makedirs(os.path.join(DEP, 'cards'), exist_ok=True)
rows = []
for n, name, stem, desc in CARDS:
    src = os.path.join(HERE, f'{stem}.jpg')
    if not os.path.exists(src): continue
    shutil.copy(src, os.path.join(DEP, 'og', 'v4', f'card-{n}.jpg'))
    rows.append(f'''<section><img src="/og/v4/card-{n}.jpg" alt="{html.escape(desc)}" loading="lazy" width="1200" height="630">
<div class="meta"><div><span class="n">{n:02d}</span><h2>{html.escape(name)}</h2><p>{html.escape(desc)}</p></div>
<button class="copy" data-url="{ORIGIN}/option/{n}">Copy preview link</button></div></section>''')
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Card options</title><meta name="robots" content="noindex">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght,SOFT@9..144,500..700,0..100&family=Bricolage+Grotesque:opsz,wght@12..96,400..700&family=JetBrains+Mono&display=swap">
<style>:root{{color-scheme:dark}}body{{margin:0;background:#121014;color:#f3ead8;font-family:"Bricolage Grotesque",Arial,sans-serif}}
.wrap{{max-width:980px;margin:0 auto;padding:36px 16px 80px}}h1{{font-family:Fraunces,Georgia,serif;font-size:clamp(32px,6vw,52px);margin:0 0 8px;font-variation-settings:"SOFT" 80}}
.lede{{color:#a99e8b;margin:0 0 34px;max-width:62ch;line-height:1.5}}section{{margin:0 0 42px}}img{{width:100%;height:auto;display:block;border-radius:14px;border:1px solid #2c2730}}
.meta{{display:flex;gap:16px;align-items:flex-start;justify-content:space-between;margin-top:14px;flex-wrap:wrap}}.meta>div{{min-width:0;flex:1}}
.n{{font-family:"JetBrains Mono",monospace;color:#f2a541;font-size:13px;letter-spacing:.1em}}h2{{font-family:Fraunces,Georgia,serif;font-size:26px;margin:2px 0 4px}}p{{margin:0;color:#a99e8b;line-height:1.45}}
.copy{{font:inherit;font-size:14px;color:#121014;background:#f3ead8;border:0;border-radius:999px;padding:10px 16px;cursor:pointer}}.copy.ok{{background:#7fd1a0}}</style></head><body><div class="wrap">
<h1>Card options</h1><p class="lede">What the link looks like when it's shared. Each "preview link" is the same site advertising that card, so pasting it into a draft tweet shows the real card.</p>
{''.join(rows)}</div><script>document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',()=>{{navigator.clipboard.writeText(b.dataset.url).then(()=>{{b.textContent='Copied';b.classList.add('ok');setTimeout(()=>{{b.textContent='Copy preview link';b.classList.remove('ok')}},1600)}}).catch(()=>{{}})}}))</script></body></html>'''
open(os.path.join(DEP, 'cards', 'index.html'), 'w', encoding='utf-8').write(page)
print('gallery:', len(rows), 'cards')
