#!/usr/bin/env python3
"""Turn a search result line into (a) a neutral generator-matrix file for mindist.c and (b) Magma input.
usage: mkmatrix.py '<RESULT LINE>' outprefix"""
import sys, re, subprocess, os
line = sys.argv[1]; pref = sys.argv[2]
g = lambda key: re.search(r'\b' + key + r'=(-?[0-9,]+)', line).group(1)
q, n, k, d = int(g('q')), int(g('n')), int(g('k')), int(g('d'))
m, alpha, r, d1, t1, d2, t2 = int(g('m')), int(g('alpha')), int(g('r')), int(g('d1')), int(g('t1')), int(g('d2')), int(g('t2'))
na = int(g('na')) if re.search(r'\bna=', line) else 0
s1, s2 = g('s1'), g('s2'); L = len(s1.split(','))
here = os.path.dirname(os.path.abspath(__file__))
if r == 3:   # (x-1) h1 h2 with na repetition coordinates
    out = subprocess.run([os.path.join(here, '..', 'src', 'qt'), str(q), 'verify3', str(m), '1', str(d1), str(t1), str(d2), str(t2), str(L), s1, s2, '0', str(na)], capture_output=True, text=True, check=True).stdout
else:
    out = subprocess.run([os.path.join(here, '..', 'src', 'qt'), str(q), 'verify', str(m), str(alpha), str(r), str(d1), str(t1), str(d2), str(t2), str(L), s1, s2, '0', str(na)], capture_output=True, text=True, check=True).stdout
rows = [[int(x) for x in l.split()] for l in out.splitlines() if l and not l.startswith('#')]
if r == 3 and re.search(r'\bnb=', line):   # second level: an MDS code [nb, d1, nb-d1+1] on the h1 component (rows 1..d1)
    nb = int(g('nb')); assert d1 in (1, 2) and nb <= q + 1
    for col in range(nb):
        for e in range(len(rows)):
            v = 0
            if d1 == 1 and e == 1: v = 1
            if d1 == 2 and e == 1: v = 1 if col < q else 0
            if d1 == 2 and e == 2: v = col if col < q else 1
            rows[e].append(v)
assert len(rows) == k and all(len(rw) == n for rw in rows), (len(rows), k, len(rows[0]), n)
# internal index -> exponent of w  (independent re-derivation of the field representation)
def exps(q):
    if q in (2, 3, 5, 7): return None
    if q == 4:   # index a+2b = a + b w, w^2 = w+1
        mul = lambda x, y: ((x & 1) * (y & 1) + (x >> 1) * (y >> 1)) % 2 + 2 * (((x & 1) * (y >> 1) + (x >> 1) * (y & 1) + (x >> 1) * (y >> 1)) % 2); w = 2
    elif q == 8:  # index = bits of c0 + c1 w + c2 w^2, w^3 = w+1
        def mul(x, y):
            r = 0
            for i in range(3):
                if (y >> i) & 1: r ^= x << i
            for i in (4, 3):
                if (r >> i) & 1: r ^= 0b1011 << (i - 3)
            return r
        w = 2
    elif q == 9:  # index a+3b = a + b w, w^2 = w+1
        def mul(x, y):
            a, b, c, dd = x % 3, x // 3, y % 3, y // 3
            return (a * c + b * dd) % 3 + 3 * ((a * dd + b * c + b * dd) % 3)
        w = 3
    tab = {0: -1}; x = 1
    for e in range(q - 1):
        tab[x] = e; x = mul(x, w)
    assert x == 1 and len(tab) == q
    return tab
tab = exps(q)
with open(pref + '.mat', 'w') as f:
    f.write(f'{q} {n} {k}\n')
    for rw in rows: f.write(' '.join(str(x if tab is None else tab[x]) for x in rw) + '\n')
def mg(x):
    if tab is None: return str(x)
    e = tab[x]
    return '0' if e < 0 else ('1' if e == 0 else ('w' if e == 1 else f'w^{e}'))
with open(pref + '.magma', 'w') as f:
    f.write(f'// [{n},{k},{d}] code over GF({q}); paste into Magma (http://magma.maths.usyd.edu.au/calc/)\n')
    f.write((f'F<w> := GF({q});' if q in (4, 8, 9) else f'F := GF({q});') + f'\nC := LinearCode<F, {n} |\n')
    f.write(',\n'.join('[' + ','.join(mg(x) for x in rw) + ']' for rw in rows))
    f.write('>;\nC; MinimumDistance(C);\n')
print(f'wrote {pref}.mat and {pref}.magma  [{n},{k}] over GF({q}), claimed d={d}')
