"""Minimal Standard MIDI File writer. Times are in seconds (PPQ 1000 @ 60 BPM => 1 tick = 1 ms)."""
import struct

def _varlen(n):
    out = [n & 0x7F]; n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80); n >>= 7
    return bytes(reversed(out))

def write_midi(path, notes, pedal=(), program=0, drums=False):
    """notes: iterable of (t_sec, dur_sec, midi_pitch, velocity[, channel]). pedal: (t_sec, on_bool)."""
    ch_default = 9 if drums else 0
    ev = []
    if not drums:
        ev.append((0, 0, bytes([0xC0 | ch_default, program])))
    for n in notes:
        t, d, p, v = n[:4]; ch = n[4] if len(n) > 4 else ch_default
        p = int(max(0, min(127, round(p)))); v = int(max(1, min(127, round(v))))
        t0 = int(round(t * 1000)); t1 = int(round((t + max(d, 0.02)) * 1000))
        ev.append((t0, 1, bytes([0x90 | ch, p, v])))
        ev.append((t1, 0, bytes([0x80 | ch, p, 0])))
    for t, on in pedal:
        ev.append((int(round(t * 1000)), 0 if not on else 1, bytes([0xB0 | ch_default, 64, 127 if on else 0])))
    ev.sort(key=lambda e: (e[0], e[1]))
    track = bytearray()
    track += _varlen(0) + b'\xFF\x51\x03' + struct.pack('>I', 1_000_000)[1:]  # tempo: 1 s per quarter
    last = 0
    for t, _, msg in ev:
        track += _varlen(t - last) + msg; last = t
    track += _varlen(0) + b'\xFF\x2F\x00'
    with open(path, 'wb') as f:
        f.write(b'MThd' + struct.pack('>IHHH', 6, 0, 1, 1000))
        f.write(b'MTrk' + struct.pack('>I', len(track)) + bytes(track))
