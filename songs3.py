"""v3.2: two remixes per song as one story; transitions happen UNDER the tune (new rhythm section fades in while the melody keeps going)."""
import random
import score as S
from engine import Section, mel, chords, prog, tremolo, comp_rh, from_score, shift, transpose, T
from theory import PC, voice, root_of, pitch
import styles, perc, licks
from perf import phrase_arc, melody_lift, articulate, octaves, grace, trill, run, gliss
from songs2 import retime, pick, between, hold, velmap, chord, classical, cue, moon, MOON_BARS, CSM, canon_straight, CANON, HALF, QUARTER

def fade(notes, b0, b1, lo=0.25, hands=('bs', 'lh', 'rh')):
    """Velocity fade-in between beats b0..b1 for the given hands (notes before b0 get `lo`)."""
    out = []
    for b, d, p, v, h in notes:
        if h in hands and b < b1:
            x = max(0.0, min(1.0, (b - b0) / max(b1 - b0, 1e-6))); out.append((b, d, p, v * (lo + (1 - lo) * x), h))
        else: out.append((b, d, p, v, h))
    return out
def fade_perc(hits, b0, b1, lo=0.2):
    out = []
    for b, name, v in hits:
        x = max(0.0, min(1.0, (b - b0) / max(b1 - b0, 1e-6))); out.append((b, name, v * (lo + (1 - lo) * x)))
    return out
def ramp_perc(hits, k): return [(b, n, v * k) for b, n, v in hits]

# ---------- 1. Elise Goes South: Vienna → Havana (6/8, same pulse) → New Orleans → home ----------
def latin68(p, start=0.0, vel=78, rng=None):
    """Piano left hand for Afro-Cuban 6/8 (bars = 2 dotted-quarter beats): root on 1, dyads on the 3rd and 4th eighths, fifth on the 6th."""
    rng = rng or random.Random(33); out = []; b = start
    for i, (sym, d) in enumerate(p):
        nxt = p[(i + 1) % len(p)][0]
        r = pitch(root_of(sym), 40, 33, 46); f = pitch((root_of(sym) + 7) % 12, r + 7, r, r + 11); nr = pitch(root_of(nxt), 40, 33, 46)
        dy = voice(sym, 50, 62, n=2, rootless=True)
        for k in range(int(round(d / 2))):
            bb = b + k * 2; last = (k == int(round(d / 2)) - 1)
            out += [(bb, 0.9, r, vel + 6 + rng.randint(-3, 3), 'lh'), (bb, 0.9, r - 12 if r - 12 >= 24 else r, vel, 'lh')]
            for q in dy: out += [(bb + 2 * T, 0.3, q, vel - 16 + rng.randint(-4, 4), 'lh'), (bb + 1, 0.5, q, vel - 12 + rng.randint(-4, 4), 'lh')]
            out.append((bb + 1 + 2 * T, 0.3, nr - 1 if (last and nr > r) else (nr + 1 if last and nr < r else f), vel - 2, 'lh'))
        b += d
    return out
def guajeo68(sym, b, vel=80, rng=None):
    """Two beats of rolling triplet arpeggio (1 3 5 8 5 3) for bars where the melody rests."""
    rng = rng or random; r = root_of(sym); v = voice(sym, 64, 78, n=3, rootless=False)
    seq = [v[0], v[1], v[2], v[0] + 12, v[2], v[1]]
    return [(b + k * T, T * 0.95, seq[k], vel - (0 if k in (0, 3) else 8) + rng.randint(-3, 3), 'rh') for k in range(6)]

