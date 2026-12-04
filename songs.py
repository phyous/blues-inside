"""Five narrated classical-to-blues arrangements. Each builder returns a list of engine.Section."""
import score as S
from engine import *
from theory import PC

def retime(notes, f, vel=None, hand=None):
    out = []
    for b, d, p, v, h in notes:
        nb = f(b); nd = max(f(b + d) - nb, 0.1)
        out.append((nb, nd, p, vel if vel is not None else v, hand or h))
    return out
def pick(notes, hand): return [n for n in notes if n[4] == hand]
def between(notes, b0, b1): return [n for n in notes if b0 - 1e-6 <= n[0] < b1 - 1e-6]
def hold(notes, b, extra): return [(bb, d + (extra if abs(bb - b) < 1e-6 else 0), p, v, h) for bb, d, p, v, h in notes]
def velmap(notes, fn): return [(b, d, p, fn(b, p, h), h) for b, d, p, v, h in notes]
def graces(notes, pred, semis=-1, hand='rh', vel_off=-16):
    out = []
    for n in notes:
        if pred(n): out.append((n[0] - 0.09, 0.09, n[2] + semis, n[3] + vel_off, hand))
        out.append(n)
    return out
def syncopate(notes, bpb=4):
    """New Orleans push: notes on beats 1 and 3 of a bar (0-based 1,3) are anticipated by half a beat."""
    out = []
    for b, d, p, v, h in notes:
        if abs(b - round(b)) < 1e-6 and int(round(b)) % bpb in (1, 3): out.append((b - 0.5, d + 0.5, p, v + 4, h))
        else: out.append((b, d, p, v, h))
    return out
def chord(names, b, d, vel=80, hand='rh'):
    return [(b, d, PC[n[:-1]] + 12 * (int(n[-1]) + 1), vel, hand) for n in names]

