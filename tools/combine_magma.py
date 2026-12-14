#!/usr/bin/env python3
"""Write codes/eight_new.magma: the eight codes for which no other claim is known, in one Magma file.

The blocks are taken from codes/all_seventeen.magma and renumbered; each block is checked against the per-code
Magma file of the same code, so the three sets of files cannot drift apart.

usage: python3 tools/combine_magma.py          (rewrites codes/eight_new.magma)
"""
import os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
NEW = [(7, 89, 11, 59), (9, 75, 10, 52), (9, 97, 10, 69), (9, 98, 10, 70), (9, 99, 10, 71), (9, 112, 10, 82),
       (9, 115, 10, 84), (9, 116, 10, 85)]
src = open(os.path.join(ROOT, 'codes', 'all_seventeen.magma')).read()
blocks = {}
for mo in re.finditer(r'// \[(\d+),(\d+),(\d+)\] over GF\((\d)\); codetables\.de lists (\d+)\n(.*?MinimumDistance\(C\d+\);\n)', src, re.S):
    n, k, d, q, lb = map(int, mo.groups()[:5]); blocks[(q, n, k, d)] = (lb, mo.group(6))
assert len(blocks) == 17 and all(c in blocks for c in NEW)
rows = lambda text: re.findall(r'^\[.*?\]', text, re.M)
out = ['// 8 linear codes that improve lower bounds at codetables.de (as read on 14 December 2026)',
       '// and for which no other code with the same parameters has been announced.',
       '// Each MinimumDistance call should print the third number of the comment above it.']
for i, (q, n, k, d) in enumerate(NEW, 1):
    lb, body = blocks[(q, n, k, d)]; assert lb == d - 1
    single = open(os.path.join(ROOT, 'codes', f'q{q}_n{n}_k{k}_d{d}.magma')).read()
    assert rows(body) == rows(single) and len(rows(body)) == k, (q, n, k, d)
    body = re.sub(r'\bF\d+\b', f'F{i}', re.sub(r'\bC\d+\b', f'C{i}', body))
    out += [f'// [{n},{k},{d}] over GF({q}); codetables.de lists {lb}', body.rstrip('\n')]
path = os.path.join(ROOT, 'codes', 'eight_new.magma')
open(path, 'w').write('\n'.join(out) + '\n')
print('wrote', os.path.relpath(path, ROOT), 'with', len(NEW), 'codes; expected outputs:', ' '.join(str(c[3]) for c in NEW))
