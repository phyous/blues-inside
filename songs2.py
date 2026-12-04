"""v2: five genre journeys, each with its own narrative frame. Builders return engine.Section lists."""
import random
import score as S
from engine import Section, mel, chords, prog, prog_len, tremolo, comp_rh, from_score, shift, only, until, transpose, T
from theory import PC, voice, root_of, pitch
import styles, perc, licks
from perf import phrase_arc, melody_lift, articulate, octaves, grace, trill, run, gliss, accent

# ---------- helpers ----------
def retime(notes, f, vel=None, hand=None):
    out = []
    for b, d, p, v, h in notes:
        nb = f(b); nd = max(f(b + d) - nb, 0.1); out.append((nb, nd, p, vel if vel is not None else v, hand or h))
    return out
def pick(notes, hand): return [n for n in notes if n[4] == hand]
def between(notes, b0, b1): return [n for n in notes if b0 - 1e-6 <= n[0] < b1 - 1e-6]
def hold(notes, b, extra): return [(bb, d + (extra if abs(bb - b) < 1e-6 else 0), p, v, h) for bb, d, p, v, h in notes]
def velmap(notes, fn): return [(b, d, p, fn(b, p, h), h) for b, d, p, v, h in notes]
def syncopate(notes, bpb=4, amount=0.5):
    out = []
    for b, d, p, v, h in notes:
        if abs(b - round(b)) < 1e-6 and int(round(b)) % bpb in (1, 3): out.append((b - amount, d + amount, p, v + 4, h))
        else: out.append((b, d, p, v, h))
    return out
def chord(names, b, d, vel=80, hand='rh'):
    return [(b, d, PC[n[:-1]] + 12 * (int(n[-1]) + 1), vel, hand) for n in names]
def lay(notes, amount=8, hand='rh'):   # velocity scaling for a layer
    return [(b, d, p, v + amount, h) for b, d, p, v, h in notes if h == hand] + [n for n in notes if n[4] != hand]
def classical(notes, vel_rh=78, vel_lh=62, phrase=8, depth=12):
    n = from_score(notes, vel_rh, vel_lh)
    n = melody_lift(n, 8, -2); n = phrase_arc(n, phrase, depth)
    return n
def cue(b, text, voice=None, **kw):
    d = dict(kw)
    if voice: d['voice'] = voice
    return (b, text, d)

