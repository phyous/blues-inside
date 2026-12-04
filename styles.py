"""Genre accompaniment generators. Each returns notes (beat, dur, pitch, vel, hand) with hands:
'lh' piano left hand, 'rh' piano right hand (comping), 'bs' contrabass. Percussion is in perc.py."""
import random
from theory import parse, voice, pitch, root_of, bass_of, third_of, fifth_of, seventh_of, sixth_of
from engine import prog, T
import licks

def _bass(sym, near=40, lo=31, hi=50): return pitch(bass_of(sym), near, lo, hi)
def _fifth(sym, r): return pitch(fifth_of(sym), r + 7, r - 5, r + 11)
def _approach(r, nr): return nr - 1 if nr > r else nr + 1

# ---------- Afro-Cuban son montuno ----------
def montuno(p, start=0.0, vel=84, rng=None, bass=True, lh=True, octaves=True):
    """Piano guajeo in octaves on a 2-bar syncopated pattern; tumbao bass; LH anticipated chord on the 'and of 4'."""
    rng = rng or random.Random(3); out = []; b = start; bar = 0
    mask = [[1, 0, 1, 1, 0, 1, 1, 0], [1, 1, 0, 1, 0, 1, 0, 1]]
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        nxt = p[(i + 1) % len(p)][0]
        r, ivs, _ = parse(sym)
        degs = [4 if 4 in ivs else 3, 7, 12, 7 + 12 if rng.random() < 0.5 else 4 + 12, 7, 4 if 4 in ivs else 3]
        n8 = int(round(d * 2)); k8 = 0
        while k8 < n8:
            m = mask[bar % 2]
            for pos in range(8):
                if k8 + pos >= n8: break
                if m[pos]:
                    dg = degs[(pos * 3) % len(degs)]
                    q = pitch((r + dg) % 12, 70, 62, 82)
                    tt = b + (k8 + pos) / 2
                    out.append((tt, 0.42, q, vel + (4 if pos in (0, 3, 6) else -2) + rng.randint(-3, 3), 'rh'))
                    if octaves: out.append((tt, 0.42, q + 12, vel - 6 + rng.randint(-3, 3), 'rh'))
            k8 += 8; bar += 1
        if lh:
            for q in voice(sym, 48, 60, n=3, rootless=False):
                out.append((b + max(d - 0.5, 0), 0.45, q, vel - 18, 'lh')); out.append((b + 1.5, 0.4, q, vel - 22, 'lh'))
        if bass:
            br = _bass(sym, 38, 28, 45); nb = _bass(nxt, br, 28, 45); f = _fifth(sym, br)
            for k in range(int(round(d / 4)) or 1):
                bb = b + k * 4
                if k == 0 and i == 0: out.append((bb, 0.9, br, vel + 2, 'bs'))
                out += [(bb + 2.5, 1.3, f, vel - 2, 'bs'), (bb + 4.0 - 0.0, 0.0001, 0, 0, '__skip')]
                out.append((bb + 3.5 if k < int(round(d / 4)) - 1 else bb + 3.5, 1.0, br if k < int(round(d / 4)) - 1 else nb, vel + 2, 'bs'))
        b += d
    return [n for n in out if n[4] != '__skip']

# ---------- bossa nova ----------
def bossa(p, start=0.0, vel=70, rng=None, bass=True):
    rng = rng or random.Random(4); out = []; b = start; bar = 0; prev = None
    pat = [[0, 1.5, 3], [0.5, 2, 3.5]]        # João-style comping over 2 bars (quarter-beat offsets)
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        nxt = p[(i + 1) % len(p)][0]
        v = voice(sym, 57, 74, n=4, prev=prev); prev = v
        for k in range(int(round(d / 4)) or 1):
            bb = b + k * 4
            for o in pat[bar % 2]:
                for q in v: out.append((bb + o, 0.9 if o in (0, 2) else 0.6, q, vel + rng.randint(-5, 3), 'rh'))
            if bass:
                br = _bass(sym, 36, 28, 45); f = _fifth(sym, br); nb = _bass(nxt, br, 28, 45)
                out += [(bb, 1.4, br, vel + 10, 'bs'), (bb + 1.5, 0.4, br, vel - 6, 'bs'), (bb + 2, 1.4, f, vel + 6, 'bs'), (bb + 3.5, 0.4, _approach(br, nb) if k == int(round(d / 4)) - 1 and nb != br else f, vel - 4, 'bs')]
            bar += 1
        b += d
    return out

