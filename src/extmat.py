#!/usr/bin/env python3
"""extmat.py base.mat out.mat col1 col2 ...   (each col = comma-separated k tokens): append columns to a generator matrix."""
import sys
rows = open(sys.argv[1]).read().split('\n')
q, n, k = map(int, rows[0].split())
cols = [c.split(',') for c in sys.argv[3:]]
assert all(len(c) == k for c in cols)
with open(sys.argv[2], 'w') as f:
    f.write(f'{q} {n + len(cols)} {k}\n')
    for i in range(k):
        f.write(rows[1 + i].strip() + ' ' + ' '.join(c[i] for c in cols) + '\n')