# =====================================================================================
# 1. Für Elise  ->  "Elise Goes South"  (Vienna → Havana → New Orleans → church → home)
# =====================================================================================
def build_elise():
    rng = random.Random(21)
    sc = S.load('fur_Elise_WoO59.mid'); top = S.top_line(sc)
    secs = []
    cl = classical(hold(between(sc, 0, 33.5), 33.0, 2.5), 78, 60, phrase=6, depth=14)
    secs.append(Section('vienna', 33.5, 104, 100, notes=cl, pedal='half', bpb=1.5, rit=0.5, gap=0.9, lead_in=3.0, jitter=0.004, roll_ms=6, label='Vienna, 1810',
        cues=[cue(-5.0, "Beethoven wrote this for a girl named Elise. Nobody knows who she was, and he never gave it to her. So let's take it somewhere."),
              cue(14.0, "Those two notes at the start, going back and forth. Remember them. They're about to travel.")]))
    # --- hinge: fermata on A minor, conga pickup
    hinge = chord(['A2', 'E3', 'A3', 'C4', 'E4'], 0, 3.0, 62, 'lh') + chord(['A4'], 0, 3.0, 70)
    secs.append(Section('hinge1', 3, 96, 96, notes=hinge, pedal='hold', perc=perc.pickup('montuno', 2, 92), gap=0.0, label='…',
        cues=[cue(-0.2, "First stop, Havana.")]))
    # --- Havana: montuno. The A section on an eighth grid (3-beat phrases over a 4/4 clave = hemiola), then the guajeo, then the head
    f8 = lambda b: (b - 0.5) * 2
    pH = prog('Am7/3 Am7/3 E7/3 Am7/3 Am7/3 Am7/3 E7/3 Am7/3 Am7/4 Dm7/4 E7/4 Am7/4 Am7/4 Am7/4')
    acc = styles.montuno(pH, vel=80, rng=rng)                       # rh guajeo + lh + bs
    guajeo_rh = [n for n in acc if n[4] == 'rh']; rest = [n for n in acc if n[4] != 'rh']
    melH = retime(between(top, 0, 12), f8, vel=90)                 # 24 beats: the whole A section
    melH += [n for n in retime(between(top, 0, 12), lambda b: f8(b) + 40, vel=94) if n[0] < 46.5]
    melH = octaves(melH, below=True, vel_off=-6, pred=lambda n: n[1] >= 0.9)
    nH = rest + [n for n in guajeo_rh if 24 <= n[0] < 40] + melH
    nH += licks.montuno_fill('E7', 46, vel=92)
    nH += run(9, 'minor', 64, 88, 23.0, 1.0, vel=84, accel=True) + run(9, 'minor', 88, 64, 39.0, 1.0, vel=84)
    pH_perc = perc.pattern('montuno', 12, vel=88, seed=1)
    secs.append(Section('havana', 48, 100, 102, feel='straight', notes=nH, pedal='beat', perc=pH_perc, bs_ms=-10, lh_ms=-6, rh_ms=0, jitter=0.005, label='Havana: montuno',
        cues=[cue(9.0, "Same tune. Now it's a Cuban dance band. Feel the bass pulling you forward? That's Havana.")]))
    # --- bridge: E7 tremolo, tempo drops, blues run down into New Orleans
    br = tremolo('E7', 0, 3, vel=84, lo=64, hi=81) + run(9, 'blues', 88, 57, 3.0, 1.5, vel=84) + chord(['E2', 'E3', 'G#3', 'D4'], 0, 4.5, 70, 'lh')
    secs.append(Section('bridge1', 4.5, 100, 64, notes=br, pedal='hold', gap=0.3, label='…', cues=[cue(-0.5, "Slow it down. New Orleans, midnight.")]))
    # --- New Orleans: slow blues 12/8
    f12 = lambda b: (b - 0.5) * 4 / 3
    pN = prog('Am7 Am7 Dm7 Dm7 Am7 Am7 F7 E7')
    nN = styles.slow_blues(pN, vel=74, rng=rng); nN = [n for n in nN if n[0] < 28] + styles.turnaround('Am7', 28, vel=78)
    def motif12(at, vel=86):
        m = retime(between(top, 0, 12), lambda b, at=at: f12(b) + at, vel=vel)
        return grace(m, lambda n: n[2] == 69 and n[1] > 0.5, semis=-2, vel_off=-14)
    nN += motif12(0) + [n for n in motif12(16, 90) if n[0] < 28]
    nN += trill(76, 8, 1.6, rate=9, vel=88, upper=-1) + licks.blues_lick('Dm7', 9.7, 2.3, near=79, vel=86, rng=rng)
    nN += licks.blues_lick('Am7', 12, 2, near=81, vel=84, rng=rng) + licks.blues_lick('Am7', 14, 2, near=74, vel=82, rng=rng)
    nN += licks.blues_lick('F7', 24, 2, near=80, vel=88, rng=rng) + licks.blues_lick('E7', 26, 2, near=76, vel=86, rng=rng)
    nN += comp_rh(prog('r/8 Dm7/4 Dm7/4 r/8 F7/4 E7/4'), vel=58, lo=57, hi=72, hits=((2 * T, 0.3), (1 + 2 * T, 0.3), (3 + 2 * T, 0.3)))
    nN = melody_lift(nN, 6, -4)
    secs.append(Section('nola', 32, 62, 64, feel='triplet', notes=nN, pedal='half', perc=perc.pattern('slowblues', 8, vel=84, seed=2), rh_ms=22, lh_ms=-2, jitter=0.009, label='New Orleans: slow blues',
        cues=[cue(5.0, "That little wobble in the melody? B.B. King made a whole career out of it. Beethoven had it first."),
              cue(25.5, "Hear the sad chord, then the pull back home? That's the blues. Beethoven just didn't have a name for it.")]))
    # --- church: A major gospel, motif in octaves; then shout
    pG = prog('A/2 A/C#/2 D/2 D#dim7/2 A/E/2 F#m7/2 Bm7/2 E7/2 A/2 A7/2 D/2 D#dim7/2 A/E/2 E7/2 A/2 E7/2')
    nG = styles.gospel(pG, vel=82, rng=rng)
    nG = [n for n in nG if not (n[4] == 'rh' and n[2] > 74)]
    melG = retime(between(top, 0, 12), lambda b: f12(b) + 0, vel=96); melG += retime(between(top, 0, 12), lambda b: f12(b) + 16, vel=100)
    melG = transpose(melG, 12); melG = octaves(melG, below=True, vel_off=-4)
    nG += melG + licks.gospel_run('A', 14.0, 1.6, 57, 88, vel=90, rng=rng) + licks.gospel_run('E7', 30.0, 1.6, 59, 88, vel=92, rng=rng)
    secs.append(Section('church', 32, 90, 94, feel='triplet', notes=nG, pedal='half', perc=perc.pattern('gospel', 8, vel=86, seed=3), rh_ms=8, lh_ms=-6, label='Sunday morning',
        cues=[cue(-1.2, "Last stop. Sunday morning."), cue(17.0, "Clap on two and four. Elise has found religion.")]))
    pS = prog('A/2 A/C#/2 D/2 D#dim7/2 A/E/2 F#m7/2 Bm7/2 E7/2 A/2 A7/2 D/2 D#dim7/2 A/E/2 E7/2 A/2 A/2')
    nS = styles.gospel(pS, vel=88, rng=rng, comp=False) + perc.pattern('shout', 0)  # perc separately
    for k, (sym, d) in enumerate(pS): nS += tremolo(sym, k * 2, 2, vel=86 + (6 if k >= 12 else 0), lo=62, hi=84)
    melS = transpose(retime(between(top, 0, 12), lambda b: f12(b), vel=104), 12); melS += transpose(retime(between(top, 0, 12), lambda b: f12(b) + 16, vel=106), 12)
    nS += octaves(melS, below=True, vel_off=-4)
    nS += gliss(52, 96, 30.0, 1.5, vel=90)
    secs.append(Section('shout', 32, 96, 100, feel='triplet', notes=nS, pedal='half', perc=perc.pattern('shout', 8, vel=92, seed=4), label='Shout',
        ))
    # --- home
    tail = classical(between(sc, 0, 12), 68, 52, phrase=6, depth=10) + chord(['A2', 'E3', 'A3', 'C4', 'E4', 'B4'], 12, 5, vel=60)
    secs.append(Section('home', 17, 96, 72, notes=tail, pedal='hold', bpb=1.5, rit=0.6, gap=2.0, lead_in=1.0, jitter=0.004, label='Home',
        cues=[cue(0.4, "And then it comes home. Same notes. They've just been places.")]))
    return secs