# =====================================================================================
# 1. Für Elise  ->  Elise Blues (slow New Orleans blues in A)
# =====================================================================================
def build_elise():
    sc = S.load('fur_Elise_WoO59.mid')
    classical = from_score(hold(between(sc, 0, 33.5), 33.0, 2.5), 76, 64)
    classical = velmap(classical, lambda b, p, h: (84 if p >= 76 else 74) if h == 'rh' else 60)
    # motif on the 12/8 grid: 1 sixteenth -> 1 triplet eighth
    f = lambda b: (b - 0.5) * 4 / 3
    top = S.top_line(sc)
    def motif(at, vel=86, with_fills=False, src=(0, 12)):
        src_notes = between(pick(sc, 'rh') if with_fills else top, *src)
        n = retime(src_notes, lambda b: f(b) + at, vel=vel)
        return graces(n, lambda x: x[2] == 69 and x[1] > 0.5, semis=-2)   # G -> A blue approach into each landing
    secs = []
    secs.append(Section('classical', 33.5, 104, 100, notes=classical, pedal='half', bpb=1.5, rit=0.45, gap=1.2, lead_in=3.0, label='Beethoven, as written',
        cues=[(-4.5, "[warmly] Beethoven. Eighteen ten. Everybody knows this one."),
              (5.3, "Listen to the right hand. E, D sharp, E, D sharp. That's a trill. Hold that thought.")]))
    # chorus A: slow it down
    pA = prog('Am7 Am7 | E7/2 Am7/2 | Am7 Am7 | E7/2 Am7/2'.replace('|', ''))
    pA = prog('Am7/4 Am7/4 E7/2 Am7/2 Am7/4 Am7/4 E7/2 Am7/2')
    # bars: [motif|A][B|C][motif|A][B|A] -> 4 bars = 16 beats
    pA = prog('Am7/2 Am7/2 E7/2 Am7/2 Am7/2 Am7/2 E7/2 Am7/2')
    nA = slow_blues(pA, vel=70) + motif(0, vel=82)
    secs.append(Section('delta', 16, 64, 64, feel='triplet', notes=nA, pedal='half', gap=0.0, label='Slow it down',
        cues=[(-2.5, "Now slow it down. Put a shuffle under it. [softly] Bring it down to the Delta."),
              (8.0, "Same notes up top. [chuckles] I didn't change a thing.")]))
    # chorus B: four chord, five chord
    pB = prog('Am7/2 Am7/2 Dm7/2 Dm7/2 E7/2 Am7/2 F7/2 E7/2')
    nB = slow_blues(pB, vel=74) + motif(0, vel=86) + comp_rh(prog('r/8 E7/2 Am7/2 F7/2 E7/2'), vel=62, lo=60, hi=76, hits=((2 * T, 0.3), (1 + 2 * T, 0.3), (3 + 2 * T, 0.3)))
    secs.append(Section('four-five', 16, 66, 68, feel='triplet', notes=nB, pedal='half', label='The four chord, the five chord',
        cues=[(3.3, "There's the four chord."), (7.4, "And the five."), (11.4, "Six chord... five chord. [softly] That's the blues turnaround.")]))
    # chorus C: B.B. King trill, 'thrill is gone' changes (8 bars)
    pC = prog('Am7 Am7 Dm7 Dm7 Am7 Am7 F7 E7')
    trill = mel('E5/0.1667 D#5 E5 D#5 E5 D#5 E5 D#5 E5 D#5 E5 D#5 E5/t B4 D5 C5/t ~G4 A4/2', vel=88)
    nC = slow_blues(pC, vel=76) + shift(trill, 0) + motif(8, vel=86) + shift(trill, 16) + motif(24, vel=90)
    nC += comp_rh(prog('r/4 Am7/4 r/4 Dm7/4 r/4 Am7/4 F7/4 E7/4'), vel=60, lo=57, hi=74, hits=((1 + 2 * T, 0.3), (3 + 2 * T, 0.3)))
    secs.append(Section('bbking', 32, 68, 70, feel='triplet', notes=nC, pedal='half', label='A B.B. King trill, 1810',
        cues=[(-2.0, "That E to D sharp? That's a B.B. King trill. [chuckles] Beethoven wrote a B.B. King lick in eighteen ten."),
              (7.3, "Minor blues. Four chord."), (23.5, "Six chord. Five chord. The thrill is gone.")]))
    # climax: shuffle boogie in A (12 bars)
    pD = prog('A7 A7 A7 A7 D7 D7 A7 A7 E7 D7 A7 E7')
    nD = boogie(pD, vel=82)
    for k in range(0, 48, 8):
        nD += motif(k, vel=92) if k < 40 else []
    nD += comp_rh(prog('r/4 A7/4 r/4 A7/4 r/4 D7/4 r/4 A7/4 E7/4 D7/4 r/4 E7/4'), vel=70, lo=60, hi=79, hits=((1.5, 0.3), (2.5, 0.3), (3.5, 0.3)))
    nD += tremolo('A7', 40, 4, vel=86, lo=64, hi=81) + tremolo('E7', 44, 4, vel=90, lo=66, hi=83)
    nD += drums('boogie', 12, vel=84)
    secs.append(Section('stomp', 48, 92, 96, feel='swing8', swing=0.64, notes=nD, pedal='beat', label='Pick it up',
        cues=[(-1.0, "[excited] Now pick it up. Stomp your foot."), (30.0, "Same notes Beethoven gave us.")]))
    # outro
    tail = from_score(between(sc, 0, 12), 70, 56)
    tail += chord(['A2', 'E3', 'A3', 'C4', 'E4', 'B4'], 12, 6, vel=64)
    secs.append(Section('outro', 18, 96, 80, notes=tail, pedal='hold', bpb=1.5, rit=0.6, gap=2.0, lead_in=0.6, label='It was always there',
        cues=[(0.5, "[softly] It was in there the whole time. He just didn't have a name for it yet.")]))
    return secs

# =====================================================================================
# 2. Moonlight Sonata  ->  Moonlight Delta (Delta blues, then church)
# =====================================================================================
def moon(bars):
    """bars: list of (bass_names, [triad names per beat...], melody_spec or None). Returns notes, beats."""
    out = []; b = 0
    for bass, arps, melody in bars:
        n = len(arps)
        for bn in bass: out += chord([bn], b, n, vel=58, hand='lh')
        for k, tri in enumerate(arps):
            for j, nm in enumerate(tri): out += chord([nm], b + k + j * T, T * 0.95, vel=60 - (0 if j == 0 else 6), hand='rh')
        if melody: out += mel(melody, vel=78, start=b)
        b += n
    return out, b
