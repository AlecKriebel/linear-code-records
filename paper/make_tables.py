#!/usr/bin/env python3
"""Regenerate the tables and the matrix appendix of paper/main.tex from the data files of this repository.

Everything between a line `%%BEGIN:<name>` and the next `%%END:<name>` in main.tex is produced here, so that no
number in those parts is typed by hand.  Sources:
  results/records.json      d, A_d (output of verify/mindist) and the search line of every code
  results/structure.json    block structure, d(C0), w1 (output of verify/structure.py)
  paper/table_entries.json  bounds and dates of the 21 table entries as read from codetables.de
  tables/concurrent/summary.json
                            codes of other authors that reach the same parameter sets (output of verify/concurrent.py)
  codes/*.mat               the generator matrices

usage: make_tables.py            rewrite the generated parts of main.tex
       make_tables.py --check    exit 1 if main.tex is not up to date
       make_tables.py --from-pdf-text FILE
                                 read the text of the PDF (pdftotext -layout) and write every matrix found in the
                                 appendix to paper/roundtrip/<tag>.mat, for re-verification
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
recs = json.load(open(os.path.join(ROOT, 'results', 'records.json')))
S = json.load(open(os.path.join(ROOT, 'results', 'structure.json')))
T = json.load(open(os.path.join(HERE, 'table_entries.json')))['entries']
OTH = json.load(open(os.path.join(ROOT, 'tables', 'concurrent', 'summary.json')))['entries']

# part (a): no other code with these parameters is known; part (b): codes of other authors reach the parameters
NEW = ['q7_n89_k11_d59', 'q9_n75_k10_d52', 'q9_n97_k10_d69', 'q9_n98_k10_d70', 'q9_n99_k10_d71', 'q9_n112_k10_d82',
       'q9_n115_k10_d84', 'q9_n116_k10_d85']
INDEP = ['q5_n57_k11_d32', 'q5_n100_k11_d63', 'q7_n67_k11_d42', 'q7_n91_k11_d60', 'q8_n92_k9_d66', 'q9_n113_k7_d89',
         'q9_n105_k9_d78', 'q9_n106_k9_d79', 'q9_n125_k9_d95']
ORDER = NEW + INDEP
assert sorted(ORDER) == sorted(t for t, x in recs.items() if x['improves']) == sorted(S)
assert all(not OTH[t]['others'] for t in NEW) and all(OTH[t]['others'] for t in INDEP)
COROLLARIES = [('q7_n66_k11_d41', 'q7_n67_k11_d42', 1), ('q7_n88_k11_d58', 'q7_n89_k11_d59', 1),
               ('q7_n87_k11_d57', 'q7_n89_k11_d59', 2), ('q7_n86_k11_d56', 'q7_n89_k11_d59', 3)]

num = lambda v: f'{v:,}'.replace(',', '{,}')
par = lambda q, n, k, d: f'[{n},{k},{d}]_{{{q}}}'

def readmat(path):
    ls = open(path).read().split('\n'); q, n, k = map(int, ls[0].split()); rows = [l.split() for l in ls[1:1 + k]]
    assert len(rows) == k and all(len(r) == n for r in rows), path
    return q, n, k, rows

def mindist_file(tag, sub=''):
    """d and A_d from the stored output of verify/mindist for a code."""
    txt = open(os.path.join(ROOT, 'codes', sub, tag + '.verify.txt')).read()
    m = re.search(r'MINIMUM_DISTANCE=(\d+)\s+A_d=(\d+)', txt); return int(m.group(1)), int(m.group(2))

def table_results():
    rows = ['\\multicolumn{7}{@{}l}{\\emph{(a) No other code with these parameters is known to us}} \\\\']
    for tag in ORDER:
        if tag == INDEP[0]:
            rows += ['\\midrule', '\\multicolumn{7}{@{}l}{\\emph{(b) Codes of other authors reach these parameters (Table~\\ref{tab:concurrent})}} \\\\']
        x, s = recs[tag], S[tag]; q, n, k, d = x['q'], x['n'], x['k'], x['d_verified']
        e = T[f'{q},{n},{k}']; assert e['lower'] == d - 1 == x['table_lb'] and e['upper'] == x['table_ub'], tag
        dd, ad = mindist_file(tag); assert (dd, ad) == (d, x['A_d']), tag
        if s['kind'] == 'direct': how = 'Lemma~\\ref{lem:x}'
        elif s['kind'] == 'ext': how = f"\\({par(q, s['base_n'], k, s['base_d'])}\\) and {s['ext']} more coordinate" + ('s' if s['ext'] > 1 else '')
        else: how = f"\\({par(q, s['base_n'], k, s['base_d'])}\\) less one coordinate"
        rows.append(f"{q} & \\([{n},{k},\\mathbf{{{d}}}]\\) & {e['lower']} & {e['upper']} & {e['last_modified']} & {num(ad)} & {how} \\\\")
    return '\n'.join(rows)

def table_corollaries():
    rows = []
    for tag, src, cut in COROLLARIES:
        q, n, k, d = map(int, re.match(r'q(\d+)_n(\d+)_k(\d+)_d(\d+)', tag).groups())
        e = T[f'{q},{n},{k}']; assert e['lower'] == d - 1, tag
        dd, ad = mindist_file(tag, 'corollaries'); assert dd == d, tag
        x = recs[src]; assert x['n'] - cut == n
        # the stored matrix must be the source matrix without its last `cut` columns
        _, _, _, a = readmat(os.path.join(ROOT, 'codes', 'corollaries', tag + '.mat')); _, _, _, b = readmat(os.path.join(ROOT, 'codes', src + '.mat'))
        assert all(r1 == r2[:n] for r1, r2 in zip(a, b)), tag
        what = 'last coordinate' if cut == 1 else f'last {cut} coordinates'
        rows.append(f"{q} & \\([{n},{k},\\mathbf{{{d}}}]\\) & {e['lower']} & {e['upper']} & {e['last_modified']} & {num(ad)} & \\({par(q, x['n'], k, x['d_verified'])}\\) without its {what} \\\\")
    return '\n'.join(rows)

def when(stamp):
    """'2026-12-11T18:04:00Z' -> '11 Dec., 18:04'; the letter of 28 November has only an approximate time in the source."""
    mo = re.fullmatch(r'2026-(11|12)-(\d\d)T(\d\d):(\d\d):00Z', stamp); mon = {'11': 'Nov.', '12': 'Dec.'}[mo.group(1)]
    if stamp == '2026-11-28T19:00:00Z': return f'{int(mo.group(2))} {mon}, about 19:00'
    return f'{int(mo.group(2))} {mon}, {mo.group(3)}:{mo.group(4)}'

def table_concurrent():
    """For each parameter set of part (b) and of the corollary: the codes of other authors that reach it."""
    cite = {'eulari': '\\cite{Eulari}', 'rajendiran': '\\cite{Rajendiran}'}
    rows = []
    for tag in INDEP + [c[0] for c in COROLLARIES]:
        q, n, k, d = map(int, re.match(r'q(\d+)_n(\d+)_k(\d+)_d(\d+)', tag).groups()); e = OTH[tag]
        sub = 'corollaries' if e['kind'] == 'derived' else ''
        dd, ad = mindist_file(tag, sub); assert (dd, ad) == (d, e['A_d']) and e['others'], tag
        if tag == COROLLARIES[0][0]: rows.append('\\midrule')
        for i, o in enumerate(e['others']):
            oq, on, ok, od = o['code']; assert oq == q and o['gives_d'] >= d, tag
            if (on, ok, od) == (n, k, d): assert o['same_weight_distribution_as_ours'] is False, tag
            first = f"\\({par(q, n, k, d)}\\) & {num(ad)}" if i == 0 else ' & '
            sent = when(o['emailed_utc_as_stated']) if 'emailed_utc_as_stated' in o else '--'
            rows.append(f"{first} & \\({par(oq, on, ok, od)}\\) & {num(o['A_d'])} & {cite[o['source']]} & {sent} \\\\")
    return '\n'.join(rows)

def structures():
    """The 14 distinct codes of the form of Lemma 2: eleven of the seventeen and the three base codes."""
    seen, rows = set(), []
    for tag in ORDER:
        s = S[tag]
        if s['kind'] == 'punct': continue
        key = (s['q'], s['base_n'], s['k'])
        if key in seen: continue
        seen.add(key); rows.append((tag, s))
    return rows

def table_structure():
    out = []
    for tag, s in structures():
        q, k = s['q'], s['k']; base = s['kind'] == 'ext'
        degs = ', '.join(map(str, s['factor_degrees']))
        assert sum(s['factor_degrees']) == k - 1 and s['base_n'] == s['m'] * s['L'] + s['tail'] and s['base_d'] == min(s['d_C0'], s['w1'] + s['tail'])
        code = f"\\({par(q, s['base_n'], k, s['base_d'])}\\)" + ('\\(^{*}\\)' if base else '')
        out.append(f"{code} & {s['m']} & {s['L']} & {degs} & {s['tail']} & {s['d_C0']} & {s['w1']} & {s['w1'] + s['tail']} \\\\")
    return '\n'.join(out)

def table_extension():
    out = []
    groups = {}
    for tag in ORDER:
        s = S[tag]
        if s['kind'] == 'ext': groups.setdefault((s['q'], s['base_n'], s['k'], s['base_d']), []).append((tag, s))
    for (q, nb, k, db), lst in groups.items():
        low = lst[0][1]['base_low_weights']; assert all(s['base_low_weights'] == low for _, s in lst) and low[0][0] == db
        assert [w for w, _ in low] == [db, db + 1, db + 2]
        res = ', '.join(f"\\({par(q, s['n'], k, s['d'])}\\)" for _, s in lst)
        ts = ', '.join(str(s['ext']) for _, s in lst)
        out.append(f"\\({par(q, nb, k, db)}\\) & {num(low[0][1])} & {num(low[1][1])} & {num(low[2][1])} & {ts} & {res} \\\\")
    return '\n'.join(out)

def sym(q, tok):
    if q in (5, 7): return '.' if tok == '0' else tok
    return '.' if tok == '-1' else tok

def appendix():
    out = []
    for i, tag in enumerate(ORDER, 1):
        s = S[tag]; q, n, k, rows = readmat(os.path.join(ROOT, 'codes', tag + '.mat')); d = recs[tag]['d_verified']
        m, L, a, t = s['m'], s['L'], s['tail'], s['ext']
        cuts = [m * j for j in range(1, L + 1)]
        if s['kind'] == 'punct': layout = f'{L} blocks of length {m}'; assert n == m * L
        else:
            layout = f'{L} blocks of length {m}, {a} tail coordinate' + ('s' if a > 1 else '')
            if t: cuts.append(m * L + a); layout += f', {t} appended coordinate' + ('s' if t > 1 else '')
            assert n == m * L + a + t
        lines = []
        for r in rows:
            sy = ''.join(sym(q, v) for v in r); assert len(sy) == n
            parts, p = [], 0
            for c in cuts + [n]:
                if c > p: parts.append(sy[p:c]); p = c
            lines.append(' '.join(parts))
        out.append('\\noindent\\begin{minipage}{\\textwidth}\n\\noindent\\textbf{A.%d.} \\(%s\\): %s.\n\\begin{Verbatim}[fontsize=\\matsize]\n%s\n\\end{Verbatim}\n\\end{minipage}\\par\\medskip'
                   % (i, par(q, n, k, d), layout, '\n'.join(lines)))
    return '\n\n'.join(out)

BLOCKS = {'results': table_results, 'corollaries': table_corollaries, 'concurrent': table_concurrent,
          'structure': table_structure, 'extension': table_extension, 'appendix': appendix}

def render(src):
    for name, fn in BLOCKS.items():
        pat = re.compile(r'(%%BEGIN:' + name + r'\n).*?(%%END:' + name + r'\n)', re.S)
        assert len(pat.findall(src)) == 1, name
        body = fn() + '\n'
        src = pat.sub(lambda mo: mo.group(1) + body + mo.group(2), src)
    return src

def from_pdf_text(path):
    """Recover the 17 matrices from the text layer of the PDF and write them in .mat format."""
    txt = open(path, encoding='utf-8', errors='replace').read().replace('\x0c', '\n')
    lines = txt.split('\n'); outdir = os.path.join(HERE, 'roundtrip'); os.makedirs(outdir, exist_ok=True)
    heads = [(i, int(mo.group(1))) for i, l in enumerate(lines) for mo in [re.match(r'\s*A\.(\d+)\.', l)] if mo]
    assert [h for _, h in heads] == list(range(1, 18)), [h for _, h in heads]
    for (i, no) in heads:
        tag = ORDER[no - 1]; x = recs[tag]; q, n, k = x['q'], x['n'], x['k']
        rows, j = [], i + 1
        while len(rows) < k:
            sy = re.sub(r'\s+', '', lines[j]); j += 1
            if not sy: continue
            assert re.fullmatch(r'[.0-9]+', sy) and len(sy) == n, (tag, len(rows), sy[:40], len(sy))
            rows.append(sy)
        tok = (lambda c: '0' if c == '.' else c) if q in (5, 7) else (lambda c: '-1' if c == '.' else c)
        with open(os.path.join(outdir, tag + '.mat'), 'w') as f:
            f.write(f'{q} {n} {k}\n' + ''.join(' '.join(tok(c) for c in r) + '\n' for r in rows))
        same = open(os.path.join(outdir, tag + '.mat')).read() == open(os.path.join(ROOT, 'codes', tag + '.mat')).read()
        print(tag, 'recovered from the PDF text;', 'identical to codes/' + tag + '.mat' if same else 'DIFFERS from codes/' + tag + '.mat')
        assert same, tag
    print('all 17 matrices in the PDF are identical to the files in codes/')

if __name__ == '__main__':
    if sys.argv[1:2] == ['--from-pdf-text']:
        from_pdf_text(sys.argv[2]); sys.exit(0)
    p = os.path.join(HERE, 'main.tex'); src = open(p).read(); new = render(src)
    if sys.argv[1:2] == ['--check']:
        print('main.tex is up to date' if new == src else 'main.tex is NOT up to date'); sys.exit(0 if new == src else 1)
    open(p, 'w').write(new); print('main.tex updated' if new != src else 'main.tex unchanged')
