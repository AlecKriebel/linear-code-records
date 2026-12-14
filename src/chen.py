"""Parse the downloaded listings of Chen's online database of quasi-twisted codes into tables/chen_entries.json."""
import glob, re, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def build():
    ent = {}
    for fn in glob.glob(os.path.join(HERE, '..', 'tables', 'chen', 'chen_q*_k*.html')):
        txt = re.sub(r'<[^>]*>', ' ', open(fn, errors='replace').read())
        for q, n, k, d in re.findall(r'(\d+)-ary\s+\[\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\]', txt):
            ent.setdefault(q, set()).add((int(n), int(k), int(d)))
    out = {q: sorted(v) for q, v in ent.items()}
    json.dump(out, open(os.path.join(HERE, '..', 'tables', 'chen_entries.json'), 'w'))
    return out
if __name__ == '__main__':
    o = build(); print({q: len(v) for q, v in sorted(o.items())})
