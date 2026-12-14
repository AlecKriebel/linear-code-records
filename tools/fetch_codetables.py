#!/usr/bin/env python3
"""Fetch the published bounds that the search and the page builder compare against.

The tables of best known linear codes are the work of Markus Grassl (http://www.codetables.de).  They are not
redistributed in this repository; this script downloads them for local use: one request per field for the
bounds and, with --entries, one request per code in results/records.json for that cell's detail page.

usage:
  fetch_codetables.py                  bounds for GF(5), GF(7), GF(8), GF(9)  -> tables/bounds_q{q}.txt
  fetch_codetables.py 2 3 4            bounds for other fields
  fetch_codetables.py --entries        detail pages of the record cells       -> results/<tag>.table_entry.html
  fetch_codetables.py --parse F.html   parse a saved table page, print "n k lower upper" lines (no network)

Lines of tables/bounds_q{q}.txt:  n k lower upper
"""
import sys, os, re, json, time, urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
NMAX = {2: 256, 3: 243, 4: 256, 5: 130, 7: 100, 8: 130, 9: 130}      # largest length the site tabulates
BASE = 'http://codetables.de/BKLC/'

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'linear-code-records/1.0'})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read().decode('utf-8', errors='replace')

def parse(html):
    """{(n, k): (lower, upper)} from a Tables.php page."""
    tab = {}
    for row in re.findall(r'<TR>(.*?)</TR>', html, flags=re.S):
        cells = [re.sub(r'<[^>]*>', '', c).strip() for c in re.findall(r'<TD[^>]*>(.*?)</TD>', row, flags=re.S)]
        if not cells or not cells[0].isdigit(): continue
        n = int(cells[0])
        for k, c in enumerate(cells[1:], start=1):
            m = re.match(r'^(\d+)(?:-(\d+))?$', c)
            if not m: continue
            lb = int(m.group(1)); ub = int(m.group(2)) if m.group(2) else lb
            tab[(n, k)] = (lb, ub)
    return tab

def lines(tab):
    return ''.join(f'{n} {k} {lb} {ub}\n' for (n, k), (lb, ub) in sorted(tab.items()))

if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['--parse']:
        sys.stdout.write(lines(parse(open(args[1], encoding='utf-8', errors='replace').read())))
    elif args[:1] == ['--entries']:
        recs = json.load(open(os.path.join(ROOT, 'results', 'records.json')))
        for tag, r in sorted(recs.items()):
            html = get(f"{BASE}BKLC.php?q={r['q']}&n={r['n']}&k={r['k']}")
            open(os.path.join(ROOT, 'results', tag + '.table_entry.html'), 'w').write(html)
            txt = re.sub(r'<[^>]*>', ' ', html)
            lb = re.search(r'lower bound:\s*(\d+)', txt); mod = re.search(r'last modified:\s*([0-9-]+)', txt)
            print(tag, 'lower bound now', lb.group(1) if lb else '?', '| last modified', mod.group(1) if mod else '?')
            time.sleep(1)
    else:
        for q in ([int(a) for a in args] or [5, 7, 8, 9]):
            n1 = NMAX[q]
            tab = parse(get(f'{BASE}Tables.php?q={q}&n0=1&n1={n1}&k0=1&k1={n1}'))
            if len(tab) < 100: sys.exit(f'GF({q}): the page did not parse ({len(tab)} cells); the site layout may have changed')
            open(os.path.join(ROOT, 'tables', f'bounds_q{q}.txt'), 'w').write(lines(tab))
            print(f'GF({q}): {len(tab)} cells -> tables/bounds_q{q}.txt')
            time.sleep(1)