def build_elise():
    rng = random.Random(21)
    sc = S.load('fur_Elise_WoO59.mid'); top = S.top_line(sc)
    cl = classical(hold(between(sc, 0, 33.5), 33.0, 1.0), 78, 60, phrase=6, depth=14)
    # Vienna at 104 (quarter) = 208 eighths a minute; Havana at 69 dotted-quarters = the same eighth pulse, so nothing lurches
    secs = [Section('vienna', 33.5, 104, 104, notes=cl, pedal='half', bpb=1.5, rit=0.0, gap=0.0, lead_in=3.0, jitter=0.004, roll_ms=6,
        perc=[(32.0, 'conga_tap', 60), (32.5, 'conga', 74), (33.0, 'conga', 84)], label='Beethoven, Vienna', short='Beethoven', tint='#e8d5a8',
        cues=[cue(-5.0, "Beethoven wrote this for a girl named Elise. Nobody knows who she was, and he never gave it to her. So we're going to take it on a little trip."),
              cue(13.0, "Those two notes going back and forth at the start? Keep an ear on them. They're the whole story."),
              cue(25.0, "Okay. Watch what happens now. I'm going to keep the melody exactly the same... and only change what the left hand is doing. First stop, Havana.")])]
    f12 = lambda b: (b - 0.5) * 4 / 3
    pH = prog('Am7/2 Am7/2 E7/2 Am7/2 Am7/2 Am7/2 E7/2 Am7/2 Dm7/2 Dm7/2 E7/2 E7/2 Am7/2 Am7/2 E7/2 E7/2 Am7/2 Am7/2 E7/2 Am7/2 Dm7/2 E7/2')
    nH = latin68(pH, vel=76, rng=rng)
    melH = retime(between(top, 0, 12), f12, vel=88)
    melH += [n for n in retime(between(top, 0, 12), lambda b: f12(b) + 32, vel=92) if n[0] < 39.5]
    melH = grace(melH, lambda n: n[2] == 69 and n[1] > 0.5, semis=-2, vel_off=-14)
    for k, sym in enumerate(['Dm7', 'Dm7', 'E7', 'E7', 'Am7', 'Am7', 'E7', 'E7']): nH += guajeo68(sym, 16 + k * 2, vel=78 + (4 if k >= 4 else 0), rng=rng)
    nH += melody_lift(melH, 6, 0) + run(9, 'minor', 60, 88, 31.0, 1.0, vel=80, accel=True)
    nH += [(40, T, 76, 86, 'rh'), (40 + T, T, 79, 88, 'rh'), (40 + 2 * T, T, 81, 90, 'rh'), (41, T, 84, 92, 'rh'), (41 + T, T, 88, 94, 'rh'), (41 + 2 * T, 1.2, 93, 96, 'rh')]
    secs.append(Section('havana', 44, 69, 69, feel='triplet', bpb=2, notes=nH, pedal='beat', perc=perc.pattern('afro68', 22, vel=82, seed=1, bpb=2), rh_ms=4, lh_ms=-4, jitter=0.005, label='Havana', short='Havana', tint='#ff9f43',
        cues=[cue(8.0, "Same notes. Now it's a Cuban dance band. Hear the bell, and the left hand leaning forward? That's Havana."),
              cue(28.5, "Now I'm going to slow it right down... and take it to New Orleans.")]))
    br = tremolo('E7', 0, 2, vel=74, lo=64, hi=81) + run(9, 'blues', 88, 57, 2.0, 1.5, vel=80) + chord(['E2', 'E3', 'G#3', 'D4'], 0, 3.5, 66, 'lh')
    secs.append(Section('bridge1', 3.5, 69, 62, feel='triplet', notes=br, pedal='hold', gap=0.2, perc=[(2.0, 'brush', 56), (3.0, 'brush', 62)], label='…'))
    pN = prog('Am7 Am7 Dm7 Dm7 Am7 Am7 F7 E7')
    nN = [n for n in styles.slow_blues(pN, vel=72, rng=rng) if n[0] < 28] + styles.turnaround('Am7', 28, vel=76)
    def motif12(at, vel=86):
        m = retime(between(top, 0, 12), lambda b, at=at: f12(b) + at, vel=vel)
        return grace(m, lambda n: n[2] == 69 and n[1] > 0.5, semis=-2, vel_off=-14)
    nN += motif12(0) + [n for n in motif12(16, 90) if n[0] < 28]
    nN += trill(76, 8, 1.6, rate=9, vel=86, upper=-1) + licks.blues_lick('Dm7', 9.7, 2.3, near=79, vel=84, rng=rng)
    nN += licks.blues_lick('Am7', 12, 2, near=81, vel=82, rng=rng) + licks.blues_lick('F7', 24, 2, near=80, vel=86, rng=rng) + licks.blues_lick('E7', 26, 2, near=76, vel=84, rng=rng)
    nN += comp_rh(prog('r/8 Dm7/4 Dm7/4 r/8 F7/4 E7/4'), vel=54, lo=57, hi=72, hits=((2 * T, 0.3), (1 + 2 * T, 0.3), (3 + 2 * T, 0.3)))
    nN = melody_lift(nN, 6, -4)
    secs.append(Section('nola', 32, 62, 60, feel='triplet', notes=nN, pedal='half', perc=perc.pattern('slowblues', 8, vel=78, seed=2), rh_ms=22, lh_ms=-2, jitter=0.009, rit=0.35, gap=0.8, label='New Orleans', short='New Orleans', tint='#6fa8ff',
        cues=[cue(5.0, "That little wobble in the melody? B.B. King made a career out of it. Beethoven had it first."),
              cue(21.0, "Hear the sad chord, then the pull back home? That's the blues. Beethoven just didn't have a name for it yet."),
              cue(29.0, "And now... back to Vienna.")]))
    tail = classical(between(sc, 0, 12), 66, 50, phrase=6, depth=10) + chord(['A2', 'E3', 'A3', 'C4', 'E4', 'B4'], 12, 5, vel=58)
    secs.append(Section('home', 17, 92, 66, notes=tail, pedal='hold', bpb=1.5, rit=0.7, gap=2.0, lead_in=0.6, jitter=0.004, label='Home', short='Home', tint='#e8d5a8',
        cues=[cue(1.5, "Same notes. They've just been places.")]))
    return secs

