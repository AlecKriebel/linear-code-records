#!/usr/bin/env python3
"""Compare the codes of this repository with the 111 codes of the repository eulari/codetables-linear-codes.

That repository (https://github.com/eulari/codetables-linear-codes, commit 3c33b44 of 14 December 2026, CC0 1.0)
was made public on 14 December 2026 at 13:42 UTC, ten hours after this one.  Its data file codes.json gives a
generator matrix for each code and the time at which, according to its author, the code was e-mailed to the
maintainer of the tables.  This script

  1. lists which of the 21 parameter sets of this repository are reached by one of those codes, directly or by
     taking a subcode, shortening, deleting coordinates or appending zero coordinates;
  2. writes the generator matrices of the codes that reach one, in the .mat format of this repository, to
     tables/concurrent/eulari_<id>.mat, and counts their codewords with verify/mindist;
  3. writes tables/concurrent/summary.json, which also holds the [113,7,89] code over GF(9) of S. Rajendiran
     (see verify/rebuild_concurrent.py) and is the source of the comparison table of the note.

codes.json is read as data only.   usage: python3 -I verify/concurrent.py PATH/codes.json
"""
import ast, json, os, re, subprocess, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'tables', 'concurrent')
recs = json.load(open(os.path.join(ROOT, 'results', 'records.json')))
tagre = re.compile(r'q(\d+)_n(\d+)_k(\d+)_d(\d+)')
cell = lambda tag: tuple(map(int, tagre.fullmatch(tag).groups()))
ours = {tag: 'code' for tag, x in recs.items() if x['improves']}
ours.update({f[:-4]: 'derived' for f in os.listdir(os.path.join(ROOT, 'codes', 'corollaries')) if f.endswith('.mat')})
assert sorted(ours.values()).count('code') == 17 and len(ours) == 21

J = json.load(open(sys.argv[1]))
theirs = []
for c in J['codes']:
    G = c['generator_matrix']
    G = ast.literal_eval(G) if isinstance(G, str) else G
    q, n, k, d = int(c['q']), int(c['n']), int(c['k']), int(c['d'])
    assert len(G) == k and all(len(r) == n for r in G) and c['id'] == f'q{q}_n{n}_k{k}_d{d}', c['id']
    theirs.append(dict(id=c['id'], q=q, n=n, k=k, d=d, stated_Ad=int(c['min_weight_codewords']), emailed=c['emailed_utc'], G=G))
assert len(theirs) == 111

def gives(c, q, n, k):
    """Best minimum distance that the usual rules guarantee at [n,k] over GF(q) from the code c, or None."""
    if c['q'] != q or c['k'] < k: return None
    return c['d'] - max(0, c['n'] - (c['k'] - k) - n)       # shorten while too long, then subcode, delete or pad

# element numbering of codes.json -> exponents of the Conway generator w (-1 stands for 0)
def gf8_log():
    pw, x = [], 1
    for _ in range(7):
        pw.append(x); x <<= 1
        if x & 8: x ^= 0b1011                                # w^3 = w + 1
    return {v: e for e, v in enumerate(pw)} | {0: -1}
