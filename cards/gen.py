#!/usr/bin/env python3
"""Card backgrounds via Codex image gen. Each job in its own dir; dedupe after."""
import os, subprocess, time, hashlib
from concurrent.futures import ThreadPoolExecutor
OUT = os.path.abspath('gen')
JOBS = {
 'xray-a': "Wide landscape image. A concert grand piano seen from directly above with the lid removed, rendered as a medical X-ray radiograph: luminous translucent blue-white structure revealing the cast-iron plate, the long fan of strings, the hammers and the keys, as if they were bones. Deep black background, fine film grain, high contrast, clinical and beautiful. Place the piano in the right 60 percent of the frame, angled slightly, and leave the left 40 percent as empty black space. No text, no letters, no numbers, no watermark.",
 'xray-b': "Wide landscape image. An upright piano seen from the side, rendered as an X-ray radiograph clipped to a glowing light box: pale cyan and white internal structure, hammers, strings, keys and pedals visible like a skeleton, soft bloom, deep black surroundings, subtle film scratches. The piano fills the right half of the frame; the left half is empty and dark. No text, no letters, no numbers, no watermark.",
 'club-a': "Wide landscape cinematic photograph. A white marble bust of Ludwig van Beethoven sits on top of a black upright piano in a small, dark music club late at night. Warm amber spotlight from above right, deep blue and magenta stage glow in the background, light haze in the air, shallow depth of field, rich 35mm film color. The bust is in the right third of the frame, turned slightly left; the left two thirds are dark and softly out of focus. No text, no letters, no signs, no logos.",
 'club-b': "Wide landscape cinematic photograph. A classical white marble bust of Beethoven on a worn wooden bar counter in a dim, smoky bar at two in the morning, a single red neon glow from off-frame, cool blue shadows, a few loose sheets of handwritten music on the counter, haze, shallow depth of field, moody film look. The bust is in the right third; the left side is dark empty space. No text, no letters, no signs, no logos.",
}
def one(item):
    name, prompt = item
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True); dst = os.path.join(d, f'{name}.png')
    for attempt in range(2):
        if os.path.exists(dst): return f'{name} ok'
        t = time.time()
        msg = ("Use your image generation tool to generate exactly ONE image in landscape 16:9 (widest size available). "
               f"Then copy the exact PNG your image tool just produced (take the path from your own tool result; never pick the newest file in a directory, other sessions write there too) to {dst} . Do nothing else, do not edit the prompt. Prompt:\n\n{prompt}")
        r = subprocess.run(['codex', 'exec', '--skip-git-repo-check', '-m', 'gpt-5.6-luna', '-c', 'model_reasoning_effort=low', '-s', 'workspace-write', '-C', d, msg],
                           capture_output=True, text=True, timeout=900)
        if os.path.exists(dst): return f'{name} {time.time() - t:.0f}s'
        err = [l for l in (r.stdout + r.stderr).splitlines() if 'rror' in l or 'refus' in l.lower() or "can't" in l.lower()]
        print(f'  retry {name}: {err[-2:]}', flush=True)
    return f'{name} FAILED'
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(one, JOBS.items()): print(r, flush=True)
seen = {}
for name in JOBS:
    p = os.path.join(OUT, name, f'{name}.png')
    if os.path.exists(p):
        h = hashlib.sha1(open(p, 'rb').read()).hexdigest()
        print(name, 'DUPLICATE of ' + seen[h] if h in seen else 'unique', flush=True); seen.setdefault(h, name)