# ---------- 2. 2 A.M.: can't sleep → Mississippi → sunrise → goodnight ----------
def build_moonlight():
    rng = random.Random(22)
    notes, nb = moon(MOON_BARS[:7])                         # bars 1-6: ends on the G-sharp seventh, which wants to go home to C-sharp minor
    notes = phrase_arc(melody_lift(notes, 10, -3), 16, 10)
    secs = [Section('vienna', nb, 54, 53, feel='triplet', notes=notes, pedal='half', rit=0.2, gap=0.25, lead_in=3.5, jitter=0.004, roll_ms=0, label='Two in the morning', short="Can't sleep", tint='#a6bdff',
        cues=[cue(-5.5, "It's two in the morning. You're still up, so am I. This is Beethoven's Moonlight Sonata. I'm going to let it play... and then I'm going to take it somewhere."),
              cue(14.0, "Hear that? Three notes, over and over, like a slow heartbeat. That heartbeat is about to go to Mississippi."),
              cue(21.5, "Here we go. Same heartbeat. Now the left hand's a thumb on a bass string, and there's a foot on the porch boards.")])]
    pD = prog('C#m7 C#m7 C#m7 F#m7 F#m7 C#m7 C#m7 G#7 F#m7 C#m7 B7')
    nD = [(b, d, p, v * (0.8 if b < 2 else 1.0), h) for b, d, p, v, h in styles.delta(pD, vel=78, rng=rng)]
    for k in range(8):   # the heartbeat carries straight across the seam
        for j, nm in enumerate(CSM): nD += chord([nm], k + j * T, T * 0.9, vel=int(56 - k * 1.2) - (0 if j == 0 else 5), hand='rh')
    melD = mel('r/3 G#4/0.75 G#4/0.25 | G#4/3 ~F#4 G#4/0.75 G#4/0.25 | G#4/2 ~G#4 A4/2 | G#4/1 ~G4 F#4/1 E4/1 ~D#4 E4/1 | '
               'G#4/0.75 G#4/0.25 G#4/2 B4/t G4/t F#4/t | E4/2 ~D#4 E4/1 G#4/1 | F#4/2 ~F4 F#4/1 E4/1 | G#4/2 B4/1 ~A4 G#4/1', vel=84, start=4)
    for k in range(8):
        for j, nm in enumerate(CSM): melD += chord([nm], 20 + k + j * T, T * 0.9, vel=46 - (0 if j == 0 else 5), hand='rh')
    melD += mel('G#4/0.75 G#4/0.25 G#4/2 ~F#4 G#4/1 | F#4/2 E4/1 D#4/1', vel=84, start=36)
    nD += melody_lift(melD, 6, -2)
    pD_perc = [(b, n, v * (0.55 if b < 2 else 0.8 if b < 4 else 1.0)) for b, n, v in perc.pattern('porch', 11, vel=76, seed=5)] + [(41, 'clap', 64), (43, 'clap', 70)]
    secs.append(Section('delta', 44, 52, 54, feel='triplet', notes=nD, pedal='half', perc=pD_perc, rh_ms=26, lh_ms=0, jitter=0.012, rit=0.15, gap=0.2, label='Mississippi', short='Mississippi', tint='#e0a458',
        cues=[cue(17.0, "That's a blues. It was always a blues. Beethoven just played it in a nicer room."),
              cue(33.0, "Now listen for the claps. The sun's about to come up.")]))
    pG = prog('E/2 E/G#/2 A/2 B7/2 E/2 C#m7/2 F#m7/2 B7/2 E/2 E7/2 A/2 A#dim7/2 E/B/2 B7/2 E/2 E/2')
    nG = styles.gospel(pG, vel=78, rng=rng)
    melG = mel('G#4/0.75 G#4/0.25 G#4/2 B4/1 | G#4/2 E4/1 F#4/1 | G#4/3 A4/1 | G#4/2 F#4/1 E4/1', vel=90) + mel('B4/0.75 B4/0.25 B4/2 E5/1 | C#5/2 B4/1 G#4/1 | A4/2 B4/2 | B4/1 A4/1 G#4/2', vel=92, start=16)
    nG += melody_lift(melG, 8, 0) + licks.gospel_run('E', 14, 1.5, 56, 88, vel=86, rng=rng) + tremolo('E', 28, 2, vel=80, lo=64, hi=80) + tremolo('B7', 30, 2, vel=82, lo=66, hi=82)
    secs.append(Section('dawn', 32, 60, 58, feel='triplet', notes=nG, pedal='half', perc=[(b, n, v * (0.75 if b < 8 else 1.0)) for b, n, v in perc.pattern('gospel', 8, vel=74, seed=6, intensity=0.7) if not (n == 'tamb' and b < 16)], rh_ms=6, lh_ms=-6, rit=0.5, gap=1.2, label='Sunrise', short='Sunrise', tint='#ffd166',
        cues=[cue(2.0, "There it is. Same melody, major key. Sunday morning."), cue(26.0, "And then we go back to bed.")]))
    tail, nb2 = moon([(['C#2', 'C#3'], [CSM] * 4, 'r/3 G#4/0.75 G#4/0.25'), (['C#2', 'C#3'], [CSM] * 4, 'G#4/3 G#4/0.75 G#4/0.25'), (['A1', 'A2'], [['A3', 'C#4', 'E4']] * 2, 'G#4/2'), (['G#1', 'G#2'], [['G#3', 'B#3', 'F#4']] * 2, 'F#4/2')], vel_arp=52, vel_mel=70)
    tail += chord(['C#2', 'G#2', 'C#3', 'E3', 'G#3', 'C#4', 'G#4'], nb2, 6, vel=56)
    secs.append(Section('goodnight', nb2 + 6, 52, 40, feel='triplet', notes=tail, pedal='hold', rit=0.6, gap=2.5, lead_in=0.6, label='Goodnight', short='Goodnight', tint='#a6bdff',
        cues=[cue(2.0, "That was the Moonlight Sonata. Go to sleep.")]))
    return secs

