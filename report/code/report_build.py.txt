#!/usr/bin/env python3
"""Build report/index.html from results/records.json and the verified result files."""
import json, os, re, html, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')
OUT = os.path.join(ROOT, 'report', 'index.html')

recs = json.load(open(os.path.join(RES, 'records.json')))
extra = {}
ep = os.path.join(ROOT, 'report', 'extra.json')
if os.path.exists(ep):
    extra = json.load(open(ep))

def an_th(k):
    """'an 11th' / 'a 10th': article plus ordinal for a dimension."""
    return ('an ' if (k in (11, 18) or str(k)[0] == '8') else 'a ') + f'{k}th'
def load_bounds(q):
    b = {}
    for line in open(os.path.join(ROOT, 'tables', f'bounds_q{q}.txt')):
        n, k, lb, ub = map(int, line.split())
        b[(n, k)] = (lb, ub)
    return b

BOUNDS = {}
def neighbour_len(q, n, k, d):
    """Smallest length at which the table already lists distance >= d for this k (None if not in range)."""
    if q not in BOUNDS:
        BOUNDS[q] = load_bounds(q)
    b = BOUNDS[q]
    m = n
    while (m, k) in b:
        if b[(m, k)][0] >= d:
            return m
        m += 1
    return None

import hashlib
def gap_result(tag, sha):
    """minimum distance returned by GAP/GUAVA for this matrix (None if not run, or run on a different matrix)"""
    op = os.path.join(ROOT, 'verify', 'gap', tag + '.out'); gp = os.path.join(ROOT, 'verify', 'gap', tag + '.g')
    mp = os.path.join(RES, tag + '.mat')
    if not (os.path.exists(op) and os.path.exists(gp)): return None
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as td:      # the stored GAP script must encode exactly this matrix
        subprocess.run([sys.executable, os.path.join(ROOT, 'verify', 'mat2gap.py'), mp, os.path.join(td, 'x.g')], check=True)
        if open(os.path.join(td, 'x.g')).read() != open(gp).read(): return None
    mm = re.search(r'GAPMINDIST (\d+) ms (\d+)', open(op).read())
    return (int(mm.group(1)), int(mm.group(2))) if mm else None

MINT = json.load(open(os.path.join(RES, 'mint.json'))) if os.path.exists(os.path.join(RES, 'mint.json')) else {}
codes = []
for tag, r in sorted(recs.items(), key=lambda kv: (kv[1]['q'], kv[1]['k'], kv[1]['n'])):
    if not (r.get('improves') and r.get('rank_ok') and r['d_verified'] > r['table_lb']):
        continue
    q, n, k = r['q'], r['n'], r['k']
    mat = open(os.path.join(RES, tag + '.mat')).read().split('\n')
    hdr = mat[0].split()
    assert list(map(int, hdr)) == [q, n, k]
    rows = []
    for line in mat[1:1 + k]:
        vals = list(map(int, line.split()))
        assert len(vals) == n
        if q in (4, 8, 9):
            rows.append(''.join('.' if v < 0 else str(v) for v in vals))
        else:
            rows.append(''.join('0123456789abcdefghijklmnopqrstuvwxyz'[v] for v in vals))
    ver = open(os.path.join(RES, tag + '.verify.txt')).read()
    wd = {}
    m = re.search(r'weight distribution[^:]*:\s*(.*)', ver.replace('(weight:count, all nonzero codewords)', ''))
    for tok in m.group(1).split():
        w, c = tok.split(':')
        wd[int(w)] = int(c)
    assert min(wd) == r['d_verified'] and sum(wd.values()) == q ** k - 1
    magma = open(os.path.join(RES, tag + '.magma')).read()
    lastmod = None; brouwer = None
    tp = os.path.join(RES, tag + '.table_entry.html')
    if os.path.exists(tp):
        tt = html.unescape(re.sub(r'<[^>]+>', ' ', open(tp, encoding='utf-8', errors='replace').read()))
        hm = re.search(r'lower bound:\s*(\d+)', tt)
        lm = re.findall(r'last modified:\s*(\d{4})-(\d\d)-(\d\d)', tt)
        if hm and int(hm.group(1)) == r['table_lb'] and len(lm) == 1:
            lastmod = tuple(map(int, lm[0]))
        bm = re.search(r'Lb\(%d,%d\)\s*=\s*(\d+)' % (n, k), tt)
        if bm and "From Brouwer's table (as of 2007-02-13)" in ' '.join(tt.split()): brouwer = int(bm.group(1))
    line = r['line']
    par = dict(re.findall(r'(\w+)=([\w,.-]+)', line))
    mint = MINT.get(f'{q}_{n}_{k}')        # MinT (Salzburg) values for the same parameters, fetched separately
    codes.append(dict(
        id=tag, q=q, n=n, k=k, d=r['d_verified'], prev=r['table_lb'], ub=min(r['table_ub'], mint['ub']) if mint else r['table_ub'],
        table_ub=r['table_ub'], mint=mint,
        Ad=r['A_d'], rows=rows, wd=sorted(wd.items()), magma=magma, sha=r['matrix_sha256'],
        checked=r['checked_utc'], secs=r.get('verify_seconds'),
        m=int(par.get('m', 0)), L=len(par.get('s2', '').split(',')), na=int(par.get('na', 0)),
        r=int(par.get('r', 2)), d1=int(par.get('d1', 0)), d2=int(par.get('d2', 0)), Q=int(par.get('Q', 0)),
        kind=r.get('kind', 'x'), note=r.get('note', ''), ext_t=int(r.get('ext_t', 0)), base=r.get('base'),
        nextlen=neighbour_len(q, n, k, r['d_verified']), lastmod=lastmod, brouwer=brouwer, gap=gap_result(tag, r['matrix_sha256']),
    ))

