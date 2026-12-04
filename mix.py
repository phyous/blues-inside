"""Render assembled sections to audio, mix narration with ducking, encode MP3."""
import os, subprocess, json, hashlib
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
from midi import write_midi
from render import render, PIANO_SF2, GM_SF2, SR
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(HERE, 'tmp'); os.makedirs(TMP, exist_ok=True)

def load_audio(path):
    wav = os.path.join(TMP, hashlib.md5(path.encode()).hexdigest() + '.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', str(SR), wav], check=True)
    sr, x = wavfile.read(wav)
    return x.astype(np.float32) / 32768.0

def render_music(slug, asm, piano_gain=0.7, drum_gain=0.55):
    piano = [(t, d, p, v) for t, d, p, v, h in asm['notes'] if h != 'dr']
    dr = [(t, d, p, v) for t, d, p, v, h in asm['notes'] if h == 'dr']
    total = asm['total'] + 3.0
    pm = os.path.join(TMP, f'{slug}-piano.mid'); write_midi(pm, piano, pedal=asm['pedal'])
    x = render(pm, PIANO_SF2, gain=piano_gain)
    n = int(total * SR)
    mixd = np.zeros((n, 2), np.float32)
    mixd[:min(n, len(x))] += x[:n]
    if dr:
        dm = os.path.join(TMP, f'{slug}-drums.mid'); write_midi(dm, dr, drums=True)
        y = render(dm, GM_SF2, gain=drum_gain, reverb=True, room=0.3, level=0.25)
        mixd[:min(n, len(y))] += y[:n]
    return mixd

def rms_norm(x, target_db=-17.0):
    r = np.sqrt((x ** 2).mean() + 1e-12)
    return x * (10 ** (target_db / 20) / r)

from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import lfilter
def limiter(x, ceiling=0.95, lookahead=0.004, release=0.12):
    """Lookahead peak limiter: instant attack, exponential release."""
    mono = np.abs(x).max(1) if x.ndim > 1 else np.abs(x)
    k = max(1, int(lookahead * SR))
    env = maximum_filter1d(mono, size=2 * k + 1)
    gr = np.minimum(1.0, ceiling / (env + 1e-9))
    a = np.exp(-1.0 / (release * SR))
    smooth = lfilter([1 - a], [1, -a], 1 - gr)      # smoothed gain reduction (release)
    g = np.minimum(gr, 1 - smooth)
    g = np.minimum(g, gr)
    return x * (g[:, None] if x.ndim > 1 else g)

def compress(x, thresh_db=-22.0, ratio=2.5, window=0.08, release=0.4):
    """Gentle RMS compressor to tame the dynamic range between quiet classical and loud shout sections."""
    mono = x.mean(1) if x.ndim > 1 else x
    env = np.sqrt(uniform_filter1d(mono ** 2, size=int(window * SR)) + 1e-12)
    a = np.exp(-1.0 / (release * SR))
    env = np.maximum(env, lfilter([1 - a], [1, -a], env))
    thr = 10 ** (thresh_db / 20)
    g = np.where(env > thr, (thr / env) ** (1 - 1 / ratio), 1.0)
    return x * (g[:, None] if x.ndim > 1 else g)

def trim_tail(x, floor=2e-3, pad=1.0, fade=0.6):
    mono = np.abs(x).max(1) if x.ndim > 1 else np.abs(x)
    idx = np.nonzero(mono > floor)[0]
    end = min(len(x), (idx[-1] if len(idx) else len(x)) + int(pad * SR))
    y = x[:end].copy(); f = int(fade * SR)
    if f < len(y): y[-f:] *= np.linspace(1, 0, f)[:, None] if y.ndim > 1 else np.linspace(1, 0, f)
    return y

def duck_env(n, spans, depth=0.32, attack=0.25, release=0.9):
    """Gain envelope: 1.0 normally, `depth` inside spans (seconds), smooth edges."""
    g = np.ones(n, np.float32)
    cos = lambda m: (1 - np.cos(np.linspace(0, np.pi, m))) / 2   # raised-cosine ramp 0..1
    for a, b in spans:
        ia, ib = int(a * SR), int(b * SR)
        i0, i1 = int(max(0, a - attack) * SR), int(min(n / SR, b + release) * SR)
        g[ia:ib] = np.minimum(g[ia:ib], depth)
        ra = 1 - (1 - depth) * cos(ia - i0); g[i0:ia] = np.minimum(g[i0:ia], ra)
        rr = depth + (1 - depth) * cos(i1 - ib); g[ib:i1] = np.minimum(g[ib:i1], rr)
    return g

def place_narration(music, lines, min_gap=0.35, level=0.85, depth=0.4, room=0.0):
    """lines: [dict(t, audio(np mono), text, words)] -> (mixed, placed_lines). Pushes lines later if they would overlap."""
    n = len(music); out = music.copy(); spans = []; placed = []; t_free = 0.0
    narr = np.zeros(n, np.float32)
    for ln in lines:
        t = max(ln['t'], t_free)
        a = ln['audio'].copy()
        # trim trailing near-silence, then fade edges so a clip never starts/ends on a non-zero sample (click)
        nz = np.nonzero(np.abs(a) > 1e-3)[0]
        if len(nz): a = a[:min(len(a), nz[-1] + int(0.06 * SR))]
        fi, fo = int(0.012 * SR), int(0.05 * SR)
        a[:fi] *= np.linspace(0, 1, fi); a[-fo:] *= np.linspace(1, 0, fo)
        i0 = int(t * SR); i1 = min(n, i0 + len(a))
        narr[i0:i1] += a[:i1 - i0]
        end = t + len(a) / SR
        spans.append((t, end)); t_free = end + min_gap
        placed.append(dict(ln, t=t, end=end, audio=None))
    denv = duck_env(n, spans, depth=depth)
    out = out * denv[:, None]
    # voice chain: dry (no room: short reflections comb-filter speech and sound hollow), body + presence EQ, gentle compression
    from scipy.signal import butter, sosfilt
    from scipy.ndimage import uniform_filter1d
    body = sosfilt(butter(2, 180, 'lowpass', fs=SR, output='sos'), narr) * 0.35          # +~2.5 dB below 180 Hz
    mud = sosfilt(butter(2, [280, 520], 'bandpass', fs=SR, output='sos'), narr) * -0.25  # -~2 dB boxiness
    harsh = sosfilt(butter(2, [2600, 4200], 'bandpass', fs=SR, output='sos'), narr) * -0.18
    narr = narr + body + mud + harsh
    env = np.sqrt(uniform_filter1d(narr ** 2, size=int(0.03 * SR)) + 1e-9)
    thr = 0.12; g = np.where(env > thr, (thr / env) ** 0.45, 1.0)
    narr = narr * g * 1.25
    out += np.stack([narr, narr], 1) * level
    return out, placed

def encode_mp3(x, path, kbps=160):
    wav = path[:-4] + '.wav'
    wavfile.write(wav, SR, (limiter(x) * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-codec:a', 'libmp3lame', '-b:a', f'{kbps}k', path], check=True)
    os.remove(wav)
    return path
