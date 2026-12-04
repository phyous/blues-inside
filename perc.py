"""Percussion patterns on the sampled kit. Each returns hits [(beat, name, vel)] for `bars` bars from `start`."""
import random
T = 1 / 3

def _fill_snare(b, rng, vel=80):
    """Last-beat fill variants."""
    k = rng.random()
    if k < 0.4: return [(b + 3 + i * 0.25, 'brush', vel - 10 + i * 4) for i in range(4)]
    if k < 0.7: return [(b + 3, 'snare', vel - 6), (b + 3.5, 'snare', vel), (b + 3.75, 'snare', vel + 4)]
    return [(b + 3 + i * T, 'conga', vel - 8 + i * 3) for i in range(3)]

def pattern(style, bars, start=0.0, vel=90, seed=11, bpb=4, intensity=1.0):
    rng = random.Random(seed); out = []
    for bar in range(bars):
        b = start + bar * bpb; last = (bar % 4 == 3)
        j = lambda: rng.randint(-5, 5)
        if style == 'porch':          # delta: foot on the boards
            out += [(b, 'thump', vel - 40 + j()), (b + 2, 'thump', vel - 46 + j())]
        elif style == 'slowblues':    # brushes on 2 & 4, foot on 1 & 3, shaker in triplets (light)
            out += [(b, 'thump', vel - 36 + j()), (b + 2, 'thump', vel - 42 + j()), (b + 1, 'brush', vel - 26 + j()), (b + 3, 'brush', vel - 22 + j())]
            for k in range(bpb * 3):
                if k % 3 != 1: out.append((b + k * T, 'shaker', vel - 52 + (8 if k % 3 == 0 else 0) + j()))
            if last and rng.random() < 0.6: out += [(b + 3 + 2 * T, 'brush', vel - 30)]
        elif style == 'gospel':
            out += [(b, 'stomp', vel - 14 + j()), (b + 2, 'stomp', vel - 20 + j()), (b + 1, 'clap', vel + j()), (b + 3, 'clap', vel + 3 + j())]
            for k in range(bpb * 3): out.append((b + k * T, 'tamb', vel - 44 + (14 if k % 3 == 0 else 0) + j()))
            if intensity > 1.1: out += [(b + 1, 'snare', vel - 18 + j()), (b + 3, 'snare', vel - 16 + j())]
            if last: out += [(b + 3 + 2 * T, 'clap', vel - 4), (b + 3.5, 'tamb_shake', vel - 20)]
        elif style == 'shout':
            out += [(b, 'kick', vel - 8 + j()), (b + 2, 'kick', vel - 12 + j()), (b + 2 + 2 * T, 'kick', vel - 24 + j()),
                    (b + 1, 'clap', vel + 4 + j()), (b + 3, 'clap', vel + 6 + j()), (b + 1, 'snare', vel - 10 + j()), (b + 3, 'snare', vel - 6 + j())]
            for k in range(bpb * 3): out.append((b + k * T, 'tamb', vel - 36 + (16 if k % 3 == 0 else 0) + j()))
            if last: out += _fill_snare(b, rng, vel)
        elif style == 'boogie':       # shuffle: kick 4-on-floor, snare 2&4, hat shuffle, ride
            out += [(b + k, 'kick', vel - 16 + (6 if k % 2 == 0 else 0) + j()) for k in range(4)]
            out += [(b + 1, 'snare', vel - 8 + j()), (b + 3, 'snare', vel - 4 + j())]
            for k in range(bpb * 3):
                if k % 3 != 1: out.append((b + k * T, 'hat', vel - 34 + (10 if k % 3 == 0 else 0) + j()))
            if last and rng.random() < 0.7: out += _fill_snare(b, rng, vel)
        elif style == 'secondline':   # street beat
            out += [(b, 'kick', vel - 6 + j()), (b + 1.5, 'kick', vel - 16 + j()), (b + 3, 'kick', vel - 10 + j())]
            sn = [(0.5, -30), (1, -2), (1.5, -24), (2.5, -14), (3, 0), (3.5, -20), (3.75, -26)]
            out += [(b + o, 'snare', vel + v + j()) for o, v in sn]
            out += [(b + k * 0.5, 'hat', vel - 40 + (8 if k % 2 == 0 else 0) + j()) for k in range(8)]
            out += [(b + 1, 'cowbell', vel - 30 + j()), (b + 2.5, 'cowbell', vel - 34 + j()), (b + 3.5, 'tamb', vel - 30 + j())]
            if last: out += [(b + 2.5 + i * 0.25, 'snare', vel - 22 + i * 6) for i in range(6)]
        elif style == 'ska':
            out += [(b, 'kick', vel - 8 + j()), (b + 2, 'kick', vel - 10 + j()), (b + 1, 'cross', vel + j()), (b + 3, 'cross', vel + 2 + j())]
            out += [(b + k * 0.5, 'hat', vel - 36 + (12 if k % 2 == 1 else 0) + j()) for k in range(8)]
            if last: out += [(b + 3.5, 'snare', vel - 12), (b + 3.75, 'snare', vel - 6)]
        elif style == 'bossa':
            clave = [0, 1.5, 3, 4.5, 6] if bar % 2 == 0 else [0.5, 2, 3.5, 5, 6.5]   # over 2 bars in eighths -> use per bar
            cs = [0, 1.5, 3] if bar % 2 == 0 else [0.5, 2, 3.5]
            out += [(b + o, 'cross', vel - 14 + j()) for o in cs]
            out += [(b, 'kick', vel - 26 + j()), (b + 1.5, 'kick', vel - 34 + j()), (b + 2, 'kick', vel - 28 + j()), (b + 3.5, 'kick', vel - 34 + j())]
            out += [(b + k * 0.5, 'shaker', vel - 38 + (10 if k % 2 == 0 else 0) + j()) for k in range(8)]
            out += [(b + k * 0.5, 'hat', vel - 48 + (6 if k % 2 == 0 else 0) + j()) for k in range(8)]
        elif style == 'montuno':      # 2-3 son clave, conga tumbao, cowbell, guiro, maracas
            if bar % 2 == 0: out += [(b + 1, 'claves', vel - 10 + j()), (b + 2, 'claves', vel - 10 + j())]
            else: out += [(b, 'claves', vel - 8 + j()), (b + 1.5, 'claves', vel - 10 + j()), (b + 3, 'claves', vel - 8 + j())]
            out += [(b + 1, 'conga_tap', vel - 22 + j()), (b + 1.5, 'quinto_tap', vel - 26 + j()), (b + 3, 'conga', vel - 6 + j()), (b + 3.5, 'conga', vel - 2 + j()),
                    (b + 0.5, 'quinto_tap', vel - 30 + j()), (b + 2.5, 'tumba', vel - 12 + j())]
            out += [(b + k, 'cowbell', vel - 24 + (8 if k % 2 == 0 else 0) + j()) for k in range(4)]
            out += [(b, 'guiro_long', vel - 30 + j()), (b + 2, 'guiro_long', vel - 32 + j()), (b + 1, 'guiro', vel - 30), (b + 3, 'guiro', vel - 30)]
            out += [(b + k * 0.5, 'shaker', vel - 36 + (8 if k % 2 == 0 else 0) + j()) for k in range(8)]
            if last: out += [(b + 2 + i * 0.5, 'quinto', vel - 6 + i * 3) for i in range(4)]
        elif style == 'afro68':       # Afro-Cuban 6/8 (bars of 2 dotted-quarter beats): bell pattern over 2 bars, congas, shaker
            bell = [0, 2, 3, 5] if bar % 2 == 0 else [0, 2, 4, 5]
            for e in bell: out.append((b + e * T, 'cowbell', vel - 22 + (8 if e == 0 else 0) + j()))
            out += [(b + 1 * T, 'conga_tap', vel - 28 + j()), (b + 3 * T, 'conga', vel - 10 + j()), (b + 5 * T, 'conga', vel - 6 + j())]
            if bar % 2 == 1: out.append((b, 'tumba', vel - 12 + j()))
            if bar % 4 == 3: out += [(b + 4 * T, 'quinto', vel - 8 + j()), (b + 5 * T, 'quinto', vel - 4 + j())]
            for e in range(6): out.append((b + e * T, 'shaker', vel - 42 + (10 if e in (0, 3) else 0) + j()))
        elif style == 'montuno_lite':   # claves, congas, shaker only
            if bar % 2 == 0: out += [(b + 1, 'claves', vel - 14 + j()), (b + 2, 'claves', vel - 14 + j())]
            else: out += [(b, 'claves', vel - 12 + j()), (b + 1.5, 'claves', vel - 14 + j()), (b + 3, 'claves', vel - 12 + j())]
            out += [(b + 1, 'conga_tap', vel - 26 + j()), (b + 3, 'conga', vel - 10 + j()), (b + 3.5, 'conga', vel - 6 + j()), (b + 2.5, 'tumba', vel - 16 + j())]
            out += [(b + k * 0.5, 'shaker', vel - 40 + (8 if k % 2 == 0 else 0) + j()) for k in range(8)]
        elif style == 'swing':        # ride "ding ding-a-ding", hat 2&4, brushed snare comp, occasional kick
            for k in range(4):
                out.append((b + k, 'ride', vel - 24 + (6 if k % 2 == 0 else 0) + j()))
                if k % 2 == 1: out.append((b + k + 2 * T, 'ride', vel - 32 + j()))
            out += [(b + 1, 'hat', vel - 30 + j()), (b + 3, 'hat', vel - 30 + j())]
            for k in range(8):
                if rng.random() < 0.22: out.append((b + k * 0.5 + (T * 2 - 0.5 if k % 2 else 0), 'brush', vel - 36 + j()))
            if rng.random() < 0.3: out.append((b + rng.choice([0, 2.5, 3.5]), 'kick', vel - 34 + j()))
            if last and rng.random() < 0.5: out += [(b + 3.5, 'snare_off', vel - 20), (b + 3.5 + 2 * T - 0.5, 'snare_off', vel - 16)]
        elif style == 'tango':        # no drums: nothing (keep silence); optional soft rim on 1
            pass
        elif style == 'stride':       # brushes on 2 & 4 only, very light
            out += [(b + 1, 'brush', vel - 30 + j()), (b + 3, 'brush', vel - 28 + j())]
        elif style == 'pop':
            out += [(b, 'kick', vel + j()), (b + 2, 'kick', vel - 2 + j()), (b + 2.5, 'kick', vel - 18 + j()) if bar % 2 else (b + 1.5, 'kick', vel - 20 + j()),
                    (b + 1, 'clap', vel + j()), (b + 3, 'clap', vel + 2 + j()), (b + 1, 'snare', vel - 14 + j()), (b + 3, 'snare', vel - 12 + j())]
            out += [(b + k * 0.5, 'hat', vel - 36 + (10 if k % 2 == 0 else 0) + j()) for k in range(8)]
            if bar % 8 == 0: out.append((b, 'crash', vel - 14))
            if last: out += [(b + 3.5, 'snare', vel - 10), (b + 3.75, 'snare', vel - 2)]
        elif style == 'motown':      # kick 1&3 (+ and of 2), snare 2&4 doubled by tambourine, hats 8ths
            out += [(b, 'kick', vel - 4 + j()), (b + 2, 'kick', vel - 6 + j()), (b + 2.5, 'kick', vel - 20 + j()),
                    (b + 1, 'snare', vel + j()), (b + 3, 'snare', vel + 2 + j()), (b + 1, 'tamb', vel - 8 + j()), (b + 3, 'tamb', vel - 6 + j())]
            out += [(b + k * 0.5, 'hat', vel - 34 + (10 if k % 2 == 0 else 0) + j()) for k in range(8)]
            if last: out += [(b + 3.5, 'snare', vel - 12), (b + 3.75, 'snare', vel - 4)]
        elif style == 'funk':
            out += [(b, 'kick', vel + j()), (b + 1.75, 'kick', vel - 12 + j()), (b + 2.5, 'kick', vel - 8 + j()), (b + 1, 'snare', vel + j()), (b + 3, 'snare', vel + 2 + j())]
            out += [(b + k * 0.25, 'hat', vel - 40 + (12 if k % 2 == 0 else 0) + (6 if k % 4 == 0 else 0) + j()) for k in range(16)]
            out += [(b + 2.5, 'hat_open', vel - 30 + j())]
            if last: out += [(b + 3.5, 'snare', vel - 14), (b + 3.75, 'snare', vel - 4)]
    return [(bt, nm, int(max(1, min(127, v * intensity)))) for bt, nm, v in out]

def pickup(style, b, vel=90):
    """One-beat drum pickup into a new section (placed at beat b, i.e. last beat before the section)."""
    if style in ('shout', 'gospel'): return [(b + i * 0.25, 'snare', vel - 20 + i * 6) for i in range(4)] + [(b + 0.75, 'crash', vel - 10)]
    if style in ('secondline',): return [(b, 'snare', vel - 10), (b + 0.5, 'snare', vel - 6), (b + 0.75, 'snare', vel)]
    if style in ('boogie', 'funk'): return [(b + 0.5, 'snare', vel - 12), (b + 0.75, 'snare', vel - 4)]
    if style == 'montuno': return [(b, 'tumba', vel - 6), (b + 0.5, 'conga', vel), (b + 0.75, 'quinto', vel)]
    if style == 'ska': return [(b + 0.5, 'cross', vel - 6), (b + 0.75, 'snare', vel)]
    if style == 'swing': return [(b + 0.5, 'brush', vel - 16), (b + 0.75, 'snare_off', vel - 10)]
    return []
