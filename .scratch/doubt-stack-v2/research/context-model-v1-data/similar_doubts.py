import json, glob, os, re, sys, math, collections
BASE = sys.argv[1]
sys.path.insert(0, os.path.dirname(__file__))
STOP = set('the a an is are was were be to of in on and or it this that what why how does do i you your for with as at by from not but if so can there then than which who when where its they them these those my me we just like right about actually mean means meaning here also would will should could get got'.split())
def toks(s): return [w for w in re.findall(r'[a-z0-9]+', s.lower()) if w not in STOP and len(w) > 2]
allpairs = []
for meta in sorted(glob.glob(f'{BASE}/*.json')):
    sid = os.path.basename(meta)[:-5]
    fs = glob.glob(f'{BASE}/{sid}/nodes/*.json')
    ns = {}
    for f in fs:
        d = json.load(open(f)); d = d.get('data', d); ns[d['id']] = d
    for n in ns.values(): n['kids'] = []
    for n in ns.values():
        if n['parent']: ns[n['parent']]['kids'].append(n['id'])
    for n in ns.values(): n['kids'].sort(key=lambda k: (ns[k]['seq'], ns[k].get('created', 0)))
    def path(n):
        p = [n]
        while p[-1]['parent']: p.append(ns[p[-1]['parent']])
        return p[::-1]
    lab = lambda n: '.'.join(str(x['seq']) for x in path(n)[1:])
    ds = [n for n in ns.values() if n['id'] != 'root']
    docs = {n['id']: toks(' '.join(t['q'] for t in n['turns']) + ' ' + n['anchor']['quote']) for n in ds}
    df = collections.Counter(w for v in docs.values() for w in set(v)); N = len(ds) or 1
    vec = {}
    for k, v in docs.items():
        c = collections.Counter(v); x = {w: c[w] * math.log(N / df[w]) for w in c}
        nrm = math.sqrt(sum(y * y for y in x.values())) or 1; vec[k] = {w: y / nrm for w, y in x.items()}
    anc = {n['id']: set(x['id'] for x in path(n)) for n in ds}
    for i, a in enumerate(ds):
        for b in ds[i + 1:]:
            if a['id'] in anc[b['id']] or b['id'] in anc[a['id']]: continue
            s = sum(vec[a['id']].get(w, 0) * y for w, y in vec[b['id']].items())
            first, second = sorted([a, b], key=lambda n: n['created'])
            allpairs.append((round(s, 2), sid[:6], lab(first), first['turns'][0]['q'][:90], lab(second), second['turns'][0]['q'][:90]))
allpairs.sort(reverse=True)
for p in allpairs[:25]: print(p)
