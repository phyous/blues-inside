"""Chord symbols -> pitches, voicings, keys."""
import re
PC = {'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11,'B#':0,'E#':5,'Cb':11,'Fb':4}
NAMES = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
QUAL = {
 '': [0,4,7], 'maj': [0,4,7], 'm': [0,3,7], 'min': [0,3,7], 'dim': [0,3,6], 'dim7': [0,3,6,9], 'aug': [0,4,8],
 '7': [0,4,7,10], 'm7': [0,3,7,10], 'maj7': [0,4,7,11], 'm7b5': [0,3,6,10], '6': [0,4,7,9], 'm6': [0,3,7,9],
 '9': [0,4,7,10,14], 'm9': [0,3,7,10,14], 'maj9': [0,4,7,11,14], '13': [0,4,10,14,21], '7#9': [0,4,10,15],
 '7b9': [0,4,10,13], 'sus4': [0,5,7], '7sus4': [0,5,7,10], 'sus2': [0,2,7], 'add9': [0,4,7,14], 'madd9': [0,3,7,14],
 '69': [0,4,7,9,14], 'm69': [0,3,7,9,14], '7b13': [0,4,10,20], 'm11': [0,3,7,10,17], '5': [0,7],
}
def parse(sym):
    """'F#m7b5/A' -> (root_pc, intervals, bass_pc)"""
    m = re.match(r'^([A-G][#b]?)([^/]*)(?:/([A-G][#b]?))?$', sym.strip())
    if not m: raise ValueError(sym)
    root = PC[m.group(1)]; q = m.group(2); bass = PC[m.group(3)] if m.group(3) else root
    if q not in QUAL: raise ValueError(f'unknown quality {q!r} in {sym}')
    return root, QUAL[q], bass

def pitch(pc, near, lo=None, hi=None):
    """Nearest midi pitch with pitch class pc to `near`, clamped to [lo, hi]."""
    p = near + ((pc - near + 6) % 12) - 6
    if lo is not None and p < lo: p += 12 * ((lo - p + 11) // 12)
    if hi is not None and p > hi: p -= 12 * ((p - hi + 11) // 12)
    return p

def tones(sym, lo, hi):
    """All chord tones (pcs) realised as pitches within [lo, hi]."""
    root, ivs, _ = parse(sym)
    pcs = sorted({(root + i) % 12 for i in ivs})
    return [p for p in range(lo, hi + 1) if p % 12 in pcs]

def voice(sym, lo=52, hi=72, top=None, n=4, rootless=None, prev=None):
    """Close voicing with n notes inside [lo,hi]; pick inversion whose top is nearest `top` (or nearest to prev voicing)."""
    root, ivs, _ = parse(sym)
    if rootless is None: rootless = len(ivs) >= 4
    pcs = [(root + i) % 12 for i in ivs]
    if rootless and len(pcs) > 3: pcs = [pc for pc in pcs if pc != root]
    pcs = list(dict.fromkeys(pcs))
    if len(pcs) > n: pcs = (pcs[1:] if root in pcs else pcs)[:n] if len(pcs) - 1 >= n else pcs[:n]
    cands = []
    for t in range(lo, hi + 1):
        if t % 12 not in pcs: continue
        v = [t]; order = sorted(pcs, key=lambda pc: (t % 12 - pc) % 12)  # descending from top by interval
        cur = t
        for pc in order[1:]:
            cur = cur - ((cur - pc) % 12 or 12)
            v.append(cur)
        if min(v) < lo: continue
        v = sorted(v)
        if prev is not None:
            cost = sum(min(abs(a - b) for b in prev) for a in v) + abs(v[-1] - prev[-1]) * 2
        elif top is not None: cost = abs(v[-1] - top)
        else: cost = abs(v[-1] - (lo + hi) / 2)
        cands.append((cost, v))
    cands.sort(key=lambda c: c[0])
    return cands[0][1] if cands else tones(sym, lo, hi)[:n]

def root_of(sym): return parse(sym)[0]
def bass_of(sym): return parse(sym)[2]
def third_of(sym):
    r, ivs, _ = parse(sym); return (r + (3 if 3 in ivs else 4)) % 12
def fifth_of(sym):
    r, ivs, _ = parse(sym); return (r + (6 if 6 in ivs else 8 if 8 in ivs else 7)) % 12
def seventh_of(sym):
    r, ivs, _ = parse(sym); return (r + (11 if 11 in ivs else 10 if 10 in ivs else 9 if 9 in ivs else 10)) % 12
def sixth_of(sym): return (parse(sym)[0] + 9) % 12
