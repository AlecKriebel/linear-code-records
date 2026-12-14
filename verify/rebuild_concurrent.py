#!/usr/bin/env python3
"""Rebuild the [113,7,89] code over GF(9) of S. Rajendiran's deposit, for comparison with the code of this repository.

The deposit (Zenodo, doi:10.5281/zenodo.25188090, created 14 December 2026 at 10:52 UTC) holds one file,
2_classical_linear_codes_v1.0.zip.  Its verification program builds the code as an evaluation code of length 81
(1, x, y, x^2, xy, y^2 and x^3 + x*y^2 + 3*y^3 at the 81 points of the affine plane over GF(9)) followed by 32
further columns.  This script reads those 32 columns from the text of that program, which is never executed,
rebuilds the generator matrix with its own field arithmetic, counts the weight of every codeword, and writes
the matrix in the .mat format of this repository so that verify/mindist can count it again.

usage: python3 -I verify/rebuild_concurrent.py PATH/2_classical_linear_codes_v1.0.zip OUT.mat
"""
import re, sys, zipfile
import numpy as np

MEMBER = 'classical-linear-codes-wr-v1.0/solutions/frontier/f3_brouwer_codes/verify.py'
src = zipfile.ZipFile(sys.argv[1]).read(MEMBER).decode('utf-8')
block = re.search(r'ext32_113_9 = np\.array\(\[(.*?)\], dtype=np\.uint8\)\.T', src, re.S).group(1)
extra = [[int(t) for t in col.split(',')] for col in re.findall(r'\[([0-9, ]+)\]', block)]
assert len(extra) == 32 and all(len(c) == 7 and all(0 <= t < 9 for t in c) for c in extra)
assert 'G_81_7_rm = build_rm22_cubic_gf9(1, 3)' in src and 'np.hstack([G_81_7_rm, ext32_113_9]), 89, 1592' in src

# The field of the deposit: GF(3)[i]/(i^2 + 1), an element re + im*i is stored as the integer re + 3*im.
def add(a, b): return (a % 3 + b % 3) % 3 + 3 * ((a // 3 + b // 3) % 3)
def mul(a, b):
    ar, ai, br, bi = a % 3, a // 3, b % 3, b // 3
    return (ar * br + 2 * ai * bi) % 3 + 3 * ((ar * bi + ai * br) % 3)
R = range(9)
assert all(add(a, b) == add(b, a) and mul(a, b) == mul(b, a) for a in R for b in R)
assert all(mul(a, add(b, c)) == add(mul(a, b), mul(a, c)) and mul(a, mul(b, c)) == mul(mul(a, b), c)
           for a in R for b in R for c in R)
assert all(sum(mul(a, b) == 1 for b in R) == 1 for a in range(1, 9))

def point(x, y):
    x2, xy, y2 = mul(x, x), mul(x, y), mul(y, y)
    return [1, x, y, x2, xy, y2, add(mul(x2, x), add(mul(x, y2), mul(3, mul(y2, y))))]
G = np.array([point(x, y) for x in R for y in R] + extra, dtype=np.uint8).T
assert G.shape == (7, 113)

ADD = np.array([[add(a, b) for b in R] for a in R], dtype=np.uint8)
MUL = np.array([[mul(a, b) for b in R] for a in R], dtype=np.uint8)
words = np.zeros((1, 113), dtype=np.uint8)
for row in G:                                             # all 9^7 codewords
    words = np.vstack([ADD[words, MUL[a, row][None, :]] for a in R])
count = np.bincount((words != 0).sum(axis=1), minlength=114)
assert len(words) == 9 ** 7 and count[0] == 1, 'the rank is not 7'
dist = [(w, int(c)) for w, c in enumerate(count) if c and w]
print(f'[113,7] code over GF(9) of the deposit: minimum distance {dist[0][0]}, A_d = {dist[0][1]}')
print('weight distribution:', ' '.join(f'{w}:{c}' for w, c in dist))

# The same matrix with entries -1 for 0 and e for w^e, where w^2 = w + 1 (the Conway polynomial of GF(9)).
w = next(v for v in range(2, 9) if mul(v, v) == add(v, 1))
power = [1]
for _ in range(7): power.append(mul(power[-1], w))
assert len(set(power)) == 8 and mul(power[-1], w) == 1
log = {v: e for e, v in enumerate(power)}; log[0] = -1
with open(sys.argv[2], 'w') as f:
    f.write('9 113 7\n' + ''.join(' '.join(str(log[int(v)]) for v in row) + '\n' for row in G))
print('wrote', sys.argv[2])
