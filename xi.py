"""Shared ElevenLabs helpers. The key is read from the ELEVENLABS_API_KEY environment variable and never printed."""
import json, os, time, urllib.request, urllib.error
KEY = os.environ.get('ELEVENLABS_API_KEY', '')
BASE = 'https://api.elevenlabs.io'

def call(path, body=None, method=None, timeout=600, accept=None):
    if not KEY: raise RuntimeError('ELEVENLABS_API_KEY is not set')
    h = {'xi-api-key': KEY, 'Content-Type': 'application/json'}
    if accept: h['Accept'] = accept
    req = urllib.request.Request(BASE + path, method=method or ('POST' if body is not None else 'GET'),
                                 data=json.dumps(body).encode() if body is not None else None, headers=h)
    for attempt in range(4):
        try:
            return urllib.request.urlopen(req, timeout=timeout)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors='replace')[:800]
            if e.code == 429 and attempt < 3:
                time.sleep(20); continue
            raise RuntimeError(f'HTTP {e.code} {path}: {msg}')

def credits():
    s = json.load(call('/v1/user/subscription'))
    return s['character_count'], s['character_limit']

def music(chunks, out_path, fmt='mp3_44100_128', seed=None):
    body = {'model_id': 'music_v2_5', 'composition_plan': {'chunks': chunks}}
    if seed is not None: body['seed'] = seed
    t0 = time.time()
    r = call(f'/v1/music?output_format={fmt}', body)
    data = r.read()
    open(out_path, 'wb').write(data)
    return {'song_id': r.headers.get('song-id'), 'seconds': round(time.time() - t0, 1), 'bytes': len(data)}
