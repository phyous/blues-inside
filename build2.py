#!/usr/bin/env python3
"""v2 build: assemble -> piano (sfizz or own sampler) + contrabass + sampled percussion -> master -> narration -> mp3 + json."""
import sys, os, json, time, subprocess, hashlib, shutil
import numpy as np
from scipy.io import wavfile
from engine import assemble
from midi import write_midi
from sampler import render_kit, contrabass, SR
from master import master, room_ir, limiter, section_level, trim_end
from mix import place_narration, encode_mp3, load_audio, OUT, TMP
# SFIZZ_RENDER: path to the sfizz_render binary (default: found on PATH). If it is missing, the built-in sampler in piano.py is used.
SFIZZ = shutil.which(os.path.expanduser(os.environ.get('SFIZZ_RENDER', 'sfizz_render'))) or ''
from piano import SFZ   # SALAMANDER_SFZ, default soundfonts/salamander-sfz/...

def render_piano(slug, notes, pedal, total, engine='sfizz'):
    if engine == 'sfizz' and os.path.exists(SFIZZ):
        mid = os.path.join(TMP, f'{slug}-piano2.mid'); write_midi(mid, [(t, d, p, v) for t, d, p, v, h in notes], pedal=pedal)
        wav = mid[:-4] + '.wav'
        subprocess.run([SFIZZ, '--sfz', SFZ, '--midi', mid, '--wav', wav, '--quality', '2', '--samplerate', '44100'], check=True, capture_output=True)
        sr, x = wavfile.read(wav); x = x.astype(np.float32) / (32768 if x.dtype == np.int16 else 1.0)
        if x.ndim == 1: x = np.stack([x, x], 1)
        return x
    from piano import piano
    return piano().render([(t, d, p, v) for t, d, p, v, h in notes], pedal=pedal, total_sec=total) * 0.5

def build(song, narrate=True, seed=7, engine='sfizz', verbose=True):
    t0 = time.time()
    secs = song['build']()
    asm = assemble(secs, seed=seed)
    total = asm['total'] + 3.0
    n = int(total * SR)
    piano_notes = [x for x in asm['notes'] if x[4] in ('rh', 'lh')]
    bass_notes = [(t, d, p, v) for t, d, p, v, h in asm['notes'] if h == 'bs']
    px = render_piano(song['slug'], piano_notes, asm['pedal'], total, engine)
    mix = np.zeros((n, 2), np.float32); m = min(n, len(px)); mix[:m] += px[:m] * song.get('piano_gain', 1.0)
    if bass_notes:
        bx = contrabass().render(bass_notes, total); m = min(n, len(bx)); mix[:m] += bx[:m] * song.get('bass_gain', 0.9)
    if asm['perc']:
        kx = render_kit(asm['perc'], total); m = min(n, len(kx)); mix[:m] += kx[:m] * song.get('perc_gain', 0.8)
    # trim tail
    env = np.abs(mix).max(1); idx = np.nonzero(env > 2e-3)[0]; end = min(n, (idx[-1] if len(idx) else n) + int(1.2 * SR))
    mix = mix[:end]; f = int(0.8 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
    mix = section_level(mix, asm['markers'], total)
    music = master(mix, ir=room_ir(seconds=song.get('room', 1.5), decay=song.get('decay', 0.5)), verb=song.get('verb', 0.16))
    music = trim_end(music)
    info = dict(slug=song['slug'], title=song['title'], source=song['source'], style=song['style'], story=song.get('story', ''),
                markers=[dict(t=round(t, 2), label=l, short=sh, tint=ti) for t, l, sh, ti in asm['markers']], duration=round(len(music) / SR, 2))
    encode_mp3(music, os.path.join(OUT, f"{song['slug']}-instrumental.mp3"))
    lines = []
    if narrate:
        import narrate as N
        for i, (t, text, tags) in enumerate(asm['cues']):
            mp3, meta = N.speak(text, voice=N.VOICES.get('main', N.VOICE), settings=tags.get('settings'))
            a = load_audio(mp3) * 0.9
            lines.append(dict(t=t, audio=a, text=meta['display'], words=meta['words']))
        mixed, placed = place_narration(music, lines)
        mixed = limiter(mixed, 0.95)
        encode_mp3(mixed, os.path.join(OUT, f"{song['slug']}.mp3"))
        info['lines'] = [dict(t=round(p['t'], 2), end=round(p['end'], 2), text=p['text'], words=p['words']) for p in placed]
        info['duration'] = round(len(mixed) / SR, 2)
    H = {'rh': 0, 'lh': 1, 'bs': 2}
    info['notes'] = [[round(t, 3), round(d, 2), int(p), H[h]] for t, d, p, v, h in asm['notes'] if h in H]
    info['perc'] = [[round(t, 3), name] for t, name, v in asm['perc']]
    info['beats'] = [[round(t, 3), s] for t, s in asm['beats']]
    win = int(0.2 * SR); mono = music.mean(1)
    env = [float(np.sqrt((mono[i:i + win] ** 2).mean())) for i in range(0, len(mono), win)]
    mx = max(env) + 1e-9; info['loud'] = [round(v / mx, 3) for v in env]
    json.dump(info, open(os.path.join(OUT, f"{song['slug']}.json"), 'w'), separators=(',', ':'))
    if verbose:
        print(f"{song['slug']}: {info['duration']}s, {len(asm['notes'])} notes, {len(asm['perc'])} perc, {len(lines)} lines, {time.time() - t0:.0f}s", flush=True)
        for mk in info['markers']: print(f"   {mk['t']:7.2f}  {mk['label']}")
    return info

if __name__ == '__main__':
    from songs3 import SONGS
    narrate = '--no-narration' not in sys.argv
    engine = 'own' if '--own' in sys.argv else 'sfizz'
    slugs = [a for a in sys.argv[1:] if not a.startswith('--')]
    for s in SONGS:
        if not slugs or s['slug'] in slugs: build(s, narrate=narrate, engine=engine)
