#!/usr/bin/env python3
"""List tie/record lines whose code could give a record after t extension columns (table flat spots)."""
import sys, os, re, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lit import overlay
LOGS = os.path.join(HERE, '..', 'logs')
TMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 3
bc = {}
def ov(q):
    if q not in bc:
        b = {}
        for x in open(os.path.join(HERE, '..', 'tables', f'bounds_q{q}.txt')):
            nn, kk, lb, ub = map(int, x.split()); b[(nn, kk)] = (lb, ub)
        bc[q] = (overlay(q, b), b)
    return bc[q]
seen = {}
for f in glob.glob(os.path.join(LOGS, '*.out')):
    for l in open(f):
        if not l.startswith(('TIE', 'RECORD')): continue
        g = dict(re.findall(r'(\w+)=([\w,.-]+)', l))
        if 'cnt' not in g or 's2' not in g: continue
        q, n, k, d, cnt, m = int(g['q']), int(g['n']), int(g['k']), int(g['d']), int(g['cnt']), int(g['m'])
        o, b = ov(q)
        if d < o.get((n, k), 0): continue
        ts = [t for t in range(1, TMAX + 1) if (n + t, k) in o and d + t > o[(n + t, k)]]
        if not ts: continue
        key = (q, n, k, d, g['m'], g.get('t1'), g.get('t2'), g.get('na', '0'))
        if key not in seen or cnt < seen[key][0]: seen[key] = (cnt, ts, l.strip())
rows = sorted(seen.items(), key=lambda kv: kv[1][0] * int(kv[0][4]))
for key, (cnt, ts, l) in rows:
    q, n, k, d, m = key[:5]
    print(f'pts={cnt*int(m):5d} q={q} n={n} k={k} d={d} cnt={cnt} m={m} t={ts} size={q**k/(q-1):.2e} |', l)
