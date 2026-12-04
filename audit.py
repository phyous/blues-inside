import sys, os, json, numpy as np
from mix import load_audio, SR
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
for slug in sys.argv[1:]:
    info = json.load(open(f'out/{slug}.json'))
    x = load_audio(f'out/{slug}-instrumental.mp3')
    n = len(x); win = SR // 2
    rms = np.array([np.sqrt((x[i:i+win]**2).mean()) for i in range(0, n - win, win)])
    t = np.arange(len(rms)) * 0.5
    print(f'== {slug} {info["duration"]}s peak={np.abs(x).max():.2f}')
    ms = info['markers'] + [dict(t=info['duration'], label='end')]
    for a, b in zip(ms, ms[1:]):
        seg = rms[(t >= a['t']) & (t < b['t'])]
        db = 20*np.log10(seg + 1e-9)
        quiet = (db < -40).sum() * 0.5
        print(f"   {a['t']:7.1f}-{b['t']:6.1f} {a['label']:<34} rms {db.mean():6.1f} dB  max {db.max():6.1f}  min {db.min():6.1f}  quiet {quiet:4.1f}s")
    fig, ax = plt.subplots(2, 1, figsize=(16, 6), sharex=True)
    step = 50; ax[0].plot(np.arange(0, n, step) / SR, x[::step], lw=0.3, color='#345'); ax[0].set_ylim(-1, 1)
    ax[1].plot(t, 20*np.log10(rms + 1e-9), color='#a34'); ax[1].set_ylim(-50, 0); ax[1].set_ylabel('RMS dB')
    for m in info['markers']:
        for a_ in ax: a_.axvline(m['t'], color='k', lw=0.6, ls='--')
        ax[0].text(m['t'] + 0.3, 0.85, m['label'], fontsize=8)
    for ln in info.get('lines', []): ax[1].axvspan(ln['t'], ln['end'], color='#fc8', alpha=0.5)
    fig.suptitle(f'{slug} ({info["duration"]}s)'); fig.tight_layout(); fig.savefig(f'out/{slug}-audit.png', dpi=80)