# ---------- 3. Eight Chords: wedding 1680 → slow dance 1955 → Motown 1967 → wedding ----------
def build_canon():
    rng = random.Random(26)
    straight, nb = canon_straight([HALF, QUARTER], intro=4)
    straight = phrase_arc(melody_lift(straight, 10, -2), 16, 10)
    secs = [Section('wedding', nb, 72, 68, notes=straight, pedal='half', rit=0.2, gap=0.0, lead_in=3.5, jitter=0.004, roll_ms=8, label='The wedding, 1680', short='The wedding', tint='#ff9ecb',
        cues=[cue(-5.5, "You know this one. It's at every wedding. Pachelbel wrote it around sixteen eighty, and it's eight chords, going round and round."),
              cue(14.0, "Here's the secret. Those eight chords are hiding in half the songs on the radio. Let me show you."), cue(27.0, "Listen to the left hand. It's about to start rolling, and the whole thing turns into nineteen fifty-five. High school gym. Slow dance.")])]
    # slow dance: the tune comes straight back on top while the rolling left hand and brushes fade in under it
    pS = prog((' '.join(f'{sym}/2' for sym, d in CANON) + ' ') * 2)
    def doowop(p, vel=70):
        out = []; bb = 0
        for sym, d in p:
            r = root_of(sym); lo = pitch(r, 40, 33, 45); tri = voice(sym, lo + 7, lo + 19, n=3, rootless=False)
            roll = [lo, tri[0], tri[1], tri[2], tri[1], tri[0]]
            for k in range(6): out.append((bb + k * T, T * 0.95, roll[k], vel - (0 if k == 0 else 8) + rng.randint(-3, 3), 'lh'))
            out.append((bb, 1.9, lo - 12 if lo - 12 >= 26 else lo, vel + 6, 'bs'))
            bb += d
        return out
    nS = fade(doowop(pS), 0, 8, lo=0.3)
    melS = mel(HALF, vel=90) + mel(QUARTER, vel=88, start=16)
    melS = grace(melS, lambda n: n[1] >= 1.5 and n[0] >= 8 and rng.random() < 0.5, semis=-1, vel_off=-14, length=0.12)
    nS += melody_lift(melS, 6, 0)
    secs.append(Section('slowdance', 32, 66, 66, feel='triplet', notes=nS, pedal='half', perc=fade_perc(perc.pattern('slowblues', 8, vel=76, seed=27), 0, 8, lo=0.3), rh_ms=24, lh_ms=0, jitter=0.009, label='Slow dance, 1955', short='Slow dance, 1955', tint='#ff6b8a',
        cues=[cue(12.0, "Same eight chords. Same tune. Hold her a little closer."), cue(26.0, "Okay, the band's about to kick in.")]))
    # the band kicks in: bass pickup + snare, then Motown
    hinge = [(0, 0.45, 45, 88, 'bs'), (0.5, 0.45, 47, 90, 'bs'), (1.0, 0.45, 49, 92, 'bs'), (1.5, 0.45, 49, 92, 'bs')]
    secs.append(Section('hinge3', 2, 66, 116, notes=hinge, pedal='none', perc=[(0.5, 'snare', 70), (1.0, 'snare', 80), (1.5, 'snare', 90), (1.75, 'snare', 96)], label='…', cues=[cue(-0.8, "Nineteen sixty-seven. Detroit.")]))
    pM = prog((' '.join(f'{sym}/4' for sym, d in CANON) + ' ') * 2)
    nM = styles.motown(pM, vel=82, rng=rng, bass=True)
    melM = mel(HALF.replace('/2', '/4'), vel=94) + mel(QUARTER.replace('/1', '/2'), vel=92, start=32)
    melM = octaves(melM, below=True, vel_off=-8, pred=lambda n: n[0] >= 32)
    melM = grace(melM, lambda n: n[1] >= 3 and rng.random() < 0.5, semis=-2, vel_off=-14, length=0.1)
    nM += melody_lift(melM, 8, 0) + licks.gospel_run('A', 62.0, 1.2, 55, 86, vel=86, rng=rng)
    secs.append(Section('motown', 64, 116, 116, notes=nM, pedal='beat', perc=perc.pattern('motown', 16, vel=88, seed=28), rh_ms=4, bs_ms=-6, jitter=0.005, rit=0.5, gap=1.4, label='Motown, 1967', short='Motown, 1967', tint='#4dd0c4',
        cues=[cue(14.0, "Tambourine on two and four. That's the whole Motown sound, and it fits like a glove."), cue(40.0, "Change the beat, and the whole century changes.")]))
    tail, nb2 = canon_straight([HALF], vel=66)
    tail = phrase_arc(melody_lift(tail, 8, -2), 16, 8) + chord(['D2', 'A2', 'D3', 'F#3', 'A3', 'E4'], nb2, 6, vel=60)
    secs.append(Section('wedding2', nb2 + 6, 70, 56, notes=tail, pedal='half', rit=0.6, gap=2.5, lead_in=0.8, jitter=0.004, label='The wedding, again', short='The wedding, again', tint='#ff9ecb',
        cues=[cue(1.0, "Back to the wedding. Same eight chords. They've just been out all night.")]))
    return secs

