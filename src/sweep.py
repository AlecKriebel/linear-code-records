#!/usr/bin/env python3
"""Sweep driver: greedy + tabu best-response QT search over all configurations of a field.
usage: sweep.py q nmax Qmax Timprove slack nproc rank seed [kmin kmax]
"""
import sys, os, subprocess, time, struct
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from br import BR

HERE = os.path.dirname(os.path.abspath(__file__))
q, nmax, Qmax = int(sys.argv[1]), int(sys.argv[2]), int(float(sys.argv[3]))
Timp, slack, nproc, rank, seed = float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8])
kmin = int(sys.argv[9]) if len(sys.argv) > 9 else 1
kmax = int(sys.argv[10]) if len(sys.argv) > 10 else 99
tmpdir = os.environ.get('SCRATCH_DIR', '/tmp')

bounds = {}
for line in open(os.path.join(HERE, '..', 'tables', f'bounds_q{q}.txt')):
    n, k, lb, ub = map(int, line.split()); bounds[(n, k)] = (lb, ub)
cfgs = [tuple(map(int, l.split())) for l in open(os.path.join(HERE, '..', 'tables', f'cfg_q{q}.txt'))]
rng0 = np.random.default_rng(12345 + seed); order = rng0.permutation(len(cfgs))
cfgs = [cfgs[i] for i in order]

srv = subprocess.Popen([os.path.join(HERE, os.environ.get('QTBIN','qt')), str(q), 'serve'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
rng = np.random.default_rng(seed * 1000 + rank)

def get_tables(m, alpha, r, d1, t1, d2, t2):
    fn = os.path.join(tmpdir, f'srv_{q}_{rank}_{os.getpid()}.bin')
    srv.stdin.write(f'{m} {alpha} {r} {d1} {t1} {d2} {t2} {Qmax} {fn}\n'); srv.stdin.flush()
    ans = srv.stdout.readline().split()
    if ans[0] != 'OK': return None
    with open(fn, 'rb') as f:
        hdr = struct.unpack('16q', f.read(128)); N1, N2p, N2, D1 = hdr[6], hdr[7], hdr[8], hdr[9]
        Wtop = np.frombuffer(f.read(N1 * N2p), dtype=np.uint8).reshape(N1, N2p).astype(np.int16)
        W1 = W2 = None
        if r == 2:
            W1 = np.frombuffer(f.read(N1), dtype=np.uint8).astype(np.int16); W2 = np.frombuffer(f.read(N2), dtype=np.uint8).astype(np.int16)
    os.remove(fn)
    return dict(N1=N1, N2p=N2p, N2=N2, Delta1=D1, Wtop=Wtop, W1=W1, W2=W2, r=r)

def rebuild(br, s1, s2):
    br.start_empty()
    for j in range(1, len(s1)):
        B, B1, B2 = br.F, (br.F1 if br.r == 2 else None), (br.F2 if br.r == 2 else None)
        br.set_block(j, s1[j], s2[j], B, B1, B2)

for ci, (qq, m, alpha, r, d1, t1, d2, t2, k) in enumerate(cfgs):
    if ci % nproc != rank or k < kmin or k > kmax: continue
    Lmax = nmax // m
    if Lmax < 2: continue
    if not any((m * L, k) in bounds and bounds[(m * L, k)][0] < bounds[(m * L, k)][1] for L in range(2, Lmax + 1)): continue
    t0 = time.time()
    T = get_tables(m, alpha, r, d1, t1, d2, t2)
    if T is None: continue
    br = BR(T, 1, rng); br.start_empty()
    for L in range(2, Lmax + 1):
        B, B1, B2 = br.F, (br.F1 if br.r == 2 else None), (br.F2 if br.r == 2 else None)
        res = br.best_response(B, B1, B2, 0)
        br.set_block(L - 1, res[2], res[3], B, B1, B2); br.L = L
        n = m * L
        if (n, k) not in bounds: continue
        lb, ub = bounds[(n, k)]
        d = br.cur_min()
        if lb >= ub or d < lb - slack: continue
        key, state, steps = br.improve(Timp, lb + 1)
        rebuild(br, state[0], state[1]); br.L = L
        d = br.cur_min()
        if d >= lb:
            tag = 'RECORD' if d > lb else 'TIE'
            print(f'{tag} q={q} n={n} k={k} d={d} lb={lb} ub={ub} cnt={-key[1]} | m={m} alpha={alpha} r={r} d1={d1} t1={t1} d2={d2} t2={t2} Q={br.Q} | s1={",".join(map(str,state[0]))} s2={",".join(map(str,state[1]))}', flush=True)
    print(f'# cfg {ci} done m={m} k={k} r={r} Q={br.Q} in {time.time()-t0:.0f}s', file=sys.stderr, flush=True)
print('# sweep done', file=sys.stderr, flush=True)