# ---------- tango ----------
def tango(p, start=0.0, vel=86, rng=None, bass=True, sincopa=False):
    """Marcato in 4 (or 3-3-2 síncopa): LH octave bass + staccato chords; arrastre (chromatic drag) into beat 1."""
    rng = rng or random.Random(5); out = []; b = start
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        br = _bass(sym, 38, 31, 47); f = _fifth(sym, br); v = voice(sym, 52, 66, n=3, rootless=False)
        n = int(round(d))
        hits = [0, 1.5, 3] if sincopa else list(range(n))
        for k in hits:
            if k >= n: break
            bn = br if k in (0, 1.5) else f
            out += [(b + k, 0.32, bn, vel + (8 if k == 0 else 0), 'lh'), (b + k, 0.32, bn + 12, vel - 4, 'lh')]
            for q in v: out.append((b + k, 0.28, q, vel - 12 + (6 if k == 0 else 0), 'lh'))
            if bass: out.append((b + k, 0.35, bn - 12 if bn - 12 >= 24 else bn, vel + (6 if k == 0 else -2), 'bs'))
        if i < len(p) - 1 and rng.random() < 0.6:   # arrastre into the next chord
            nb = _bass(p[i + 1][0], br, 31, 47)
            for j in range(3): out.append((b + d - 0.75 + j * 0.25, 0.24, nb - 3 + j, vel - 10 + j * 4, 'lh'))
        b += d
    return out

# ---------- ska ----------
def ska(p, start=0.0, vel=80, rng=None, bass=True):
    """Offbeat skank chords (staccato) + walking bass in quarters."""
    rng = rng or random.Random(6); out = []; b = start; prev = None
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        nxt = p[(i + 1) % len(p)][0]
        v = voice(sym, 60, 76, n=3, rootless=False, prev=prev); prev = v
        n = int(round(d))
        for k in range(n):
            for q in v: out.append((b + k + 0.5, 0.22, q, vel + rng.randint(-5, 3), 'rh'))
        br = _bass(sym, 40, 31, 50); nb = _bass(nxt, br, 31, 50)
        line = [br, pitch(third_of(sym), br + 3, br, br + 11), _fifth(sym, br), _approach(br, nb) if nb != br else pitch(sixth_of(sym), br + 8, br, br + 11)][:n]
        for k, q in enumerate(line):
            out.append((b + k, 0.8, q, vel + (6 if k == 0 else 0), 'bs' if bass else 'lh'))
        b += d
    return out

# ---------- swing / bebop ----------
def swing(p, start=0.0, vel=80, rng=None, bass=True, comp=True, lo=33, hi=52):
    """Walking bass (chromatic approaches, occasional skips) + Charleston-style piano comping."""
    rng = rng or random.Random(7); out = []; b = start; prev = None; cur = _bass(p[0][0], 40, lo, hi)
    comp_pats = [[0, 2.5], [1.5, 3], [0.5, 2.5], [1, 2.5, 3.5], [0, 1.5], [2.5], [0.5, 3]]
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        nxt = p[(i + 1) % len(p)][0]
        r = pitch(bass_of(sym), cur, lo, hi); nr = pitch(bass_of(nxt), r, lo, hi)
        n = int(round(d))
        third = pitch(third_of(sym), r + 3, lo, hi); fifth = pitch(fifth_of(sym), r + 6, lo, hi); seventh = pitch(seventh_of(sym), r + 9, lo, hi)
        if n >= 4:
            choices = [[r, third, fifth, _approach(r, nr)], [r, fifth, third, _approach(r, nr)], [r, r + 1 if rng.random() < 0.5 else r - 1, third, fifth if nr != fifth else _approach(fifth, nr)],
                       [r, third, fifth, seventh], [r, seventh, fifth, _approach(r, nr)]]
            line = rng.choice(choices)
            for k in range(4, n): line.append(_approach(line[-1], nr) if k == n - 1 else rng.choice([third, fifth, seventh, r + 12 if r + 12 <= hi else r]))
        elif n == 2: line = [r, _approach(r, nr)]
        else: line = [r]
        cur = line[-1]
        for k, q in enumerate(line):
            out.append((b + k, 0.85 if k % 2 == 0 else 0.7, q, vel + (5 if k % 2 == 0 else -2) + rng.randint(-3, 3), 'bs' if bass else 'lh'))
        if comp:
            v = voice(sym, 55, 70, n=3 if rng.random() < 0.5 else 4, prev=prev); prev = v
            pat = rng.choice(comp_pats)
            for o in pat:
                if o < d:
                    for q in v: out.append((b + o, 0.35 if o % 1 else 0.6, q, vel - 14 + rng.randint(-5, 5), 'lh'))
        b += d
    return out

