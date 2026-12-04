import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import xi
NEG = ['vocals', 'singing', 'lyrics', 'rap', 'synthesizer', 'electronic', 'lo-fi', 'drums']
def ch(text, secs, styles, adh='high'):
    return {'text': text, 'duration_ms': int(secs*1000), 'positive_styles': styles, 'negative_styles': NEG, 'context_adherence': adh}
plan = [
  ch("[Theme]\n{solo grand piano, early romantic Viennese bagatelle in A minor: the right hand trills a semitone, E then D-sharp, back and forth five times, then steps down B, D, C and lands on A over a gentle rolling broken-chord left hand; delicate classical rubato}", 14,
     ['solo piano', 'classical', 'romantic era bagatelle', 'A minor', 'delicate', 'rubato', 'concert grand piano', 'instrumental', 'acoustic']),
  ch("[Blues]\n{the same semitone melody now played as a slow swinging New Orleans blues: walking bass in the left hand, flat thirds and blue notes, gospel chords, triplet feel, still solo piano}", 16,
     ['solo piano blues', 'New Orleans', 'swing triplet feel', 'walking left hand', 'blue notes', 'gospel chords', 'soulful', 'instrumental', 'acoustic piano']),
]
here = os.path.dirname(os.path.abspath(__file__))
before = xi.credits()[0]
try: print(json.dumps(xi.music(plan, os.path.join(here, 'elise-nameless.mp3'))))
except Exception as e: print('ERR', e)
print('credits used:', xi.credits()[0] - before)
