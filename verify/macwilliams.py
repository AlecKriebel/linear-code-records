#!/usr/bin/env python3
"""Consistency check of the stored weight distributions: the MacWilliams transform must give the weight distribution of
the dual code, i.e. non-negative integers B_0 = 1, B_1, ..., B_n with sum q^(n-k).  Writes results/macwilliams.json."""
import json, os, re, sys
from math import comb
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
recs = json.load(open(os.path.join(root, 'results', 'records.json')))
out = {}
for tag, r in sorted(recs.items()):
    q, n, k = r['q'], r['n'], r['k']
    ver = open(os.path.join(root, 'results', tag + '.verify.txt')).read()
    m = re.search(r'weight distribution[^:]*:\s*(.*)', ver.replace('(weight:count, all nonzero codewords)', ''))
    A = [0] * (n + 1); A[0] = 1
    for tok in m.group(1).split():
        w, c = tok.split(':'); A[int(w)] = int(c)
    assert sum(A) == q ** k
    def kraw(j, i):          # Krawtchouk polynomial K_j(i) for length n over an alphabet of size q
        return sum((-1) ** s * (q - 1) ** (j - s) * comb(i, s) * comb(n - i, j - s) for s in range(0, j + 1))
    B = []
    ok = True
    for j in range(n + 1):
        num = sum(A[i] * kraw(j, i) for i in range(n + 1) if A[i])
        if num % (q ** k) != 0 or num < 0: ok = False
        B.append(num // (q ** k))
    ok = ok and B[0] == 1 and sum(B) == q ** (n - k) and all(b % (q - 1) == 0 for b in B[1:])
    dd = next(j for j in range(1, n + 1) if B[j])
    out[tag] = dict(ok=ok, dual_distance=dd, B_dd=B[dd])
    print(tag, 'OK' if ok else 'FAILED', 'dual distance', dd, 'count', B[dd])
json.dump(out, open(os.path.join(root, 'results', 'macwilliams.json'), 'w'), indent=1)
sys.exit(0 if all(v['ok'] for v in out.values()) else 1)
