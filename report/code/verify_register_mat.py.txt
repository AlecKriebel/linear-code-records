#!/usr/bin/env python3
"""Verify an explicit generator matrix independently and add it to results/records.json.
usage: register_mat.py matfile '<base RESULT LINE>' ext_t 'col1;col2;...' """
import sys, re, subprocess, os, json, time, hashlib, shutil
mat, line, ext_t, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
kind = sys.argv[5] if len(sys.argv) > 5 else 'ext'
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..')
rowsraw = open(mat).read().split('\n')
q, n, k = map(int, rowsraw[0].split())
t0 = time.time()
out = subprocess.run([os.path.join(here, 'mindist')], stdin=open(mat), capture_output=True, text=True).stdout
el = time.time() - t0
md = int(re.search(r'MINIMUM_DISTANCE=(\d+)', out).group(1)); Ad = int(re.search(r'A_d=(\d+)', out).group(1))
rank_ok = f'rank={k} (k={k})' in out
tag = f'q{q}_n{n}_k{k}_d{md}'
pref = os.path.join(root, 'results', tag)
shutil.copyfile(mat, pref + '.mat')
open(pref + '.verify.txt', 'w').write(out)
rows = [l.split() for l in rowsraw[1:1 + k]]
def mg(tok):
    if q in (2, 3, 5, 7): return tok
    e = int(tok)
    return '0' if e < 0 else ('1' if e == 0 else ('w' if e == 1 else f'w^{e}'))
with open(pref + '.magma', 'w') as f:
    f.write(f'// [{n},{k},{md}] code over GF({q}); paste into Magma (http://magma.maths.usyd.edu.au/calc/)\n')
    f.write((f'F<w> := GF({q});' if q in (4, 8, 9) else f'F := GF({q});') + f'\nC := LinearCode<F, {n} |\n')
    f.write(',\n'.join('[' + ','.join(mg(x) for x in rw) + ']' for rw in rows))
    f.write('>;\nC; MinimumDistance(C);\n')
html = subprocess.run(['curl', '-s', '-m', '40', f'http://codetables.de/BKLC/BKLC.php?q={q}&n={n}&k={k}'], capture_output=True, text=True).stdout
open(pref + '.table_entry.html', 'w').write(html)
txt = re.sub(r'<[^>]*>', ' ', html)
mlb = re.search(r'lower bound:\s*(\d+)', txt); mub = re.search(r'upper bound:\s*(\d+)', txt)
lb = int(mlb.group(1)) if mlb else None; ub = int(mub.group(1)) if mub else None
sys.path.insert(0, os.path.join(root, 'src'))
from lit import lit_only
_b = {}
for _l in open(os.path.join(root, 'tables', f'bounds_q{q}.txt')):
    _n, _k, _lb, _ub = map(int, _l.split()); _b[(_n, _k)] = (_lb, _ub)
lit_lb = lit_only(q, _b).get((n, k))
g = lambda key: re.search(r'\b' + key + r'=(-?[0-9,]+)', line).group(1)
rec = dict(q=q, n=n, k=k, d_claimed=md, d_verified=md, A_d=Ad, rank_ok=rank_ok, table_lb=lb, table_ub=ub, lit_lb=lit_lb,
           improves=(lb is not None and md > lb and rank_ok and (lit_lb is None or md > lit_lb)), optimal=(ub is not None and md == ub), line=line.strip(),
           kind=kind, ext_t=ext_t, ext_cols=cols, base=dict(n=int(g('n')), d=int(g('d'))),
           verify_seconds=round(el, 1), checked_utc=time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()),
           matrix_sha256=hashlib.sha256(open(pref + '.mat', 'rb').read()).hexdigest())
fn = os.path.join(root, 'results', 'records.json')
recs = json.load(open(fn)) if os.path.exists(fn) else {}
old = recs.get(tag)
if old and old.get('improves') and old.get('rank_ok') and old.get('d_verified') == md:
    print(f'{tag}: already registered; kept'); sys.exit(0)
recs[tag] = rec
json.dump(recs, open(fn, 'w'), indent=1)
print(f'{tag}: verified d={md} A_d={Ad} rank_ok={rank_ok} | table lb={lb} ub={ub} lit={lit_lb} | IMPROVES={rec["improves"]} optimal={rec["optimal"]} ({el:.1f}s)')
