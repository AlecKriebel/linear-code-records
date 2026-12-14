#!/usr/bin/env python3
"""Collect RECORD lines from the search logs, verify the new ones independently (register.py) and list derived improvements."""
import glob, re, json, os, subprocess, sys
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(root, 'src'))
from lit import lit_only, overlay
recs_fn = os.path.join(root, 'results', 'records.json')
recs = json.load(open(recs_fn)) if os.path.exists(recs_fn) else {}
have = {}
for r in recs.values():
    key = (r['q'], r['n'], r['k']); have[key] = max(have.get(key, 0), r['d_verified'])
B = {}
def bounds(q):
    if q not in B:
        b = {}
        for l in open(os.path.join(root, 'tables', f'bounds_q{q}.txt')):
            n, k, lb, ub = map(int, l.split()); b[(n, k)] = (lb, ub)
        B[q] = (b, lit_only(q, b))
    return B[q]
best = {}
for fn in glob.glob(os.path.join(root, 'logs', '*.out')):
    for line in open(fn, errors='replace'):
        if not line.startswith('RECORD'): continue
        g = lambda key: int(re.search(r'\b' + key + r'=(-?\d+)', line).group(1))
        try: q, n, k, d, cnt = g('q'), g('n'), g('k'), g('d'), g('cnt')
        except Exception: continue
        if 's2=' not in line or not line.rstrip().split('s2=')[1]: continue
        b, lit = bounds(q)
        if (n, k) not in b or d <= lit[(n, k)]: continue          # not beyond table + literature
        key = (q, n, k)
        if key not in best or (d, -cnt) > (best[key][0], -best[key][1]): best[key] = (d, cnt, line.strip())
new = [(key, v) for key, v in sorted(best.items()) if v[0] > have.get(key, 0)]
print(f'{len(best)} distinct record parameter sets in logs, {len(new)} not yet verified')
for (q, n, k), (d, cnt, line) in new:
    fam = (q ** k - 1) // (q - 1)
    if fam > 6e9: print(f'  SKIP (too large to enumerate here): q={q} n={n} k={k} d={d}'); continue
    out = subprocess.run([sys.executable, os.path.join(root, 'verify', 'register.py'), line], capture_output=True, text=True)
    print('  ' + (out.stdout.strip() or out.stderr.strip()[-300:]))
# derived improvements implied by the verified records (puncturing, lengthening, subcodes, shortening)
recs = json.load(open(recs_fn))
for tag, r in recs.items():          # re-evaluate novelty against the current literature overlay
    b, lit = bounds(r['q']); ll = lit.get((r['n'], r['k']))
    r['lit_lb'] = ll
    r['improves'] = bool(r['rank_ok'] and r['table_lb'] is not None and r['d_verified'] > r['table_lb'] and (ll is None or r['d_verified'] > ll))
json.dump(recs, open(recs_fn, 'w'), indent=1)
direct = {(r['q'], r['n'], r['k']) for r in recs.values() if r.get('improves')}
der = []
for q in sorted({r['q'] for r in recs.values()}):
    b, lit = bounds(q); ov = overlay(q, b)
    for nk in sorted(b):
        if ov[nk] > lit[nk] and (q,) + nk not in direct: der.append((q,) + nk + (lit[nk], ov[nk]))
print('derived improvements (q,n,k,old,new):', der)
json.dump(der, open(os.path.join(root, 'results', 'derived.json'), 'w'))
print('verified records:', sorted((r['q'], r['n'], r['k'], r['d_verified']) for r in recs.values() if r.get('improves')))
