#!/usr/bin/env python3
"""Write a GAP/GUAVA input file that computes the minimum distance of the code in a .mat file.
usage: mat2gap.py results/<tag>.mat out.g"""
import sys
lines = open(sys.argv[1]).read().split('\n')
q, n, k = map(int, lines[0].split())
rows = [list(map(int, l.split())) for l in lines[1:1 + k]]
assert all(len(r) == n for r in rows)
def el(v):
    if q in (4, 8, 9):
        return f'0*Z({q})' if v < 0 else f'Z({q})^{v}'
    return f'{v}*Z({q})^0'
with open(sys.argv[2], 'w') as f:
    f.write('LoadPackage("guava");;\n')
    f.write('M := [\n' + ',\n'.join('[' + ','.join(el(v) for v in r) + ']' for r in rows) + '\n];;\n')
    f.write(f'C := GeneratorMatCode(M, GF({q}));;\n')
    f.write('Print("PARAMS ", WordLength(C), " ", Dimension(C), " ", Size(LeftActingDomain(C)), "\\n");\n')
    f.write('t0 := Runtime();;\n')
    f.write('d := MinimumDistance(C);;\n')
    f.write('Print("GAPMINDIST ", d, " ms ", Runtime() - t0, "\\n");\n')
    f.write('QUIT;\n')
