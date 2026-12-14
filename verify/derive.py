#!/usr/bin/env python3
"""Make the derived improvements explicit: puncture a verified record code (delete its last coordinate) when the
shorter code also beats the table, verify it independently and register it."""
import json, os, subprocess, sys
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
recs = json.load(open(os.path.join(root, 'results', 'records.json')))
der = json.load(open(os.path.join(root, 'results', 'derived.json')))
tmp = os.path.join(os.environ.get('SCRATCH_DIR', '/tmp'), 'ext'); os.makedirs(tmp, exist_ok=True)
for q, n, k, old, new in der:
    src = [r for r in recs.values() if r.get('improves') and r['q'] == q and r['k'] == k and r['n'] == n + 1 and r['d_verified'] == new + 1]
    if not src: print('no puncturing source for', (q, n, k, old, new)); continue
    r = src[0]; tag = f"q{q}_n{n+1}_k{k}_d{new+1}"
    rows = open(os.path.join(root, 'results', tag + '.mat')).read().split('\n')
    out = os.path.join(tmp, f'p_q{q}_n{n}_k{k}.mat')
    with open(out, 'w') as f:
        f.write(f'{q} {n} {k}\n')
        for i in range(k): f.write(' '.join(rows[1 + i].split()[:n]) + '\n')
    rr = subprocess.run([sys.executable, os.path.join(root, 'verify', 'register_mat.py'), out, r['line'], '0', '', 'punct'], capture_output=True, text=True)
    print('PUNCT ' + (rr.stdout.strip() or rr.stderr.strip()[-300:]))
