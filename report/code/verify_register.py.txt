#!/usr/bin/env python3
"""Verify a search result line independently and add it to results/records.json.
usage: register.py '<RESULT LINE>'"""
import sys, re, subprocess, os, json, time, hashlib
line = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..')
g = lambda key: re.search(r'\b' + key + r'=(-?[0-9,]+)', line).group(1)
q, n, k, d = int(g('q')), int(g('n')), int(g('k')), int(g('d'))
tag = f'q{q}_n{n}_k{k}_d{d}'
pref = os.path.join(root, 'results', tag)
subprocess.run([sys.executable, os.path.join(here, 'mkmatrix.py'), line, pref], check=True, capture_output=True)
t0 = time.time()
out = subprocess.run([os.path.join(here, 'mindist')], stdin=open(pref + '.mat'), capture_output=True, text=True).stdout
el = time.time() - t0
open(pref + '.verify.txt', 'w').write(out)
md = int(re.search(r'MINIMUM_DISTANCE=(\d+)', out).group(1)); Ad = int(re.search(r'A_d=(\d+)', out).group(1))
rank_ok = f'rank={k} (k={k})' in out
# live table entry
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
rec = dict(q=q, n=n, k=k, d_claimed=d, d_verified=md, A_d=Ad, rank_ok=rank_ok, table_lb=lb, table_ub=ub, lit_lb=lit_lb,
           improves=(lb is not None and md > lb and rank_ok and (lit_lb is None or md > lit_lb)), optimal=(ub is not None and md == ub), line=line.strip(),
           verify_seconds=round(el, 1), checked_utc=time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()),
           matrix_sha256=hashlib.sha256(open(pref + '.mat', 'rb').read()).hexdigest())
fn = os.path.join(root, 'results', 'records.json')
recs = json.load(open(fn)) if os.path.exists(fn) else {}
recs[tag] = rec
json.dump(recs, open(fn, 'w'), indent=1)
print(f'{tag}: verified d={md} (claimed {d}) A_d={Ad} rank_ok={rank_ok} | table lb={lb} ub={ub} | IMPROVES={rec["improves"]} optimal={rec["optimal"]} ({el:.1f}s)')
