#!/usr/bin/env python3
"""Deeper tabu search started from near-miss (TIE) lines.  usage: deep.py linesfile budget_per_line seed"""
import sys, os, re, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import br as brmod
from br import BR
from br3 import BR3, Server
from lit import overlay
brmod.QT = os.path.join(HERE, os.environ.get('QTBIN', 'qt'))
TMP = os.environ.get('SCRATCH_DIR', '/tmp')
lines = [l.strip() for l in open(sys.argv[1]) if l.startswith(('TIE', 'RECORD'))]
budget = float(sys.argv[2]); seed = int(sys.argv[3])
rng = np.random.default_rng(seed)
bcache = {}; servers = {}; tcache = {}
def bounds(q):
    if q not in bcache:
        b = {}
        for l in open(os.path.join(HERE, '..', 'tables', f'bounds_q{q}.txt')):
            n, k, lb, ub = map(int, l.split()); b[(n, k)] = (lb, ub)
        bcache[q] = (b, overlay(q, b))
    return bcache[q]
for line in lines:
    g = lambda key: re.search(r'\b' + key + r'=(-?[0-9,]+)', line).group(1)
    q, n, k, d = int(g('q')), int(g('n')), int(g('k')), int(g('d'))
    m, r, d1, t1, d2, t2, na = int(g('m')), int(g('r')), int(g('d1')), int(g('t1')), int(g('d2')), int(g('t2')), int(g('na'))
    s1 = [int(x) for x in g('s1').split(',')]; s2 = [int(x) for x in g('s2').split(',')]; L = len(s1)
    nb = int(g('nb')) if ' nb=' in line else 0; gb = int(g('gb')) if ' gb=' in line else 0      # two-level lines
    b, ov = bounds(q); lb = ov[(n, k)]; ub = b[(n, k)][1]
    if d < lb or L < 3: continue
    key = (q, m, r, d1, t1, d2, t2)
    if key not in tcache:
        tcache.clear()
        if r == 3:
            if q not in servers: servers[q] = Server(q)
            TU = servers[q].tablesU(m, d1, t1, d2, t2, 2 * 10 ** 7); TP = servers[q].tablesP(m, d1, t1, d2, t2, 2 * 10 ** 7)
            tcache[key] = BR3(TP, TU, rng, na)
        else:
            T = brmod.load_tables(q, m, 1, r, d1, t1, d2, t2, TMP); tcache[key] = BR(T, 1, rng)
    o = tcache[key]
    if r == 3: o.set_nab(na, gb); o.rebuild(s1, s2)
    else:
        o.off = int(g('delta')); o.start_empty()
        for j in range(1, L):
            o.set_block(j, s1[j], s2[j], o.F, o.F1, o.F2)
    o.L = L
    t0 = time.time(); best = None; rounds = 0
    while time.time() - t0 < budget:
        rounds += 1
        if rounds > 1:      # restart: keep a random half of the blocks, re-place the others greedily
            keep = [j for j in range(1, L) if rng.random() < 0.5]
            ss1, ss2 = [0] + [o.s1[j] for j in keep], [0] + [o.s2[j] for j in keep]
            if r == 3:
                o.rebuild(ss1, ss2)
                for j in range(len(ss1), L):
                    B, _, _ = o.current(); res = o.best_response(B); o.set_block(j, res[2], res[3], B)
            else:
                o.start_empty()
                for j in range(1, len(ss1)): o.set_block(j, ss1[j], ss2[j], o.F, o.F1, o.F2)
                for j in range(len(ss1), L):
                    res = o.best_response(o.F, o.F1, o.F2, 0); o.set_block(j, res[2], res[3], o.F, o.F1, o.F2)
            o.L = L
        keyv, state, steps = o.improve(min(budget - (time.time() - t0), max(30.0, budget / 3)), lb + 1)
        if best is None or keyv > best[0]: best = (keyv, state)
        if r == 3: o.rebuild(best[1][0], best[1][1])
        else:
            o.start_empty()
            for j in range(1, L): o.set_block(j, best[1][0][j], best[1][1][j], o.F, o.F1, o.F2)
        o.L = L
    dd = min(best[0][0], n - nb); cnt = -best[0][1]
    tag = 'RECORD' if dd > lb else 'TIE'
    Qv = o.Q
    print(f'{tag} q={q} n={n} k={k} d={dd} lb={lb} ub={ub} cnt={cnt} | m={m} alpha=1 r={r} d1={d1} t1={t1} d2={d2} t2={t2} Q={Qv} na={na}{f' nb={nb} gb={gb}' if nb else ''} delta={g("delta")} | s1={",".join(map(str,best[1][0]))} s2={",".join(map(str,best[1][1]))}', flush=True)
    print(f'# {tag} n={n} k={k} from cnt={g("cnt")} to d={dd} cnt={cnt} in {time.time()-t0:.0f}s rounds={rounds}', file=sys.stderr, flush=True)
print('# deep done', file=sys.stderr, flush=True)
