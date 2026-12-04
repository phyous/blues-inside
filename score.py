"""Load Mutopia MIDI scores into beat-based note lists: (beat, dur, pitch, vel, hand)."""
import mido, os
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name, hands=None):
    """hands: dict track_index -> 'rh'|'lh'. Default: track 1 = rh, track 2 = lh."""
    m = mido.MidiFile(os.path.join(HERE, 'scores', name))
    hands = hands or {1: 'rh', 2: 'lh'}
    out = []
    for i, tr in enumerate(m.tracks):
        t = 0; on = {}
        for msg in tr:
            t += msg.time
            if msg.type == 'note_on' and msg.velocity > 0: on.setdefault(msg.note, []).append(t)
            elif msg.type in ('note_off', 'note_on'):
                if on.get(msg.note):
                    t0 = on[msg.note].pop(0)
                    if i in hands: out.append((t0 / m.ticks_per_beat, (t - t0) / m.ticks_per_beat, msg.note, 80, hands[i]))
    out.sort()
    return out
def slice_(notes, b0, b1, shift=True):
    return [((b - b0) if shift else b, min(d, b1 - b), p, v, h) for b, d, p, v, h in notes if b0 <= b < b1]
def scale(notes, k):
    return [(b * k, d * k, p, v, h) for b, d, p, v, h in notes]
def transpose(notes, n):
    return [(b, d, p + n, v, h) for b, d, p, v, h in notes]
def shift(notes, db):
    return [(b + db, d, p, v, h) for b, d, p, v, h in notes]
def top_line(notes, hand='rh'):
    """Highest note starting at each onset (melody)."""
    by = {}
    for n in notes:
        if n[4] == hand: by.setdefault(round(n[0], 4), []).append(n)
    return [max(v, key=lambda n: n[2]) for _, v in sorted(by.items())]
