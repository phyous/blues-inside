import sys, os, json, threading
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import xi
NEG = ['vocals', 'singing', 'lyrics', 'rap', 'synthesizer', 'electronic', 'lo-fi', 'muddy mix']
def ch(text, secs, styles, adh='high'):
    return {'text': text, 'duration_ms': int(secs*1000), 'positive_styles': styles, 'negative_styles': NEG, 'context_adherence': adh}
PROBES = {
 'elise': [
   ch("[Theme]\n{solo grand piano performs the opening of Beethoven's Für Elise exactly as written: the famous alternating E and D-sharp right-hand motif, A minor, delicate classical rubato, no accompaniment}", 14,
      ['solo piano', 'classical', 'Beethoven Für Elise', 'faithful rendition', 'delicate', 'rubato', 'concert grand piano', 'instrumental', 'intimate', 'acoustic']),
   ch("[Blues]\n{the same Für Elise melody is now played as a slow swinging New Orleans blues: walking bass in the left hand, blue notes, gospel chords, triplet feel, still solo piano}", 16,
      ['solo piano blues', 'New Orleans', 'swing triplet feel', 'walking left hand', 'blue notes', 'gospel chords', 'soulful', 'instrumental', 'acoustic piano']),
 ],
 'turca': [
   ch("[Theme]\n{solo grand piano performs the opening of Mozart's Rondo alla Turca exactly as written, A minor, brisk and precise classical articulation}", 12,
      ['solo piano', 'classical', 'Mozart Rondo alla Turca', 'faithful rendition', 'precise', 'brisk', 'concert grand piano', 'instrumental', 'acoustic']),
   ch("[Stride]\n{the same Rondo alla Turca melody is now a ragtime stride piano stomp: oom-pah left hand, syncopated right hand, playful, joyful, solo piano}", 16,
      ['stride piano', 'ragtime', 'syncopated', 'oom-pah left hand', 'joyful', 'New Orleans', 'instrumental', 'acoustic piano', 'playful']),
 ],
}
here = os.path.dirname(os.path.abspath(__file__))
before = xi.credits()[0]
res = {}
def run(name):
    try: res[name] = xi.music(PROBES[name], os.path.join(here, f'{name}.mp3'))
    except Exception as e: res[name] = str(e)
ts = [threading.Thread(target=run, args=(n,)) for n in PROBES]
[t.start() for t in ts]; [t.join() for t in ts]
print(json.dumps(res, indent=1))
print('credits used:', xi.credits()[0] - before)