o2 = json.load(open(os.path.join(ROOT, 'tables', 'overlay2.json'))) if os.path.exists(os.path.join(ROOT, 'tables', 'overlay2.json')) else []
o2d = {}
for q_, n_, k_, d_, s_ in o2: o2d.setdefault((q_, k_), []).append((n_, d_, s_))
def prior(q, n, k, d):
    """Best public claim that equals or beats [n,k,d]: same distance at the same or a shorter length."""
    best = None
    for n_, d_, s_ in o2d.get((q, k), []):
        if n_ <= n and d_ - (0) >= d - 0 and d_ >= d and (best is None or n_ < best[0]): best = (n_, d_, s_)
    if best is None:
        for n_, d_, s_ in o2d.get((q, k), []):
            if n_ >= n and d_ - (n_ - n) >= d and (best is None or n_ < best[0]): best = (n_, d_, s_)
    return best
redisc = []
for tag, r in sorted(recs.items(), key=lambda kv: (kv[1]['q'], kv[1]['k'], kv[1]['n'])):
    if r.get('improves') or not r.get('rank_ok') or r['table_lb'] is None or r['d_verified'] <= r['table_lb']: continue
    pr = prior(r['q'], r['n'], r['k'], r['d_verified'])
    if pr is None and (r['q'], r['n'], r['k']) == (5, 33, 10): pr = (33, 17, "Chen's database of quasi-twisted codes, credited to A. Canli")
    redisc.append((r, pr))
if not codes:
    print('no verified records'); sys.exit(1)

# ---------- what is known from other sources: tables/concurrent/summary.json, written by verify/concurrent.py ----------
CONC = json.load(open(os.path.join(ROOT, 'tables', 'concurrent', 'summary.json')))
for c in codes:
    e = CONC['entries'][c['id']]
    assert e['kind'] == 'code' and e['A_d'] == c['Ad'], c['id']
    c['others'] = e['others']
new_codes = [c for c in codes if not c['others']]        # no other code with these parameters is known
shared_codes = [c for c in codes if c['others']]         # another author's code reaches the same parameters
assert new_codes and shared_codes

def qname(q):
    return f'GF({q})'

N = len(codes)
fields = sorted({c['q'] for c in codes})
_W = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen',
      'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen']
