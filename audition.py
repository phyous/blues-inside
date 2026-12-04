"""Voice audition: two lines per candidate on eleven_multilingual_v2, mixed over real excerpts of Elise Goes South."""
import os, json, base64, html
import numpy as np
import xi
from mix import load_audio, SR, place_narration, encode_mp3
from master import limiter
CANDS = [
 ('chris', 'iP95p4xoKVk53GoZ742B', 'Chris', 'Premade. Charming, down-to-earth, casual. Mid-range.'),
 ('brian', 'nPczCjzI2devNBz1zQrb', 'Brian', 'Premade. Deep, resonant, comforting. Radio-host weight.'),
 ('eric', 'cjVigY5qzO86Huf0OWal', 'Eric', 'Premade. Smooth, trustworthy, a little classy.'),
 ('will', 'bIHbv24MWmeRgasZH58o', 'Will', 'Premade. Young, relaxed, chill. Lightest of the bunch.'),
 ('chriso', 'O25OBJSCm417f6WHn13t', 'Chris O.', 'Library. Natural, warm, conversational Black American voice, contemporary delivery.'),
 ('marco', 'CXAc4DNZL6wonQQNlNgZ', 'Marco', 'Library. Middle-aged Black professional, slight Southern accent, calm.'),
 ('neil', 'l9tGNEOXywIMjpp2p3gN', 'Neil Junior', 'Library. Smooth, grounded, soulful edge; measured.'),
 ('tyrese', 'rWyjfFeMZ6PxkHqD3wGC', 'Tyrese Tate', 'Library. Young, smooth, slightly raspy; podcast energy.'),
]
LINES = [
 "Vienna, eighteen ten. Beethoven writes a little piece for a girl named Elise. Nobody knows who she was. The letter never got delivered... so it kept traveling.",
 "Same notes up top, I'm not changing a thing. That little trill? B.B. King played it his whole life. Beethoven had it first.",
]
MODEL = 'eleven_multilingual_v2'
SET = {'stability': 0.5, 'similarity_boost': 0.8, 'style': 0.15, 'use_speaker_boost': True}
OUT = 'site/audition/clips'; os.makedirs(OUT, exist_ok=True)
inst = load_audio('out/elise-goes-south-instrumental.mp3')
a = inst[int(3.0 * SR):int(17.0 * SR)].copy(); b = inst[int(58.5 * SR):int(76.0 * SR)].copy()
xf = int(1.0 * SR); a[-xf:] *= np.linspace(1, 0, xf); b[:xf] *= np.linspace(0, 1, xf)
music = np.concatenate([a[:-xf], a[-xf:] + b[:xf], b[xf:]]); music = np.stack([music, music], 1)
before = xi.credits()[0]; rows = []
for slug, vid, name, desc in CANDS:
    clips = []
    for i, text in enumerate(LINES):
        p = f'{OUT}/{slug}-{i}.mp3'
        if not os.path.exists(p):
            r = xi.call(f'/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128', {'text': text, 'model_id': MODEL, 'voice_settings': SET})
            d = json.load(r); open(p, 'wb').write(base64.b64decode(d['audio_base64']))
        clips.append(load_audio(p) * 0.8)
    lines = [dict(t=0.6, audio=clips[0], text=LINES[0], words=[]), dict(t=14.6, audio=clips[1], text=LINES[1], words=[])]
    mixed, placed = place_narration(music, lines)
    encode_mp3(limiter(mixed, 0.95), f'{OUT}/{slug}-mix.mp3')
    rows.append((slug, name, desc)); print('ok', name, flush=True)
print('credits used:', xi.credits()[0] - before)
cards = '\n'.join(f'''<div class="v"><div><b>{html.escape(n)}</b><small>{html.escape(d)}</small></div>
<audio controls preload="none" src="clips/{s}-mix.mp3"></audio><div class="dry"><a href="clips/{s}-0.mp3">line 1 dry</a> · <a href="clips/{s}-1.mp3">line 2 dry</a></div></div>''' for s, n, d in rows)
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Voice audition</title>
<style>body{{font-family:-apple-system,Helvetica,Arial,sans-serif;background:#141210;color:#efe7d6;margin:0 auto;padding:24px 16px 60px;max-width:720px;line-height:1.45}}
h1{{font-size:26px;margin:0 0 6px}} p{{color:#a89d8a;margin:0 0 18px}} .v{{border-top:1px solid #36312a;padding:14px 0}} .v b{{font-size:18px}} .v small{{display:block;color:#a89d8a;margin:2px 0 8px}}
audio{{width:100%}} .dry{{font-size:13px;margin-top:6px}} a{{color:#d2a847}}</style></head><body>
<h1>Voice audition</h1><p>Eight candidates, same two lines, same model (multilingual v2, no stage-direction tags), mixed over the real opening and New Orleans sections of Elise Goes South. Pick one and tell me the name.</p>
{cards}
</body></html>'''
open('site/audition/index.html', 'w').write(page); print('page written')
