"""Literature overlay: lower bounds published but not yet in the codetables.de snapshot."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))

def overlay(q, bounds, own=True):
    """Return dict (n,k)->lb improved by literature (and optionally our own verified records), closed under
    lengthening, puncturing, subcodes and shortening. bounds: (n,k)->(lb,ub) from the table."""
    d = json.load(open(os.path.join(HERE, '..', 'tables', 'overlay.json')))
    ent = [(n, k, dd) for n, k, dd, _ in d.get(str(q), [])]
    o2 = os.path.join(HERE, '..', 'tables', 'overlay2.json')            # public 2026 releases (GitHub / Zenodo / arXiv), fetched 2026-12-13
    if os.path.exists(o2):
        ent += [(n, k, dd) for qq, n, k, dd, _ in json.load(open(o2)) if qq == q and (n, k) in bounds and dd <= bounds[(n, k)][1]]
    cf = os.path.join(HERE, '..', 'tables', 'chen_entries.json')      # Chen's database of quasi-twisted codes (fetched 2026-12-13)
    if os.path.exists(cf):
        # entries above the proven upper bound are typos in the database and are ignored
        ent += [tuple(e) for e in json.load(open(cf)).get(str(q), []) if tuple(e[:2]) in bounds and e[2] <= bounds[tuple(e[:2])][1]]
    if own:
        fn = os.path.join(HERE, '..', 'results', 'records.json')
        if os.path.exists(fn):
            for r in json.load(open(fn)).values():
                if r['q'] == q and r.get('rank_ok') and r['d_verified'] > 0:
                    ent.append((r['n'], r['k'], r['d_verified']))
    lb = {nk: v[0] for nk, v in bounds.items()}
    todo = []
    for n, k, dd in ent:
        if (n, k) in lb and dd > lb[(n, k)]:
            lb[(n, k)] = dd; todo.append((n, k))
    while todo:
        n, k = todo.pop(); dd = lb[(n, k)]
        for nn, kk, d2 in ((n + 1, k, dd), (n - 1, k, dd - 1), (n, k - 1, dd), (n - 1, k - 1, dd)):
            if (nn, kk) in lb and d2 > lb[(nn, kk)]:
                lb[(nn, kk)] = d2; todo.append((nn, kk))
    return lb

def lit_only(q, bounds):
    return overlay(q, bounds, own=False)
