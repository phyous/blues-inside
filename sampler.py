"""Sample-based instruments rendered straight to audio (no MIDI): one-shot percussion kit + pitched contrabass."""
import os, glob, re, random, functools
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
SR = 44100
# Sample libraries are not in the repo. SOUNDFONT_DIR (default: ./soundfonts next to this file) holds them; VSCO2_DIR overrides the VSCO-2-CE path.
SOUNDFONTS = os.path.expanduser(os.environ.get('SOUNDFONT_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'soundfonts')))
VSCO = os.path.expanduser(os.environ.get('VSCO2_DIR', os.path.join(SOUNDFONTS, 'VSCO-2-CE')))
PERC = os.path.join(VSCO, 'Percussion'); V1 = os.path.join(VSCO, 'VSCO 1 Percussion', 'drums')

@functools.lru_cache(maxsize=4096)
def load(path):
    x, sr = sf.read(path, dtype='float32', always_2d=True)
    if sr != SR: x = resample_poly(x, SR, sr, axis=0).astype(np.float32)
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    # trim leading silence, normalise peak
    env = np.abs(x).max(1); i0 = max(0, int(np.argmax(env > 0.004)) - 8)
    x = x[i0:].copy(); x /= (np.abs(x).max() + 1e-6)
    f = min(len(x), int(0.0015 * SR)); x[:f] *= np.linspace(0, 1, f)[:, None]
    return x

def _layers(pattern):
    """Group files by velocity layer (v\\d) with round-robins."""
    files = sorted(glob.glob(pattern)); L = {}
    for f in files:
        m = re.search(r'_v(\d+)', f); L.setdefault(int(m.group(1)) if m else 1, []).append(f)
    return [L[k] for k in sorted(L)]

# Kit: name -> (velocity layers (low..high) each a list of round-robin files, gain, pan, pitch-shift semitones)
KIT = {
 'kick':    (_layers(f'{PERC}/BDrumNewhit_v*_rr*_Sum.wav'), 0.9, 0.0, 0),
 'stomp':   (_layers(f'{PERC}/BDrumNewhit_v*_rr*_Sum.wav'), 0.55, -0.1, -5),
 'snare':   (_layers(f'{PERC}/Snare2-HitSN_v*_rr*_Sum.wav'), 0.6, 0.15, 0),
 'snare_off': (_layers(f'{PERC}/Snare2-HitNS_v*_rr*_Sum.wav'), 0.55, 0.15, 0),
 'brush':   (_layers(f'{PERC}/Snare2-taps_v*_rr*_Sum.wav'), 0.5, 0.15, 0),
 'tamb':    (_layers(f'{PERC}/Tamb1-Hit_v*_rr*_Sum.wav'), 0.45, 0.35, 0),
 'tamb_shake': (_layers(f'{PERC}/Tamb1-Shake_v*_rr*_Sum.wav'), 0.4, 0.35, 0),
 'conga':   (_layers(f'{PERC}/Conga-HitN_v*_rr*_Sum.wav'), 0.7, -0.3, 0),
 'conga_tap': (_layers(f'{PERC}/Conga-Tap1_v*_rr*_Sum.wav'), 0.5, -0.3, 0),
 'quinto':  (_layers(f'{PERC}/Quinto-HitN_v*_rr*_Sum.wav'), 0.65, 0.3, 0),
 'quinto_tap': (_layers(f'{PERC}/Quinto-Tap1_v*_rr*_Sum.wav'), 0.5, 0.3, 0),
 'tumba':   (_layers(f'{PERC}/Tumba-HitN_v*_rr*_Sum.wav'), 0.75, -0.45, 0),
 'claves':  (_layers(f'{PERC}/Claves1_Hit_v*_rr*_Sum.wav'), 0.5, 0.4, 0),
 'cowbell': (_layers(f'{PERC}/Cowbell1_Hit_v*_rr*_Sum.wav'), 0.5, 0.25, 0),
 'guiro':   (_layers(f'{PERC}/Guiro-Hit_v*_rr*_Sum.wav'), 0.4, -0.2, 0),
 'guiro_long': ([[f'{PERC}/Guiro-M_v1_Sum.wav']], 0.4, -0.2, 0),
 'triangle': (_layers(f'{PERC}/Triangle6-Hit_v*_rr*_Sum.wav'), 0.3, 0.45, 0),
 'crash':   (_layers(f'{PERC}/cymbal-crash1_mf_rr*.wav'), 0.4, 0.2, 0),
 'ride':    ([[f'{PERC}/susCymb1-hitstick_mp_rr1.wav', f'{PERC}/susCymb1-hitstick_mp_rr2.wav']], 0.35, 0.3, 0),
 'bell':    ([[f'{PERC}/susCymb1-hit-bell_mf.wav']], 0.35, 0.3, 0),
 'bongo_hi': ([[f'{V1}/other/Bongos/HighBongo1.wav', f'{V1}/other/Bongos/HighBongo2.wav']], 0.6, 0.35, 0),
 'bongo_lo': ([[f'{V1}/other/Bongos/LowBongo1.wav', f'{V1}/other/Bongos/LowBongo2.wav']], 0.6, 0.2, 0),
}

def _synth(name):
    """Designed one-shots for sounds the library lacks: handclap, foot thump, hi-hat, shaker, cross-stick."""
    rng = np.random.default_rng(hash(name) % 2**32 + random.randint(0, 9))
    t = np.arange(int(0.6 * SR)) / SR
    if name == 'clap':
        x = np.zeros_like(t)
        for k, g in enumerate([1.0, 0.8, 0.7, 0.9]):
            d = int((0.0 + k * 0.011 + rng.uniform(0, 0.004)) * SR)
            burst = rng.normal(0, 1, len(t)) * np.exp(-t / (0.012 if k < 3 else 0.09))
            x[d:] += g * burst[:len(t) - d]
        from scipy.signal import butter, sosfilt
        x = sosfilt(butter(2, [900, 5500], 'bandpass', fs=SR, output='sos'), x)
    elif name == 'thump':
        x = np.sin(2 * np.pi * (55 + 40 * np.exp(-t / 0.03)) * t) * np.exp(-t / 0.11) + 0.3 * rng.normal(0, 1, len(t)) * np.exp(-t / 0.01)
    elif name == 'hat':
        from scipy.signal import butter, sosfilt
        x = sosfilt(butter(2, 7000, 'highpass', fs=SR, output='sos'), rng.normal(0, 1, len(t))) * np.exp(-t / 0.035)
    elif name == 'hat_open':
        from scipy.signal import butter, sosfilt
        x = sosfilt(butter(2, 6000, 'highpass', fs=SR, output='sos'), rng.normal(0, 1, len(t))) * np.exp(-t / 0.22)
    elif name == 'shaker':
        from scipy.signal import butter, sosfilt
        x = sosfilt(butter(2, [4000, 12000], 'bandpass', fs=SR, output='sos'), rng.normal(0, 1, len(t))) * (np.exp(-t / 0.05) * (1 - np.exp(-t / 0.006)))
    elif name == 'cross':   # cross-stick / rim click
        x = np.sin(2 * np.pi * 1900 * t) * np.exp(-t / 0.006) + 0.6 * np.sin(2 * np.pi * 420 * t) * np.exp(-t / 0.03) + 0.4 * rng.normal(0, 1, len(t)) * np.exp(-t / 0.004)
    else: raise KeyError(name)
    x = x / (np.abs(x).max() + 1e-9)
    return np.stack([x, x], 1).astype(np.float32)
SYNTH_GAIN = {'clap': 0.55, 'thump': 0.8, 'hat': 0.28, 'hat_open': 0.3, 'shaker': 0.3, 'cross': 0.45}
SYNTH_PAN = {'clap': 0.2, 'thump': 0.0, 'hat': 0.3, 'hat_open': 0.3, 'shaker': -0.35, 'cross': 0.15}

def pitch_shift(x, semis):
    if semis == 0: return x
    r = 2 ** (-semis / 12)
    from fractions import Fraction
    fr = Fraction(r).limit_denominator(200)
    return resample_poly(x, fr.numerator, fr.denominator, axis=0).astype(np.float32)

def pan2(x, pan):
    l = np.sqrt(0.5 * (1 - pan)); r = np.sqrt(0.5 * (1 + pan))
    return np.stack([x[:, 0] * l * 1.414, x[:, 1] * r * 1.414], 1)

def render_kit(hits, total_sec, seed=1):
    """hits: [(t_sec, name, vel 1..127)] -> stereo float32."""
    rng = random.Random(seed)
    out = np.zeros((int((total_sec + 2) * SR), 2), np.float32)
    for t, name, vel in hits:
        if name in KIT:
            layers, gain, pan, shift = KIT[name]
            layers = [l for l in layers if l]
            if not layers: continue
            li = min(len(layers) - 1, int(vel / 128 * len(layers)))
            x = load(rng.choice(layers[li]))
            if shift: x = pitch_shift(x, shift)
        else:
            x = _synth(name); gain = SYNTH_GAIN[name]; pan = SYNTH_PAN[name]
        g = gain * (0.25 + 0.75 * (vel / 127) ** 1.3) * rng.uniform(0.93, 1.07)
        x = pan2(x, pan + rng.uniform(-0.04, 0.04)) * g
        i0 = int(t * SR); i1 = min(len(out), i0 + len(x))
        if i0 < 0 or i0 >= len(out): continue
        out[i0:i1] += x[:i1 - i0]
    return out

# ---------- pitched: solo contrabass pizzicato ----------
class Pitched:
    def __init__(self, folder, pattern, gain=1.0, pan=-0.15, release=0.08):
        from theory import PC
        self.samples = {}  # midi -> [velocity layers -> [files]]
        for f in glob.glob(os.path.join(folder, pattern)):
            m = re.search(r'_([A-G]#?)(\d)_v(\d+)_rr(\d+)', f)
            if not m: continue
            midi = PC[m.group(1)] + 12 * (int(m.group(2)) + 1)
            self.samples.setdefault(midi, {}).setdefault(int(m.group(3)), []).append(f)
        self.keys = sorted(self.samples); self.gain, self.pan, self.release = gain, pan, release
    def render(self, notes, total_sec, seed=2):
        """notes: [(t, dur, midi, vel)]"""
        rng = random.Random(seed)
        out = np.zeros((int((total_sec + 2) * SR), 2), np.float32)
        for t, d, p, v in notes:
            k = min(self.keys, key=lambda q: abs(q - p))
            layers = self.samples[k]; ls = sorted(layers)
            li = ls[min(len(ls) - 1, int(v / 128 * len(ls)))]
            x = load(rng.choice(layers[li]))
            x = pitch_shift(x, p - k)
            n = min(len(x), int((d + self.release) * SR)); x = x[:n].copy()
            r = int(self.release * SR)
            if n > r: x[-r:] *= np.linspace(1, 0, r)[:, None]
            g = self.gain * (0.3 + 0.7 * (v / 127) ** 1.2) * rng.uniform(0.95, 1.05)
            x = pan2(x, self.pan) * g
            i0 = int(t * SR); i1 = min(len(out), i0 + len(x))
            if 0 <= i0 < len(out): out[i0:i1] += x[:i1 - i0]
        return out

def contrabass():
    return Pitched(os.path.join(VSCO, 'Strings', 'Solo Contrabass', 'Pizz'), 'BKCtbss_Pizz_*.wav', gain=1.1)