# ---------- 4. The Rent Party: Mozart walks in → Harlem, 1928 → rent's due → he leaves ----------
def build_turca():
    rng = random.Random(24)
    sc = S.load('KV331_3_RondoAllaTurca.mid'); top = S.top_line(sc)
    cl = classical(between(sc, 0, 36), 84, 60, phrase=8, depth=12)
    secs = [Section('salzburg', 36, 118, 112, notes=articulate(cl, 0.9), pedal='beat', bpb=2, rit=0.0, gap=0.0, lead_in=3.5, jitter=0.004, roll_ms=0, label='Mozart walks in', short='Mozart', tint='#d9a441',
        cues=[cue(-5.5, "Harlem, nineteen twenty-eight. A house party to pay the rent. Twenty-five cents at the door, a piano in the front room... and a kid walks in with a tune by Mozart."),
              cue(13.0, "Play it straight, somebody yells. He does not play it straight. Listen to what sneaks in under the right hand.")])]
    # the switch: the right hand keeps Mozart's run while the stride left hand sneaks in underneath (8 beats), then the swing takes over
    morph_mel = retime(between(top, 36, 44), lambda b: b - 36, vel=86)
    morph = fade(styles.stride(prog('Am/2 E7/2 Am/2 E7/2'), vel=76, rng=rng, tenths=False, walk_every=0), 0, 8, lo=0.3) + melody_lift(morph_mel, 6, 0)
    secs.append(Section('morph4', 8, 112, 102, feel='straight', notes=morph, pedal='beat', bpb=2, perc=fade_perc(perc.pattern('stride', 4, vel=78, seed=12, bpb=2), 0, 8, lo=0.3), label='…',
        cues=[cue(0.3, "See the left hand bouncing? Low note, chord, low note, chord. That's how Harlem played piano.")]))
    pR = prog('Am/2 E7/2 Am/2 E7/2 Am/2 E7/2 Am/1 E7/1 Am/2 C/2 C/E/1 G7/1 C/2 C/E/1 G7/1 Am/2 C/1 E7/1 Am/2 C/1 E7/1 Am/2 E7/2 Am/2 E7/2 F/2 Dm/1 E7/1 Am/2 Dm/1 E7/1')
    nR = styles.stride(pR, vel=78, rng=rng, tenths=True, walk_every=4)
    melR = retime(between(top, 0, 44), lambda b: b, vel=88)
    melR = octaves(melR, below=True, vel_off=-8, pred=lambda n: 16 <= n[0] < 32 and n[1] >= 0.45)
    nR += melody_lift(melR, 6, -2) + run(9, 'chrom', 57, 88, 15.0, 0.9, vel=82, accel=True)
    secs.append(Section('stride', 44, 102, 104, feel='swing16', swing=0.66, notes=nR, pedal='beat', bpb=2, perc=perc.pattern('stride', 22, vel=78, seed=12, bpb=2), rh_ms=2, lh_ms=-5, jitter=0.006, label='Harlem, 1928', short='Harlem, 1928', tint='#d0573a',
        cues=[cue(10.0, "Mozart, with a swing in his step."), cue(20.0, "Now the landlord's at the door. Watch the left hand go double time.")]))
    secs.append(Section('hinge4', 2, 104, 128, notes=chord(['E2', 'E3', 'G#3', 'B3', 'D4'], 0, 2, 76, 'lh') + chord(['E5', 'G#5', 'B5'], 0, 2, 84), pedal='hold', perc=perc.pickup('boogie', 1, 88), label='…',
        cues=[cue(-0.6, "Rent's due. Boogie-woogie.")]))
    pW = prog('A7 A7 A7 A7 D7 D7 A7 A7 E7 D7 A7 E7 A7 A7 D7 D7 A7 E7 A7 A7')
    nW = styles.boogie(pW, vel=82, rng=rng, bass=False)
    def motif(at, vel=92, span=(0, 4)): return retime(between(top, *span), lambda b: b - span[0] + at, vel=vel)
    for k in (0, 8, 16, 24, 32): nW += motif(k)
    for k in (4, 12, 28): nW += licks.boogie_riff('A7', k, vel=82, rng=rng)
    nW += motif(48, 96, (0, 8)) + motif(56, 96, (8, 16))
    for k, sym in enumerate(['A7', 'A7', 'D7', 'D7', 'A7', 'E7', 'A7', 'A7']): nW += tremolo(sym, 64 + k * 2, 2, vel=86 + (4 if k >= 6 else 0), lo=64, hi=84)
    nW += motif(72, 100) + motif(76, 102, (0, 8)) + gliss(45, 93, 78.5, 1.3, vel=90)
    nW = melody_lift(nW, 6, -2)
    secs.append(Section('boogie', 80, 128, 132, feel='swing8', swing=0.63, notes=nW, pedal='beat', perc=perc.pattern('boogie', 20, vel=86, seed=14), rh_ms=6, lh_ms=-4, jitter=0.007, rit=0.45, gap=1.0, label="Rent's due", short="Rent's due", tint='#ffd23f',
        cues=[cue(12.0, "Hear that sour note in Mozart's tune? Over this beat it isn't sour. It's the blues.")]))
    tail = classical(shift(between(sc, 32, 44), -32), 80, 56, phrase=6, depth=8); tail = hold(tail, 11.0, 1.0) + chord(['A2', 'E3', 'A3', 'C#4', 'F#4', 'B4'], 12, 6, vel=70)
    secs.append(Section('coda', 18, 116, 84, notes=tail, pedal='beat', bpb=2, rit=0.6, gap=2.5, lead_in=0.9, jitter=0.004, label='Mozart leaves', short='Mozart leaves', tint='#d9a441',
        cues=[cue(0.4, "The party made rent. Mozart got a quarter at the door, same as everybody.")]))
    return secs