def words(x):
    if x < 20: return _W[x]
    if x < 100:
        tens = ['twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'][x // 10 - 2]
        return tens + ('-' + _W[x % 10] if x % 10 else '')
    return str(x)
numword = words(N).capitalize()
_unused = {}.get(N, str(N))
NTOTAL = N + len(redisc)
field_txt = ', '.join(qname(q) for q in fields[:-1]) + (' and ' if len(fields) > 1 else '') + qname(fields[-1])

NW = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight'}

def fmt(x):
    return f'{x:,}'

def sub(q):
    return f'<sub>{q}</sub>'

def hint(c):
    fam = (c['q'] ** c['k'] - 1) // (c['q'] - 1)
    if fam > 10 ** 8:
        return f"Not run yet. {fam / 1e6:.0f} million codeword families to enumerate: allow about a minute on a laptop, several on a phone."
    return "Not run yet. Takes a few seconds on a laptop, a little longer on a phone."

def card_note(c, t_old, t_new):
    if t_new > t_old:
        return f"Repairs any {t_new} damaged symbols out of {c['n']}; the best code in the tables guarantees {t_old}."
    return f"Detects any {c['d'] - 1} damaged symbols out of {c['n']}; the best code in the tables guarantees {c['prev'] - 1}."

def card_status(c):
    """One line saying what is known from other sources about these parameters."""
    if not c['others']:
        return '<p class="card-status is-new">No other code with these numbers is known</p>'
    return '<p class="card-status">Another author has a code that reaches these numbers too</p>'

MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
def since_note(c):
    return f" The table's entry was last changed in {c['lastmod'][0]}." if c['lastmod'] else ''
def lastmod_txt(c):
    if not c['lastmod']: return 'n/a'
    y, mo, dd = c['lastmod']
    return f"{dd} {MONTHS[mo - 1]} {y}"

# ---------- record cards ----------
cards = []
for c in codes:
    t_old = (c['prev'] - 1) // 2
    t_new = (c['d'] - 1) // 2
    cards.append(f'''
    <article class="card{'' if not c['others'] else ' shared'}" id="card-{c['id']}">
      <p class="card-field">Alphabet of {c['q']} symbols, {qname(c['q'])}</p>
      <p class="params" aria-label="A code of length {c['n']}, dimension {c['k']}, minimum distance {c['d']}">[{c['n']}, {c['k']}, <b>{c['d']}</b>]{sub(c['q'])}</p>
      <dl class="facts">
        <div><dt>In the tables</dt><dd>{c['prev']}</dd></div>
        <div><dt>This code</dt><dd class="new">{c['d']}</dd></div>
        <div><dt>Proven ceiling</dt><dd>{c['ub']}</dd></div>
      </dl>
      {card_status(c)}
      <p class="card-note">{card_note(c, t_old, t_new)} {fmt(c['q'] ** c['k'])} codewords.{since_note(c)}</p>
      <div class="verify" data-code="{c['id']}">
        <button type="button" class="btn" id="btn-{c['id']}">Check every codeword on this device</button>
        <div class="bar" role="progressbar" aria-label="Verification progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span></span></div>
        <p class="verdict" id="out-{c['id']}" aria-live="polite">{hint(c)}</p>
      </div>
    </article>''')

feat = next((i for i, c in enumerate(codes) if c['id'] == 'q7_n89_k11_d59' and not c['others']),
            next((i for i, c in enumerate(codes) if not c['others'] and (c['d'] - 1) // 2 > (c['prev'] - 1) // 2),
                 next(i for i, c in enumerate(codes) if not c['others'])))
fc = codes[feat]
assert not fc['others']
ft_new, ft_old = (fc['d'] - 1) // 2, (fc['prev'] - 1) // 2
example = (f"Take the code marked [{fc['n']}, {fc['k']}, {fc['d']}]{sub(fc['q'])}. It sends {fc['n']} symbols, each with {fc['q']} possible values, "
           f"of which {fc['k']} carry information. That gives {fc['q']}<sup>{fc['k']}</sup> = {fmt(fc['q'] ** fc['k'])} permitted messages. Any two of them "
           f"differ in at least {fc['d']} places, so {ft_new} damaged symbols can always be repaired. The best code listed for that length and dimension "
           f"guarantees {fc['prev']}" + (f" and can repair {ft_old}." if ft_new > ft_old else ".")
           + (f" In the tables, a distance of {fc['d']} with {fc['k']} information symbols needs {fc['nextlen']} transmitted symbols." if fc['nextlen'] else ""))
# ---------- damage-and-repair demo on the featured code (prime fields only: symbols are shown as digits) ----------
# The demo decodes by comparing with every codeword, so it needs a small code over a prime field. None of the codes without a
# counterpart elsewhere is small enough, so it runs on one of the others and says so.
demo_section = ''
_small = [c for c in codes if c['q'] in (2, 3, 5, 7) and c['q'] ** c['k'] <= 60_000_000]
dc = next((c for c in _small if c['id'] == 'q5_n100_k11_d63'), _small[0] if _small else None)
if dc:
    dt_new, dt_old = (dc['d'] - 1) // 2, (dc['prev'] - 1) // 2
    letters = 0
    while 27 ** (letters + 1) <= dc['q'] ** dc['k']: letters += 1
    which = (f"the [{dc['n']}, {dc['k']}, {dc['d']}]{sub(dc['q'])} code from the list further down" if dc is not fc else "the code above")
    aside = (" This code is one of those whose numbers another author has reached as well; the demonstration needs a code small enough to "
             "search through in a few seconds, and the others are too large for that." if dc['others'] else "")
    demo_section = f'''  <section aria-labelledby="demo-h">
    <h2 id="demo-h">Try to break it</h2>
    <p>Type a word of up to {words(letters)} letters. The page turns it into {dc['k']} symbols, and {which} stretches those into {dc['n']}, each a digit from 0 to {dc['q'] - 1}. Then damage the result: tap any cells to change them, or let the page change {dt_new} at random. Repair compares what is left with all {fmt(dc['q'] ** dc['k'])} codewords and takes the closest.</p>
    <p>With {dt_new} damaged symbols or fewer, the closest codeword is always the one that was sent. That guarantee is what a minimum distance of {dc['d']} buys{f"; the best code in the tables promises {dt_old}" if dt_new > dt_old else ""}.{aside}</p>
    <div class="demo" id="demo" data-code="{dc['id']}" data-letters="{letters}">
      <div class="demo-row">
        <label for="demo-word">Word</label>
        <input id="demo-word" type="text" maxlength="{letters}" value="HELLO" autocomplete="off" autocapitalize="characters" spellcheck="false">
        <button type="button" class="btn small" id="demo-damage">Damage {dt_new} at random</button>
        <button type="button" class="btn small" id="demo-repair">Repair</button>
        <button type="button" class="btn small ghost" id="demo-reset">Start again</button>
      </div>
      <div class="strip" id="demo-grid" role="group" aria-label="The {dc['n']} transmitted symbols. Tap one to change it."></div>
      <div class="bar" role="progressbar" aria-label="Repair progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span></span></div>
      <p class="verdict" id="demo-status" aria-live="polite"></p>
    </div>
  </section>
'''

if redisc:
    rows = []
    for r, pr in redisc:
        who = (pr[2] if pr else 'another public release')
        if who.startswith('tracked by Crawford: '):
            who = who[len('tracked by Crawford: '):]
            who = {'Chen QT database': "Chen's database of quasi-twisted codes (credited there to A. Canli)",
                   'Loop Studio': 'Loop Studio, GitHub and Zenodo 10.5281/zenodo.24630884, 27 to 28 November 2026'}.get(who, who)
        elif who.startswith('Crawford tier'):
            who = 'J. R. Crawford, Zenodo 10.5281/zenodo.24865344, 8 December 2026'

        same = pr and pr[0] == r['n'] and pr[1] == r['d_verified']
        what = ('the same parameters' if same else (f"[{pr[0]}, {r['k']}, {pr[1]}], which is at least as good" if pr else 'equal or better parameters'))
        rows.append(f"<tr><th scope=\"row\">[{r['n']}, {r['k']}, {r['d_verified']}]{sub(r['q'])}</th><td>{r['table_lb']}</td><td>{what}</td><td>{html.escape(who)}</td></tr>")
    redisc_section = f'''  <section class="wide">
    <h2>Found here too, but not first</h2>
    <p class="section-note">These {words(len(redisc))} codes also beat codetables.de and passed the same verification, but an equal or better code had already been posted by someone else. They are independent rediscoveries and are not counted above.</p>
    <div class="tablewrap">
      <table>
        <thead><tr><th scope="col">Code found here</th><th scope="col">Table's best distance</th><th scope="col">Earlier public claim</th><th scope="col">Source of the earlier claim</th></tr></thead>
        <tbody>
{chr(10).join(rows)}
        </tbody>
      </table>
    </div>
  </section>'''
else:
    redisc_section = ''

def small_card(i):
    return cards[i].replace('Check every codeword on this device', 'Check every codeword')
NWC = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven', 12: 'twelve'}
rest_new = [small_card(i) for i, c in enumerate(codes) if i != feat and not c['others']]
rest_shared = [small_card(i) for i, c in enumerate(codes) if c['others']]

def day(iso):
    """'2026-11-28T19:00:00Z' -> '28 Nov 2026'"""
    y, mo, dd = int(iso[0:4]), int(iso[5:7]), int(iso[8:10])
    return f"{dd} {MONTHS[mo - 1]} {y}"
MONTHS_LONG = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
def day_long(iso, year=True):
    """'2026-11-28T19:00:00Z' -> '28 November 2026', for running text"""
    return f"{int(iso[8:10])} {MONTHS_LONG[int(iso[5:7]) - 1]}" + (f" {int(iso[0:4])}" if year else '')
def day_time(iso):
    """'2026-12-14T13:42:36Z' -> '14 Dec 2026, 13:42'"""
    return f"{day(iso)}, {iso[11:16]}"

SRC = CONC['sources']
SRC_NAME = {'eulari': 'eulari', 'rajendiran': 'S. Rajendiran'}
assert set(o['source'] for c in shared_codes for o in c['others']) <= set(SRC_NAME)
OURS_PUBLIC = CONC['this_repository_public_utc']
assert all(SRC[k]['public_utc'] > OURS_PUBLIC for k in SRC)          # both sources became public after the codes of this page
_sent = sorted(o.get('emailed_utc_as_stated') for c in shared_codes for o in c['others'] if o.get('emailed_utc_as_stated'))
assert _sent and _sent[-1] < '2026-12-13T18:00'                       # every stated date is before this session started
n_other_codes = len({(o['source'], tuple(o['code'])) for c in shared_codes for o in c['others']})
n_eulari_codes = len({tuple(o['code']) for c in shared_codes for o in c['others'] if o['source'] == 'eulari'})

# the shorter codes obtained by deleting coordinates (timeline, 23:13 and 23:22): are they reached by the other sources as well?
_der = {t: e for t, e in CONC['entries'].items() if e['kind'] == 'derived'}
assert _der and all(e['others'] for e in _der.values())
derived_note = (f"The timeline below mentions {words(len(_der))} shorter codes over GF(7), of lengths "
                + ', '.join(str(int(re.search(r'_n(\d+)_', t).group(1))) for t in sorted(_der, key=lambda t: int(re.search(r'_n(\d+)_', t).group(1)))[:-1])
                + f" and {max(int(re.search(r'_n(\d+)_', t).group(1)) for t in _der)}, that are obtained by deleting symbols and also beat the tables. "
                "The other repository has codes that give all of them, so they are not claimed as new either.")

_pd = {day(SRC[k]['public_utc']) for k in SRC}
assert len(_pd) == 1                       # both sources became public on the same day, so the table shows the time only
public_day = _pd.pop()
orows = []
for c in shared_codes:
    for j, o in enumerate(c['others']):
        q_, n_, k_, d_ = o['code']
        assert q_ == c['q'] and o['gives_d'] == c['d']
        theirs = f"[{n_}, {k_}, {d_}]{sub(q_)}"
        if (n_, k_, d_) == (c['n'], c['k'], c['d']):
            assert o['same_weight_distribution_as_ours'] is False
            rel = 'same numbers, a different code'
        else:
            assert k_ == c['k'] and n_ - c['n'] == d_ - c['d'] == 1
            rel = f"one symbol longer and one better; deleting a symbol gives [{c['n']}, {c['k']}, {c['d']}]"
        sent = day(o.get('emailed_utc_as_stated')) if o.get('emailed_utc_as_stated') else 'not stated'
        first = (f'<th scope="row" rowspan="{len(c["others"])}">[{c["n"]}, {c["k"]}, {c["d"]}]{sub(c["q"])}</th>' if j == 0 else '')
        orows.append(f"<tr>{first}<td>{theirs}</td><td class=\"txt\">{rel}</td><td class=\"who\">{SRC_NAME[o['source']]}</td>"
                     f"<td>{sent}</td><td>{SRC[o['source']]['public_utc'][11:16]}</td></tr>")

rest_section = f'''  <section class="wide">
    <h2>The other {words(len(rest_new))} new code{"s" if len(rest_new) != 1 else ""}</h2>
    <p class="section-note">For these, as for the code at the top, no other code with the same numbers is known. Each card has its own check; allow about a minute for each on a laptop.</p>
    <div class="cards compact">
{chr(10).join(rest_new)}
    </div>
  </section>

  <section class="wide" id="others">
    <h2>{words(len(shared_codes)).capitalize()} codes that others found too</h2>
    <p>The {words(len(codes))} codes on this page were made public on {day_long(OURS_PUBLIC)} at {OURS_PUBLIC[11:16]} UTC. Later the same day, two other sources appeared.</p>
    <p>At {SRC['eulari']['public_utc'][11:16]} UTC a repository by a GitHub user who publishes as <a href="{SRC['eulari']['url']}">eulari</a> became public. It holds 111 codes that beat the tables. Its author writes that they were found and checked with AI coding agents, independently of anyone else, and e-mailed to the maintainer of the tables between 27 November and 13 December 2026. {words(n_eulari_codes).capitalize()} of them reach {words(len(shared_codes))} of the {words(len(codes))} sets of numbers on this page, and for those {words(n_eulari_codes)} the stated dates run from {day_long(_sent[0], year=False)} to {day_long(_sent[-1])}: all before this session started. At {SRC['rajendiran']['public_utc'][11:16]} UTC S. Rajendiran had published <a href="https://doi.org/{SRC['rajendiran']['doi']}">an archive on Zenodo</a> that contains one more code with the numbers [113, 7, 89] over GF(9).</p>
    <p>Claude found both sources in a routine search before the results were archived. It rebuilt every one of these codes from the published files and counted their codewords with the checker used for this page. The other authors' codes are real, and their distances are as stated. They are also different codes from the ones here: wherever the three numbers agree, the count of codewords of each weight does not.</p>
    <p>So for these {words(len(shared_codes))} sets of numbers, the codes on this page were the first to be made public, and the codes of the other repository were, by its author's account, found and reported earlier. Those e-mail dates are the author's statement and cannot be checked from outside. No priority is claimed here for the {words(len(shared_codes))}. Which code is entered in the tables is for their maintainer to decide.</p>
    <p>{derived_note}</p>
    <div class="tablewrap">
      <table class="others">
        <thead><tr><th scope="col">Code found here</th><th scope="col">Other author's code</th><th scope="col">How it compares</th><th scope="col">Author</th><th scope="col">Sent to the tables' maintainer, as its author states</th><th scope="col">Public on {public_day} from (UTC)</th></tr></thead>
        <tbody>
{chr(10).join(orows)}
        </tbody>
      </table>
    </div>
    <p class="section-note">The codes on this page were found on 13 December 2026 between 19:02 and 23:49 UTC and have been public since {day_long(OURS_PUBLIC)}, {OURS_PUBLIC[11:16]} UTC.</p>
    <div class="cards compact">
{chr(10).join(rest_shared)}
    </div>
  </section>
'''

# ---------- evidence table ----------
trs = []
for c in new_codes + shared_codes:
    nl = c['nextlen']
    if c is new_codes[0]:
        trs.append('<tr class="group"><th colspan="8" scope="colgroup">No other code with these numbers is known</th></tr>')
    if c is shared_codes[0]:
        trs.append('<tr class="group"><th colspan="8" scope="colgroup">Another author\'s code reaches these numbers too</th></tr>')
    trs.append(f'''<tr>
      <th scope="row">[{c['n']}, {c['k']}]{sub(c['q'])}</th>
      <td>{c['prev']}</td><td class="new">{c['d']}</td><td>{c['ub']}</td>
      <td>{fmt(c['Ad'])}</td>
      <td>{fmt((c['q'] ** c['k'] - 1) // (c['q'] - 1))}</td>
      <td>{nl if nl else 'n/a'}</td>
      <td>{lastmod_txt(c)}</td></tr>''')

def gap_line(c):
    if not c['gap']: return ''
    assert c['gap'][0] == c['d'], (c['id'], c['gap'])
    return f"GAP with GUAVA returns minimum distance {c['gap'][0]} for this matrix. "
ngap = sum(1 for c in codes if c['gap'] and c['gap'][0] == c['d'])
if ngap == len(codes):
    gap_step = (" As a further check the matrices were given to GAP, an established open-source computer algebra system that shares nothing with the programs above. "
                "Its coding theory package GUAVA computed the minimum distance of each code with a different algorithm and returned the same values.")
    gap_caveat = " A fourth, GAP with the GUAVA package, computed the same values with a different algorithm."
elif ngap:
    gap_step = (f" As a further check the matrices are being given to GAP, an established open-source computer algebra system that shares nothing with the programs above. "
                f"Its coding theory package GUAVA has so far returned the same minimum distance for {words(ngap)} of the {words(len(codes))} codes; the rest were still running when this page was built.")
    gap_caveat = f" A fourth, GAP with the GUAVA package, has so far confirmed {words(ngap)} of the {words(len(codes))} with a different algorithm."
else:
    gap_step = gap_caveat = ''
print('GAP confirmed', ngap, 'of', len(codes))
_mwp = os.path.join(RES, 'macwilliams.json')
if os.path.exists(_mwp):
    _mw = json.load(open(_mwp))
    assert all(_mw.get(c['id'], {}).get('ok') for c in codes), 'MacWilliams check missing or failed'
    gap_step += (" Finally, the complete list of codeword weights of each code was put through the MacWilliams identities, a classical formula that turns it "
                 "into the corresponding list for the dual code. A miscounted list would almost surely produce fractions or negative counts; every list passed.")

# ---------- per-code detail ----------
details = []
for c in codes:
    if c['kind'] == 'x' and c['d1'] == 1:
        desc = (f"Take a quasi-twisted code of length {c['m'] * c['L']} and dimension {c['k'] - 1}, built from {c['L']} blocks of "
                f"{c['m']} coordinates. Each block is a shifted copy of one sequence of period {c['m']} whose check polynomial is an "
                f"irreducible factor of degree {c['d2']} of x<sup>{c['m']}</sup> − 1 over {qname(c['q'])}. Add the all-ones word as "
                f"{an_th(c['k'])} generator, then append {c['na']} extra coordinate{'s' if c['na'] != 1 else ''} that "
                f"{'are' if c['na'] != 1 else 'is'} 1 on the all-ones word and 0 on the other generators. The search chose the "
                f"{c['L']} shifts out of {fmt(c['Q'])} possibilities per block.")
    elif c['r'] == 3:
        same = c['d1'] == c['d2']
        fac = (f"two irreducible factors of degree {c['d1']}" if same else f"irreducible factors of degrees {c['d1']} and {c['d2']}")
        desc = (f"Take a quasi-cyclic code of length {c['m'] * c['L']} and dimension {c['k'] - 1}, built from {c['L']} blocks of "
                f"{c['m']} coordinates, whose check polynomial is the product of {fac} of x<sup>{c['m']}</sup> − 1 over {qname(c['q'])}. "
                f"Add the all-ones word as {an_th(c['k'])} generator, then append {c['na']} extra coordinate{'s' if c['na'] != 1 else ''} that "
                f"{'are' if c['na'] != 1 else 'is'} 1 on the all-ones word and 0 on the other generators. The search chose the "
                f"{c['L']} block shifts out of {fmt(c['Q'])} possibilities per block.")
    else:
        desc = c['note'] or 'Construction details are in the generator matrix below.'
    if c['kind'] == 'punct':
        b = c['base']
        desc = (f"Delete the last coordinate of the [{b['n']}, {c['k']}, {b['d']}] code on this page. A codeword loses at most one nonzero "
                f"symbol, so none is lighter than {c['d']}, while the table's value for length {c['n']} is {c['prev']}. The shorter code "
                f"was enumerated separately like all the others.")
    if c['kind'] == 'ext':
        t = c['ext_t']; b = c['base']; d0 = b['d']
        if c['r'] == 3:
            same = c['d1'] == c['d2']
            fac = (f"two irreducible factors of degree {c['d1']}" if same else f"irreducible factors of degrees {c['d1']} and {c['d2']}")
            fam = (f"{c['L']} blocks of {c['m']} coordinates from a quasi-cyclic code whose check polynomial is the product of {fac} "
                   f"of x<sup>{c['m']}</sup> − 1, plus the all-ones word and {c['na']} extra coordinate{'s' if c['na'] != 1 else ''}")
        elif c['d1'] == 1 and c['na'] > 0:
            fam = (f"{c['L']} blocks of {c['m']} coordinates from a quasi-twisted code with an irreducible check polynomial of degree {c['d2']}, "
                   f"plus the all-ones word and {c['na']} extra coordinate{'s' if c['na'] != 1 else ''}")
        else:
            fam = f"{c['L']} blocks of {c['m']} coordinates from a quasi-twisted code"
        if t == 1:
            how = (f"Append one more coordinate, a fixed linear combination of the {c['k']} message symbols, chosen by a computer search so that "
                   f"every codeword of weight {d0} is nonzero in it.")
        elif t == 2:
            how = (f"Append 2 more coordinates, each a fixed linear combination of the {c['k']} message symbols, chosen by computer search so that "
                   f"every codeword of weight {d0} is nonzero in both and every codeword of weight {d0 + 1} in at least one.")
        elif t == 3:
            how = (f"Append 3 more coordinates, each a fixed linear combination of the {c['k']} message symbols, chosen by computer search so that "
                   f"every codeword of weight {d0} is nonzero in all three, every codeword of weight {d0 + 1} in at least two, and every codeword "
                   f"of weight {d0 + 2} in at least one.")
        else:
            how = (f"Append {t} more coordinates, each a fixed linear combination of the {c['k']} message symbols, chosen by computer search so that "
                   f"a codeword of weight {d0} + j is zero in at most j of them, for every j below {t}.")
        if c['q'] not in BOUNDS: BOUNDS[c['q']] = load_bounds(c['q'])
        tb0 = BOUNDS[c['q']][(b['n'], c['k'])][0]        # the table's own value at the base length
        if tb0 >= d0:
            only = "That code only equals the table's value for its length, but it has unusually few codewords of minimum weight."
        else:                                             # the base beats the table but ties a claim made elsewhere
            pr0 = prior(c['q'], b['n'], c['k'], d0)
            assert pr0 is not None and pr0[0] == b['n'] and pr0[1] == d0, (c['id'], pr0)
            src0 = 'Chen\'s database of quasi-twisted codes' if 'Chen' in pr0[2] else 'a 2026 public release'
            only = (f"That code is one better than the table's value for its length ({tb0}), but a code with the same parameters is already listed in "
                    f"{src0}, so it is not counted as new. It has unusually few codewords of minimum weight.")
        desc = (f"Start from a [{b['n']}, {c['k']}, {d0}] code of the kind used for the other codes on this page: {fam}. {only} "
                f"{how} No codeword of the longer code is then lighter than "
                f"{c['d']}, one more than the table's value for length {c['n']}.")
    details.append(f'''
    <section class="code" id="code-{c['id']}">
      <h3>[{c['n']}, {c['k']}, {c['d']}]{sub(c['q'])}</h3>
      <p>{desc}</p>
      <figure class="portrait">
        <canvas id="cv-{c['id']}" data-code="{c['id']}" role="img" aria-label="Generator matrix drawn as a grid: {c['k']} rows by {c['n']} columns, one cell per symbol"></canvas>
        <figcaption>The generator matrix: {c['k']} rows of {c['n']} symbols. Empty cells are zero, and the {NW[c['q'] - 1]} shades are the nonzero symbols. Every codeword is a combination of these rows.</figcaption>
      </figure>
      <figure class="chart">
        <div class="chart-box" id="ch-{c['id']}" data-code="{c['id']}"></div>
        <figcaption>How many of the {fmt(c['q'] ** c['k'] - 1)} nonzero codewords have each weight (number of nonzero symbols), on a logarithmic scale. Nothing lies at or below {c['prev']}, the value in the tables.</figcaption>
      </figure>
      <details>
        <summary>Generator matrix as Magma input</summary>
        <div class="copyrow"><button type="button" class="btn small" data-copy="mg-{c['id']}">Copy</button><span class="copied" aria-live="polite"></span></div>
        <pre id="mg-{c['id']}" tabindex="0">{html.escape(c['magma'])}</pre>
      </details>
      <p class="sha">{gap_line(c)}SHA-256 of the matrix file: <code>{c['sha']}</code></p>
    </section>''')

# ---------- one script with every matrix, for sending to the maintainer of the tables ----------
allm = ['// %d linear codes that improve lower bounds at codetables.de (as read on 13 December 2026).' % len(codes),
        '// Each MinimumDistance call should print the third number of the comment above it.']
for i, c in enumerate(codes, 1):
    body = c['magma'].split('\n')
    assert body[1].startswith(('F<w> := GF(', 'F := GF(')) and body[2].startswith('C := LinearCode<F,') and body[-2 if body[-1] == '' else -1].startswith('C; MinimumDistance(C);')
    txt = '\n'.join(body[1:]).rstrip('\n')
    txt = txt.replace('F<w> := GF(', f'F{i}<w> := GF(', 1).replace('F := GF(', f'F{i} := GF(', 1).replace('C := LinearCode<F,', f'C{i} := LinearCode<F{i},', 1)
    txt = txt.replace('C; MinimumDistance(C);', f'MinimumDistance(C{i});')
    allm.append(f"// [{c['n']},{c['k']},{c['d']}] over GF({c['q']}); codetables.de lists {c['prev']}")
    allm.append(txt)
all_magma = '\n'.join(allm) + '\n'
open(os.path.join(RES, 'all_codes.magma'), 'w').write(all_magma)
details.append(f'''
    <section class="code" id="code-all">
      <h3>All {words(len(codes))} together</h3>
      <p>One script with every matrix above, in the form the maintainer of the tables asks for.</p>
      <details>
        <summary>All matrices as one Magma script</summary>
        <div class="copyrow"><button type="button" class="btn small" data-copy="mg-all">Copy</button><span class="copied" aria-live="polite"></span></div>
        <pre id="mg-all" tabindex="0">{html.escape(all_magma)}</pre>
      </details>
    </section>''')

data = [dict(id=c['id'], q=c['q'], n=c['n'], k=c['k'], d=c['d'], prev=c['prev'], ub=c['ub'], rows=c['rows'],
             wd=c['wd'], m=c['m'], L=c['L'], na=(c['n'] - c['m'] * c['L'] if c['m'] else 0)) for c in codes]

yrs = sorted(c['lastmod'][0] for c in new_codes if c['lastmod'])
if yrs and len(yrs) == len(new_codes):
    age_sentence = (f" According to the tables, the entries those {words(len(new_codes))} improve were last changed between {yrs[0]} and {yrs[-1]}." if yrs[0] != yrs[-1]
                    else f" According to the tables, the entries those {words(len(new_codes))} improve were last changed in {yrs[0]}.")
else:
    age_sentence = ''
print('lastmod:', [(c['id'], c['lastmod'], c['brouwer'], c['prev']) for c in codes])
for c in codes:
    assert c['brouwer'] is None or c['brouwer'] < c['d'], ('Brouwer 2007 table already has this distance', c['id'], c['brouwer'])
for c in codes:
    assert c['mint'] is None or c['mint']['lb'] < c['d'], ('MinT already lists this distance', c['id'], c['mint'])
mint_note = (" MinT, the Salzburg database of code and net parameters (last updated in September 2024), also lists lower values for all "
             + words(len(codes)) + ".") if codes and all(c['mint'] is not None for c in codes) else ''
_tight = [c for c in codes if c['mint'] and c['mint']['ub'] < c['table_ub']]
ub_note = (" Each upper limit is the tighter of the one on codetables.de and the one in the MinT database; MinT's is tighter for "
           + words(len(_tight)) + " of these.") if _tight else ''
brouwer_note = (" The older tables of A. E. Brouwer, which codetables.de quotes on each entry page as they stood in February 2007, list lower values for all "
                + words(len(codes)) + " as well.") if all(c['brouwer'] is not None for c in codes) else ''
stats = dict(ties=extra.get('ties', 177), lit=extra.get('lit', ''), end=extra.get('end', ''))

# ---------- the programs themselves, stored as text files beside the page and shown on demand ----------
CODEFILES = [
    ('src/qt.cpp', 'Search engine core, in C++. Builds the weight tables for quasi-twisted codes and computes exact minimum distances of candidates.'),
    ('src/br.py', 'The fast scorer. One Fourier transform scores every possible next block; a tabu search improves a code block by block.'),
    ('src/br3.py', 'The same scorer for three-factor codes: the all-ones word plus two further factors.'),
    ('src/sweepx.py', 'Sweep over two-factor codes with Construction X.'),
    ('src/sweep3.py', 'Sweep over three-factor codes.'),
    ('src/sweep4.py', 'Sweep over a two-level variant of Construction X. It produced ties with the table and no record.'),
    ('src/deep.py', 'Longer searches started from near misses.'),
    ('src/ext.c', 'Extension search, in C: finds extra coordinates that are nonzero on every light codeword.'),
    ('src/ext3.c', 'A second extension search, in C: looks at every possible extra coordinate and searches for three that fit together. It found the length-99 code.'),
    ('src/extcand.py', 'Picks the codes worth trying to extend.'),
    ('src/extrun.py', 'Runs the extension search and verifies what it finds.'),
    ('src/lit.py', 'The baseline: table values combined with claims gathered from the literature.'),
    ('src/mkoverlay2.py', 'Builds that list of claims from the downloaded archives.'),
    ('verify/mindist.c', 'The independent checker, in C: enumerates every codeword of a generator matrix.'),
    ('verify/mkmatrix.py', 'Rebuilds an explicit generator matrix from a search result.'),
    ('verify/register.py', 'Verifies a search result and records it.'),
    ('verify/register_mat.py', 'The same for a code given as a matrix.'),
    ('verify/harvest.py', 'Collects record candidates from the search logs and sends them to verification.'),
    ('verify/mat2gap.py', 'Writes a generator matrix as a GAP script.'),
    ('verify/macwilliams.py', 'The MacWilliams consistency check of the weight lists.'),
    ('report/build.py', 'Builds this page from the verified results.'),
]
CODEDIR = os.path.join(ROOT, 'report', 'code'); os.makedirs(CODEDIR, exist_ok=True)
code_items = []; code_manifest = []
for rel, descr in CODEFILES:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p): continue
    flat = rel.replace('/', '_') + '.txt'
    txt = open(p, encoding='utf-8', errors='replace').read()
    open(os.path.join(CODEDIR, flat), 'w', encoding='utf-8').write(txt)
    code_manifest.append({'as': 'code/' + flat, 'path': os.path.join(CODEDIR, flat)})
    nlines = txt.count('\n') + 1
    cid = 'cf-' + re.sub(r'[^a-z0-9]+', '-', rel.lower())
    code_items.append(f"""      <details class="codefile" data-src="code/{flat}">
        <summary><span class="cf-name">{html.escape(rel)}</span> <span class="cf-desc">{html.escape(descr)} {nlines:,} lines.</span></summary>
        <div class="copyrow"><button type="button" class="btn small" data-copy="{cid}">Copy</button><span class="copied" aria-live="polite"></span></div>
        <pre id="{cid}" tabindex="0">Loading…</pre>
      </details>""")
json.dump(code_manifest, open(os.path.join(ROOT, 'report', 'code_manifest.json'), 'w'), indent=1)
code_section = f"""  <section>
    <h2>The programs</h2>
    <p>Everything was written during the session: about {round(sum(open(m['path'], encoding='utf-8').read().count(chr(10)) for m in code_manifest), -2):,} lines of C, C++ and Python. The listings are stored beside this page so that they outlive the sandbox they ran in. They are working research code, written against the clock.</p>
    <div class="codelist">
{chr(10).join(code_items)}
    </div>
  </section>
""" if code_items else ''

tpl = open(os.path.join(ROOT, 'report', 'template.html')).read()
page = (tpl
        .replace('%%NUMWORD%%', numword)
        .replace('%%NUMWORD_LC%%', numword.lower())
        .replace('%%N%%', str(N))
        .replace('%%PLURAL_S%%', '' if N == 1 else 's')
        .replace('%%FIELDS%%', field_txt)
        .replace('%%CARD_FEATURED%%', cards[feat])
        .replace('%%REST_SECTION%%', rest_section)
        .replace('%%DEMO_SECTION%%', demo_section)
        .replace('%%REDISC_SECTION%%', redisc_section)
        .replace('%%EXAMPLE%%', example)
        .replace('%%EX_D%%', str(fc['d']))
        .replace('%%NTOTAL_LC%%', words(NTOTAL))
        .replace('%%AGE_SENTENCE%%', age_sentence)
        .replace('%%GAP_STEP%%', gap_step)
        .replace('%%GAP_CAVEAT%%', gap_caveat)
        .replace('%%EX_SINCE%%', (f" The table's entry for these parameters was last changed in {fc['lastmod'][0]}." if fc['lastmod'] else ''))
        .replace('%%NREDISC_LC%%', words(len(redisc)))
        .replace('%%ROWS%%', '\n'.join(trs))
        .replace('%%DETAILS%%', '\n'.join(details))
        .replace('%%TIES%%', str(stats['ties']))
        .replace('%%LIT%%', stats['lit'] + brouwer_note + mint_note)
        .replace('%%UB_NOTE%%', ub_note)
        .replace('%%CODE_SECTION%%', code_section)
        .replace('%%EXTRA_FINDINGS%%', extra.get('findings_html', ''))
        .replace('%%TIMELINE_EXTRA%%', extra.get('timeline_html', ''))
        .replace('%%TIMELINE_DAY2%%', extra.get('timeline2_html', ''))
        .replace('%%NNEW%%', words(len(new_codes)))
        .replace('%%NNEW_CAP%%', words(len(new_codes)).capitalize())
        .replace('%%NSHARED%%', words(len(shared_codes)))
        .replace('%%NSHARED_CAP%%', words(len(shared_codes)).capitalize())
        .replace('%%DATA%%', json.dumps(data, separators=(',', ':'))))
left = re.findall(r'%%[A-Z_]+%%', page)
assert not left, left
open(OUT, 'w').write(page)
print('wrote', OUT, len(page), 'bytes;', N, 'codes')
