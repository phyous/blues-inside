"""Performance engine: sections in beats -> humanized, swung, tempo-mapped note events in seconds.
Note = (beat, dur, pitch, vel, hand)  hand in {'rh','lh','dr'}
"""
import math, random, re
import numpy as np
from theory import parse, voice, tones, pitch, root_of, bass_of, third_of, fifth_of, seventh_of, sixth_of

T = 1/3  # triplet eighth

# ---------- compact melody notation ----------
_PN = re.compile(r'^(~?)([A-G][#b]?)(-?\d)(?:/([\dt.]+))?([\^_]*)$')
def _dur(s):
    if s is None: return None
    if s == 't': return T
    if s.endswith('t'): return float(s[:-1]) * T
    return float(s)
def mel(spec, hand='rh', vel=80, start=0.0, default=1.0):
    """'E5/t D#5 E5 B4 D5 C5 A4/2 r/1 (C4 E4 A4)/1 ~C#5 D5' -> notes. '~' = grace note into next, '^' accent, '_' soft.
    Durations persist until changed. 'r' = rest. '|' ignored."""
    from theory import PC
    out = []; b = start; d = default; grace = []
    for tok in spec.replace('|', ' ').split():
        if tok.startswith('('):
            inner, _, rest = tok[1:].partition(')')
            dd = _dur(rest[1:]) if rest.startswith('/') else d
            d = dd
            for pn in inner.split(','):
                m = _PN.match(pn); assert m, pn
                p = PC[m.group(2)] + 12 * (int(m.group(3)) + 1)
                out.append((b, d, p, vel, hand))
            b += d; continue
        if tok.startswith('r'):
            dd = _dur(tok[2:]) if '/' in tok else d
            d = dd; b += d; continue
        m = _PN.match(tok); assert m, tok
        p = PC[m.group(2)] + 12 * (int(m.group(3)) + 1)
        if m.group(1) == '~':
            grace.append(p); continue
        dd = _dur(m.group(4))
        if dd is not None: d = dd
        v = vel + 10 * m.group(5).count('^') - 12 * m.group(5).count('_')
        for i, g in enumerate(grace):
            out.append((b - 0.09 * (len(grace) - i), 0.09, g, v - 14, hand))
        grace = []
        out.append((b, d, p, v, hand)); b += d
    return out

def chords(spec, hand='rh', vel=72, start=0.0, lo=55, hi=76, n=4, roll=0.0):
    """'Am7/2 Dm7/2 | E7/1 F7/1 E7/2' -> voiced chord hits with voice leading."""
    out = []; b = start; prev = None; d = 2.0
    for tok in spec.replace('|', ' ').split():
        sym, dd = _split_dur(tok)
        if dd: d = float(dd)
        if sym == 'r': b += d; continue
        v = voice(sym, lo, hi, n=n, prev=prev); prev = v
        for i, p in enumerate(v):
            out.append((b + roll * i, d, p, vel, hand))
        b += d
    return out

# ---------- progression helpers ----------
def prog(spec):
    """'Am7/4 Dm7/4 E7/2 F7/2' -> [(sym, beats)] (default 4 beats)."""
    out = []; d = 4.0
    for tok in spec.replace('|', ' ').split():
        sym, dd = _split_dur(tok)
        if dd: d = float(dd)
        out.append((sym, d))
    return out
def _split_dur(tok):
    """'E/G#/2' -> ('E/G#', '2'); 'Am7' -> ('Am7', None)"""
    head, _, tail = tok.rpartition('/')
    if _ and tail.replace('.', '', 1).isdigit(): return head, tail
    return tok, None
def prog_len(p): return sum(d for _, d in p)
def chord_at(p, beat):
    b = 0
    for sym, d in p:
        if sym == 'r': b += d; continue
        if b <= beat < b + d: return sym
        b += d
    return p[-1][0]

# ---------- left-hand generators (beats, relative) ----------
def _bass(sym, near=40, lo=31, hi=50): return pitch(bass_of(sym), near, lo, hi)