CSM = ['G#3', 'C#4', 'E4']
def build_moonlight():
    bars = [
        (['C#2', 'C#3'], [CSM] * 4, None),
        (['B1', 'B2'], [CSM] * 4, None),
        (['A1', 'A2'], [['A3', 'C#4', 'E4']] * 2, None), (['F#1', 'F#2'], [['A3', 'D4', 'F#4']] * 2, None),
        (['G#1', 'G#2'], [['G#3', 'B#3', 'F#4']] * 2 + [CSM] * 2, None),
        (['C#2', 'C#3'], [['E3', 'G#3', 'C#4']] * 3 + [CSM], 'r/3 G#4/0.75 G#4/0.25'),
        (['B#1', 'B#2'], [['G#3', 'D#4', 'F#4']] * 4, 'G#4/3 G#4/0.75 G#4/0.25'),
        (['C#2', 'C#3'], [CSM] * 2, 'G#4/2'), (['F#1', 'F#2'], [['A3', 'C#4', 'F#4']] * 2, 'A4/2'),
        (['B1', 'B2'], [['G#3', 'B3', 'E4']] * 2, 'G#4/2'), (['B1', 'B2'], [['F#3', 'A3', 'D#4']] * 2, 'F#4/2'),
        (['E2', 'E3'], [['G#3', 'B3', 'E4']] * 4, 'E4/4'),
    ]
    notes, nb = moon(bars)
    secs = [Section('classical', nb, 54, 52, feel='triplet', notes=notes, pedal='half', rit=0.5, gap=1.5, lead_in=3.0, label='Beethoven, as written',
        cues=[(-4.0, "[softly] Eighteen oh one. The Moonlight Sonata. Listen to what the right hand is doing."),
              (8.5, "Those triplets. Over and over. [warmly] That's a shuffle. He just didn't know it yet.")])]
    # Delta: arpeggio ostinato becomes a 12/8 shuffle in the LH; melody with blue notes on top
    pD = prog('C#m7 C#m7 F#m7 C#m7 G#7 F#m7 C#m7 G#7')
    def ost(p, vel=66):
        out = []; b = 0
        for sym, d in p:
            r = root_of(sym); lo = pitch(r, 37, 31, 44)
            tri = voice(sym, 55, 66, n=3, rootless=True)
            for k in range(int(d)):
                if k % 2 == 0: out.append((b + k, 0.9, lo, vel + 8, 'lh')); out.append((b + k, 0.9, lo + 12, vel, 'lh'))
                for j, q in enumerate(tri): out.append((b + k + j * T, T * 0.9, q, vel - 8 - (0 if j == 0 else 5), 'lh'))
            b += d
        return out
    melD = mel('r/3 G#4/0.75 G#4/0.25 | G#4/3 ~F#4 G#4/0.75 G#4/0.25 | G#4/2 ~G#4 A4/2 | G#4/1 ~G4 F#4/1 E4/1 ~D#4 E4/1 | '
               'G#4/0.75 G#4/0.25 G#4/2 B4/t G4/t F#4/t | E4/2 ~D#4 E4/1 G#4/1 | F#4/2 ~F4 F#4/1 E4/1 | G#4/2 B4/1 ~A4 G#4/1', vel=84)
    nD = ost(pD) + melD
    secs.append(Section('delta', 32, 56, 58, feel='triplet', notes=nD, pedal='half', label='Bring it to the Delta',
        cues=[(-2.5, "So keep the triplets. Put the weight in the left hand. [softly] Now it's a slow blues."),
              (1.0, "One chord."), (7.5, "Four chord."), (15.5, "There's the five."), (20.3, "Blue note down there. [softly] The flat five.")]))
    # church: relative major, gospel
    pG = prog('E/2 E/G#/2 A/2 B7/2 E/2 C#m7/2 F#m7/2 B7/2 E/2 E7/2 A/2 A#dim7/2 E/B/2 B7/2 E/2 B7/2')
    nG = gospel_lh(pG, vel=80) + comp_rh(pG, vel=72, lo=59, hi=78, hits=((0, 1.2), (1 + 2 * T, 0.3), (2, 1.0), (3 + 2 * T, 0.3)))
    nG += mel('G#4/0.75 G#4/0.25 G#4/2 B4/1 | G#4/2 E4/1 F#4/1 | G#4/3 A4/1 | G#4/2 F#4/1 E4/1', vel=90, start=0) + mel('B4/0.75 B4/0.25 B4/2 E5/1 | C#5/2 B4/1 G#4/1 | A4/2 B4/2 | B4/1 A4/1 G#4/2', vel=92, start=16)
    nG += drums('gospel', 8, vel=78)
    pG2 = prog('E/2 E/G#/2 A/2 A#dim7/2 E/B/2 C#m7/2 F#m7/2 B7/2 E/2 E7/2 A/2 A#dim7/2 E/B/2 B7/2 E/2 E/2')
    nG2 = gospel_lh(pG2, vel=86) + drums('gospel', 8, vel=86)
    for k, (sym, d) in enumerate(pG2):
        nG2 += tremolo(sym, k * 2, 2, vel=84 if k < 12 else 92, lo=64, hi=84)
    nG2 += mel('G#5/0.75 G#5/0.25 G#5/2 B5/1 | G#5/2 E5/1 F#5/1 | G#5/3 A5/1 | G#5/2 F#5/1 E5/1', vel=96, start=0)
    secs.append(Section('church', 32, 62, 64, feel='triplet', notes=nG, pedal='half', label='Take it to church',
        cues=[(-1.5, "Now flip it to the major. [warmly] Same key signature. Different Sunday."), (15.0, "That walk-up in the bass? That's church.")]))
    secs.append(Section('shout', 32, 66, 70, feel='triplet', notes=nG2, pedal='half', label='Shout',
        cues=[(-1.0, "[excited] Come on now.")]))
    # outro: back to C# minor, pp
    bars2 = [(['C#2', 'C#3'], [CSM] * 4, 'r/3 G#4/0.75 G#4/0.25'), (['C#2', 'C#3'], [CSM] * 4, 'G#4/4')]
    tail, nb2 = moon(bars2)
    tail += chord(['C#2', 'G#2', 'C#3', 'E3', 'G#3', 'D#4', 'G#4'], nb2, 6, vel=56)
    secs.append(Section('outro', nb2 + 5, 52, 42, feel='triplet', notes=tail, pedal='hold', rit=0.4, gap=1.5, lead_in=0.8, label='Moonlight again',
        cues=[(0.5, "[softly] Same moon. [chuckles] Different porch.")]))
    return secs