# =====================================================================================
# 2. Moonlight Sonata  ->  "2 A.M."  (late-night radio: Vienna → Buenos Aires → Clarksdale → dawn)
# =====================================================================================
CSM = ['G#3', 'C#4', 'E4']
def moon(bars, vel_arp=58, vel_mel=78):
    out = []; b = 0
    for bass, arps, melody in bars:
        n = len(arps)
        for bn in bass: out += chord([bn], b, n, vel=vel_arp - 2, hand='lh')
        for k, tri in enumerate(arps):
            for j, nm in enumerate(tri): out += chord([nm], b + k + j * T, T * 0.95, vel=vel_arp - (0 if j == 0 else 6), hand='rh')
        if melody: out += mel(melody, vel=vel_mel, start=b)
        b += n
    return out, b
MOON_BARS = [
    (['C#2', 'C#3'], [CSM] * 4, None), (['B1', 'B2'], [CSM] * 4, None),
    (['A1', 'A2'], [['A3', 'C#4', 'E4']] * 2, None), (['F#1', 'F#2'], [['A3', 'D4', 'F#4']] * 2, None),
    (['G#1', 'G#2'], [['G#3', 'B#3', 'F#4']] * 2 + [CSM] * 2, None),
    (['C#2', 'C#3'], [['E3', 'G#3', 'C#4']] * 3 + [CSM], 'r/3 G#4/0.75 G#4/0.25'),
    (['B#1', 'B#2'], [['G#3', 'D#4', 'F#4']] * 4, 'G#4/3 G#4/0.75 G#4/0.25'),
    (['C#2', 'C#3'], [CSM] * 2, 'G#4/2'), (['F#1', 'F#2'], [['A3', 'C#4', 'F#4']] * 2, 'A4/2'),
    (['B1', 'B2'], [['G#3', 'B3', 'E4']] * 2, 'G#4/2'), (['B1', 'B2'], [['F#3', 'A3', 'D#4']] * 2, 'F#4/2'),
    (['E2', 'E3'], [['G#3', 'B3', 'E4']] * 4, 'E4/4'),
]
def build_moonlight():
    rng = random.Random(22); V = 'grant'
    notes, nb = moon(MOON_BARS)
    notes = phrase_arc(melody_lift(notes, 10, -3), 16, 10)
    secs = [Section('vienna', nb, 54, 52, feel='triplet', notes=notes, pedal='half', rit=0.5, gap=1.2, lead_in=3.5, jitter=0.004, roll_ms=0, label='2 a.m., Vienna',
        cues=[cue(-5.5, "It's two in the morning. You're still up, so am I. This is Beethoven's Moonlight Sonata. I'm going to let it play.", V),
              cue(17.0, "Hear that? Three notes, over and over, like a slow heartbeat. Keep that in your head.", V)])]
    # --- Buenos Aires: tango
    pT1 = prog('C#m G#7 C#m/2 F#m/2 E/2 B7/2 E C#m F#m/2 G#7/2 C#m')
    pT2 = prog('C#m G#7 A G#7 C#m F#m G#7 C#m')
    nT = styles.tango(pT1, vel=78, rng=rng, bass=True) + styles.tango(pT2, start=32, vel=84, rng=rng, bass=True, sincopa=True)
    melT = mel('r/3 G#4/0.75 G#4/0.25 | G#4/3 G#4/0.75 G#4/0.25 | G#4/2 A4/2 | G#4/2 F#4/1 ~F4 F#4/1 | E4/2 r/1 ~D#4 E4/0.5 F#4/0.5 | G#4/3 ~G4 G#4/1 | A4/2 G#4/1 F#4/1 | G#4/4', vel=92)
    melT = melT + mel('r/3 G#5/0.75 G#5/0.25 | G#5/3 G#5/0.75 G#5/0.25 | G#5/2 A5/2 | G#5/2 F#5/2 | E5/1 F#5/1 G#5/1 A5/1 | B5/2 A5/1 G#5/1 | A5/2 G#5/1 F#5/1 | G#5/4', vel=96, start=32)
    melT = octaves(melT, below=True, vel_off=-6, pred=lambda n: n[0] >= 32)
    arp = []
    for k in range(4):
        arp += run(1, 'harmminor', 56, 80, 28 + k * 0 + 0, 0.0001, vel=70)[:0]
    nT += articulate(melT, 0.8) + run(1, 'harmminor', 56, 81, 30.0, 1.0, vel=86, accel=True) + run(1, 'harmminor', 93, 61, 62.0, 1.5, vel=88)
    secs.append(Section('tango', 64, 112, 116, notes=nT, pedal='beat', rh_ms=-4, lh_ms=-2, bs_ms=-4, jitter=0.005, roll_ms=0, label='2 a.m., Buenos Aires',
        cues=[cue(-2.5, "Two a.m. in Buenos Aires. Same notes. Now they're dancing a tango.", V),
              cue(45.0, "Sharp heels on a wood floor. Beethoven would have liked this.", V)]))
    # --- bridge: G#7 held, tremolo, tempo falls
    br = tremolo('G#7', 0, 3, vel=82, lo=63, hi=80) + chord(['G#1', 'G#2', 'B#3', 'F#4'], 0, 4, 72, 'lh') + run(1, 'blues', 86, 54, 3.0, 1.2, vel=82)
    secs.append(Section('bridge2', 4.2, 112, 54, notes=br, pedal='hold', gap=0.6, label='…', cues=[cue(-0.3, "Two a.m. in Mississippi. Porch light's on.", V)]))
    # --- Clarksdale: delta
    pD = prog('C#m7 C#m7 F#m7 F#m7 C#m7 C#m7 G#7 F#m7 C#m7 C#m7')
    nD = styles.delta(pD, vel=78, rng=rng)
    melD = mel('r/3 G#4/0.75 G#4/0.25 | G#4/3 ~F#4 G#4/0.75 G#4/0.25 | G#4/2 ~G#4 A4/2 | G#4/1 ~G4 F#4/1 E4/1 ~D#4 E4/1 | '
               'G#4/0.75 G#4/0.25 G#4/2 B4/t G4/t F#4/t | E4/2 ~D#4 E4/1 G#4/1 | F#4/2 ~F4 F#4/1 E4/1 | G#4/2 B4/1 ~A4 G#4/1', vel=84)
    melD += licks.blues_lick('C#m7', 32, 2, near=76, vel=82, rng=rng) + licks.blues_lick('C#m7', 34, 2, near=70, vel=80, rng=rng)
    melD += mel('r/2 G#4/0.75 G#4/0.25 G#4/1', vel=84, start=36)
    # the hidden shuffle: the arpeggio returns as a quiet RH triplet figure under the melody (bars 5-6)
    for k in range(8):
        for j, nm in enumerate(CSM): melD += chord([nm], 16 + k + j * T, T * 0.9, vel=46 - (0 if j == 0 else 5), hand='rh')
    nD += melody_lift(melD, 6, -2)
    secs.append(Section('delta', 40, 52, 54, feel='triplet', notes=nD, pedal='half', perc=perc.pattern('porch', 10, vel=84, seed=5), rh_ms=26, lh_ms=0, jitter=0.012, label='2 a.m., Clarksdale',
        cues=[cue(21.0, "There's the heartbeat again. Turns out it was a blues the whole time.", V)]))
    # --- dawn: gospel in E
    pG = prog('E/2 E/G#/2 A/2 B7/2 E/2 C#m7/2 F#m7/2 B7/2 E/2 E7/2 A/2 A#dim7/2 E/B/2 B7/2 E/2 B7/2')
    nG = styles.gospel(pG, vel=80, rng=rng)
    melG = mel('G#4/0.75 G#4/0.25 G#4/2 B4/1 | G#4/2 E4/1 F#4/1 | G#4/3 A4/1 | G#4/2 F#4/1 E4/1', vel=90) + mel('B4/0.75 B4/0.25 B4/2 E5/1 | C#5/2 B4/1 G#4/1 | A4/2 B4/2 | B4/1 A4/1 G#4/2', vel=92, start=16)
    nG += melody_lift(melG, 8, 0) + licks.gospel_run('E', 14, 1.5, 56, 88, vel=88, rng=rng) + licks.gospel_run('B7', 30, 1.5, 59, 90, vel=92, rng=rng)
    secs.append(Section('dawn', 32, 62, 66, feel='triplet', notes=nG, pedal='half', perc=perc.pattern('gospel', 8, vel=82, seed=6), rh_ms=6, lh_ms=-6, label='Dawn',
        cues=[cue(-1.8, "And then the sun comes up.", V)]))
    pS = prog('E/2 E/G#/2 A/2 A#dim7/2 E/B/2 C#m7/2 F#m7/2 B7/2 E/2 E7/2 A/2 A#dim7/2 E/B/2 B7/2 E/2 E/2')
    nS = styles.gospel(pS, vel=88, rng=rng, comp=False)
    for k, (sym, d) in enumerate(pS): nS += tremolo(sym, k * 2, 2, vel=84 + (6 if k >= 12 else 0), lo=64, hi=84)
    nS += melody_lift(mel('G#5/0.75 G#5/0.25 G#5/2 B5/1 | G#5/2 E5/1 F#5/1 | G#5/3 A5/1 | G#5/2 F#5/1 E5/1', vel=98) + mel('B5/0.75 B5/0.25 B5/2 E6/1 | C#6/2 B5/1 G#5/1 | A5/2 B5/2 | B5/1 A5/1 G#5/2', vel=100, start=16), 6, 0)
    nS += gliss(50, 94, 30, 1.6, vel=88)
    secs.append(Section('shout', 32, 68, 72, feel='triplet', notes=nS, pedal='half', perc=perc.pattern('shout', 8, vel=90, seed=7), label='Shout',
        ))
    tail, nb2 = moon([(['C#2', 'C#3'], [CSM] * 4, 'r/3 G#4/0.75 G#4/0.25'), (['C#2', 'C#3'], [CSM] * 4, 'G#4/4')], vel_arp=52, vel_mel=70)
    tail += chord(['C#2', 'G#2', 'C#3', 'E3', 'G#3', 'D#4', 'G#4'], nb2, 5, vel=54)
    secs.append(Section('signoff', nb2 + 5, 52, 42, feel='triplet', notes=tail, pedal='hold', rit=0.4, gap=1.5, lead_in=1.0, label='Sign-off',
        cues=[cue(0.4, "That was the Moonlight Sonata. Vienna, Buenos Aires, Mississippi, and church. Go to sleep.", V)]))
    return secs