# ---------- 5. Four Notes: fate knocks → a New Orleans parade → the 1976 dance floor → fate knocks again ----------
def build_fifth():
    rng = random.Random(27)
    sc = S.load('beethoven_fifth_op67.mid')
    def seg(b0, b1, vel_rh=86, vel_lh=70):
        return classical(shift(between(sc, b0, b1), -b0), vel_rh, vel_lh, phrase=8, depth=10)
    secs = [Section('knock1', 4, 200, 200, notes=hold(seg(0, 4), 2.0, 1.5), pedal='hold', bpb=2, gap=1.3, lead_in=3.0, jitter=0.003, roll_ms=0, label='Fate knocks', short='The knock', tint='#e9e6f0',
        cues=[cue(-5.5, "Everybody knows the first four notes. Beethoven said it's fate, knocking at the door. Stick around... we're going to open the door.")])]
    secs.append(Section('knock2', 6, 200, 200, notes=hold(seg(4, 10), 2.0, 2.0), pedal='hold', bpb=2, gap=1.4, jitter=0.003, roll_ms=0, label='…'))
    body = seg(10, 48, 88, 72); body = hold(body, 34.0, 1.5)
    secs.append(Section('storm', 38, 200, 196, notes=body, pedal='beat', bpb=2, rit=0.35, gap=1.3, jitter=0.004, roll_ms=0, label='…'))
    # the snare answers the knock, the bass starts walking, and the four notes become the hook of a parade
    kn = [(0, 'snare', 70), (0.5, 'snare', 76), (1.0, 'snare', 82), (1.5, 'snare', 96), (3.0, 'snare', 72), (3.5, 'snare', 78), (4.0, 'snare', 84), (4.5, 'kick', 96)]
    secs.append(Section('hinge5', 6, 104, 104, notes=[(4.5, 1.2, 36, 86, 'bs'), (5.5, 0.5, 43, 84, 'bs')], pedal='none', perc=kn, label='…', cues=[cue(-0.8, "Outside, it's New Orleans. A parade's going by.")]))
    pP = prog('Cm7 Cm7 Fm7 Cm7 Ab7 G7 Cm7 G7 Cm7 Cm7 Fm7 Cm7 Ab7 G7 Cm7 Cm7')
    nP = fade(styles.second_line(pP, vel=84, rng=rng, bass=True), 0, 4, lo=0.5)
    def hook(at, vel=92, up=0):
        return octaves(mel(f'G{4+up}/0.5 G{4+up}/0.5 G{4+up}/0.5 D#{4+up}/2.5', vel=vel, start=at), below=True, vel_off=-6)
    for k, (at, up) in enumerate([(4, 0), (8, 0), (12, 1), (20, 0), (24, 1), (36, 0), (40, 1), (44, 1), (52, 0), (56, 1)]):
        nP += hook(at, 90 + (4 if up else 0), up)
    nP += mel('F4/0.5 F4/0.5 F4/0.5 D4/2.5', vel=90, start=16) + mel('F5/0.5 F5/0.5 F5/0.5 D5/2.5', vel=92, start=28)
    nP += licks.blues_lick('Cm7', 32, 2, near=79, vel=86, rng=rng) + licks.blues_lick('G7', 48, 2, near=76, vel=86, rng=rng) + licks.gospel_run('G7', 62.5, 1.4, 55, 86, vel=86, rng=rng, down=True)
    secs.append(Section('parade', 64, 104, 106, feel='swing8', swing=0.6, notes=melody_lift(nP, 6, -2), pedal='half', perc=fade_perc(perc.pattern('secondline', 16, vel=84, seed=31), 0, 4, lo=0.5), rh_ms=10, bs_ms=-6, jitter=0.008, label='The parade', short='New Orleans', tint='#f0c050',
        cues=[cue(10.0, "Same four notes. Now they're the hook."), cue(34.0, "Beethoven wrote a riff. It just took a hundred and sixty years to find the drums."), cue(50.0, "Hang on. The band's about to stop, and then we're going somewhere very different.")]))
    # stop time: the four notes alone, then the floor
    stop = octaves(mel('G4/0.5 G4/0.5 G4/0.5 D#4/2.5', vel=96), below=True, vel_off=-4)
    secs.append(Section('stop6', 4, 106, 100, notes=stop, pedal='hold', perc=perc.pickup('funk', 3, 92), label='…', cues=[cue(-1.0, "Now it's nineteen seventy-six. Same four notes. Disco ball.")]))
    pF = prog('Cm7 Cm7 Cm7 Cm7 Fm7 Fm7 Cm7 Cm7 Ab7 G7 Cm7 Cm7 Cm7 Cm7 Fm7 Fm7')
    nF = [n for n in styles.funk(pF, vel=86, rng=rng, bass=True) if n[4] != 'rh']
    riff = []
    for bar in range(16):
        b = bar * 4; r = 60 if bar % 8 < 4 else 65
        if bar % 4 in (0, 1, 2):
            for o, p, dd in [(0, 67, 0.2), (0.5, 67, 0.2), (1.0, 67, 0.2), (1.5, 63, 1.2), (3.0, 67, 0.2), (3.25, 70, 0.2), (3.5, 72, 0.2), (3.75, 75, 0.2)]:
                riff += [(b + o, dd, p, 92 + rng.randint(-4, 4), 'rh'), (b + o, dd, p + 12, 86, 'rh')]
        else:
            for o, p, dd in [(0, 75, 0.2), (0.5, 75, 0.2), (1.0, 75, 0.2), (1.5, 72, 0.8), (2.5, 70, 0.3), (3.0, 67, 0.3), (3.5, 63, 0.4)]:
                riff += [(b + o, dd, p, 94 + rng.randint(-4, 4), 'rh'), (b + o, dd, p + 12, 88, 'rh')]
    nF += riff + comp_rh(prog('r/4 Cm7/4 r/4 Cm7/4 r/4 Fm7/4 r/4 Cm7/4 r/4 G7/4 r/4 Cm7/4 r/4 Cm7/4 r/4 Fm7/4'), vel=66, lo=55, hi=70, hits=((1.75, 0.25), (2.5, 0.25), (3.75, 0.25)))
    nF += gliss(50, 94, 62.5, 1.3, vel=90)
    secs.append(Section('floor', 64, 100, 102, notes=melody_lift(nF, 4, -2), pedal='none', perc=perc.pattern('funk', 16, vel=90, seed=32), rh_ms=-6, bs_ms=-8, jitter=0.004, rit=0.3, gap=1.2, label='1976', short='The dance floor, 1976', tint='#ff5e8a',
        cues=[cue(16.0, "Fate, on the dance floor.")]))
    coda = hold(seg(0, 4, 82, 66), 2.0, 2.0)
    secs.append(Section('knock3', 4, 200, 200, notes=coda, pedal='hold', bpb=2, gap=1.2, lead_in=0.8, jitter=0.003, roll_ms=0, label='Fate knocks again', short='The knock, again', tint='#e9e6f0', cues=[cue(-0.6, "And then fate knocks again.")]))
    last = hold(seg(4, 10, 80, 64), 2.0, 3.0) + chord(['C2', 'G2', 'C3', 'D#3', 'G3', 'C4'], 6.2, 6, vel=64)
    secs.append(Section('knock4', 12.2, 200, 150, notes=last, pedal='hold', bpb=2, rit=0.5, gap=2.5, jitter=0.003, roll_ms=0, label='…'))
    return secs

