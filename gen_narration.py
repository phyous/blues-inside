"""Pre-generate all narration lines (cached by text) so the music build can mix them in."""
import time
from engine import assemble
from songs import SONGS
import narrate as N, xi
before = xi.credits()[0]
n = 0
for song in SONGS:
    cues = assemble(song['build']())['cues']
    for i, (t, text, tags) in enumerate(cues):
        prev = cues[i - 1][1] if i > 0 else None; nxt = cues[i + 1][1] if i + 1 < len(cues) else None
        mp3, meta = N.speak(text, prev=N.TAG.sub('', prev) if prev else None, nxt=N.TAG.sub('', nxt) if nxt else None)
        n += 1
        print(f"{song['slug']} {i:2d} {meta['words'][-1]['e'] if meta['words'] else '?':>5}s  {meta['display']}", flush=True)
print('lines:', n, 'credits used:', xi.credits()[0] - before)