# =====================================================================================
# 3. Ode to Joy  ->  Ode to Joyful (second line, then a gospel shout)
# =====================================================================================
def build_ode():
    sc = S.load('ode.mid')
    classical = from_score(between(sc, 0, 32), 80, 66)
    classical = velmap(classical, lambda b, p, h: 86 if (h == 'rh' and p >= 67) else (68 if h == 'rh' else 62))
    secs = [Section('classical', 32, 88, 86, notes=classical, pedal='beat', rit=0.4, gap=1.0, lead_in=3.0, label='Beethoven, as written',
        cues=[(-4.0, "[warmly] Ode to Joy. Eighteen twenty four. Beethoven couldn't hear a note of it."),
              (16.5, "It's a hymn. Four parts. Everybody singing the same rhythm. Now watch.")])]
    top = S.top_line(sc)
    # second line: syncopated melody over tresillo bass
    pS = prog('G G D7 G G G D7 G')
    melS = syncopate(retime(between(top, 0, 32), lambda b: b, vel=88))
    melS = graces(melS, lambda n: n[2] == 67 and abs(n[0] - round(n[0])) < 0.01 and int(round(n[0])) % 8 == 0, semis=3 - 12)  # Bb below G: blue third
    nS = second_line(pS, vel=80) + melS + drums('secondline', 8, vel=80)
    secs.append(Section('secondline', 32, 102, 104, feel='swing8', swing=0.6, notes=nS, pedal='half', label='Second line',
        cues=[(-2.5, "Push the melody ahead of the beat. Tresillo in the left hand. [chuckles] Now it's a parade."),
              (8.0, "Same hymn. Just walking down the street."), (15.3, "Blue third right there.")]))
    # gospel shout: walk-up changes, tremolos, stop-time break
    pG = prog('G/2 G/B/2 C/2 C#dim7/2 G/D/2 E7/2 A7/2 D7/2 G/2 G7/2 C/2 C#dim7/2 G/D/2 D7/2 G/2 G/2')
    melG = retime(between(top, 0, 32), lambda b: b, vel=94)
    nG = gospel_lh(pG, vel=84) + comp_rh(pG, vel=70, lo=55, hi=72, hits=((1 + 2 * T, 0.3), (3 + 2 * T, 0.3))) + melG + drums('gospel', 8, vel=84)
    secs.append(Section('shout', 32, 108, 110, feel='triplet', notes=nG, pedal='half', label='Shout chorus',
        cues=[(-1.5, "[excited] Now take it to church. Stomp. Clap on two and four."), (19.0, "Walk the bass up. C, C sharp, D. That's gospel.")]))
    # stop-time: melody alone, then full
    melB = retime(between(top, 0, 8), lambda b: b, vel=96)
    nB = melB + chord(['G2', 'G3'], 0, 0.3, 90, 'lh') + chord(['D3', 'D4'], 4, 0.3, 90, 'lh')
    pG2 = prog('G/2 G7/2 C/2 C#dim7/2 G/D/2 E7/2 A7/2 D7/2 G/2 G/B/2 C/2 C#dim7/2 G/D/2 D7/2 G/2 G/2')
    nG2 = gospel_lh(pG2, vel=88) + drums('gospel', 8, vel=90)
    for k, (sym, d) in enumerate(pG2): nG2 += tremolo(sym, k * 2, 2, vel=86 if k < 12 else 94, lo=62, hi=84)
    nG2 += retime(between(top, 0, 32), lambda b: b, vel=100)
    secs.append(Section('break', 8, 110, 110, feel='triplet', notes=nB, pedal='beat', label='Stop time',
        cues=[(0.2, "Stop time. [softly] Just the melody.")]))
    secs.append(Section('shout2', 32, 112, 116, feel='triplet', notes=nG2, pedal='half', label='Everybody',
        cues=[(-0.5, "[excited] Everybody!")]))
    tail = from_score(shift(between(sc, 48, 64), -48), 74, 60)
    tail = hold(tail, 14, 3)
    secs.append(Section('outro', 18, 84, 70, notes=tail, pedal='beat', rit=0.5, gap=2.0, lead_in=0.8, label='Hymn again',
        cues=[(2.0, "[warmly] Joy is joy. Eighteen twenty four or last Sunday.")]))
    return secs