def walking(p, vel=78, lo=33, hi=52, start=0.0, hand='lh'):
    """Quarter-note walking bass: root, 3rd/5th, 5th/6th, chromatic approach to next root."""
    out = []; b = start; cur = pitch(bass_of(p[0][0]), 40, lo, hi)
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        nxt = p[(i + 1) % len(p)][0]
        r = pitch(bass_of(sym), cur, lo, hi); cur = r
        nr = pitch(bass_of(nxt), r, lo, hi)
        n = int(round(d))
        if n >= 4:
            line = [r, pitch(third_of(sym), r + 3, lo, hi), pitch(fifth_of(sym), r + 6, lo, hi)]
            line += [nr - 1 if nr > r else nr + 1]  # approach
            line += [pitch(sixth_of(sym), r + 8, lo, hi), pitch(fifth_of(sym), r + 6, lo, hi), pitch(third_of(sym), r + 3, lo, hi), nr + 1 if nr >= r else nr - 1][: n - 4]
        elif n == 3: line = [r, pitch(fifth_of(sym), r + 6, lo, hi), nr - 1 if nr > r else nr + 1]
        elif n == 2: line = [r, nr - 1 if nr > r else nr + 1]
        else: line = [r]
        for k, pp in enumerate(line):
            out.append((b + k, 0.95, pp, vel + (4 if k == 0 else 0), hand))
        b += d
    return out

def slow_blues(p, vel=76, start=0.0, hand='lh', stab=True):
    """12/8 slow-blues LH: bass walk R 3 5 6 per bar (one per beat) + soft chord 'push' on the 3rd triplet."""
    out = []; b = start
    for sym, d in p:
        if sym == 'r': b += d; continue
        r = _bass(sym, 38, 31, 48)
        walk = [r, pitch(third_of(sym), r + 3, r, r + 11), pitch(fifth_of(sym), r + 6, r, r + 11), pitch(sixth_of(sym), r + 8, r, r + 11)]
        if '7' in sym or 'm' in sym: walk[3] = pitch(seventh_of(sym), r + 9, r, r + 11) if d >= 4 else walk[3]
        n = int(round(d))
        for k in range(n):
            out.append((b + k, 0.9, walk[k % 4], vel + (5 if k % 4 == 0 else 0), hand))
            if stab:
                for q in voice(sym, 50, 62, n=2, rootless=True): out.append((b + k + 2 * T, 0.3, q, vel - 22, hand))
        b += d
    return out

def stride(p, vel=80, start=0.0, hand='lh', octaves=True, lo_b=31, hi_b=46, swing_walk=True):
    """Stride: bass on 1 & 3 (root/5th alternating, octave), chord on 2 & 4."""
    out = []; b = start; i = 0
    for sym, d in p:
        if sym == 'r': b += d; continue
        r = _bass(sym, 36, lo_b, hi_b); f = pitch(fifth_of(sym), r - 4, lo_b, hi_b + 4)
        n = int(round(d))
        for k in range(n):
            if k % 2 == 0:
                bn = r if (i % 2 == 0 or n < 4) else f
                out.append((b + k, 0.55, bn, vel + 6, hand))
                if octaves: out.append((b + k, 0.55, bn + 12, vel - 6, hand))
                i += 1
            else:
                for q in voice(sym, 50, 64, n=3, rootless=False): out.append((b + k, 0.4, q, vel - 10, hand))
        b += d
    return out

def boogie(p, vel=84, start=0.0, hand='lh', pattern=(0, 0, 7, 7, 9, 9, 10, 10)):
    """Boogie-woogie eighths: R R 5 5 6 6 b7 b7 per bar (octave doubled on beat 1)."""
    out = []; b = start
    for sym, d in p:
        if sym == 'r': b += d; continue
        r = _bass(sym, 36, 31, 45)
        n = int(round(d * 2))
        for k in range(n):
            iv = pattern[k % 8]
            out.append((b + k / 2, 0.45, r + iv, vel + (6 if k % 2 == 0 else -4), hand))
            if k % 8 == 0: out.append((b + k / 2, 0.45, r - 12, vel - 2, hand))
        b += d
    return out