# ---------- New Orleans second line ----------
def second_line(p, start=0.0, vel=84, rng=None, bass=True):
    rng = rng or random.Random(8); out = []; b = start; prev = None
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        nxt = p[(i + 1) % len(p)][0]
        br = _bass(sym, 38, 31, 48); f = _fifth(sym, br); nb = _bass(nxt, br, 31, 48)
        v = voice(sym, 52, 66, n=3, rootless=False, prev=prev); prev = v
        for k in range(int(round(d / 4)) or 1):
            bb = b + k * 4; lastbar = (k == int(round(d / 4)) - 1)
            tres = [(0, br), (1.5, f), (3, br if not lastbar or nb == br else _approach(br, nb))]
            for o, q in tres:
                out.append((bb + o, 0.6, q, vel + (6 if o == 0 else 0), 'bs' if bass else 'lh'))
                if not bass: out.append((bb + o, 0.6, q - 12 if q - 12 > 28 else q, vel - 6, 'lh'))
            for o in (1.5, 3.5, 2.0 if rng.random() < 0.4 else 0.5):
                for q in v: out.append((bb + o, 0.3, q, vel - 16 + rng.randint(-4, 4), 'lh'))
        b += d
    return out

# ---------- slow blues (12/8) ----------
def slow_blues(p, start=0.0, vel=76, rng=None, bass=False, turnaround_last=True):
    rng = rng or random.Random(9); out = []; b = start
    walks = [[0, 4, 7, 9], [0, 7, 9, 10], [0, 0, 7, 7], [0, 4, 7, 10], [0, 3, 4, 7]]
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        r = _bass(sym, 38, 31, 48); r_, ivs, _ = parse(sym); minor = 3 in ivs
        w = rng.choice(walks)
        if minor: w = [x if x != 4 else 3 for x in w]
        n = int(round(d))
        for k in range(n):
            q = r + w[k % 4]
            out.append((b + k, 0.9, q, vel + (5 if k % 4 == 0 else 0) + rng.randint(-3, 3), 'lh'))
            if bass: out.append((b + k, 0.9, q - 12 if q - 12 >= 24 else q, vel - 4, 'bs'))
            if rng.random() < 0.75:
                for q2 in voice(sym, 50, 62, n=2, rootless=True): out.append((b + k + 2 * T, 0.28, q2, vel - 24 + rng.randint(-4, 4), 'lh'))
        b += d
    return out

def turnaround(sym_I, b, vel=80, hand='lh'):
    """Classic blues turnaround in the last bar: I  I7/3  IV  #IVdim  I/5  V7 (two beats of walk-down then V)."""
    r = root_of(sym_I); out = []
    steps = [(0, [0, 7, 10]), (4, [0, 3, 6]), (5, [0, 4, 7]), (6, [0, 3, 6])]
    for k, (deg, chord) in enumerate(steps):
        base = pitch((r + deg) % 12, 45, 38, 52)
        for c in chord: out.append((b + k * 0.75, 0.6, base + c, vel - 6, hand))
    v = pitch((r + 7) % 12, 40, 33, 47)
    out += [(b + 3, 1.0, v, vel + 4, hand), (b + 3, 1.0, v + 12, vel - 2, hand)]
    return out

