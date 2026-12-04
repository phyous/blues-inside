"""Render MIDI through FluidSynth soundfonts to float32 numpy audio."""
import os, subprocess, tempfile, numpy as np
from scipy.io import wavfile
# Soundfonts are not in the repo. SOUNDFONT_DIR (default: ./soundfonts next to this file) holds them; SALAMANDER_SF2 / GENERALUSER_SF2 override each file.
SOUNDFONTS = os.path.expanduser(os.environ.get('SOUNDFONT_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'soundfonts')))
PIANO_SF2 = os.path.expanduser(os.environ.get('SALAMANDER_SF2', os.path.join(SOUNDFONTS, 'SalamanderGrandPiano-SF2-V3+20200602', 'SalamanderGrandPiano-V3+20200602.sf2')))
GM_SF2 = os.path.expanduser(os.environ.get('GENERALUSER_SF2', os.path.join(SOUNDFONTS, 'GeneralUser-GS', 'GeneralUser-GS.sf2')))
SR = 44100

def render(mid_path, sf2=PIANO_SF2, gain=0.6, reverb=True, room=0.4, level=0.5):
    wav = mid_path[:-4] + '.wav'
    cmd = ['fluidsynth', '-ni', '-q', '-g', str(gain), '-r', str(SR), '-F', wav,
           '-o', f'synth.reverb.active={1 if reverb else 0}', '-o', f'synth.reverb.room-size={room}',
           '-o', f'synth.reverb.level={level}', '-o', 'synth.reverb.damp=0.3', '-o', 'synth.reverb.width=0.8',
           '-o', 'synth.chorus.active=0', '-o', 'synth.polyphony=512', sf2, mid_path]
    subprocess.run(cmd, check=True, capture_output=True)
    sr, x = wavfile.read(wav)
    x = x.astype(np.float32) / 32768.0
    if x.ndim == 1: x = np.stack([x, x], 1)
    return x