def gospel_lh(p, vel=82, start=0.0, hand='lh', walkups=True):
    """12/8 gospel LH: octave bass on 1 & 3 (root, 5th), chord on 2 & 4, triplet walk-up into the next chord."""
    out = []; b = start
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        r = _bass(sym, 36, 29, 46); f = pitch(fifth_of(sym), r + 6, r, r + 11)
        nxt = p[(i + 1) % len(p)][0]; nr = _bass(nxt, 36, 29, 46)
        n = int(round(d))
        for k in range(n):
            if k % 2 == 0:
                bn = r if k % 4 == 0 else f
                out.append((b + k, 0.9, bn, vel + 6, hand)); out.append((b + k, 0.9, bn + 12, vel - 4, hand))
            else:
                last = (k == n - 1)
                if walkups and last and nr != r:
                    steps = [nr - 3, nr - 2, nr - 1] if nr > r else [nr + 3, nr + 2, nr + 1]
                    for j, s in enumerate(steps): out.append((b + k + j * T, T, s, vel - 2, hand))
                else:
                    for q in voice(sym, 48, 60, n=3, rootless=False): out.append((b + k, 0.6, q, vel - 14, hand))
        b += d
    return out

def second_line(p, vel=82, start=0.0, hand='lh'):
    """New Orleans tresillo bass (eighths 0,3,6 of 8) + chord on the offbeat 'and' of 2 and 4."""
    out = []; b = start
    for i, (sym, d) in enumerate(p):
        if sym == 'r': b += d; continue
        r = _bass(sym, 38, 31, 48); f = pitch(fifth_of(sym), r - 5, 28, 48)
        nxt = p[(i + 1) % len(p)][0]; nr = _bass(nxt, 38, 31, 48)
        n8 = int(round(d * 2))
        for k in range(n8):
            pos = k % 8
            if pos == 0: out.append((b + k / 2, 0.6, r, vel + 8, hand))
            elif pos == 3: out.append((b + k / 2, 0.6, f, vel, hand))
            elif pos == 6: out.append((b + k / 2, 0.45, r if nr == r else (nr - 1 if nr > r else nr + 1), vel + 2, hand))
            elif pos in (3, 7) or pos == 5:
                pass
            if pos in (3, 7):
                for q in voice(sym, 50, 62, n=3, rootless=False): out.append((b + k / 2 + 0.0, 0.3, q, vel - 18, hand))
        b += d
    return out

def comp_rh(p, vel=70, start=0.0, hand='rh', lo=57, hi=76, hits=((0, 1.0), (2, 1.0), (3 + 2 * T, 0.3)), n=4):
    """RH chord comping at given (beat offset within bar, dur) hits. Voice-led."""
    out = []; b = start; prev = None
    for sym, d in p:
        if sym == 'r': b += d; continue
        v = voice(sym, lo, hi, n=n, prev=prev); prev = v
        for off, dd in hits:
            if off < d:
                for q in v: out.append((b + off, dd, q, vel, hand))
        b += d
    return out

def tremolo(sym, beat, beats, vel=84, hand='rh', lo=60, hi=79, rate=6, n=3, prev=None):
    """Gospel tremolo: alternate chord and its octave-up/next-inversion at `rate` notes per beat."""
    v = voice(sym, lo, hi, n=n, prev=prev)
    up = [x + 12 for x in v[:-1]] + [v[-1] + 12] if max(v) + 12 <= 96 else v
    out = []; k = 0; t = beat
    while t < beat + beats - 1e-6:
        src = v if k % 2 == 0 else up
        for q in src: out.append((t, 1.0 / rate * 0.9, q, vel - (0 if k % 2 == 0 else 8) + random.randint(-3, 3), hand))
        t += 1.0 / rate; k += 1
    return out