# =====================================================================================
# 3. Canon in D  ->  "Eight Chords"  (wedding → 1955 slow dance → stadium pop → church → wedding)
# =====================================================================================
CANON = prog('D/2 A/2 Bm/2 F#m/2 G/2 D/2 G/2 A/2')
CANON_BASS = ['D3', 'A2', 'B2', 'F#2', 'G2', 'D2', 'G2', 'A2']
HALF = 'F#5/2 E5/2 D5/2 C#5/2 B4/2 A4/2 B4/2 C#5/2'
QUARTER = 'D5/1 C#5 B4 A4 G4 F#4 G4 E4 D4 F#4 A4 G4 F#4 D4 F#4 E4'
def canon_straight(cycles, start=0.0, vel=74, intro=0):
    """Continuo: bass half notes + block chords on each beat; `cycles` is a list of melody specs (None = bass only). intro = chords of bass-only lead-in."""
    out = []; b = start; prev = None
    for k, (sym, d) in enumerate(CANON[:intro]):
        out += chord([CANON_BASS[k]], b, 2.0, vel - 6, 'lh')
        v = voice(sym, 55, 70, n=3, rootless=False, prev=prev); prev = v
        for q in v: out += [(b, 0.95, q, vel - 18, 'rh'), (b + 1, 0.95, q, vel - 22, 'rh')]
        b += d
    for spec in cycles:
        for k, (sym, d) in enumerate(CANON):
            out += chord([CANON_BASS[k]], b, 2.0, vel - 6, 'lh')
            v = voice(sym, 55, 70, n=3, rootless=False, prev=prev); prev = v
            for q in v: out += [(b, 0.95, q, vel - 16, 'rh'), (b + 1, 0.95, q, vel - 20, 'rh')]
            b += d
        if spec: out += mel(spec, vel=vel + 8, start=b - 16)
    return out, b
