import sys
from engine import assemble
from songs3 import SONGS
import narrate as N, xi
before = xi.credits()[0]; n = 0
for song in SONGS:
    if len(sys.argv) > 1 and song['slug'] not in sys.argv[1:]: continue
    cues = assemble(song['build']())['cues']
    for i, (t, text, tags) in enumerate(cues):
        mp3, meta = N.speak(text, voice=tags.get('voice', song.get('voice', 'antoine')), settings=tags.get('settings'))
        n += 1
        print(f"{song['slug']:<18} {i:2d} {tags.get('voice', song.get('voice')):<8} {(meta['words'][-1]['e'] if meta['words'] else 0):5.1f}s  {meta['display'][:90]}", flush=True)
print('lines:', n, 'credits used:', xi.credits()[0] - before)
