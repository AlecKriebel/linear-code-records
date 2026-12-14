#!/usr/bin/env python3
"""Build tables/overlay2.json: lower bounds claimed in public 2026 releases (GitHub / Zenodo / arXiv) that are not
necessarily in codetables.de yet.  Inputs are text/JSON files fetched on 2026-12-13 into the scratchpad (read as data)."""
import json, re, os, glob, collections
L2 = os.environ.get('LIT_DIR', 'lit2')        # folder with the downloaded public releases (not redistributed here)
G = os.path.join(L2, 'gh')
out = collections.defaultdict(dict)      # (q,n,k) -> (d, source)
def add(q, n, k, d, src):
    q, n, k, d = int(q), int(n), int(k), int(d)
    if q not in (2, 3, 4, 5, 7, 8, 9) or not (1 <= k <= n) or d > n - k + 1 or d < 1: return
    key = (q, n, k)
    if key not in out or d > out[key][0]: out[key] = (d, src)
def rd(name):
    p = os.path.join(G, name)
    return open(p, errors='replace').read() if os.path.exists(p) else ''
# (a) Crawford: tracked external releases + own tiers (GitHub v2.1.0, and the Zenodo v2.0.0 zip as fallback)
for p in (os.path.join(G, 'jrc-exp_algebraic-code-search_data_external_bounds_2026.json'), os.path.join(L2, 'zen', 'x', 'data', 'external_bounds_2026.json')):
    if os.path.exists(p):
        e = json.load(open(p))
        for fld, dd in e['propagated'].items():
            for v in dd.values(): add(fld.replace('GF', ''), v['n'], v['k'], v['d'], 'tracked by Crawford: ' + str(v.get('source')))
        for r in e['raw_codes']: add(r['q'], r['n'], r['k'], r['d'], 'tracked by Crawford: ' + str(r.get('source')))
for p in glob.glob(os.path.join(G, 'jrc-exp_*tier1_gf*.json')) + glob.glob(os.path.join(L2, 'zen', 'x', 'submissions', 'tier1_magma_verified', 'tier1_gf*.json')):
    for r in json.load(open(p)): add(r['q'], r['n'], r['k'], r['d'], 'Crawford tier 1 (Zenodo 10.5281/zenodo.24865344)')
for p in glob.glob(os.path.join(G, 'jrc-exp_*tier2_gf*.json')) + glob.glob(os.path.join(L2, 'zen', 'x', 'submissions', 'tier2_custom_verified', 'tier2_gf*.json')):
    for r in json.load(open(p)): add(r['q'], r['n'], r['k'], r['d'], 'Crawford tier 2 (Zenodo 10.5281/zenodo.24865344)')
# (b) Quantavane table
t = rd('arhancanli_quantavane-records_tables_linear-codes_TABLE.md')
for m in re.finditer(r'\[(\d+),(\d+),(\d+)\] over GF\((\d)\)', t): add(m.group(4), m.group(1), m.group(2), m.group(3), 'Quantavane (A. Canli), GitHub')
for m in re.finditer(r'\[(\d+),(\d+),(\d+)\]_(\d)', t): add(m.group(4), m.group(1), m.group(2), m.group(3), 'Quantavane (A. Canli), GitHub')
# (c) Loop Studio
t = rd('loopstudioapp_science_results_001-linear-codes_README.md')
for m in re.finditer(r'\|\s*\[(\d+),(\d+)\]_(\d)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|', t): add(m.group(3), m.group(1), m.group(2), m.group(5), 'Loop Studio, GitHub/Zenodo 10.5281/zenodo.24630884')
# (d) Patankar (GF(5))
t = rd('vidigoat_optimization-records_README.md')
for m in re.finditer(r'\|\s*\[(\d+),\s*(\d+)\]\s*\|\s*(\d+)\s*\|\s*\*\*(\d+)\*\*', t): add(5, m.group(1), m.group(2), m.group(4), 'V. Patankar, GitHub')
# (e) other READMEs: bracket patterns with an explicit field subscript
sub = {'₂': 2, '₃': 3, '₄': 4, '₅': 5, '₇': 7, '₈': 8, '₉': 9}
for f in glob.glob(os.path.join(G, '*.md')):
    name = os.path.basename(f).split('_README')[0].replace('_', '/', 1)
    t = open(f, errors='replace').read()
    for m in re.finditer(r'\[\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\]\s*(?:\\?_\{?\s*(\d)\s*\}?|<sub>\s*(\d)\s*</sub>|([₂₃₄₅₇₈₉]))', t):
        q = m.group(4) or m.group(5) or sub[m.group(6)]
        add(q, m.group(1), m.group(2), m.group(3), name + ', GitHub')
    if 'IgnacioBolivarCenteno' in f:
        for m in re.finditer(r'\[\s*(\d{3})\s*,\s*(\d{1,2})\s*,\s*(\d{2,3})\s*\]', t): add(4, m.group(1), m.group(2), m.group(3), 'I. Bolivar Centeno, Zenodo 10.5281/zenodo.23989998')
    if 'thomasabirached1' in f:
        for m in re.finditer(r'\[\s*(\d{2,3})\s*,\s*(\d{1,2})\s*,\s*(\d{1,3})\s*\]', t): add(2, m.group(1), m.group(2), m.group(3), 'T. Abirached, GitHub')
# (f) Zenodo deposits found by phrase search on 2026-12-13 (parameters parsed from titles and descriptions)
for zf in ('zen_cells.json', 'zen_cells2.json'):
    zp = os.path.join(L2, zf)
    if os.path.exists(zp):
        for q, n, k, d, src in json.load(open(zp)): add(q, n, k, d, src)
res = [[q, n, k, d, s] for (q, n, k), (d, s) in sorted(out.items())]
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tables', 'overlay2.json'), 'w'))
cnt = collections.Counter(r[0] for r in res)
print(len(res), 'cells;', dict(sorted(cnt.items())))