def build_canon():
    rng = random.Random(26)
    straight, nb = canon_straight([HALF, QUARTER], intro=4)
    straight = phrase_arc(melody_lift(straight, 10, -2), 16, 10)
    secs = [Section('wedding', nb, 72, 70, notes=straight, pedal='half', rit=0.4, gap=0.9, lead_in=3.5, jitter=0.004, roll_ms=8, label='The wedding',
        cues=[cue(-5.5, "You know this one. It's at every wedding. Pachelbel wrote it around sixteen eighty, and it's eight chords, going round and round."),
              cue(14.0, "Here's the secret. Those eight chords are hiding in half the songs on the radio. Let me show you.")])]
    # --- 1955 slow dance: 12/8 doo-wop roll in the left hand, crooner melody, brushes
    pS = prog(' '.join(f'{sym}/2' for sym, d in CANON) + ' ' + ' '.join(f'{sym}/2' for sym, d in CANON))
    def doowop(p, vel=72):
        out = []; bb = 0
        for sym, d in p:
            r = root_of(sym); lo = pitch(r, 40, 33, 45); tri = voice(sym, lo + 7, lo + 19, n=3, rootless=False)
            roll = [lo, tri[0], tri[1], tri[2], tri[1], tri[0]]
            for k in range(6): out.append((bb + k * T, T * 0.95, roll[k], vel - (0 if k == 0 else 8) + rng.randint(-3, 3), 'lh'))
            out.append((bb, 1.9, lo - 12 if lo - 12 >= 26 else lo, vel + 6, 'bs'))
            bb += d
        return out
    nS = doowop(pS)
    melS = mel(HALF, vel=90) + mel(QUARTER, vel=88, start=16)
    melS = grace(melS, lambda n: n[1] >= 1.5 and rng.random() < 0.5, semis=-1, vel_off=-14, length=0.12)
    nS += melody_lift(melS, 6, 0) + comp_rh(prog('r/16 ' + ' '.join(f'{sym}/2' for sym, d in CANON)), vel=56, lo=57, hi=72, hits=((1 + 2 * T, 0.3), (1 + 2 * T + 0.0001, 0.0001)))
    secs.append(Section('slowdance', 32, 66, 66, feel='triplet', notes=nS, pedal='half', perc=perc.pattern('slowblues', 8, vel=80, seed=27), rh_ms=24, lh_ms=0, jitter=0.009, label='Slow dance, 1955',
        cues=[cue(-2.5, "Nineteen fifty-five. High school gym. Slow dance."), cue(14.0, "Same eight chords. Same tune. Hold her a little closer.")]))
    # --- stadium pop: driving eighth-note piano, four-on-the-floor, melody in octaves
    pP = prog(' '.join(f'{sym}/4' for sym, d in CANON) + ' ' + ' '.join(f'{sym}/4' for sym, d in CANON))
    nP = []; bb = 0
    for i, (sym, d) in enumerate(pP):
        r = root_of(sym); lo = pitch(r, 38, 31, 43); v = voice(sym, 62, 76, n=3, rootless=False)
        pat = [v[2], v[1], v[0], v[1]]
        for k in range(8): nP.append((bb + k / 2, 0.45, pat[k % 4] + (12 if i >= 8 and k % 4 == 0 else 0), 78 + (6 if k % 2 == 0 else 0) + rng.randint(-3, 3), 'rh'))
        for k in range(8): nP.append((bb + k / 2, 0.45, lo if k % 4 != 3 else lo + 7, 80 + (6 if k % 2 == 0 else -2), 'lh'))
        for k in range(4): nP.append((bb + k, 0.9, lo - 12 if lo - 12 >= 24 else lo, 86, 'bs'))
        bb += d
    melP = octaves(mel(HALF.replace('/2', '/4'), vel=96, start=32), below=True, vel_off=-6)
    nP += melody_lift(melP, 8, 0) + run(2, 'major', 50, 86, 30.5, 1.2, vel=86, accel=True)
    secs.append(Section('stadium', 64, 118, 120, notes=nP, pedal='beat', perc=perc.pattern('pop', 16, vel=90, seed=28), rh_ms=-4, bs_ms=-6, jitter=0.004, label='Stadium',
        cues=[cue(-1.5, "Now it's a stadium. Same eight chords. Twenty thousand phones in the air."), cue(18.0, "That's the trick. Change the beat, and the whole century changes.")]))
    # --- church: gospel walk-ups on the same eight chords, then a shout
    pG = prog(' '.join(f'{sym}/2' for sym, d in CANON) + ' ' + ' '.join(f'{sym}/2' for sym, d in CANON))
    nG = styles.gospel(pG, vel=82, rng=rng)
    melG = mel(HALF, vel=94) + mel(QUARTER, vel=92, start=16)
    nG += melody_lift(transpose(melG, 0), 8, 0) + licks.gospel_run('A', 30.5, 1.5, 57, 88, vel=90, rng=rng)
    secs.append(Section('church', 32, 72, 74, feel='triplet', notes=nG, pedal='half', perc=perc.pattern('gospel', 8, vel=84, seed=29), rh_ms=8, lh_ms=-6, label='Sunday morning',
        cues=[cue(-1.5, "And then Sunday morning. Clap on two and four.")]))
    nSh = styles.gospel(pG, vel=88, rng=rng, comp=False)
    for k, (sym, d) in enumerate(pG): nSh += tremolo(sym, k * 2, 2, vel=86 + (6 if k >= 12 else 0), lo=62, hi=84)
    nSh += octaves(mel(HALF, vel=100), below=True, vel_off=-4) + octaves(mel(QUARTER, vel=100, start=16), below=True, vel_off=-4) + gliss(48, 96, 30, 1.6, vel=92)
    secs.append(Section('shout', 32, 76, 80, feel='triplet', notes=nSh, pedal='half', perc=perc.pattern('shout', 8, vel=92, seed=30), label='Shout'))
    tail, nb2 = canon_straight([HALF], vel=66)
    tail = phrase_arc(melody_lift(tail, 8, -2), 16, 8) + chord(['D2', 'A2', 'D3', 'F#3', 'A3', 'E4'], nb2, 5, vel=60)
    secs.append(Section('wedding2', nb2 + 5, 70, 60, notes=tail, pedal='half', rit=0.5, gap=2.0, lead_in=1.0, jitter=0.004, label='The wedding, again',
        cues=[cue(1.0, "Back to the wedding. Same eight chords. They've just been out all night.")]))
    return secs