# ---------- gospel (12/8) ----------
def gospel(p, start=0.0, vel=82, rng=None, walkups=True, comp=True, bass=False):
    rng = rng or random.Random(10); out = []; b = start; prev = None
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        r = _bass(sym, 36, 29, 46); f = _fifth(sym, r)
        nxt = p[(i + 1) % len(p)][0]; nr = _bass(nxt, 36, 29, 46)
        n = int(round(d))
        for k in range(n):
            if k % 2 == 0:
                bn = r if k % 4 == 0 else f
                out += [(b + k, 0.9, bn, vel + 6, 'lh'), (b + k, 0.9, bn + 12, vel - 4, 'lh')]
                if bass: out.append((b + k, 0.9, bn - 12 if bn - 12 >= 24 else bn, vel, 'bs'))
            else:
                last = (k == n - 1)
                if walkups and last and nr != r and abs(nr - r) <= 7:
                    steps = [nr - 3, nr - 2, nr - 1] if nr > r else [nr + 3, nr + 2, nr + 1]
                    for j, s in enumerate(steps): out.append((b + k + j * T, T, s, vel - 2 + j * 3, 'lh'))
                else:
                    for q in voice(sym, 48, 60, n=3, rootless=False): out.append((b + k, 0.6, q, vel - 14, 'lh'))
        if comp:
            v = voice(sym, 59, 78, n=4, prev=prev); prev = v
            hits = [(0, 1.2), (1 + 2 * T, 0.3), (2, 1.0), (3 + 2 * T, 0.3)] if rng.random() < 0.7 else [(0, 1.0), (2 * T, 0.3), (2, 1.0), (3, 0.6)]
            for o, dd in hits:
                if o < d:
                    for q in v: out.append((b + o, dd, q, vel - 8 + rng.randint(-4, 4), 'rh'))
        b += d
    return out

