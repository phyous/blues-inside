import json, urllib.parse, sys
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import xi
seen = {}
queries = [dict(search='southern'), dict(search='soulful'), dict(search='new orleans'), dict(search='warm conversational'), dict(search='smooth'), dict(search='gospel'), dict(search='jazz'), dict(search='raspy warm'), dict(descriptives='warm'), dict(descriptives='soulful')]
for q in queries:
    params = dict(gender='male', language='en', page_size=30, **q)
    try:
        d = json.load(xi.call('/v1/shared-voices?' + urllib.parse.urlencode(params)))
    except Exception as e:
        print('ERR', q, str(e)[:120]); continue
    for v in d.get('voices', []):
        if v['voice_id'] in seen: continue
        seen[v['voice_id']] = v
print(len(seen), 'voices')
rows = sorted(seen.values(), key=lambda v: -(v.get('cloned_by_count') or 0))
for v in rows[:60]:
    print(f"{v['voice_id']} | {v.get('public_owner_id','')[:10]} | {v['name'][:34]:<34} | {v.get('accent','')[:14]:<14} | {v.get('age','')[:11]:<11} | {v.get('descriptive','')[:12]:<12} | {v.get('use_case','')[:14]:<14} | cloned {v.get('cloned_by_count',0):>6} | {str(v.get('description',''))[:110]}")
