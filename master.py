"""Mastering chain: synthetic room IR convolution, EQ, bus compression, limiter."""
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt, lfilter
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR = 44100

def room_ir(seconds=1.6, decay=0.55, predelay=0.012, width=0.9, seed=3, bright=0.35):
    """Stereo IR: sparse early reflections + exponentially decaying filtered noise tail."""
    rng = np.random.default_rng(seed)
    n = int(seconds * SR); t = np.arange(n) / SR
    tail = rng.normal(0, 1, (n, 2)) * np.exp(-t / decay)[:, None]
    # darker over time: lowpass the tail progressively (simple 2-stage)
    tail = sosfilt(butter(1, 5500 + 4000 * bright, 'lowpass', fs=SR, output='sos'), tail, axis=0)
    tail[:, 1] = width * tail[:, 1] + (1 - width) * tail[:, 0]
    ir = np.zeros((n + int(predelay * SR), 2), np.float32)
    ir[int(predelay * SR):] += tail * 0.12
    for d, g in [(0.009, 0.5), (0.017, 0.4), (0.026, 0.3), (0.034, 0.22), (0.047, 0.18)]:
        i = int((predelay + d) * SR); ir[i, 0] += g * rng.uniform(0.7, 1.0); ir[i + int(0.0007 * SR), 1] += g * rng.uniform(0.7, 1.0)
    ir /= np.abs(ir).sum(0).max() / 1.2
    return ir

def reverb(x, ir, mix=0.18):
    wet = np.stack([fftconvolve(x[:, 0], ir[:, 0])[:len(x)], fftconvolve(x[:, 1], ir[:, 1])[:len(x)]], 1)
    return x * (1 - mix * 0.5) + wet * mix

def eq(x, low_cut=32, low_shelf=(110, 1.0), presence=(3200, 1.08), air=(11000, 1.05)):
    y = sosfilt(butter(2, low_cut, 'highpass', fs=SR, output='sos'), x, axis=0)
    # simple shelves via parallel band boosts
    if presence[1] != 1:
        band = sosfilt(butter(2, [presence[0] * 0.7, presence[0] * 1.4], 'bandpass', fs=SR, output='sos'), y, axis=0)
        y = y + band * (presence[1] - 1)
    if air[1] != 1:
        band = sosfilt(butter(2, air[0], 'highpass', fs=SR, output='sos'), y, axis=0)
        y = y + band * (air[1] - 1)
    if low_shelf[1] != 1:
        band = sosfilt(butter(2, low_shelf[0], 'lowpass', fs=SR, output='sos'), y, axis=0)
        y = y + band * (low_shelf[1] - 1)
    return y.astype(np.float32)

def compress(x, thresh_db=-20.0, ratio=2.2, window=0.06, release=0.35, makeup=1.0):
    mono = x.mean(1)
    env = np.sqrt(uniform_filter1d(mono ** 2, size=int(window * SR)) + 1e-12)
    a = np.exp(-1.0 / (release * SR))
    env = np.maximum(env, lfilter([1 - a], [1, -a], env))
    thr = 10 ** (thresh_db / 20)
    g = np.where(env > thr, (thr / env) ** (1 - 1 / ratio), 1.0)
    return (x * g[:, None] * makeup).astype(np.float32)

def limiter(x, ceiling=0.95, lookahead=0.006, release=0.12):
    """Lookahead limiter with a ramped attack (no gain steps -> no clicks) and exponential release."""
    mono = np.abs(x).max(1); k = max(2, int(lookahead * SR))
    env = maximum_filter1d(mono, size=2 * k + 1)
    gr = np.minimum(1.0, ceiling / (env + 1e-9))
    gr = uniform_filter1d(gr, size=k)                 # ramp the attack over the first half of the lookahead
    gr = np.minimum(gr, np.minimum(1.0, ceiling / (maximum_filter1d(mono, size=k + 1) + 1e-9)))  # never under-limit
    a = np.exp(-1.0 / (release * SR))
    smooth = lfilter([1 - a], [1, -a], 1 - gr)
    g = np.minimum(gr, 1 - smooth)
    g = uniform_filter1d(g, size=max(2, k // 3))      # soften any remaining corners
    return (x * g[:, None]).astype(np.float32)

def rms_norm(x, target_db=-16.5):
    r = np.sqrt((x ** 2).mean() + 1e-12); return x * (10 ** (target_db / 20) / r)

def saturate(x, drive=1.15):
    return (np.tanh(x * drive) / np.tanh(drive)).astype(np.float32)

def master(x, ir=None, verb=0.16, target_db=-16.0):
    y = eq(x)
    y = reverb(y, ir if ir is not None else room_ir(), mix=verb)
    y = compress(rms_norm(y, -20.0))
    y = saturate(rms_norm(y, -17.5), 1.1)
    return limiter(rms_norm(y, target_db), 0.95)


def section_level(x, markers, total, lo_db=-22.5, hi_db=-14.5, xfade=1.2):
    """Per-section RMS trim toward [lo, hi] dB so quiet classical passages and loud band sections sit closer together."""
    n = len(x); bounds = [int(t * SR) for t, *_ in markers] + [n]
    g = np.ones(n, np.float32)
    for a, b in zip(bounds, bounds[1:]):
        seg = x[a:b]
        if len(seg) < SR: continue
        r = 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)
        target = min(max(r, lo_db), hi_db)
        g[a:b] = 10 ** ((target - r) / 20)
    k = int(xfade * SR)
    if k > 1:
        kern = np.hanning(k); kern /= kern.sum()
        g = np.convolve(g, kern, mode='same').astype(np.float32)
    return x * g[:, None]

def trim_end(x, floor_db=-52, pad=0.9, fade=0.7):
    mono = np.abs(x).max(1); thr = 10 ** (floor_db / 20)
    idx = np.nonzero(mono > thr)[0]; end = min(len(x), (idx[-1] if len(idx) else len(x)) + int(pad * SR))
    y = x[:end].copy(); f = int(fade * SR)
    if f < len(y): y[-f:] *= np.linspace(1, 0, f)[:, None]
    return y