# ---------- stride ----------
def stride(p, start=0.0, vel=80, rng=None, tenths=True, walk_every=4):
    rng = rng or random.Random(12); out = []; b = start; bar = 0; prev = None
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        nxt = p[(i + 1) % len(p)][0]
        r = _bass(sym, 36, 29, 45); f = _fifth(sym, r); nr = _bass(nxt, 36, 29, 45)
        n = int(round(d))
        v = voice(sym, 50, 64, n=3, rootless=False, prev=prev); prev = v
        if walk_every and bar % walk_every == walk_every - 1 and n >= 4:   # walking bar (chromatic/diatonic quarter notes)
            line = [r, pitch(third_of(sym), r + 3, r, r + 11), f, _approach(f, nr)]
            for k, q in enumerate(line): out += [(b + k, 0.6, q, vel + 2, 'lh'), (b + k, 0.6, q + 12, vel - 8, 'lh')]
        else:
            for k in range(n):
                if k % 2 == 0:
                    bn = r if k % 4 == 0 else f
                    out.append((b + k, 0.5, bn, vel + 6, 'lh'))
                    if tenths and bn + 16 <= 60 and rng.random() < 0.5: out.append((b + k, 0.5, bn + (16 if 4 in parse(sym)[1] else 15), vel - 10, 'lh'))
                    else: out.append((b + k, 0.5, bn + 12, vel - 6, 'lh'))
                else:
                    for q in v: out.append((b + k, 0.38, q, vel - 10 + rng.randint(-4, 4), 'lh'))
        bar += max(1, n // 4); b += d
    return out

# ---------- boogie-woogie ----------
def boogie(p, start=0.0, vel=84, rng=None, bass=False):
    rng = rng or random.Random(13); out = []; b = start
    pats = [(0, 0, 7, 7, 9, 9, 10, 10), (0, 4, 7, 9, 10, 9, 7, 4), (0, 7, 9, 10, 12, 10, 9, 7), (0, 0, 4, 4, 7, 7, 9, 9)]
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        r = _bass(sym, 36, 31, 45); pat = pats[(i // 2) % len(pats)]
        n = int(round(d * 2))
        for k in range(n):
            q = r + pat[k % 8]
            out.append((b + k / 2, 0.45, q, vel + (6 if k % 2 == 0 else -4) + rng.randint(-3, 3), 'lh'))
            if k % 8 == 0: out.append((b + k / 2, 0.45, r - 12 if r - 12 >= 24 else r, vel - 2, 'lh'))
            if bass and k % 2 == 0: out.append((b + k / 2, 0.45, q - 12 if q - 12 >= 24 else q, vel - 2, 'bs'))
        b += d
    return out

# ---------- delta (sparse porch blues) ----------
def delta(p, start=0.0, vel=70, rng=None):
    rng = rng or random.Random(14); out = []; b = start
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        r = _bass(sym, 38, 31, 48); f = _fifth(sym, r)
        n = int(round(d))
        for k in range(n):
            if k % 2 == 0: out.append((b + k, 1.6, r if k % 4 == 0 else f, vel + 4 + rng.randint(-3, 3), 'lh'))
            if k % 4 == 3 and rng.random() < 0.5: out.append((b + k + 2 * T, 0.3, r + 10, vel - 14, 'lh'))     # b7 thumb slide
            if k % 4 == 1 and rng.random() < 0.6:
                for q in voice(sym, 50, 62, n=2, rootless=True): out.append((b + k + 2 * T, 0.3, q, vel - 22, 'lh'))
        b += d
    return out

# ---------- funk / soul vamp ----------
def funk(p, start=0.0, vel=86, rng=None, bass=True):
    rng = rng or random.Random(15); out = []; b = start; prev = None
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        r = _bass(sym, 38, 31, 48); v = voice(sym, 57, 74, n=4, prev=prev); prev = v
        for k in range(int(round(d / 4)) or 1):
            bb = b + k * 4
            bl = [(0, r, 0.3), (0.75, r, 0.2), (1.5, r + 10, 0.2), (1.75, r + 12, 0.2), (2.5, r + 7, 0.2), (3, r, 0.25), (3.5, r + 10, 0.2) if rng.random() < 0.6 else (3.75, r + 11, 0.15)]
            for o, q, dd in bl: out.append((bb + o, dd, q, vel + (8 if o == 0 else 0) + rng.randint(-4, 4), 'bs' if bass else 'lh'))
            for o in (0, 1.5, 2.25, 3.5):
                for q in v: out.append((bb + o, 0.2, q, vel - 12 + rng.randint(-5, 5), 'rh'))
        b += d
    return out


# ---------- Motown (1960s soul) ----------
def motown(p, start=0.0, vel=82, rng=None, bass=True):
    """Syncopated walking-octave bass line, piano chords on the off-beats with a push into beat 3, root on 1."""
    rng = rng or random.Random(16); out = []; b = start; prev = None
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        nxt = p[(i + 1) % len(p)][0]
        r = _bass(sym, 38, 31, 46); f = _fifth(sym, r); nr = _bass(nxt, r, 31, 46)
        th = pitch(third_of(sym), r + 3, r, r + 11); sx = pitch(sixth_of(sym), r + 8, r, r + 11)
        v = voice(sym, 57, 72, n=3, rootless=False, prev=prev); prev = v
        for k in range(int(round(d / 4)) or 1):
            bb = b + k * 4; last = (k == int(round(d / 4)) - 1)
            line = [(0, r, 0.6), (1, r + 12, 0.4), (1.5, f, 0.4), (2, r, 0.6), (2.5, th, 0.4), (3, f, 0.5), (3.5, _approach(f, nr) if last and nr != r else sx, 0.4)]
            for o, q, dd in line: out.append((bb + o, dd, q, vel + (6 if o == 0 else 0) + rng.randint(-3, 3), 'bs' if bass else 'lh'))
            for o, dd in ((0, 0.7), (1.5, 0.3), (2, 0.7), (2.5, 0.3), (3.5, 0.3)):
                for q in v: out.append((bb + o, dd, q, vel - 14 + (4 if o in (0, 2) else 0) + rng.randint(-4, 4), 'lh'))
        b += d
    return out
