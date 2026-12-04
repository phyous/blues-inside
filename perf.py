"""Performance shaping: phrasing dynamics, melody lift, articulation, ornaments, octaves, runs."""
import math, random
from theory import parse, pitch, tones

def phrase_arc(notes, phrase_beats=8, depth=12, peak=0.62, hand=None):
    """Velocity arc within each phrase: rises to `peak` of the phrase then falls."""
    out = []
    for b, d, p, v, h in notes:
        if hand and h != hand: out.append((b, d, p, v, h)); continue
        x = (b % phrase_beats) / phrase_beats
        w = math.sin(math.pi * min(x / peak, 1.0) * 0.5) if x < peak else math.cos(math.pi * (x - peak) / (1 - peak) * 0.5)
        out.append((b, d, p, v + depth * (w - 0.5), h))
    return out

def melody_lift(notes, amount=10, others=-3, hand='rh'):
    """Top note at each RH onset is the melody: lift it, soften the rest."""
    by = {}
    for n in notes:
        if n[4] == hand: by.setdefault(round(n[0], 3), []).append(n[2])
    out = []
    for b, d, p, v, h in notes:
        if h == hand:
            top = max(by[round(b, 3)]); out.append((b, d, p, v + (amount if p == top else others), h))
        else: out.append((b, d, p, v, h))
    return out

def articulate(notes, factor=0.6, hand=None, min_dur=0.08):
    return [(b, max(min_dur, d * factor) if (hand is None or h == hand) else d, p, v, h) for b, d, p, v, h in notes]

def accent(notes, pred, amount=8):
    return [(b, d, p, v + (amount if pred(b, d, p, v, h) else 0), h) for b, d, p, v, h in notes]

def octaves(notes, hand='rh', below=True, vel_off=-8, pred=None):
    out = []
    for n in notes:
        out.append(n)
        if n[4] == hand and (pred is None or pred(n)): out.append((n[0], n[1], n[2] + (-12 if below else 12), n[3] + vel_off, hand))
    return out

def grace(notes, pred, semis=-1, hand='rh', vel_off=-14, length=0.08):
    out = []
    for n in notes:
        if n[4] == hand and pred(n): out.append((n[0] - length, length, n[2] + semis, n[3] + vel_off, hand))
        out.append(n)
    return out

def trill(p, b, beats, rate=8, vel=80, hand='rh', upper=1):
    out = []; k = 0; t = b
    while t < b + beats - 1e-6:
        out.append((t, 1 / rate * 0.95, p + (upper if k % 2 else 0), vel + random.randint(-4, 2), hand)); t += 1 / rate; k += 1
    return out

SCALES = {
 'major': [0, 2, 4, 5, 7, 9, 11], 'minor': [0, 2, 3, 5, 7, 8, 10], 'dorian': [0, 2, 3, 5, 7, 9, 10], 'mixo': [0, 2, 4, 5, 7, 9, 10],
 'blues': [0, 3, 5, 6, 7, 10], 'minpent': [0, 3, 5, 7, 10], 'majpent': [0, 2, 4, 7, 9], 'gospel': [0, 2, 3, 4, 7, 9], 'chrom': list(range(12)),
 'bebop_dom': [0, 2, 4, 5, 7, 9, 10, 11], 'harmminor': [0, 2, 3, 5, 7, 8, 11],
}
def scale_pitches(root_pc, scale, lo, hi):
    s = SCALES[scale]; return [p for p in range(lo, hi + 1) if (p - root_pc) % 12 in s]

def run(root_pc, scale, p0, p1, b, beats, vel=84, hand='rh', accel=False):
    """Scalar run from p0 to p1 spread evenly over `beats` (gliss-like when fast)."""
    ps = scale_pitches(root_pc, scale, min(p0, p1), max(p0, p1))
    if p1 < p0: ps = ps[::-1]
    if not ps: return []
    out = []
    for i, p in enumerate(ps):
        x = i / max(len(ps) - 1, 1)
        t = b + beats * (x ** 1.35 if accel else x)
        out.append((t, beats / len(ps) * 1.1, p, vel + int(10 * x) + random.randint(-3, 3), hand))
    return out

def gliss(p0, p1, b, beats, vel=78, hand='rh'):
    return run(0, 'chrom', p0, p1, b, beats, vel, hand, accel=True)
