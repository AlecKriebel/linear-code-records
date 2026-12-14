#!/usr/bin/env python3
"""Rebuild every generator matrix from the search output stored in results/records.json and compare it, byte for
byte (SHA-256), with the stored matrix.

  direct finds     rebuilt by src/qt from the two polynomial seeds in the search line (via verify/mkmatrix.py)
  extended codes   the rebuilt base matrix with the stored extra columns appended
  punctured codes  the rebuilt base matrix without its last coordinate(s)

Needs `make` first.  Takes a few seconds.
"""
import json, os, subprocess, sys, hashlib, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
recs = json.load(open(os.path.join(ROOT, 'results', 'records.json')))
derived = json.load(open(os.path.join(ROOT, 'results', 'derived.json')))
sha = lambda path: hashlib.sha256(open(path, 'rb').read()).hexdigest()

def read(path):
    rows = open(path).read().split('\n'); q, n, k = map(int, rows[0].split())
    return q, n, k, [r.split() for r in rows[1:1 + k]]

def write(path, q, k, rows):
    with open(path, 'w') as f:
        f.write(f'{q} {len(rows[0])} {k}\n')
        for r in rows: f.write(' '.join(r) + '\n')

bad = 0
with tempfile.TemporaryDirectory() as tmp:
    for tag, r in sorted(recs.items()):
        base = os.path.join(tmp, 'base')
        subprocess.run([sys.executable, os.path.join(ROOT, 'verify', 'mkmatrix.py'), r['line'], base], check=True, capture_output=True)
        q, n, k, rows = read(base + '.mat')
        kind = r.get('kind', 'direct')
        if kind == 'ext':
            for col in r['ext_cols'].split(';'):
                toks = col.split(','); assert len(toks) == k
                rows = [row + [t] for row, t in zip(rows, toks)]
        elif kind == 'punct':
            rows = [row[:r['n']] for row in rows]
        out = os.path.join(tmp, tag + '.mat'); write(out, q, k, rows)
        same = sha(out) == r['matrix_sha256'] == sha(os.path.join(ROOT, 'results', tag + '.mat'))
        copy = [d for d in ('codes', 'codes/rediscoveries') if os.path.exists(os.path.join(ROOT, d, tag + '.mat'))]
        same_copy = all(sha(os.path.join(ROOT, d, tag + '.mat')) == r['matrix_sha256'] for d in copy)
        how = {'direct': 'direct', 'ext': f"base [{r.get('base', {}).get('n')},{k}] + {r.get('ext_t')} column(s)", 'punct': f"base [{r.get('base', {}).get('n')},{k}] punctured"}[kind]
        print(f"{'ok  ' if same and same_copy else 'DIFF'} [{r['n']},{r['k']},{r['d_verified']}]_{r['q']:<2} {how}")
        bad += not (same and same_copy)
    # the four corollaries: delete the last coordinate(s) of a record code
    for q, n, k, old, new in derived:
        src = min((r for r in recs.values() if r['improves'] and r['q'] == q and r['k'] == k and r['n'] > n and r['d_verified'] - new == r['n'] - n),
                  key=lambda r: r['n'])
        _, _, _, rows = read(os.path.join(ROOT, 'results', f"q{q}_n{src['n']}_k{k}_d{src['d_verified']}.mat"))
        out = os.path.join(tmp, 'c.mat'); write(out, q, k, [row[:n] for row in rows])
        stored = os.path.join(ROOT, 'codes', 'corollaries', f'q{q}_n{n}_k{k}_d{new}.mat')
        same = os.path.exists(stored) and sha(out) == sha(stored)
        print(f"{'ok  ' if same else 'DIFF'} [{n},{k},{new}]_{q:<2} [{src['n']},{k},{src['d_verified']}] without its last {src['n'] - n} coordinate(s)")
        bad += not same
print('all matrices reproduced' if not bad else f'{bad} matrices differ')
sys.exit(1 if bad else 0)
