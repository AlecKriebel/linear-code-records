import sys, time, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import br as brm
brm.QT = os.path.join(brm.HERE, os.environ.get('QTBIN', 'qt'))
a = sys.argv[1:]
q, m, alpha, r, d1, t1, d2, t2, Lmax = [int(x) for x in a[:9]]
t0 = time.time()
T = brm.load_tables(q, m, alpha, r, d1, t1, d2, t2, os.environ.get('SCRATCH_DIR', '/tmp'))
print('tables', T['N1'], T['N2p'], T['N2'], 'Q', T['N1'] * T['N2p'], 'wrange', T['Wtop'].min(), T['Wtop'].max(), f'{time.time()-t0:.1f}s', flush=True)
b = brm.BR(T, 1, np.random.default_rng(1)); b.start_empty()
print('init', f'{time.time()-t0:.1f}s', flush=True)
for L in range(2, Lmax + 1):
    B, B1, B2 = b.F, (b.F1 if b.r == 2 else None), (b.F2 if b.r == 2 else None)
    res = b.best_response(B, B1, B2, 0)
    b.set_block(L - 1, res[2], res[3], B, B1, B2); b.L = L
    print(f'L={L} n={m*L} d={b.cur_min()} cnt={b.count_below(b.cur_min()+1)} ties={res[4]} s1={b.s1} s2={b.s2} {time.time()-t0:.1f}s', flush=True)
