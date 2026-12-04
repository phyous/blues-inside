"""Lick and line generators relative to a chord. All return notes in beats (relative), hand 'rh'."""
import random
from theory import parse, pitch, third_of, fifth_of, seventh_of, root_of
from perf import SCALES, scale_pitches
T = 1 / 3

def _near(root_pc, degree, near, lo=55, hi=90):
    return pitch((root_pc + degree) % 12, near, lo, hi)

def blues_lick(sym, b, beats=2.0, near=76, vel=84, rng=None):
    """Triplet-feel minor-blues licks; returns notes within [b, b+beats)."""
    rng = rng or random; r = root_of(sym)
    shapes = [  # (degree, dur in triplets) ; -1 = rest
        [(10, 1), (7, 1), (5, 1), (3, 1), (0, 3)],
        [(3, 1), (4, 2), (0, 1), (10, 2)],              # b3->3 bend then root, b7
        [(7, 1), (6, 1), (5, 1), (3, 2), (0, 1)],       # 5 b5 4 b3 1
        [(0, 1), (3, 1), (5, 1), (6, 1), (7, 2)],       # up the blues scale
        [(12, 2), (10, 1), (7, 1), (5, 1), (3, 1)],     # from the octave down
        [(3, 1), (4, 1), (7, 1), (9, 1), (12, 2)],      # gospel-ish b3 3 5 6 8
    ]
    sh = rng.choice(shapes); out = []; t = b; cur = near
    for deg, dur in sh:
        if t >= b + beats - 1e-6: break
        p = _near(r, deg, cur, 55, 92); cur = p
        d = dur * T
        if deg == 4 and rng.random() < 0.7: out.append((t - 0.08, 0.08, p - 1, vel - 16, 'rh'))   # b3 grace into the 3rd
        out.append((t, min(d, b + beats - t) * 0.95, p, vel + rng.randint(-6, 4), 'rh')); t += d
    return out

def gospel_run(sym, b, beats=1.0, p0=60, p1=84, vel=86, rng=None, down=False):
    """Major-pentatonic / gospel run up (or down) ending on a chord tone."""
    r = root_of(sym); ps = scale_pitches(r, 'gospel', min(p0, p1), max(p0, p1))
    if down: ps = ps[::-1]
    out = []
    for i, p in enumerate(ps):
        x = i / max(len(ps) - 1, 1); out.append((b + beats * x, beats / len(ps) * 1.15, p, vel + int(8 * x) + (rng or random).randint(-3, 3), 'rh'))
    return out

def boogie_riff(sym, b, vel=86, rng=None):
    """One bar (4 beats, swing 8ths) of right-hand boogie: 1 b3 3 5 6 b7 6 5 or chord chops."""
    rng = rng or random; r = root_of(sym); out = []
    if rng.random() < 0.5:
        degs = [0, 3, 4, 7, 9, 10, 9, 7]
        for k, dg in enumerate(degs): out.append((b + k / 2, 0.42, _near(r, dg, 72, 60, 84), vel + (4 if k % 2 == 0 else -4), 'rh'))
    else:   # chord chops: 3rd+5th / 3rd+6th alternating (the Pinetop sound)
        for k in range(8):
            top = 9 if k % 4 in (2, 3) else 7
            for dg in (4, top): out.append((b + k / 2, 0.3, _near(r, dg, 72, 60, 84), vel - 6 + (6 if k % 2 == 0 else 0), 'rh'))
    return out

def bebop_line(prog, start=0.0, lo=60, hi=86, vel=82, density=0.8, rng=None, swing_grid=0.5):
    """Stochastic bebop line over a progression: chord tones on strong beats, scale/chromatic steps and enclosures between."""
    rng = rng or random; out = []; b = start; cur = rng.randint(lo + 6, hi - 10)
    for sym, d in prog:
        r, ivs, _ = parse(sym); q = 'mixo' if 10 in ivs and 4 in ivs else 'dorian' if 3 in ivs else 'major'
        ctones = sorted({(r + i) % 12 for i in ivs}); sc = scale_pitches(r, q, lo, hi)
        n8 = int(round(d / swing_grid)); k = 0
        phrase_rest = rng.random() < 0.25
        while k < n8:
            t = b + k * swing_grid
            if phrase_rest and k < 2: k += 1; continue
            if rng.random() > density: k += 1; continue
            strong = (k % 2 == 0)
            if strong and rng.random() < 0.6:
                cands = [p for p in range(cur - 5, cur + 6) if p % 12 in ctones and lo <= p <= hi] or [cur]
                cur = rng.choice(cands)
            else:
                step = rng.choice([-2, -1, 1, 2, -1, 1]); near = [p for p in sc if lo <= p <= hi]
                if rng.random() < 0.3: cur = cur + step  # chromatic
                else:
                    idx = min(range(len(near)), key=lambda i: abs(near[i] - cur)); cur = near[max(0, min(len(near) - 1, idx + step))]
            dur = swing_grid * (0.9 if rng.random() < 0.8 else 1.9)
            out.append((t, dur, cur, vel + (3 if strong else -3) + rng.randint(-4, 4), 'rh'))
            k += 1 if dur < swing_grid * 1.5 else 2
            if rng.random() < 0.08: k += rng.randint(1, 3)   # breath
        b += d
    return out

def enclosure(target, b, vel=80):
    return [(b - 0.5, 0.24, target + 1, vel - 8, 'rh'), (b - 0.25, 0.24, target - 1, vel - 8, 'rh')]

def montuno_fill(sym, b, vel=88):
    r = root_of(sym); out = []
    for k, dg in enumerate([0, 4, 7, 12, 7, 4]):
        p = _near(r, dg, 72, 60, 88); out += [(b + k / 2, 0.4, p, vel, 'rh'), (b + k / 2, 0.4, p + 12, vel - 6, 'rh')]
    return out
