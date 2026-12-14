#!/usr/bin/env python3
"""Fetch the MinT (mint.sbg.ac.at) page for every verified record's parameters and store its best-known lower bound and
its upper bound in results/mint.json.  Pages are cached as data in the scratch directory and only parsed with regexes."""
import json, os, re, subprocess, sys
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
cache = os.path.join(os.environ.get('SCRATCH_DIR', '/tmp'), 'mint'); os.makedirs(cache, exist_ok=True)
recs = json.load(open(os.path.join(root, 'results', 'records.json')))
fn = os.path.join(root, 'results', 'mint.json')
out = json.load(open(fn)) if os.path.exists(fn) else {}
for tag, r in sorted(recs.items()):
    q, n, k = r['q'], r['n'], r['k']; key = f'{q}_{n}_{k}'
    if key in out: continue
    p = os.path.join(cache, f'c_{q}_{n}_{k}.html')
    if not os.path.exists(p) or os.path.getsize(p) < 2000:
        subprocess.run(['curl', '-sS', '-m', '40', '-o', p, f'http://mint.sbg.ac.at/query.php?i=c&de=1&b={q}&s={n}&n={k}'])
    try: s = open(p, encoding='utf-8', errors='replace').read()
    except OSError: print('no page for', key); continue
    t = re.sub(r'<script.*?</script>', ' ', s, flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', t).replace('&#160;', ' '); t = re.sub(r'&[a-z#0-9]+;', ' ', t); t = re.sub(r'\s+', ' ', t)
    ent = re.findall(r'Linear \[%d, %d, (\d+) ?\]- Code over F %d( — Constructive| — Upper bound on d)?' % (n, k, q), t)
    lbs = [int(d) for d, g in ent if 'Upper' not in g]; ubs = [int(d) for d, g in ent if 'Upper' in g]
    upd = re.search(r'Last update to the database: ([0-9-]+)', t)
    if not lbs or not ubs or not upd: print('could not parse', key); continue
    out[key] = dict(lb=max(lbs), ub=min(ubs), db=upd.group(1))
    print(key, out[key], 'our d', r['d_verified'], 'OK' if out[key]['lb'] < r['d_verified'] or not r.get('improves') else 'MINT ALREADY HAS IT')
json.dump(out, open(fn, 'w'), indent=1)
