#!/usr/bin/env python3
"""Run the (t,t)-extension search on tie/record lines.  usage: extrun.py TMAX maxpts [maxsize] [qfilter]
Reads candidate lines from extcand.py logic, runs ext, verifies and registers every record found."""
import sys, os, re, subprocess, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
TMP = os.path.join(os.environ.get('SCRATCH_DIR', '/tmp'), 'ext'); os.makedirs(TMP, exist_ok=True)
TMAX = int(sys.argv[1]); MAXPTS = int(sys.argv[2]); MAXSIZE = float(sys.argv[3]) if len(sys.argv) > 3 else 6e8
QF = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
sys.path.insert(0, HERE)
from lit import overlay
bc = {}
def ov(q):
    b = {}
    for x in open(os.path.join(ROOT, 'tables', f'bounds_q{q}.txt')):
        nn, kk, lb, ub = map(int, x.split()); b[(nn, kk)] = (lb, ub)
    return overlay(q, b)
donefn = os.path.join(ROOT, 'logs', 'ext_done.json')
done = json.load(open(donefn)) if os.path.exists(donefn) else {}
cands = subprocess.run([sys.executable, os.path.join(HERE, 'extcand.py'), str(TMAX)], capture_output=True, text=True).stdout.splitlines()
for cl in cands:
    head, line = cl.split('|', 1); line = line.strip()
    g = dict(re.findall(r'(\w+)=\s*([\w,.e+-]+)', head))
    q, n, k, d, pts = int(g['q']), int(g['n']), int(g['k']), int(g['d']), int(g['pts'])
    if QF and q not in QF: continue
    if pts > MAXPTS or float(g['size']) > MAXSIZE or q == 2: continue
    key = re.sub(r'\s+', ' ', line.split('|', 1)[1])
    key = f'{q}:{n}:{k}:{d}:' + key
    if done.get(key, 0) >= TMAX: continue
    o = ov(q)
    ts = [t for t in range(1, TMAX + 1) if (n + t, k) in o and d + t > o[(n + t, k)]]
    if not ts: continue
    pref = os.path.join(TMP, f'b_q{q}_n{n}_k{k}_{abs(hash(key)) % 10**8}')
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'verify', 'mkmatrix.py'), line, pref], capture_output=True, text=True)
    if r.returncode != 0: print('# mkmatrix failed', cl[:80], r.stderr[-200:], flush=True); continue
    got = 0; cols = []
    for T in sorted(set(ts)):
        t0 = time.time()
        out = subprocess.run([os.path.join(HERE, 'ext'), pref + '.mat', str(d), str(T), '200000', '40', str(T)], capture_output=True, text=True).stdout
        mt = re.search(r'CHAIN t=(\d+)', out)
        info = ' '.join(l for l in out.splitlines() if l.startswith(('MIN', 'FUNC')))
        if not mt: print(f'# ext failed q={q} n={n} k={k}: {out[:200]}', flush=True); break
        t = int(mt.group(1))
        print(f'# q={q} n={n} k={k} d={d} pts={pts} T={T}: chain {t} ({time.time()-t0:.0f}s) {info}', flush=True)
        if t < T: break
        got = T; cols = [','.join(l.split()[2:]) for l in out.splitlines() if l.startswith('COL')]
        # verify + register this extension
        xm = pref + f'_x{T}.mat'
        subprocess.run([sys.executable, os.path.join(HERE, 'extmat.py'), pref + '.mat', xm] + cols[:T], check=True)
        rr = subprocess.run([sys.executable, os.path.join(ROOT, 'verify', 'register_mat.py'), xm, line, str(T), ';'.join(cols[:T])], capture_output=True, text=True)
        print('EXT ' + (rr.stdout.strip() or rr.stderr.strip()[-300:]), flush=True)
    done[key] = TMAX
    json.dump(done, open(donefn, 'w'))
print('# extrun done', flush=True)