# =====================================================================================
# 4. Rondo alla Turca  ->  Alla Turca Rag (stride, then boogie)
# =====================================================================================
def build_turca():
    sc = S.load('KV331_3_RondoAllaTurca.mid')
    classical = from_score(hold(between(sc, 0, 44), 43.0, 1.0), 82, 62)
    classical = velmap(classical, lambda b, p, h: (88 if p >= 81 else 80) if h == 'rh' else 58)
    secs = [Section('classical', 44, 118, 120, notes=classical, pedal='beat', bpb=2, rit=0.4, gap=1.0, lead_in=3.0, label='Mozart, as written',
        cues=[(-5.0, "[warmly] Mozart. Seventeen eighty three. Rondo alla Turca. Everybody's phone ringtone."),
              (16.5, "Right hand's running. Left hand's marching. Keep that in mind.")])]
    top = S.top_line(sc)
    # stride rag: swung sixteenths over oom-pah
    pR = prog('Am/2 E7/2 Am/2 E7/2 Am/2 E7/2 Am/1 E7/1 Am/2 C/2 C/E/1 G7/1 C/2 C/E/1 G7/1 Am/2 C/1 E7/1 Am/2 C/1 E7/1 '
              'Am/2 E7/2 Am/2 E7/2 F/2 Dm/1 E7/1 Am/2 Dm/1 E7/1')
    melR = retime(between(top, 0, 44), lambda b: b, vel=86)
    nR = stride(pR, vel=78) + melR
    secs.append(Section('rag', 44, 96, 102, feel='swing16', swing=0.66, notes=nR, pedal='beat', bpb=2, label='Stride it',
        cues=[(-2.0, "Now swing the sixteenths. Oom-pah in the left hand. [chuckles] That's a rag."),
              (8.0, "Scott Joplin would've been fine with this."), (16.5, "Same chords Mozart wrote. C major. Back to A minor.")]))
    # boogie: A7 twelve-bar, the minor third as a blue note
    pB = prog('A7 A7 A7 A7 D7 D7 A7 A7 E7 D7 A7 E7 A7 A7 A7 A7 D7 D7 A7 A7 E7 D7 A7 E7')
    def motif(at, vel=92, span=(0, 4)): return retime(between(top, *span), lambda b: b - span[0] + at, vel=vel)
    nB = boogie(pB, vel=84) + drums('boogie', 24, vel=84)
    for k in (0, 8, 16, 24, 32): nB += motif(k)
    nB += motif(48, vel=96, span=(0, 8)) + motif(56, vel=96, span=(8, 16)) + motif(64, vel=98, span=(0, 8))
    nB += comp_rh(prog('r/4 A7/4 r/4 A7/4 r/4 D7/4 r/4 A7/4 r/4 D7/4 r/4 E7/4'), vel=70, lo=60, hi=79, hits=((1.5, 0.3), (2.5, 0.3), (3.5, 0.3)))
    nB += tremolo('A7', 40, 4, vel=88, lo=64, hi=81) + tremolo('E7', 44, 4, vel=92, lo=66, hi=83)
    for k, sym in enumerate(['A7', 'A7', 'D7', 'D7', 'A7', 'A7', 'E7', 'D7', 'A7', 'E7']):
        nB += tremolo(sym, 72 + k * 2 + (0 if k < 4 else 0), 2, vel=90 + (4 if k >= 6 else 0), lo=64, hi=84) if k < 4 or k >= 6 else []
    nB += motif(80, vel=100, span=(0, 4)) + motif(84, vel=100, span=(0, 4)) + motif(88, vel=104, span=(0, 8))
    secs.append(Section('boogie', 96, 126, 134, feel='swing8', swing=0.63, notes=nB, pedal='beat', label='Boogie',
        cues=[(-1.0, "[excited] Boogie woogie. Left hand, eight to the bar."),
              (6.0, "Mozart's minor third over a dominant seventh? [chuckles] That's a blue note."), (31.0, "Five chord."), (46.5, "[excited] One more time. Louder."), (78.0, "Bring it home.")]))
    tail = from_score(shift(between(sc, 32, 44), -32), 78, 58)
    tail = hold(tail, 11.0, 1.0) + chord(['A2', 'E3', 'A3', 'C#4', 'F#4', 'B4'], 12, 5, vel=70)
    secs.append(Section('outro', 17, 116, 90, notes=tail, pedal='beat', bpb=2, rit=0.5, gap=3.0, lead_in=0.8, label='Mozart again',
        cues=[(0.5, "[warmly] Seventeen eighty three. [softly] He was just early.")]))
    return secs

