#!/usr/bin/env python3
"""Build one or more songs: assemble -> render -> (narrate) -> mix -> mp3 + json."""
import sys, os, json, time
import numpy as np
from engine import assemble
from mix import render_music, rms_norm, limiter, compress, trim_tail, place_narration, encode_mp3, load_audio, OUT, SR
from songs import SONGS

def build(song, narrate=True, seed=7):
    t0 = time.time()
    secs = song['build']()
    asm = assemble(secs, seed=seed)
    music = trim_tail(render_music(song['slug'], asm))
    music = compress(rms_norm(music, -20.0))
    music = limiter(rms_norm(music, -16.5), 0.92)
    info = dict(slug=song['slug'], title=song['title'], source=song['source'], style=song['style'],
                markers=[dict(t=round(t, 2), label=l) for t, l in asm['markers']], duration=round(len(music) / SR, 2))
    encode_mp3(music, os.path.join(OUT, f"{song['slug']}-instrumental.mp3"))
    lines = []
    if narrate:
        import narrate as N
        cues = asm['cues']
        for i, (t, text, tags) in enumerate(cues):
            prev = cues[i - 1][1] if i > 0 else None; nxt = cues[i + 1][1] if i + 1 < len(cues) else None
            mp3, meta = N.speak(text, prev=N.TAG.sub('', prev) if prev else None, nxt=N.TAG.sub('', nxt) if nxt else None)
            a = load_audio(mp3) * 0.9
            lines.append(dict(t=t, audio=a, text=meta['display'], words=meta['words']))
        mixed, placed = place_narration(music, lines)
        mixed = limiter(mixed, 0.95)
        encode_mp3(mixed, os.path.join(OUT, f"{song['slug']}.mp3"))
        info['lines'] = [dict(t=round(p['t'], 2), end=round(p['end'], 2), text=p['text'], words=p['words']) for p in placed]
        info['duration'] = round(len(mixed) / SR, 2)
    json.dump(info, open(os.path.join(OUT, f"{song['slug']}.json"), 'w'), indent=1)
    print(f"{song['slug']}: {info['duration']}s, {len(asm['notes'])} notes, {len(lines)} lines, {time.time() - t0:.0f}s", flush=True)
    for m in info['markers']: print(f"   {m['t']:7.2f}  {m['label']}")
    return info

if __name__ == '__main__':
    narrate = '--no-narration' not in sys.argv
    slugs = [a for a in sys.argv[1:] if not a.startswith('--')]
    for s in SONGS:
        if not slugs or s['slug'] in slugs: build(s, narrate=narrate)