# =====================================================================================
# 4. Rondo alla Turca  ->  "The Rent Party"  (Salzburg → stride → bebop → boogie → coda)
# =====================================================================================
def build_turca():
    rng = random.Random(24)
    sc = S.load('KV331_3_RondoAllaTurca.mid'); top = S.top_line(sc)
    cl = classical(hold(between(sc, 0, 44), 43.0, 1.0), 84, 60, phrase=8, depth=12)
    secs = [Section('salzburg', 44, 118, 120, notes=articulate(cl, 0.9), pedal='beat', bpb=2, rit=0.4, gap=0.8, lead_in=3.5, jitter=0.004, roll_ms=0, label='Salzburg, 1783',
        cues=[cue(-5.5, "Harlem, nineteen twenty-eight. A house party to pay the rent. Twenty-five cents at the door, a piano in the front room... and a kid walks in with a tune by Mozart."),
              cue(13.0, "Play it straight, somebody yells. He does not play it straight.")])]
    # --- stride
    pR = prog('Am/2 E7/2 Am/2 E7/2 Am/2 E7/2 Am/1 E7/1 Am/2 C/2 C/E/1 G7/1 C/2 C/E/1 G7/1 Am/2 C/1 E7/1 Am/2 C/1 E7/1 Am/2 E7/2 Am/2 E7/2 F/2 Dm/1 E7/1 Am/2 Dm/1 E7/1')
    nR = styles.stride(pR, vel=78, rng=rng, tenths=True, walk_every=4)
    melR = retime(between(top, 0, 44), lambda b: b, vel=88)
    melR = octaves(melR, below=True, vel_off=-8, pred=lambda n: 16 <= n[0] < 32 and n[1] >= 0.45)
    nR += melody_lift(melR, 6, -2) + run(9, 'chrom', 57, 88, 15.0, 0.9, vel=84, accel=True)
    secs.append(Section('stride', 44, 100, 104, feel='swing16', swing=0.66, notes=nR, pedal='beat', bpb=2, perc=perc.pattern('stride', 22, vel=80, seed=12, bpb=2), rh_ms=2, lh_ms=-5, jitter=0.006, label='Stride',
        cues=[cue(-1.8, "See the left hand bouncing? Low note, chord, low note, chord. That's how Harlem played piano in the twenties."),
              cue(14.0, "Mozart, with a swing in his step.")]))
    # --- bridge into bebop: drum pickup, tempo jumps
    secs.append(Section('bridge4', 2, 104, 196, notes=chord(['E2', 'E3', 'G#3', 'B3', 'D4'], 0, 2, 78, 'lh') + chord(['E5', 'G#5', 'B5'], 0, 2, 86), pedal='hold', perc=perc.pickup('swing', 1, 90), label='…',
        cues=[cue(-0.4, "Now the kid from Kansas City sits down. Fast.")]))
    # --- bebop: 32 bars. theme (8) + blowing (16) + theme (8)
    pB = prog('Am7 D7 Am7 D7 Dm7 G7 Cmaj7 E7 Am7 D7 Am7 D7 Dm7 G7 Cmaj7 E7 Am7 D7 Am7 D7 Dm7 G7 Cmaj7 E7 Am7 D7 Am7 D7 F7 E7 Am7 E7')
    nB = styles.swing(pB, vel=76, rng=rng, bass=True, comp=True)
    f2 = lambda b: b * 2
    theme = retime(between(top, 0, 16), f2, vel=90)
    nB += articulate(theme, 0.75) + articulate(retime(between(top, 0, 16), lambda b: f2(b) + 96, vel=94), 0.75)
    blow = licks.bebop_line(prog('Am7 D7 Am7 D7 Dm7 G7 Cmaj7 E7 Am7 D7 Am7 D7 Dm7 G7 Cmaj7 E7'), start=32, lo=62, hi=90, vel=86, density=0.82, rng=rng)
    nB += blow + run(9, 'bebop_dom', 60, 91, 94.0, 1.6, vel=88, accel=True)
    nB = melody_lift(nB, 4, 0)
    secs.append(Section('bebop', 128, 196, 200, feel='swing8', swing=0.6, notes=nB, pedal='none', perc=perc.pattern('swing', 32, vel=84, seed=13), rh_ms=4, lh_ms=6, bs_ms=-8, jitter=0.006, label='Bebop',
        cues=[cue(10.0, "Mozart wrote these runs. The jazz guys just doubled the speed and moved the accents."),
              cue(42.0, "Now he's making it up as he goes. Listen to the bass walk.")]))
    # --- boogie: 24 bars at 132
    pW = prog('A7 A7 A7 A7 D7 D7 A7 A7 E7 D7 A7 E7 A7 A7 A7 A7 D7 D7 A7 A7 E7 D7 A7 E7')
    nW = styles.boogie(pW, vel=84, rng=rng, bass=False)
    def motif(at, vel=92, span=(0, 4)): return retime(between(top, *span), lambda b: b - span[0] + at, vel=vel)
    for k in (0, 8, 16, 24, 32): nW += motif(k)
    for k in (4, 12, 20, 28): nW += licks.boogie_riff('A7' if k in (4, 28) else 'D7' if k == 20 else 'A7', k, vel=84, rng=rng)
    nW += motif(48, 96, (0, 8)) + motif(56, 96, (8, 16)) + motif(64, 98, (0, 8))
    for k, sym in enumerate(['A7', 'A7', 'D7', 'D7', 'A7', 'A7', 'E7', 'D7', 'A7', 'E7']):
        if k < 4 or k >= 6: nW += tremolo(sym, 72 + k * 2, 2, vel=90 + (4 if k >= 6 else 0), lo=64, hi=84)
    nW += motif(80, 100) + motif(84, 100) + motif(88, 104, (0, 8)) + gliss(45, 93, 94.0, 1.4, vel=92)
    nW = melody_lift(nW, 6, -2)
    secs.append(Section('boogie', 96, 128, 136, feel='swing8', swing=0.63, notes=nW, pedal='beat', perc=perc.pattern('boogie', 24, vel=88, seed=14), rh_ms=6, lh_ms=-4, jitter=0.007, label='Boogie-woogie',
        cues=[cue(-1.2, "Rent's due. Boogie-woogie."),
              cue(12.0, "Hear that sour note in Mozart's tune? Over this beat it isn't sour. It's the blues.")]))
    tail = classical(shift(between(sc, 32, 44), -32), 80, 56, phrase=6, depth=8); tail = hold(tail, 11.0, 1.0) + chord(['A2', 'E3', 'A3', 'C#4', 'F#4', 'B4'], 12, 5, vel=72)
    secs.append(Section('coda', 17, 116, 88, notes=tail, pedal='beat', bpb=2, rit=0.5, gap=2.0, lead_in=1.0, jitter=0.004, label='Coda',
        cues=[cue(0.4, "The party made rent. Mozart got a quarter at the door, same as everybody.")]))
    return secs