# =====================================================================================
# 5. Prelude in C  ->  Prelude in C, Sunday Morning (gospel)
# =====================================================================================
def build_bach():
    sc = S.load('wtk1-prelude1.mid', hands={1: 'lh', 2: 'rh'})
    classical = from_score(between(sc, 0, 32), 74, 62)
    classical = velmap(classical, lambda b, p, h: 70 + (8 if p >= 76 else 0) if h == 'rh' else 60)
    secs = [Section('classical', 32, 72, 70, notes=classical, pedal='half', rit=0.4, gap=1.0, lead_in=3.0, label='Bach, as written',
        cues=[(-4.0, "[warmly] Bach. Seventeen twenty two. Prelude in C. No melody. Just the changes."),
              (12.0, "Every bar is one chord, broken up. Listen to the chords move.")])]
    # Bach's own voicings per bar
    bars = []
    for bar in range(12):
        ps = sorted({p for b, d, p, v, h in sc if bar * 4 <= b < bar * 4 + 2})
        bars.append(ps)
    def church(bar_list, vel=74, trem=False, start=0.0):
        out = []
        for i, ps in enumerate(bar_list):
            b = start + i * 4; bass = ps[0] - 12; upper = ps[1:]
            fifth = bass + 7 if bass + 7 < ps[1] else bass - 5
            out += [(b, 1.8, bass, vel + 8, 'lh'), (b, 1.8, bass + 12, vel, 'lh'), (b + 2, 1.8, fifth, vel + 4, 'lh'), (b + 2, 1.8, fifth + 12, vel - 2, 'lh')]
            out += [(b + 1, 0.6, q, vel - 14, 'lh') for q in ps[1:3]] + [(b + 3, 0.6, q, vel - 14, 'lh') for q in ps[1:3]]
            if trem:
                hi = [q + 12 for q in upper]
                k = 0; t = b
                while t < b + 4 - 1e-6:
                    src = upper if k % 2 == 0 else hi
                    out += [(t, 0.15, q, vel + (0 if k % 2 == 0 else -6), 'rh') for q in src]
                    t += 1 / 6; k += 1
            else:
                out += [(b, 1.2, q, vel + 2, 'rh') for q in upper] + [(b, 1.2, upper[-1] + 12, vel + 4, 'rh')]
                out += [(b + 1 + 2 * T, 0.3, q, vel - 10, 'rh') for q in upper]
                out += [(b + 2, 1.0, q, vel, 'rh') for q in upper] + [(b + 3 + 2 * T, 0.3, q, vel - 8, 'rh') for q in upper]
        return out
    nC = church(bars[:8]) + drums('stomp_soft', 8, vel=70)
    secs.append(Section('church', 32, 60, 62, feel='triplet', notes=nC, pedal='half', label='Sunday morning',
        cues=[(-2.5, "Now slow it down. Twelve eight. [warmly] Same chords, voiced like a church organ."),
              (3.5, "That's a two five one. Bach wrote it. The church kept it."), (24.0, "Push on the and of two. Push on the and of four.")]))
    nS = church(bars[:8], vel=84, trem=True) + church(bars[8:12], vel=90, trem=True, start=32) + drums('gospel', 12, vel=84)
    secs.append(Section('shout', 48, 76, 84, feel='triplet', notes=nS, pedal='half', label='Shout',
        cues=[(-1.5, "[excited] Now shout it."), (20.0, "Bach wrote the changes. [chuckles] Sunday morning wrote the feel."), (43.0, "Seventh chord with the flat nine. That's bar twelve. That's Bach.")]))
    # amen tag: plagal cadence then the opening bar
    amen = chords('F/C/2 C/2 F/C/2 C/4', vel=80, lo=60, hi=79) + mel('F2/2 C2/2 F2/2 C2/4', hand='lh', vel=84) + mel('F3/2 C3/2 F3/2 C3/4', hand='lh', vel=70)
    tail = shift(from_score(between(sc, 0, 8), 68, 56), 10) + chord(['C2', 'G2', 'C3', 'E3', 'G3', 'D4', 'E4'], 18, 6, vel=60)
    secs.append(Section('amen', 24, 66, 56, feel='triplet', notes=amen + tail, pedal='half', rit=0.5, gap=2.0, lead_in=0.5, label='Amen',
        cues=[(0.3, "[softly] Amen."), (9.5, "[warmly] Seventeen twenty two. Still works.")]))
    return secs

SONGS = [
    dict(slug='elise-blues', title='Elise Blues', source='Für Elise (Beethoven, 1810)', style='slow New Orleans blues → boogie shuffle', build=build_elise),
    dict(slug='moonlight-delta', title='Moonlight Delta', source='Moonlight Sonata, 1st mvt (Beethoven, 1801)', style='Delta blues → gospel in E', build=build_moonlight),
    dict(slug='ode-to-joyful', title='Ode to Joyful', source='Ode to Joy (Beethoven, 1824)', style='second line → gospel shout', build=build_ode),
    dict(slug='alla-turca-rag', title='Alla Turca Rag', source='Rondo alla Turca (Mozart, 1783)', style='stride rag → boogie-woogie', build=build_turca),
    dict(slug='prelude-sunday', title='Prelude in C, Sunday Morning', source='Prelude in C, WTC I (Bach, 1722)', style='12/8 gospel → shout', build=build_bach),
]
