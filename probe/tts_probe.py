import sys, os, json, base64
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import xi
VOICE = 'CwhRBWXzGAHq8TQ4Fs17'  # Roger
body = {'text': "[warmly] It's the blues, really. Three chords. One, four, five. [chuckles] It just wasn't invented yet.",
        'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.5, 'similarity_boost': 0.8, 'style': 0.4, 'use_speaker_boost': True}}
before = xi.credits()[0]
try:
    r = xi.call(f'/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128', body)
    d = json.load(r)
    here = os.path.dirname(os.path.abspath(__file__))
    open(os.path.join(here, 'tts-roger.mp3'), 'wb').write(base64.b64decode(d['audio_base64']))
    al = d.get('alignment') or {}
    print('keys:', list(d.keys()), '| chars:', len(al.get('characters', [])), '| last end:', (al.get('character_end_times_seconds') or [None])[-1])
    print(''.join(al.get('characters', []))[:200])
except Exception as e:
    print('ERR', e)
print('credits used:', xi.credits()[0] - before)