def drums(pattern, bars, start=0.0, bpb=4, vel=90):
    """GM percussion. 36 kick(stomp) 38 snare 39 clap 42 hat 54 tambourine 82 shaker 41 low tom."""
    out = []
    for bar in range(bars):
        b = start + bar * bpb
        if pattern == 'stomp':          # foot stomp 1 & 3, clap 2 & 4
            out += [(b, .3, 36, vel - 25, 'dr'), (b + 2, .3, 36, vel - 30, 'dr'), (b + 1, .3, 39, vel, 'dr'), (b + 3, .3, 39, vel + 4, 'dr')]
        elif pattern == 'stomp_soft':
            out += [(b, .3, 36, vel - 45, 'dr'), (b + 2, .3, 36, vel - 48, 'dr')]
        elif pattern == 'gospel':       # stomp + clap + tambourine triplets
            out += [(b, .3, 36, vel - 20, 'dr'), (b + 2, .3, 36, vel - 26, 'dr'), (b + 1, .3, 39, vel, 'dr'), (b + 3, .3, 39, vel + 4, 'dr')]
            for k in range(bpb * 3):
                out.append((b + k * T, .2, 54, vel - 40 + (12 if k % 3 == 0 else 0), 'dr'))
        elif pattern == 'shuffle':      # light shaker shuffle + stomp
            out += [(b, .3, 36, vel - 35, 'dr'), (b + 2, .3, 36, vel - 40, 'dr'), (b + 1, .3, 39, vel - 22, 'dr'), (b + 3, .3, 39, vel - 20, 'dr')]
            for k in range(bpb * 3):
                if k % 3 != 1: out.append((b + k * T, .15, 82, vel - 45 + (8 if k % 3 == 0 else 0), 'dr'))
        elif pattern == 'secondline':   # snare 2 & 4 with ghost pushes, bass drum tresillo
            out += [(b, .3, 36, vel - 10, 'dr'), (b + 1.5, .3, 36, vel - 20, 'dr'), (b + 3, .3, 36, vel - 14, 'dr')]
            out += [(b + 1, .3, 38, vel - 4, 'dr'), (b + 3, .3, 38, vel, 'dr'), (b + 2.5, .2, 38, vel - 32, 'dr'), (b + 3.75, .2, 38, vel - 30, 'dr')]
            for k in range(bpb * 2): out.append((b + k / 2, .15, 42, vel - 42 + (8 if k % 2 == 0 else 0), 'dr'))
        elif pattern == 'boogie':
            out += [(b, .3, 36, vel - 12, 'dr'), (b + 2, .3, 36, vel - 16, 'dr'), (b + 1, .3, 39, vel - 6, 'dr'), (b + 3, .3, 39, vel - 2, 'dr')]
            for k in range(bpb * 2): out.append((b + k / 2, .15, 42, vel - 40 + (10 if k % 2 == 0 else 0), 'dr'))
    return out

# ---------- timing ----------
class Section:
    def __init__(self, name, beats, bpm, bpm_end=None, feel='straight', swing=0.62, notes=(), pedal='bar', bpb=4,
                 rit=0.0, gap=0.0, vel_scale=1.0, cues=(), jitter=0.006, lead_in=0.0, label=None,
                 rh_ms=0.0, lh_ms=-4.0, bs_ms=0.0, roll_ms=10.0, perc=(), accel_in=0.0, short=None, tint=None):
        """feel: 'straight' | 'swing8' | 'swing16' | 'triplet' (already on a triplet grid, no swing applied)
        rit: fraction of the final 2 beats' slowdown (0.3 => 30% slower by the end). gap: seconds of hold after the section.
        cues: [(beat, text, tag_dict)] narration cue points (beat relative to section start; may be negative = before)."""
        self.name, self.beats, self.bpm, self.bpm_end = name, beats, bpm, bpm_end or bpm
        self.feel, self.swing, self.notes, self.pedal, self.bpb = feel, swing, list(notes), pedal, bpb
        self.rit, self.gap, self.vel_scale, self.cues, self.jitter, self.lead_in = rit, gap, vel_scale, list(cues), jitter, lead_in
        self.label = label or name
        self.rh_ms, self.lh_ms, self.bs_ms, self.roll_ms, self.perc, self.accel_in = rh_ms, lh_ms, bs_ms, roll_ms, list(perc), accel_in
        self.short = short or self.label
        self.tint = tint

def _swing_beat(b, feel, ratio):
    if feel == 'swing8':
        f = b - math.floor(b)
        if abs(f - 0.5) < 0.02: return math.floor(b) + ratio
    elif feel == 'swing16':
        f = (b * 2) - math.floor(b * 2)
        if abs(f - 0.5) < 0.02: return (math.floor(b * 2) + ratio) / 2
    return b

