#!/usr/bin/env python3
"""Poll the search logs and print only the lines worth acting on (one event per line)."""
import glob, os, re, sys, time
root = '/home/user/discovery'
pos = {}
def files():
    return glob.glob(root + '/logs/*.out') + glob.glob(root + '/logs/*.err') + glob.glob(root + '/logs/extrun*.log') + [root + '/verify/gap/log.txt', root + '/logs/runner.log']
for f in files():
    try: pos[f] = os.path.getsize(f)
    except OSError: pass
def want(f, l):
    b = os.path.basename(f)
    if b.endswith('.out'):
        if l.startswith('RECORD'): return True
        m = re.match(r'TIE q=(\d+) n=(\d+) k=(\d+) .*cnt=(\d+) ', l)
        return bool(m and int(m.group(3)) >= 9 and int(m.group(4)) <= 2)
    if b.startswith('extrun'): return ('RECORD' in l or 'registered' in l.lower() or 'extrun done' in l or re.search(r'chain [1-9]', l) is not None or 'Traceback' in l)
    if b == 'log.txt': return ' done ' in l
    if b == 'runner.log': return 'lane' in l or 'queue empty' in l
    if b.endswith('.err'): return any(x in l for x in ('Traceback', 'Killed', 'MemoryError', 'Error')) or (('sweep done' in l or 'deep done' in l) and re.match(r'(q9m19|q7m22|q7m11|q9m34|q9r3k10b|q7r3k11|q5r3k13|deepM19)\.err', b) is not None)
    return False
while True:
    for f in files():
        try: sz = os.path.getsize(f)
        except OSError: continue
        p = pos.get(f, 0)
        if sz > p:
            with open(f, errors='replace') as fh:
                fh.seek(p); chunk = fh.read()
            if not chunk.endswith('\n'):
                cut = chunk.rfind('\n') + 1; chunk = chunk[:cut]
            pos[f] = p + len(chunk.encode('utf-8', errors='replace'))
            for l in chunk.split('\n'):
                if l and want(f, l): print(f'[{os.path.basename(f)}] {l[:260]}', flush=True)
        elif sz < p: pos[f] = sz
    time.sleep(10)
