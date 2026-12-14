#!/usr/bin/env python3
"""Sweep driver (Construction X variant): QT code with check polynomial h1*h2, deg h1 = d1 <= 3, extended by an
MDS auxiliary code [na, d1, na-d1+1] attached to the h1-component.
usage: sweepx.py q nmax Qmax Timprove slack nproc rank seed [kmin kmax]
"""
import sys, os, subprocess, time, struct, gc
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
from lit import overlay
_ov = overlay(q, bounds)          # table + literature not yet in the table + our own verified records
bounds = {nk: (_ov[nk], v[1]) for nk, v in bounds.items()}
cfgs = [tuple(map(int, l.split())) for l in open(os.path.join(HERE, '..', 'tables', f'cfg_q{q}.txt'))]
extra = os.path.join(HERE, '..', 'tables', f'cfgH_q{q}.txt')
if os.path.exists(extra) and os.environ.get('USEH', '1') == '1':
    cfgs += [tuple(map(int, l.split())) for l in open(extra)]
if os.environ.get('CFGADD'): cfgs.append(tuple(map(int, os.environ['CFGADD'].split())))      # one extra configuration line
rng0 = np.random.default_rng(12345 + seed); order = rng0.permutation(len(cfgs))
cfgs = [cfgs[i] for i in order]
cfgs.sort(key=lambda c: -c[8])          # high dimension first
done_file = os.environ.get('SKIPFILE')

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
    if ci % nproc != rank or k < kmin or k > kmax or r != 2 or d1 > int(os.environ.get('D1MAX','3')) or d1 < int(os.environ.get('D1MIN','1')): continue
    if os.environ.get('MONLY') and str(m) not in os.environ['MONLY'].split(','): continue
    Lmax = nmax // m
    t0 = time.time()
    T = get_tables(m, alpha, r, d1, t1, d2, t2)
    if T is None: continue
    br = BR(T, 1, rng)
    for na in range(max(d1, int(os.environ.get('NAMIN','0'))), min(q + 1, int(os.environ.get('NAMAX','8'))) + 1):
        delta = na - d1 + 1
        if not any((m * L + na, k) in bounds and bounds[(m * L + na, k)][0] < bounds[(m * L + na, k)][1] for L in range(1, Lmax + 1)): continue
        br.off = delta; br.start_empty(); br.L = 1
        for L in range(1, Lmax + 1):
            if L >= 2:
                B, B1, B2 = br.F, br.F1, br.F2
                res = br.best_response(B, B1, B2, 0)
                br.set_block(L - 1, res[2], res[3], B, B1, B2); br.L = L
            n = m * L + na
            if (n, k) not in bounds: continue
            lb, ub = bounds[(n, k)]
            d = br.cur_min()
            if lb >= ub or d < lb - slack: continue
            cntv = br.count_below(d + 1)
            if L >= 3:
                key, state, steps = br.improve(Timp, lb + 1)
                rebuild(br, state[0], state[1]); br.L = L
                d = br.cur_min(); cntv = -key[1]
            if d >= lb:
                tag = 'RECORD' if d > lb else 'TIE'
                print(f'{tag} q={q} n={n} k={k} d={d} lb={lb} ub={ub} cnt={cntv} | m={m} alpha={alpha} r={r} d1={d1} t1={t1} d2={d2} t2={t2} Q={br.Q} na={na} delta={delta} | s1={",".join(map(str,br.s1))} s2={",".join(map(str,br.s2))}', flush=True)
    print(f'# cfg {ci} done m={m} k={k} r={r} Q={br.Q} in {time.time()-t0:.0f}s', file=sys.stderr, flush=True)
    gc.collect()
print('# sweep done', file=sys.stderr, flush=True)
