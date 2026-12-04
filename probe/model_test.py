import sys, os, json, base64
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import xi
LINE = "Okay. Same notes up top, I'm not changing a thing. Listen to what the left hand does now."
here = os.path.dirname(os.path.abspath(__file__))
tests = [('chris', 'iP95p4xoKVk53GoZ742B', 'eleven_v4'), ('chris', 'iP95p4xoKVk53GoZ742B', 'eleven_multilingual_v2'), ('chris', 'iP95p4xoKVk53GoZ742B', 'eleven_v3'),
         ('antoine', 'edRtkKm7qEwZ8pH9ggtf', 'eleven_v4'), ('antoine', 'edRtkKm7qEwZ8pH9ggtf', 'eleven_multilingual_v2')]
for name, vid, model in tests:
    body = {'text': LINE, 'model_id': model, 'voice_settings': {'stability': 0.5, 'similarity_boost': 0.8, 'style': 0.2, 'use_speaker_boost': True}}
    try:
        r = xi.call(f'/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128', body)
        d = json.load(r)
        open(os.path.join(here, f'model-{name}-{model}.mp3'), 'wb').write(base64.b64decode(d['audio_base64']))
        print('ok ', name, model, 'dur %.1fs' % d['alignment']['character_end_times_seconds'][-1], '| quality_check:', json.dumps(d.get('quality_check'))[:200])
    except Exception as e:
        print('ERR', name, model, str(e)[:220])
print('credits:', xi.credits())
