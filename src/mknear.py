#!/usr/bin/env python3
"""Collect near-miss TIE lines (Construction-X type, L>=3) that have not been deep-searched yet.
usage: mknear.py tag maxcnt  ->  writes logs/near{tag}_q{q}.txt"""
import sys, os, re, glob, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lit import overlay
LOGS = os.path.join(HERE, '..', 'logs')
tag = sys.argv[1]; maxcnt = int(sys.argv[2])
done = set()
for f in glob.glob(os.path.join(LOGS, 'near*_q*.txt')) + glob.glob(os.path.join(LOGS, 'near_q*.txt')):
    for l in open(f):
        g = dict(re.findall(r'(\w+)=([\w,.-]+)', l))
        if 'q' in g: done.add((int(g['q']), int(g['n']), int(g['k']), int(g['m']), g.get('t1'), g.get('t2')))
best = {}
for f in glob.glob(os.path.join(LOGS, '*.out')):
    for l in open(f):
        if not l.startswith('TIE'): continue
        g = dict(re.findall(r'(\w+)=([\w,.-]+)', l))
        if 'na' not in g or int(g['na']) < 1 or 'cnt' not in g or 's2' not in g: continue
        L = len(g['s2'].split(','))
        if L < 3: continue
        q, n, k, d, cnt = int(g['q']), int(g['n']), int(g['k']), int(g['d']), int(g['cnt'])
        key = (q, n, k, int(g['m']), g.get('t1'), g.get('t2'))
        if key in done: continue
        if key not in best or (d, -cnt) > best[key][0]: best[key] = ((d, -cnt), l.strip())
bc = {}
out = {}
for key, ((d, mc), l) in best.items():
    q, n, k = key[:3]
    if q not in bc:
        b = {}
        for x in open(os.path.join(HERE, '..', 'tables', f'bounds_q{q}.txt')):
            nn, kk, lb, ub = map(int, x.split()); b[(nn, kk)] = (lb, ub)
        bc[q] = overlay(q, b)
    if d < bc[q][(n, k)] or -mc > maxcnt: continue
    out.setdefault(q, []).append((-mc, l))
for q, v in sorted(out.items()):
    v.sort()
    with open(os.path.join(LOGS, f'near{tag}_q{q}.txt'), 'w') as fh:
        for c, l in v: fh.write(l + '\n')
    print(q, len(v), [c for c, _ in v])
