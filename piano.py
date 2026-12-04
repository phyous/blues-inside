"""Minimal SFZ sampler for the Salamander Grand Piano V3 (velocity layers, pitch shift, sustain pedal, release envelope,
release/harmonic samples, pedal noise). notes: [(t, dur, pitch, vel)], pedal: [(t, on)] -> stereo float32."""
import os, re, functools, random
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from fractions import Fraction
SR = 44100
# Sample libraries are not in the repo. SOUNDFONT_DIR (default: ./soundfonts next to this file) holds them; SALAMANDER_SFZ overrides the piano path.
SOUNDFONTS = os.path.expanduser(os.environ.get('SOUNDFONT_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'soundfonts')))
SFZ = os.path.expanduser(os.environ.get('SALAMANDER_SFZ', os.path.join(SOUNDFONTS, 'salamander-sfz', 'SalamanderGrandPianoV3_44.1khz16bit', 'SalamanderGrandPianoV3.sfz')))
ROOT = os.path.dirname(SFZ)

def parse_sfz(path=SFZ):
    regions = []; group = {}
    for line in open(path, encoding='utf-8', errors='replace'):
        line = line.split('//')[0].strip()
        if not line: continue
        for chunk in re.split(r'(?=<)', line):
            chunk = chunk.strip()
            if not chunk: continue
            head, _, rest = chunk.partition('>')
            ops = dict(re.findall(r'(\w+)=(\S+)', rest))
            if head == '<group': group = ops
            elif head == '<region': regions.append({**group, **ops})
    return regions

class Piano:
    def __init__(self, path=SFZ, max_poly=None):
        rs = parse_sfz(path)
        self.notes, self.release, self.pedal_down, self.pedal_up = [], [], [], []
        for r in rs:
            r['_file'] = os.path.join(ROOT, r['sample'].replace('\\', '/'))
            if 'on_locc64' in r or 'on_hicc64' in r:
                (self.pedal_down if int(r.get('on_locc64', 0)) > 64 else self.pedal_up).append(r)
            elif r.get('trigger') == 'release': self.release.append(r)
            else: self.notes.append(r)
        self.rel_t = float(rs[0].get('ampeg_release', 1.0)) if rs else 1.0

    @staticmethod
    def _match(regions, key, vel):
        for r in regions:
            if int(r.get('lokey', 0)) <= key <= int(r.get('hikey', 127)) and int(r.get('lovel', 1)) <= vel <= int(r.get('hivel', 127)):
                return r
        return None

    @functools.lru_cache(maxsize=2048)
    def _load(self, path, frames):
        x, sr = sf.read(path, dtype='float32', always_2d=True, frames=frames)
        if x.shape[1] == 1: x = np.repeat(x, 2, 1)
        return x

    def _play(self, r, key, vel, hold_sec, out, t0, gain_db=0.0, decay_t=None):
        kc = int(r.get('pitch_keycenter', key)); semis = key - kc
        need = int((hold_sec + self.rel_t * 1.6 + 0.05) * SR * (2 ** (-semis / 12)) + 2)
        x = self._load(r['_file'], need)
        if semis:
            fr = Fraction(2 ** (-semis / 12)).limit_denominator(400)
            x = resample_poly(x, fr.numerator, fr.denominator, axis=0)
        vt = float(r.get('amp_veltrack', 100)) / 100
        g = (1 - vt) + vt * (vel / 127) ** 2
        g *= 10 ** ((float(r.get('volume', 0)) + gain_db) / 20)
        n = len(x); hold = int(hold_sec * SR)
        env = np.ones(n, np.float32)
        if hold < n:
            tt = np.arange(n - hold) / SR
            env[hold:] = np.exp(-tt / (decay_t or (self.rel_t * 0.33)))
        y = x * (env * g)[:, None]
        # cut where the envelope is negligible
        cut = np.argmax(env < 1e-3) if (env < 1e-3).any() else n
        y = y[:cut]
        i0 = int(t0 * SR); i1 = min(len(out), i0 + len(y))
        if 0 <= i0 < len(out): out[i0:i1] += y[:i1 - i0]

    def render(self, notes, pedal=(), total_sec=None, seed=5, with_release=True, with_pedal_noise=True):
        rng = random.Random(seed)
        total_sec = total_sec or (max(t + d for t, d, p, v in notes) + 4)
        out = np.zeros((int((total_sec + 3) * SR), 2), np.float32)
        ped = sorted(pedal)
        def pedal_release_time(t_off):
            """If the pedal is down at t_off, the note sustains until the next pedal-up."""
            state = False; last_t = -1
            for t, on in ped:
                if t > t_off: break
                state = on
            if not state: return t_off
            for t, on in ped:
                if t > t_off and not on: return t
            return total_sec
        for t, d, p, v in notes:
            v = int(max(1, min(127, round(v)))); p = int(p)
            r = self._match(self.notes, p, v)
            if not r: continue
            t_off = pedal_release_time(t + d)
            self._play(r, p, v, t_off - t, out, t)
            if with_release:
                rr = self._match(self.release, p, v)
                if rr:
                    rt = float(rr.get('rt_decay', 0)); held = t_off - t
                    self._play(rr, p, v, 0.0, out, t_off, gain_db=-rt * held - 2, decay_t=0.8)
        if with_pedal_noise:
            for t, on in ped:
                regs = self.pedal_down if on else self.pedal_up
                if regs:
                    r = rng.choice(regs); self._play(r, int(r.get('pitch_keycenter', 60)), 60, 0.0, out, t, gain_db=-6, decay_t=0.6)
        return out

_PIANO = None
def piano():
    global _PIANO
    if _PIANO is None: _PIANO = Piano()
    return _PIANO
