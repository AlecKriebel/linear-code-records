#!/usr/bin/env python3
"""Sweep over three-component codes (x-1) h1 h2 with na repetition coordinates.
usage: sweep3.py q nmax Qmax Timprove slack nproc rank seed kmin kmax [mlo mhi]"""
import sys, os, time, math, gc
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from br3 import BR3, Server, configs3
from lit import overlay

q, nmax, Qmax = int(sys.argv[1]), int(sys.argv[2]), int(float(sys.argv[3]))
Timp, slack, nproc, rank, seed = float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8])
kmin, kmax = int(sys.argv[9]), int(sys.argv[10])
mlo = int(sys.argv[11]) if len(sys.argv) > 11 else 2
mhi = int(sys.argv[12]) if len(sys.argv) > 12 else nmax - 1
NAMAX = int(os.environ.get('NAMAX', '3'))
p = {2: 2, 3: 3, 4: 2, 5: 5, 7: 7, 8: 2, 9: 3}[q]

bounds = {}
for line in open(os.path.join(HERE, '..', 'tables', f'bounds_q{q}.txt')):
    n, k, lb, ub = map(int, line.split()); bounds[(n, k)] = (lb, ub)
_ov = overlay(q, bounds); bounds = {nk: (_ov[nk], v[1]) for nk, v in bounds.items()}

cfgs = []
for m in range(mlo, mhi + 1):
    if math.gcd(m, p) != 1: continue
    for c in configs3(q, m, kmin, kmax, Qmax): cfgs.append((m,) + c)
cfgs.sort(key=lambda c: (-c[1], c[2]))            # high dimension first, small tables first
print(f'# {len(cfgs)} configs', file=sys.stderr, flush=True)
srv = Server(q); rng = np.random.default_rng(seed * 1000 + rank)

for ci, (m, k, Qp, d1, t1, d2, t2) in enumerate(cfgs):
    if ci % nproc != rank: continue
    Lmax = (nmax - 1) // m
    # is there any open entry reachable at all?
    if not any((m * L + na, k) in bounds and bounds[(m * L + na, k)][0] < bounds[(m * L + na, k)][1] for L in range(1, Lmax + 1) for na in range(1, NAMAX + 1)): continue
    t0 = time.time()
    TU = srv.tablesU(m, d1, t1, d2, t2, Qmax)
    if TU is None: continue
    TP = srv.tablesP(m, d1, t1, d2, t2, Qmax)
    if TP is None: continue
    b3 = BR3(TP, TU, rng, 1)
    for na in range(1, NAMAX + 1):
        b3.set_na(na); b3.start_empty(); b3.L = 1
        for L in range(1, Lmax + 1):
            if L >= 2:
                B, _, _ = b3.current(); res = b3.best_response(B); b3.set_block(L - 1, res[2], res[3], B); b3.L = L
            n = m * L + na
            if (n, k) not in bounds: continue
            lb, ub = bounds[(n, k)]
            d = min(b3.cur_min(), n)
            if lb >= ub or d < lb - slack: continue
            cntv = b3.count_below(d + 1)
            if L >= 3 and Timp > 0:
                key, state, steps = b3.improve(Timp, lb + 1)
                b3.rebuild(state[0], state[1]); b3.L = L
                d = min(b3.cur_min(), n); cntv = -key[1]
            if d >= lb:
                tag = 'RECORD' if d > lb else 'TIE'
                print(f'{tag} q={q} n={n} k={k} d={d} lb={lb} ub={ub} cnt={cntv} | m={m} alpha=1 r=3 d1={d1} t1={t1} d2={d2} t2={t2} Q={b3.Q} na={na} delta={na} | s1={",".join(map(str,b3.s1))} s2={",".join(map(str,b3.s2))}', flush=True)
    print(f'# cfg {ci} done m={m} k={k} d1={d1} d2={d2} Qp={b3.Q} in {time.time()-t0:.0f}s', file=sys.stderr, flush=True)
    gc.collect()
print('# sweep done', file=sys.stderr, flush=True)
