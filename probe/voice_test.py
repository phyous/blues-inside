import sys, os, json, base64, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import xi
CANDS = {  # voice_id: (public_owner_id, name)
 'O25OBJSCm417f6WHn13t': ('35e3a3bf36', 'Chris O'), 'edRtkKm7qEwZ8pH9ggtf': ('6dfbbeaf18', 'Antoine'),
 'CXAc4DNZL6wonQQNlNgZ': ('ea2bc94f43', 'Marco'), 'rWyjfFeMZ6PxkHqD3wGC': ('4411355f51', 'Tyrese Tate'),
 'l9tGNEOXywIMjpp2p3gN': ('29c468b4d9', 'Neil Junior'), 'ToW5f6Q4JNOYHENdBd0v': ('c8294b16e0', 'Grant'),
}
# need full public_owner_id: look them up again from shared-voices
full = {}
for q in ['Chris O.', 'Antoine', 'Marco - Southern', 'Tyrese Tate', 'Neil Junior', 'Grant - Guided']:
    d = json.load(xi.call('/v1/shared-voices?' + urllib.parse.urlencode(dict(search=q, gender='male', page_size=10))))
    for v in d['voices']:
        if v['voice_id'] in CANDS: full[v['voice_id']] = v['public_owner_id']
mine = {v['voice_id'] for v in json.load(xi.call('/v2/voices?page_size=100'))['voices']}
for vid, (_, name) in CANDS.items():
    if vid in mine: print('already in library:', name); continue
    try:
        r = xi.call(f'/v1/voices/add/{full[vid]}/{vid}', {'new_name': name})
        print('added', name, json.load(r))
    except Exception as e: print('ADD FAIL', name, str(e)[:160])
LINE = "[warmly] Now slow it down. Put a shuffle under it. Same notes up top, I didn't change a thing. [chuckles] That's the blues. It just wasn't invented yet."
here = os.path.dirname(os.path.abspath(__file__))
for vid, (_, name) in CANDS.items():
    try:
        r = xi.call(f'/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128',
                    {'text': LINE, 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.45, 'similarity_boost': 0.8, 'style': 0.4, 'use_speaker_boost': True}})
        d = json.load(r); p = os.path.join(here, f'voice-{name.replace(" ", "")}.mp3'); open(p, 'wb').write(base64.b64decode(d['audio_base64']))
        print('ok', name, (d['alignment']['character_end_times_seconds'] or [0])[-1], 's')
    except Exception as e: print('TTS FAIL', name, str(e)[:200])
print('credits left:', xi.credits())
