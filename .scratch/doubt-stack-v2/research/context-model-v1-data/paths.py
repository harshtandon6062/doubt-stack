import json, glob, os, re, sys, math, collections
BASE = sys.argv[1]
def load(sid):
    ns = {}
    for f in glob.glob(f'{BASE}/{sid}/nodes/*.json'):
        d = json.load(open(f)); d = d.get('data', d); ns[d['id']] = d
    for n in ns.values(): n['kids'] = []
    for n in ns.values():
        if n['parent']: ns[n['parent']]['kids'].append(n['id'])
    for n in ns.values(): n['kids'].sort(key=lambda k: (ns[k]['seq'], ns[k].get('created', 0)))
    return ns
def path(ns, n):
    p = [n]
    while p[-1]['parent']: p.append(ns[p[-1]['parent']])
    return p[::-1]  # root ... n
def label(ns, n):
    return '.'.join(str(x['seq']) for x in path(ns, n)[1:])
def L(t): return len(t.get('a') or '') + len(t.get('q') or '')
stats = collections.Counter(); out = []
sizes = {'fork': [], 'v1': [], 'all': []}
for meta in sorted(glob.glob(f'{BASE}/*.json')):
    sid = os.path.basename(meta)[:-5]
    if not os.path.isdir(f'{BASE}/{sid}/nodes'): continue
    ns = load(sid); root = ns['root']; doubts = [n for n in ns.values() if n['id'] != 'root']
    if not doubts: continue
    # earliest evidence that a Turn of node X existed: min created of doubts anchored in it
    seen = {}
    for d in doubts:
        k = (d['parent'], d['anchor']['turn']); seen[k] = min(seen.get(k, 9e18), d['created'])
    def existed_before(node_id, turn_idx, t):
        # any evidence that turn turn_idx of node existed before time t
        if node_id != 'root':
            nd = ns[node_id]
            if turn_idx == 0: return nd['created'] < t
        return seen.get((node_id, turn_idx), 9e18) < t or any(seen.get((node_id, j), 9e18) < t for j in range(turn_idx + 1, 99))
    for d in doubts:
        p = path(ns, d); stats['doubts'] += 1
        # jump-back / past-fork at each level
        past_any_level = []; past_exist_any = []
        for anc, child in zip(p[:-1], p[1:]):
            at = child['anchor']['turn']; later = len(anc['turns']) - 1 - at
            if later > 0:
                past_any_level.append((label(ns, anc) or 'main', later))
                # did a later turn of anc provably exist when d was created?
                if any(existed_before(anc['id'], j, d['created']) for j in range(at + 1, len(anc['turns']))):
                    past_exist_any.append(label(ns, anc) or 'main')
        if past_any_level: stats['has_turns_past_fork_now'] += 1
        if past_exist_any: stats['provably_existed_when_asked'] += 1
        if past_exist_any:
            out.append((sid, label(ns, d), past_exist_any, d['turns'][0]['q'][:110]))
        if any(l == 'main' for l in past_exist_any): stats['main_jumpback'] += 1
        if any(l != 'main' for l in past_exist_any): stats['ancestor_followup_past_fork'] += 1
        # context sizes (chars) for the first turn of d
        fork = sum(L(t) for anc, child in zip(p[:-1], p[1:]) for t in anc['turns'][:child['anchor']['turn'] + 1])
        mt = p[1]['anchor']['turn']
        v1 = sum(min(len(root['turns'][k].get('a') or ''), 14000 if k == mt else 1500) for k in range(max(0, mt - 3), mt + 1)) \
           + sum(min(len(t.get('a') or ''), 4000) for a in p[1:-1] for t in a['turns'])
        chain = set(x['id'] for x in p)
        allm = sum(L(t) for t in root['turns']) + sum(L(t) for a in p[1:-1] for t in a['turns']) \
             + sum(len(o['anchor']['quote'][:200]) + sum(len(t['q']) for t in o['turns']) + 10 for o in doubts if o['id'] not in chain)
        sizes['fork'].append(fork); sizes['v1'].append(v1); sizes['all'].append(allm)
        stats['depth_%d' % (len(p) - 1)] += 1
        stats['followups'] += len(d['turns']) - 1
print(dict(stats))
med = lambda xs: sorted(xs)[len(xs) // 2]
for k, v in sizes.items(): print(k, 'median chars', med(v), 'mean', sum(v) // len(v), 'max', max(v))
print('\nDoubts asked when content past their fork point provably existed:')
for r in out: print(' ', r)