def gf9_log():
    add = lambda a, b: (a % 3 + b % 3) % 3 + 3 * ((a // 3 + b // 3) % 3)
    def mul(a, b):                                           # a + 3b stands for a + b*i, i^2 = -1
        ar, ai, br, bi = a % 3, a // 3, b % 3, b // 3
        return (ar * br + 2 * ai * bi) % 3 + 3 * ((ar * bi + ai * br) % 3)
    w = 2 + 3 * 1                                            # w = i - 1, so that i = w + 1
    assert mul(w, w) == add(w, 1)
    pw, x = [], 1
    for _ in range(8): pw.append(x); x = mul(x, w)
    assert len(set(pw)) == 8 and x == 1
    return {v: e for e, v in enumerate(pw)} | {0: -1}
LOG = {5: {v: v for v in range(5)}, 7: {v: v for v in range(7)}, 8: gf8_log(), 9: gf9_log()}

def counted(path):
    """Minimum distance, A_d and weight distribution from the output of verify/mindist for the matrix at path."""
    out = path[:-4] + '.verify.txt'
    if not os.path.exists(out):
        with open(path) as f, open(out, 'w') as g: subprocess.run([os.path.join(ROOT, 'verify', 'mindist')], stdin=f, stdout=g, check=True)
    t = open(out).read()
    m = re.search(r'MINIMUM_DISTANCE=(\d+)\s+A_d=(\d+)', t)
    return int(m.group(1)), int(m.group(2)), re.search(r'all nonzero codewords\):\s*(.*)', t).group(1).split()
def our_file(tag): return os.path.join(ROOT, 'codes', 'corollaries' if ours[tag] == 'derived' else '', tag + '.verify.txt')
def our_counts(tag):
    t = open(our_file(tag)).read(); m = re.search(r'MINIMUM_DISTANCE=(\d+)\s+A_d=(\d+)', t)
    return int(m.group(1)), int(m.group(2)), re.search(r'all nonzero codewords\):\s*(.*)', t).group(1).split()

entries = {}
for tag in sorted(ours, key=lambda t: (ours[t], cell(t))):
    q, n, k, d = cell(tag); dd, ad, wd = our_counts(tag); assert dd == d
    others = []
    for c in theirs:
        g = gives(c, q, n, k)
        if g is None or g < d: continue
        p = os.path.join(OUT, 'eulari_' + c['id'] + '.mat')
        with open(p, 'w') as f:
            f.write(f"{c['q']} {c['n']} {c['k']}\n" + ''.join(' '.join(str(LOG[c['q']][int(v)]) for v in r) + '\n' for r in c['G']))
        cd, cad, cwd = counted(p); assert (cd, cad) == (c['d'], c['stated_Ad']), c['id']
        others.append({'source': 'eulari', 'code': [c['q'], c['n'], c['k'], c['d']], 'A_d': cad, 'gives_d': g,
                       'emailed_utc_as_stated': c['emailed'], 'file': 'tables/concurrent/eulari_' + c['id'] + '.mat',
                       **({'same_weight_distribution_as_ours': cwd == wd} if (c['n'], c['k'], c['d']) == (n, k, d) else {})})
    if (q, n, k, d) == (9, 113, 7, 89):
        p = os.path.join(OUT, 'rajendiran_q9_n113_k7_d89.mat'); cd, cad, cwd = counted(p); assert cd == 89
        others.append({'source': 'rajendiran', 'code': [9, 113, 7, 89], 'A_d': cad, 'gives_d': 89, 'file': 'tables/concurrent/rajendiran_q9_n113_k7_d89.mat',
                       'same_weight_distribution_as_ours': cwd == wd})
    entries[tag] = {'kind': ours[tag], 'A_d': ad, 'others': others}
    print(f"{ours[tag]:8s} [{n},{k},{d}]_{q}: " + ('no other code' if not others else '; '.join(
        f"{o['source']} [{o['code'][1]},{o['code'][2]},{o['code'][3]}] A_d={o['A_d']}" + (f" sent {o['emailed_utc_as_stated']}" if 'emailed_utc_as_stated' in o else '') for o in others)))

summary = {
 '_comment': 'Codes of other authors that reach one of the 21 parameter sets of this repository. Written by verify/concurrent.py. '
             'A_d values were recounted here with verify/mindist. The times at which codes were e-mailed to the maintainer of the tables are '
             'those stated in the source and have not been verified here.',
 'this_repository_public_utc': '2026-12-14T03:21:41Z',
 'sources': {
  'eulari': {'what': 'GitHub repository eulari/codetables-linear-codes, 111 codes', 'url': 'https://github.com/eulari/codetables-linear-codes',
             'commit': '3c33b4435ca0c0c35a47d3b0aa57f217d3a6eccf', 'public_utc': '2026-12-14T13:42:36Z', 'licence': 'CC0 1.0',
             'statement': 'README: the codes were e-mailed to Markus Grassl between 2026-11-27 and 2026-12-13 and were found independently.'},
  'rajendiran': {'what': 'S. Rajendiran, Zenodo deposit', 'doi': '10.5281/zenodo.25188090', 'public_utc': '2026-12-14T10:52:54Z', 'licence': 'CC BY 4.0'}},
 'entries': entries}
with open(os.path.join(OUT, 'summary.json'), 'w') as f: json.dump(summary, f, indent=1); f.write('\n')
free = [t for t, e in entries.items() if e['kind'] == 'code' and not e['others']]
print(len(free), 'of the 17 codes are reached by no other code:', ', '.join(free))