SONGS = [
    dict(slug='elise-goes-south', title='Elise Goes South', source='Für Elise · Beethoven, 1810', style='Vienna → Havana → New Orleans → home', story='A love note that never got delivered, so it went traveling.', build=build_elise, bass_gain=0.9, perc_gain=0.65),
    dict(slug='two-am', title='2 A.M.', source='Moonlight Sonata · Beethoven, 1801', style="can't sleep → Mississippi → sunrise", story='A late-night radio host, and the sun coming up.', build=build_moonlight, bass_gain=0.9, perc_gain=0.5, room=2.0, decay=0.7, verb=0.2),
    dict(slug='eight-chords', title='Eight Chords', source='Canon in D · Pachelbel, 1680', style='the wedding → a 1955 slow dance → Motown, 1967', story='The wedding song that secretly runs the radio.', build=build_canon, bass_gain=0.95, perc_gain=0.8),
    dict(slug='rent-party', title='The Rent Party', source='Rondo alla Turca · Mozart, 1783', style="Mozart walks in → Harlem, 1928 → rent's due", story='Harlem, 1928. A house party, and a tune by Mozart.', build=build_turca, bass_gain=1.0, perc_gain=0.58),
    dict(slug='four-notes', title='Four Notes', source='Symphony No. 5 · Beethoven, 1808', style='fate knocks → a New Orleans parade → the 1976 dance floor', story='Fate knocks at the door. We open it.', build=build_fifth, bass_gain=1.0, perc_gain=0.8),
]
