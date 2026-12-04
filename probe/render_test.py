import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from midi import write_midi
from render import render, GM_SF2
from scipy.io import wavfile
# piano: A minor arpeggio + chord with pedal, varying velocity
notes = [(0.0, 0.3, 57, 60), (0.25, 0.3, 64, 70), (0.5, 0.3, 69, 80), (0.75, 0.3, 72, 90), (1.0, 2.0, 76, 100),
         (1.5, 1.5, 45, 90), (3.0, 1.5, 52, 40), (3.5, 2.5, 60, 110), (3.5, 2.5, 64, 110), (3.5, 2.5, 67, 110)]
write_midi('probe/t_piano.mid', notes, pedal=[(0.0, True), (3.4, False), (3.5, True), (6.5, False)])
p = render('probe/t_piano.mid')
print('piano', p.shape, p.shape[0]/44100, 'peak', np.abs(p).max(), 'rms', np.sqrt((p**2).mean()))
# drums: kick 36, stomp-ish low tom 41, clap 39, tambourine 54, shaker 82
d = [(i*0.5, 0.2, 36 if i%2==0 else 39, 100) for i in range(8)] + [(i*0.25, 0.1, 54, 70) for i in range(16)] + [(4.5, 0.3, 41, 110)]
write_midi('probe/t_drums.mid', d, drums=True)
q = render('probe/t_drums.mid', sf2=GM_SF2, reverb=False)
print('drums', q.shape, 'peak', np.abs(q).max(), 'rms', np.sqrt((q**2).mean()))
# note-onset timing check: first onset in piano render
env = np.abs(p).mean(1); i = np.argmax(env > 0.01); print('first onset at', i/44100, 's')
