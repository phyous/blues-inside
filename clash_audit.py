"""Arrangement sanity: simultaneous semitone clashes between melody (top rh) and accompaniment, range extremes, density."""
import sys
from songs3 import SONGS
from engine import assemble
for s in SONGS:
    if len(sys.argv) > 1 and s['slug'] not in sys.argv[1:]: continue
    secs = s['build'](); asm = assemble(secs)
    notes = asm['notes']; marks = [(t, l) for t, l, *_ in asm['markers']] + [(asm['total'], 'end')]
    print('==', s['slug'])
    for (t0, lab), (t1, _) in zip(marks, marks[1:]):
        seg = [n for n in notes if t0 <= n[0] < t1]
        if not seg or lab == '…': continue
        rh = [n for n in seg if n[4] == 'rh']; acc = [n for n in seg if n[4] in ('lh', 'bs')]
        # melody = top rh note per 50ms slot
        slots = {}
        for t, d, p, v, h in rh: slots.setdefault(int(t * 20), []).append(p)
        mel = {k: max(v) for k, v in slots.items()}
        clashes = 0; checked = 0
        for t, d, p, v, h in acc:
            k = int(t * 20)
            for kk in range(k, k + max(1, int(d * 20))):
                if kk in mel:
                    checked += 1
                    iv = abs(mel[kk] - p) % 12
                    if iv == 1 and v > 50: clashes += 1
        hi = max(n[2] for n in seg); lo = min(n[2] for n in seg)
        dens = len(seg) / max(t1 - t0, 1)
        flag = '  <-- clashy' if checked and clashes / checked > 0.08 else ''
        print(f'   {lab:<28} notes/s {dens:5.1f}  range {lo}-{hi}  semitone clashes {clashes}/{checked}{flag}')
