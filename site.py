#!/usr/bin/env python3
"""Generate site/index.html (player page) from out/*.json; copies mp3s into site/audio/."""
import json, os, shutil, html
from songs3 import SONGS
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); SITE = os.path.join(HERE, 'site')
os.makedirs(os.path.join(SITE, 'audio'), exist_ok=True)
PAL = {'elise-goes-south': dict(acc='#f2a541', acc2='#37b8a8'), 'two-am': dict(acc='#a6bdff', acc2='#e8c37a'), 'eight-chords': dict(acc='#ff9ecb', acc2='#7fd1ff'),
       'rent-party': dict(acc='#d9a441', acc2='#d0573a'), 'four-notes': dict(acc='#e9e6f0', acc2='#ff5e8a')}
def short(label):
    s = label.split(':')[0].split(',')[0].strip()
    return {'2 a.m.': '2 a.m.'}.get(s, s).replace('2 a.m. ', '')
tracks = []
for s in SONGS:
    info = json.load(open(os.path.join(OUT, s['slug'] + '.json')))
    for suffix in ('', '-instrumental'):
        if not os.path.exists(os.path.join(OUT, f"{s['slug']}{suffix}.mp3")): continue
        shutil.copy(os.path.join(OUT, f"{s['slug']}{suffix}.mp3"), os.path.join(SITE, 'audio', f"{s['slug']}{suffix}.mp3"))
    markers = [dict(t=m['t'], label=m['label'], short=m.get('short') or short(m['label']), tint=m.get('tint')) for m in info['markers']]
    tracks.append(dict(slug=s['slug'], title=s['title'], source=s['source'], style=s['style'], story=s.get('story', ''), duration=info['duration'],
                       markers=markers, pal=PAL.get(s['slug'], PAL['elise-goes-south']),
                       lines=[dict(t=l['t'], end=l['end'], text=l['text'], words=[[w['w'], w['s'], w['e']] for w in l['words']]) for l in info.get('lines', [])],
                       notes=info.get('notes', []), perc=info.get('perc', []), beats=info.get('beats', []), loud=info.get('loud', [])))
DATA = json.dumps(tracks, ensure_ascii=False)
TEMPLATE = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
page = TEMPLATE.replace('/*__DATA__*/null', DATA)
open(os.path.join(SITE, 'index.html'), 'w', encoding='utf-8').write(page)
ORIGIN = 'https://already-there.agent-alpha.workers.dev'
CARD = os.environ.get('CARD', '1')          # which /og/card-N.jpg the root page advertises
DESC = "Five songs you know by heart, taken somewhere they don't belong."
ALT = 'Cover art for The Blues Was Already There: five famous melodies, each taken somewhere new.'
HEAD = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        f'<link rel="canonical" href="{ORIGIN}/">'
        '<meta property="og:type" content="website"><meta property="og:site_name" content="The Blues Was Already There">'
        f'<meta property="og:url" content="{ORIGIN}/"><meta property="og:title" content="The Blues Was Already There"><meta property="og:description" content="{DESC}">'
        f'<meta property="og:image" content="{ORIGIN}/og/v4/card-{CARD}.jpg"><meta property="og:image:width" content="2400"><meta property="og:image:height" content="1260"><meta property="og:image:alt" content="{ALT}">'
        f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="The Blues Was Already There"><meta name="twitter:description" content="{DESC}">'
        f'<meta name="twitter:image" content="{ORIGIN}/og/v4/card-{CARD}.jpg"><meta name="twitter:image:alt" content="{ALT}">'
        '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}</style>')
dep = os.path.join(HERE, 'deploy', 'public'); os.makedirs(os.path.join(dep, 'audio'), exist_ok=True)
open(os.path.join(dep, 'index.html'), 'w', encoding='utf-8').write(HEAD + page)
for f in os.listdir(os.path.join(dep, 'audio')): os.remove(os.path.join(dep, 'audio', f))
for f in os.listdir(os.path.join(SITE, 'audio')): shutil.copy(os.path.join(SITE, 'audio', f), os.path.join(dep, 'audio', f))
open(os.path.join(dep, '.assetsignore'), 'w').write('*.zip\n')
total = sum(t['duration'] for t in tracks)
print('site/index.html written;', len(tracks), 'tracks,', f'{total/60:.1f} min total;', sum(os.path.getsize(os.path.join(SITE, "audio", f)) for f in os.listdir(os.path.join(SITE, "audio"))) // 1024 // 1024, 'MB audio')
