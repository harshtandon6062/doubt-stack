"""Find Turns where the question refers to something elsewhere, or the answer says it can't see something.
Usage: python3 -I missing_context.py <dir>/data/users/me   (run from that directory's parent, or adjust globs)"""
import json, glob, re, sys
B = sys.argv[1]
A = re.compile(r"(?i)(can'?t see|cannot see|don'?t see|excerpts? above|i don'?t have (the|your|access)|hasn'?t shown|i'?ll assume|didn'?t mention)")
Q = re.compile(r"(?i)(earlier|you said|you mentioned|previous|last time|other doubt|again|already|we (did|learned|covered|discussed|explained))")
for f in sorted(glob.glob(f'{B}/*/nodes/*.json')):
    d = json.load(open(f)); d = d.get('data', d)
    for i, t in enumerate(d['turns']):
        a, q = t.get('a') or '', t.get('q') or ''
        ma, mq = A.search(a), Q.search(q)
        if ma or mq:
            print(('A' if ma else '') + ('Q' if mq else ''), f.split('/')[-3][:6], d['id'][-6:], 't%d' % i, '|', q[:150].replace('\n', ' '))
            if ma: print('     A…', a[max(0, ma.start() - 100):ma.end() + 120].replace('\n', ' '))
