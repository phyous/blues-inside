"""ElevenLabs v3 narration with word timestamps. Cached by text hash so retries don't spend credits."""
import os, json, base64, hashlib, re
import xi
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'narration'); os.makedirs(CACHE, exist_ok=True)
VOICE = 'edRtkKm7qEwZ8pH9ggtf'   # Antoine - warm, conversational (main narrator)
VOICES = {'main': 'iP95p4xoKVk53GoZ742B', 'chris': 'iP95p4xoKVk53GoZ742B', 'brian': 'nPczCjzI2devNBz1zQrb', 'chriso': 'O25OBJSCm417f6WHn13t', 'antoine': 'edRtkKm7qEwZ8pH9ggtf', 'grant': 'ToW5f6Q4JNOYHENdBd0v', 'roger': 'CwhRBWXzGAHq8TQ4Fs17'}
MODEL = 'eleven_multilingual_v2'
SETTINGS = {'stability': 0.5, 'similarity_boost': 0.75, 'style': 0.2, 'use_speaker_boost': False}
TAG = re.compile(r'\[[^\]]+\]\s*')

def speak(text, prev=None, nxt=None, voice=VOICE, settings=None):
    voice = VOICES.get(voice, voice); settings = settings or SETTINGS
    key = hashlib.md5(f'{voice}|{MODEL}|{json.dumps(settings)}|{text}'.encode()).hexdigest()[:12]
    mp3 = os.path.join(CACHE, key + '.mp3'); meta = os.path.join(CACHE, key + '.json')
    if os.path.exists(mp3) and os.path.exists(meta):
        return mp3, json.load(open(meta))
    body = {'text': text, 'model_id': MODEL, 'voice_settings': settings}
    pass  # eleven_v3 does not accept previous_text/next_text
    pass
    r = xi.call(f'/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128', body)
    d = json.load(r)
    open(mp3, 'wb').write(base64.b64decode(d['audio_base64']))
    words = words_from_alignment(text, d.get('alignment') or {})
    m = {'text': text, 'display': TAG.sub('', text).strip(), 'words': words}
    json.dump(m, open(meta, 'w'))
    return mp3, m

def words_from_alignment(text, al):
    chars = al.get('characters') or []; t0 = al.get('character_start_times_seconds') or []; t1 = al.get('character_end_times_seconds') or []
    # mark characters that belong to [tags]
    in_tag = [False] * len(chars); depth = 0
    for i, c in enumerate(chars):
        if c == '[': depth += 1
        in_tag[i] = depth > 0
        if c == ']': depth = max(0, depth - 1)
    words = []; cur = ''; ws = None
    for i, c in enumerate(chars):
        if in_tag[i]: continue
        if c.isspace():
            if cur: words.append({'w': cur, 's': round(ws, 3), 'e': round(t1[i - 1], 3)}); cur = ''
        else:
            if not cur: ws = t0[i]
            cur += c
    if cur: words.append({'w': cur, 's': round(ws, 3), 'e': round(t1[len(chars) - 1], 3)})
    return words