# =====================================================================================
# 5. Prelude in C  ->  "Saturday Night, Sunday Morning"  (Leipzig → bossa → late set funk → church → amen)
# =====================================================================================
def build_bach():
    rng = random.Random(25)
    sc = S.load('wtk1-prelude1.mid', hands={1: 'lh', 2: 'rh'})
    cl = classical(between(sc, 0, 32), 74, 60, phrase=8, depth=12)
    secs = [Section('leipzig', 32, 72, 70, notes=cl, pedal='half', rit=0.4, gap=0.8, lead_in=3.5, jitter=0.004, roll_ms=0, label='Leipzig, 1722',
        cues=[cue(-5.5, "Saturday night I play the bar. Sunday morning I play the church. People ask how I keep them apart. I don't. Here's Bach. No tune, just the chords."),
              cue(12.0, "Every bar is one chord, rippled. Listen to them walk.")])]
    bars = [sorted({p for b, d, p, v, h in sc if bar * 4 <= b < bar * 4 + 2}) for bar in range(12)]
    # --- Saturday night: bossa
    pBo = prog('C Dm7 G7 C Am7 D7 G Cmaj7 Am7 D7 G G7b9 Fmaj7 F#dim7 C/G G7')
    nBo = styles.bossa(pBo, vel=70, rng=rng, bass=True)
    melBo = []
    for i, ps in enumerate(bars[:12] + bars[:4]):
        b = i * 4; tops = ps[2:] + [ps[-1] + 12]   # Bach's upper figure, re-cut on the bossa clave
        offs = [0, 1.5, 3, 4.5, 6, 7.5] if i % 2 == 0 else [0.5, 2, 3.5, 5, 6.5]
        for k, o in enumerate([o for o in offs if o < 4]): melBo.append((b + o, 1.2, tops[k % len(tops)] + (0 if i % 4 < 2 else 12), 82 + rng.randint(-4, 4), 'rh'))
    nBo += melody_lift(melBo, 8, 0) + run(0, 'major', 60, 88, 62.5, 1.2, vel=80, accel=True)
    secs.append(Section('bossa', 64, 126, 128, notes=nBo, pedal='half', perc=perc.pattern('bossa', 16, vel=84, seed=15), rh_ms=14, bs_ms=-4, jitter=0.006, label='Saturday night: bossa nova',
        cues=[cue(-1.8, "Saturday night. Rio. The bar's full."),
              cue(14.0, "Same chords. Now they're wearing sunglasses.")]))
    # --- late set: funk vamp
    pF = prog('C7 C7 F7 C7 G7 F7 C7 G7')
    nF = styles.funk(pF, vel=86, rng=rng, bass=True)
    riff = []
    for i in range(8):
        b = i * 4; ps = bars[0] if i % 4 in (0, 1, 3) else bars[1]
        fig = [ps[2], ps[3], ps[4], ps[3]]
        for k, o in enumerate([0, 0.75, 1.5, 2.25, 3.0, 3.5]):
            p = fig[k % 4] + (12 if i >= 4 else 0); riff += [(b + o, 0.3, p, 92 + rng.randint(-4, 4), 'rh'), (b + o, 0.3, p + 12, 86, 'rh')]
    nF = [n for n in nF if n[4] != 'rh'] + riff + licks.blues_lick('C7', 28, 2, near=84, vel=90, rng=rng) + licks.blues_lick('G7', 30, 2, near=79, vel=90, rng=rng)
    secs.append(Section('funk', 32, 98, 100, feel='straight', notes=nF, pedal='none', perc=perc.pattern('funk', 8, vel=90, seed=16), rh_ms=-6, bs_ms=-6, jitter=0.004, label='Late set',
        cues=[cue(-1.5, "Late set. The floor wants a beat.")]))
    # --- Sunday morning: church (Bach's own voicings as organ stabs) then shout
    def church(bar_list, vel=74, trem=False, start=0.0):
        out = []
        for i, ps in enumerate(bar_list):
            b = start + i * 4; bass = ps[0] - 12; upper = ps[1:]
            fifth = bass + 7 if bass + 7 < ps[1] else bass - 5
            out += [(b, 1.8, bass, vel + 8, 'lh'), (b, 1.8, bass + 12, vel, 'lh'), (b + 2, 1.8, fifth, vel + 4, 'lh'), (b + 2, 1.8, fifth + 12, vel - 2, 'lh')]
            out += [(b + 1, 0.6, q, vel - 14, 'lh') for q in ps[1:3]] + [(b + 3, 0.6, q, vel - 14, 'lh') for q in ps[1:3]]
            if trem:
                hi = [q + 12 for q in upper]; k = 0; t = b
                while t < b + 4 - 1e-6:
                    src = upper if k % 2 == 0 else hi
                    out += [(t, 0.15, q, vel + (0 if k % 2 == 0 else -6) + rng.randint(-3, 3), 'rh') for q in src]; t += 1 / 6; k += 1
            else:
                out += [(b, 1.2, q, vel + 2, 'rh') for q in upper] + [(b, 1.2, upper[-1] + 12, vel + 4, 'rh')]
                out += [(b + 1 + 2 * T, 0.3, q, vel - 10, 'rh') for q in upper]
                out += [(b + 2, 1.0, q, vel, 'rh') for q in upper] + [(b + 3 + 2 * T, 0.3, q, vel - 8, 'rh') for q in upper]
        return out
    nC = church(bars[:8]) + licks.gospel_run('G7', 30.5, 1.5, 55, 88, vel=86, rng=rng)
    secs.append(Section('church', 32, 60, 62, feel='triplet', notes=nC, pedal='half', perc=perc.pattern('gospel', 8, vel=76, seed=17, intensity=0.8), rh_ms=8, lh_ms=-6, label='Sunday morning',
        cues=[cue(-2.2, "Sunday morning. Same hands, same chords."),
              cue(5.0, "Bach wrote these chords three hundred years ago. The church never gave them back.")]))
    nS = church(bars[:8], vel=84, trem=True) + church(bars[8:12], vel=90, trem=True, start=32) + gliss(40, 96, 46.0, 1.6, vel=92)
    secs.append(Section('shout', 48, 78, 86, feel='triplet', notes=nS, pedal='half', perc=perc.pattern('shout', 12, vel=88, seed=18), label='Shout',
        cues=[cue(18.0, "Bach wrote the chords. Church wrote the feel.")]))
    amen = chords('F/C/2 C/2 F/C/2 C/4', vel=80, lo=60, hi=79) + mel('F2/2 C2/2 F2/2 C2/4', hand='lh', vel=84) + mel('F3/2 C3/2 F3/2 C3/4', hand='lh', vel=70)
    tail = shift(classical(between(sc, 0, 8), 66, 52, phrase=8, depth=6), 10) + chord(['C2', 'G2', 'C3', 'E3', 'G3', 'D4', 'E4'], 18, 5, vel=58)
    secs.append(Section('amen', 23, 66, 56, feel='triplet', notes=amen + tail, pedal='half', rit=0.5, gap=2.0, lead_in=0.6, label='Amen',
        cues=[cue(9.0, "Saturday night, Sunday morning. Same hands.")]))
    return secs

