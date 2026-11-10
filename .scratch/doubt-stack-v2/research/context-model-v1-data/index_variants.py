"""Compare index variants for doubts: whole-Lesson, on-Path only, and earlier-in-outline
(the one chosen). Prints median/max sizes in tokens (chars/4) and the three test cases.
Usage: python3 -I index_variants.py <dir>/data/users/me"""
import json, glob, os, sys, re
B = sys.argv[1]; med = lambda xs: sorted(xs)[len(xs) // 2]
res = {'path': [], 'whole': [], 'on_path': [], 'earlier': []}
for meta in glob.glob(f'{B}/*.json'):
    sid = os.path.basename(meta)[:-5]; ns = {}
    for f in glob.glob(f'{B}/{sid}/nodes/*.json'):
        d = json.load(open(f)); d = d.get('data', d); ns[d['id']] = d
    ds = [n for n in ns.values() if n['id'] != 'root']
    def path(n):
        p = [n]
        while p[-1]['parent']: p.append(ns[p[-1]['parent']])
        return p[::-1]
    key = lambda n: tuple(x['seq'] for x in path(n)[1:]); lab = lambda n: '.'.join(map(str, key(n)))
    entry = lambda o: 12 + min(len(o['anchor']['quote']), 150) + sum(len(t['q']) for t in o['turns'])
    L = lambda t: len(t.get('a') or '') + len(t.get('q') or '')
    for d in ds:
        p = path(d); chain = {x['id'] for x in p}
        vis = {(a['id'], i) for a, c in zip(p[:-1], p[1:]) for i in range(c['anchor']['turn'] + 1)}
        prior = [o for o in ds if o['id'] not in chain and o['created'] < d['created']]
        sets = {'whole': prior, 'on_path': [o for o in prior if (o['parent'], o['anchor']['turn']) in vis],
                'earlier': [o for o in prior if key(o) < key(d)]}
        res['path'].append(sum(L(t) for a, c in zip(p[:-1], p[1:]) for t in a['turns'][:c['anchor']['turn'] + 1]))
        for k, v in sets.items(): res[k].append(sum(map(entry, v)))
        if sid.startswith('smw73p') and lab(d) == '5':
            for k, v in sets.items():
                print(f'bcrypt case ({k}):', [lab(o) for o in v if re.search('bcrypt', o['anchor']['quote'][:150] + ' '.join(t['q'] for t in o['turns']), re.I)])
for k, v in res.items(): print(f'{k}: median {med(v)//4} tokens, max {max(v)//4}')
