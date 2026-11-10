import json, glob, sys, datetime
BASE, sid = sys.argv[1], sys.argv[2]; want = sys.argv[3:]
ns = {}
for f in glob.glob(f'{BASE}/{sid}*/nodes/*.json'):
    d = json.load(open(f)); d = d.get('data', d); ns[d['id']] = d
def path(n):
    p = [n]
    while p[-1]['parent']: p.append(ns[p[-1]['parent']])
    return p[::-1]
lab = lambda n: '.'.join(str(x['seq']) for x in path(n)[1:])
by = {lab(n): n for n in ns.values() if n['id'] != 'root'}
root = ns['root']
print('MAIN TURNS:', [(i, t['q'][:70]) for i, t in enumerate(root['turns'])])
for w in want:
    if w.startswith('main'):
        i = int(w[4:]); print(f'\n--- main turn {i}: {root["turns"][i]["q"][:200]}\n{root["turns"][i]["a"][:1500]}'); continue
    n = by[w]
    print(f'\n=== {w} created {datetime.datetime.fromtimestamp(n["created"]/1000):%m-%d %H:%M} anchor turn {n["anchor"]["turn"]} quote: {n["anchor"]["quote"][:200]}')
    for i, t in enumerate(n['turns']): print(f'  [{i}] Q: {t["q"][:400]}\n      A: {(t["a"] or "")[:700]}')