SONGS = [
    dict(slug='elise-goes-south', title='Elise Goes South', source='Für Elise (Beethoven, 1810)', style='Vienna → Havana → New Orleans → Sunday morning', story='A love note that never got delivered, so it kept traveling.', build=build_elise, bass_gain=0.95, perc_gain=0.8),
    dict(slug='two-am', title='2 A.M.', source='Moonlight Sonata (Beethoven, 1801)', style='Vienna → Buenos Aires → Mississippi → dawn', story='A late-night radio host plays the same piece in four cities.', build=build_moonlight, bass_gain=0.9, perc_gain=0.75, room=2.0, decay=0.7, verb=0.2),
    dict(slug='eight-chords', title='Eight Chords', source='Canon in D (Pachelbel, c. 1680)', style='wedding → 1955 slow dance → stadium → Sunday morning', story='The wedding song that secretly runs the radio.', build=build_canon, bass_gain=0.95, perc_gain=0.85),
    dict(slug='rent-party', title='The Rent Party', source='Rondo alla Turca (Mozart, 1783)', style='Salzburg → Harlem → fast jazz → boogie-woogie', story='Harlem, 1928. A house party, and a tune by Mozart.', build=build_turca, bass_gain=1.0, perc_gain=0.8),
    dict(slug='saturday-sunday', title='Saturday Night, Sunday Morning', source='Prelude in C (Bach, 1722)', style='Leipzig → Rio → late set → church', story='One musician, two gigs, the same hands.', build=build_bach, bass_gain=0.95, perc_gain=0.8),
]