def assemble(sections, seed=7):
    """-> dict(notes=[(t_sec, dur_sec, pitch, vel, hand)], pedal=[(t, on)], cues=[(t_sec, text, tags)], markers=[(t, label)], total)"""
    rng = random.Random(seed)
    notes, pedal, cues, markers, perc, beats = [], [], [], [], [], []
    t_cursor = 0.0
    for s in sections:
        t_cursor += s.lead_in
        # beat -> seconds map for this section (dense grid)
        grid = np.linspace(0, s.beats, int(s.beats * 48) + 1)
        bpm = s.bpm + (s.bpm_end - s.bpm) * grid / max(s.beats, 1e-9)
        spb = 60.0 / bpm
        if s.rit > 0:
            w = np.clip((grid - (s.beats - 2)) / 2, 0, 1)
            spb = spb * (1 + s.rit * w ** 1.5)
        tt = np.concatenate([[0], np.cumsum(0.5 * (spb[1:] + spb[:-1]) * np.diff(grid))])
        def t_of(b):
            b = _swing_beat(b, s.feel, s.swing)
            return t_cursor + float(np.interp(b, grid, tt, left=tt[0] + (b - grid[0]) * spb[0], right=tt[-1] + (b - grid[-1]) * spb[-1]))
        markers.append((t_cursor, s.label, s.short, s.tint))
        for k in range(int(math.ceil(s.beats))):
            beats.append((t_of(k), 2 if k % s.bpb == 0 else 1))
        # chord roll bookkeeping: notes with same onset & hand get a slight spread (bottom first)
        by_onset = {}
        for n in s.notes: by_onset.setdefault((round(n[0], 3), n[4]), []).append(n)
        offs = {'rh': s.rh_ms, 'lh': s.lh_ms, 'bs': s.bs_ms}
        for key, group in by_onset.items():
            group.sort(key=lambda n: n[2])
            for i, (b, d, p, v, h) in enumerate(group):
                t0 = t_of(b); t1 = t_of(b + d)
                if h != 'dr':
                    t0 += i * (s.roll_ms / 1000) * (1 if len(group) > 2 else 0) + rng.gauss(0, s.jitter) + offs.get(h, 0) / 1000
                    v = v * s.vel_scale + rng.gauss(0, 3.5)
                    if abs(b - round(b)) < 0.01 and int(round(b)) % s.bpb == 0: v += 4
                else:
                    t0 += rng.gauss(0, 0.004)
                notes.append((t0, max(t1 - t0 - 0.01, 0.03), p, max(1, min(127, v)), h))
        for b, name, v in s.perc:
            perc.append((t_of(b) + rng.gauss(0, 0.003), name, max(1, min(127, v * s.vel_scale + rng.gauss(0, 3)))))
        # pedal
        if s.pedal == 'bar':
            for k in range(int(math.ceil(s.beats / s.bpb))):
                pedal.append((t_of(k * s.bpb) + 0.02, True)); pedal.append((t_of(min((k + 1) * s.bpb, s.beats)) - 0.03, False))
        elif s.pedal == 'half':
            for k in range(int(math.ceil(s.beats / (s.bpb / 2)))):
                pedal.append((t_of(k * s.bpb / 2) + 0.02, True)); pedal.append((t_of(min((k + 1) * s.bpb / 2, s.beats)) - 0.03, False))
        elif s.pedal == 'beat':
            for k in range(int(math.ceil(s.beats))):
                pedal.append((t_of(k) + 0.02, True)); pedal.append((t_of(min(k + 1, s.beats)) - 0.03, False))
        elif s.pedal == 'hold':
            pedal.append((t_of(0) + 0.02, True)); pedal.append((t_of(s.beats) + s.gap - 0.05, False))
        for b, text, *rest in s.cues:
            cues.append((t_of(b), text, rest[0] if rest else {}))
        t_cursor = t_of(s.beats) + s.gap
    notes.sort()
    perc.sort(key=lambda x: x[0])
    return dict(notes=notes, pedal=sorted(pedal), cues=sorted(cues, key=lambda c: c[0]), markers=markers, total=t_cursor, perc=perc, beats=beats)

# ---------- score adaptation ----------
def from_score(notes, vel_rh=78, vel_lh=68):
    return [(b, d, p, (vel_rh if h == 'rh' else vel_lh), h) for b, d, p, v, h in notes]
def shape(notes, fn):
    """Apply fn(beat, dur, pitch, vel, hand) -> vel to each note (phrasing/dynamics)."""
    return [(b, d, p, fn(b, d, p, v, h), h) for b, d, p, v, h in notes]
def transpose(notes, n, hand=None):
    return [(b, d, p + (n if hand in (None, h) else 0), v, h) for b, d, p, v, h in notes]
def shift(notes, db):
    return [(b + db, d, p, v, h) for b, d, p, v, h in notes]
def only(notes, hand): return [n for n in notes if n[4] == hand]
def until(notes, b1): return [n for n in notes if n[0] < b1 - 1e-6]
