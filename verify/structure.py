#!/usr/bin/env python3
"""Structure of the 17 codes, checked with the independent enumerator verify/mindist.

Every code is built on a block part of length L*m.  Row 1 of each generator matrix is the all-ones word followed
by `a` ones (the tail of Construction X); rows 2..k are zero on the tail.  For each code this script checks that
layout and computes, by complete enumeration,

  d0 = minimum distance of C0, the code spanned by rows 2..k on the first L*m coordinates,
  w1 = minimum weight of the words c + 1 with c in C0 (1 = all-ones word),

so that the code before any further extension has minimum distance min(d0, w1 + a).

usage: structure.py            writes results/structure.json   (needs `make` first)
"""
import json, os, re, subprocess, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
recs = json.load(open(os.path.join(ROOT, 'results', 'records.json')))

def readmat(path):
    ls = open(path).read().split('\n'); q, n, k = map(int, ls[0].split()); rows = [l.split() for l in ls[1:1 + k]]
    assert all(len(r) == n for r in rows); return q, n, k, rows

def weights(q, rows):
    k, n = len(rows), len(rows[0]); s = f'{q} {n} {k}\n' + '\n'.join(' '.join(r) for r in rows) + '\n'
    o = subprocess.run([os.path.join(ROOT, 'verify', 'mindist')], input=s, capture_output=True, text=True, check=True).stdout
    wd = re.search(r'all nonzero codewords\):(.*)', o).group(1)
    return {int(a): int(b) for a, b in (t.split(':') for t in wd.split())}

g = lambda key, line: re.search(r'\b' + key + r'=(-?[0-9,]+)', line).group(1)
out = {}
for tag, x in sorted(recs.items()):
    if not x['improves']: continue
    line, q = x['line'], x['q']
    m, L, a, r = int(g('m', line)), len(g('s1', line).split(',')), int(g('na', line)), int(g('r', line))
    d1, d2 = int(g('d1', line)), int(g('d2', line)); kind = x.get('kind', 'direct'); t = x.get('ext_t', 0) if kind == 'ext' else 0
    q_, n, k, rows = readmat(os.path.join(ROOT, 'codes', tag + '.mat')); assert q_ == q
    zero, one = ('0', '1') if q in (5, 7) else ('-1', '0')
    Lm = L * m; nb = Lm + a                                   # length before extension or puncturing
    assert n == (nb - 1 if kind == 'punct' else nb + t), tag
    assert all(v == one for v in rows[0][:min(n, nb)]), tag    # row 1: all ones on blocks and tail
    assert all(v == zero for rw in rows[1:] for v in rw[Lm:min(n, nb)]), tag   # rows 2..k: zero on the tail
    w0 = weights(q, [rw[:Lm] for rw in rows[1:]])             # C0
    wall = weights(q, [rw[:Lm] for rw in rows])               # C0 + <1>
    coset = {w: wall[w] - w0.get(w, 0) for w in wall if wall[w] - w0.get(w, 0) > 0}
    d0, w1 = min(w0), min(coset)
    base = weights(q, [rw[:nb] for rw in rows]) if kind == 'ext' else None
    out[tag] = dict(q=q, n=n, k=k, d=x['d_verified'], kind=kind, m=m, L=L, tail=a, ext=t,
                    factor_degrees=[d2] if (r == 2 and d1 == 1) else [d1, d2],
                    d_C0=d0, A_C0=w0[d0], w1=w1, A_w1=coset[w1], base_n=nb, base_d=min(d0, w1 + a))
    if base: out[tag]['base_low_weights'] = [[w, base[w]] for w in sorted(base)[:3]]; assert min(base) == out[tag]['base_d']
    if kind == 'direct': assert out[tag]['base_d'] == x['d_verified'], tag
    print(tag, out[tag], flush=True)
json.dump(out, open(os.path.join(ROOT, 'results', 'structure.json'), 'w'), indent=1, sort_keys=True)
print('wrote results/structure.json for', len(out), 'codes')
