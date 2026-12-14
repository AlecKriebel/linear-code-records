#!/usr/bin/env python3
"""Three-component codes: check polynomial (x - 1) h1 h2 over GF(q), i.e. a quasi-cyclic code with check polynomial
h1 h2 plus the all-ones word, extended by `na` coordinates that repeat the all-ones coefficient (Construction X with a
repetition code).  Layer P holds the codewords with nonzero all-ones coefficient (classes modulo the cyclic shift),
layer U the quasi-cyclic code itself (classes modulo shift and scalars)."""
import sys, os, subprocess, struct, time, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from br import BR

TMP = os.environ.get('SCRATCH_DIR', '/tmp')        # working directory for table files

class Server:
    def __init__(self, q, binary='qt'):
        self.q = q
        self.p = subprocess.Popen([os.path.join(HERE, binary), str(q), 'serve'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        self.fn = os.path.join(TMP, f'srv3_{q}_{os.getpid()}.bin')
    def _read(self):
        with open(self.fn, 'rb') as f:
            hdr = struct.unpack('16q', f.read(128)); N1, N2p, N2, D1 = hdr[6], hdr[7], hdr[8], hdr[9]
            Wtop = np.frombuffer(f.read(N1 * N2p), dtype=np.uint8).reshape(N1, N2p).astype(np.int16)
            W1 = np.frombuffer(f.read(N1), dtype=np.uint8).astype(np.int16); W2 = np.frombuffer(f.read(N2), dtype=np.uint8).astype(np.int16)
        os.remove(self.fn)
        return dict(N1=N1, N2p=N2p, N2=N2, Delta1=D1, Wtop=Wtop, W1=W1, W2=W2, r=2)
    def tablesU(self, m, d1, t1, d2, t2, Qmax):
        self.p.stdin.write(f'{m} 1 2 {d1} {t1} {d2} {t2} {Qmax} {self.fn}\n'); self.p.stdin.flush()
        ans = self.p.stdout.readline().split()
        return self._read() if ans and ans[0] == 'OK' else None
    def tablesP(self, m, d1, t1, d2, t2, Qmax):
        self.p.stdin.write(f'P {m} 1 {d1} {t1} {d2} {t2} {Qmax} {self.fn}\n'); self.p.stdin.flush()
        ans = self.p.stdout.readline().split()
        return self._read() if ans and ans[0] == 'OK' else None


class BR3:
    def __init__(self, TP, TU, rng, na=1):
        self.P = BR(TP, 1, rng); self.U = BR(TU, 1, rng)
        self.rng = rng; self.L = 1
        self.N1, self.N2p, self.Q = self.P.N1, self.P.N2p, self.P.Q
        a = np.arange(self.P.N1, dtype=np.int64)[:, None]; b = np.arange(self.P.N2p, dtype=np.int64)[None, :]
        ua = a % self.U.N1; ub = (b - (a // self.U.N1) * self.U.D1) % self.U.N2p
        self.pi = (ua * self.U.N2p + ub).ravel()          # class of Q (layer U) for every class of Q' (layer P)
        self.set_na(na)
    def set_na(self, na):
        self.na = na; self.P.off = na; self.P.off2 = na   # every codeword of layer P gains the na repeated coordinates
    def set_nab(self, na, gb):
        """two-level Construction X: na coordinates repeat the all-ones coefficient, and further coordinates (an MDS code
        applied to the first component) add at least gb to every codeword whose first component is nonzero"""
        self.na = na
        self.P.off = na + gb; self.P.off2 = na
        self.U.off = gb; self.U.off2 = 0
    def proj(self, s1, s2):
        return int(s1 % self.U.N1), int((s2 - (s1 // self.U.N1) * self.U.D1) % self.U.N2p)
    def start_empty(self):
        self.P.start_empty(); self.U.start_empty(); self.s1 = [0]; self.s2 = [0]
    def cur_min(self):
        return min(self.P.cur_min(), self.U.cur_min())
    def count_below(self, c):
        return self.P.count_below(c) + self.U.count_below(c)
    def current(self):
        return ((self.P.F, self.P.F1, self.P.F2), (self.U.F, self.U.F1, self.U.F2)), None, None
    def without(self, j):
        return (self.P.without(j), self.U.without(j)), None, None
    def set_block(self, j, s1, s2, B, B1=None, B2=None):
        BP, BU = B; u1, u2 = self.proj(s1, s2)
        self.P.set_block(j, int(s1), int(s2), *BP); self.U.set_block(j, u1, u2, *BU)
        if j == len(self.s1): self.s1.append(int(s1)); self.s2.append(int(s2))
        else: self.s1[j] = int(s1); self.s2[j] = int(s2)
    def counts_at(self, B, c, caches):
        BP, BU = B
        cp = self.P.counts_at(*BP, c, caches[0]); cu = self.U.counts_at(*BU, c, caches[1])
        return cp + cu.ravel()[self.pi].reshape(cp.shape)
    def counts_for(self, B, B1, B2, cs):
        caches = ({}, {})
        return [self.counts_at(B, c, caches) for c in cs]
    def lower(self, B):
        (FP, F1P, F2P), (FU, F1U, F2U) = B
        lp = min(int(FP.min()) + self.P.wmin, int(F1P.min()) + self.P.w1min, int(F2P.min()) + self.P.w2min) + self.na
        lu = min(int(FU.min()) + self.U.wmin, int(F1U.min()) + self.U.w1min, int(F2U.min()) + self.U.w2min)
        return min(lp, lu)
    def best_response(self, B):
        """best shift for one more block on top of the partial sums B: maximise the minimum weight, then minimise the
        number of classes that attain it.  Returns (newmin, count, s1, s2, number of optimal shifts)."""
        caches = ({}, {}); c = self.lower(B); feas = None
        while True:
            c += 1
            cn = self.counts_at(B, c, caches)
            ok = (cn == 0) if feas is None else (feas & (cn == 0))
            if ok.any(): feas = ok; continue
            vals = cn if feas is None else np.where(feas, cn, np.iinfo(np.int64).max)
            best = vals.min(); idx = np.flatnonzero(vals.ravel() == best); pick = int(idx[self.rng.integers(len(idx))])
            return (c - 1, int(best), pick // self.N2p, pick % self.N2p, len(idx))
    improve = BR.improve
    def rebuild(self, s1, s2):
        self.start_empty()
        for j in range(1, len(s1)):
            B, _, _ = self.current(); self.set_block(j, s1[j], s2[j], B)


def cyclo_cosets(q, m):
    seen = set(); out = []
    for i in range(m):
        if i in seen: continue
        c = []; x = i
        while x not in c: c.append(x); x = x * q % m
        seen.update(c); out.append((min(c), len(c)))
    return out

def configs3(q, m, kmin, kmax, Qmax):
    """pairs of distinct nontrivial irreducible factors of x^m - 1, up to multipliers; returns (k, Qp, d1, t1, d2, t2)"""
    cos = cyclo_cosets(q, m); rep = {}
    for r0, d in cos:
        x = r0
        for _ in range(d): rep[x] = (d, r0); x = x * q % m
    units = [a for a in range(1, m) if math.gcd(a, m) == 1]
    nz = [c for c in cos if c[0] != 0]; seen = set(); out = []
    for ia in range(len(nz)):
        for ib in range(ia + 1, len(nz)):
            (i1, d1), (i2, d2) = nz[ia], nz[ib]
            if d1 > d2: (i1, d1), (i2, d2) = (i2, d2), (i1, d1)
            k = 1 + d1 + d2
            if k < kmin or k > kmax: continue
            o1, o2 = m // math.gcd(m, i1), m // math.gcd(m, i2)
            if o1 * o2 // math.gcd(o1, o2) != m: continue
            Qp = (q ** d1 - 1) * (q ** d2 - 1) // m
            if Qp > Qmax: continue
            key = min(tuple(sorted((rep[a * i1 % m], rep[a * i2 % m]))) for a in units)
            if key in seen: continue
            seen.add(key)
            out.append((k, Qp, d1, i1 * (q ** d1 - 1) // m, d2, i2 * (q ** d2 - 1) // m))
    return out


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'test':
    q = int(sys.argv[2]); mlist = [int(x) for x in sys.argv[3].split(',')]; ntest = int(sys.argv[4]) if len(sys.argv) > 4 else 20
    kmaxb = int(sys.argv[5]) if len(sys.argv) > 5 else 9
    rng = np.random.default_rng(1); srv = Server(q); bad = 0; tot = 0
    for m in mlist:
        cfgs = configs3(q, m, 3, kmaxb, 3 * 10 ** 5)
        print(f'm={m}: {len(cfgs)} configs', cfgs[:6], flush=True)
        for (k, Qp, d1, t1, d2, t2) in cfgs[:4]:
            TU = srv.tablesU(m, d1, t1, d2, t2, 10 ** 7); TP = srv.tablesP(m, d1, t1, d2, t2, 10 ** 7)
            if TU is None or TP is None: print('  skip', k, Qp); continue
            b3 = BR3(TP, TU, rng, 1)
            for it in range(ntest):
                L = int(rng.integers(1, 4)); na = int(rng.integers(0, 4)); b3.set_na(na)
                s1 = [0] + [int(rng.integers(b3.N1)) for _ in range(L - 1)]; s2 = [0] + [int(rng.integers(b3.N2p)) for _ in range(L - 1)]
                if it % 3 == 0 and L >= 2:      # also exercise greedy / best response
                    b3.start_empty()
                    for j in range(1, L):
                        B, _, _ = b3.current(); res = b3.best_response(B); b3.set_block(j, res[2], res[3], B)
                        assert res[0] == b3.cur_min(), (res, b3.cur_min())
                        assert res[1] == b3.count_below(res[0] + 1), (res, b3.count_below(res[0] + 1))
                    s1, s2 = list(b3.s1), list(b3.s2)
                else:
                    b3.rebuild(s1, s2)
                dmine = min(b3.cur_min(), m * L + na)
                out = subprocess.run([os.path.join(HERE, 'qt'), str(q), 'verify3', str(m), '1', str(d1), str(t1), str(d2), str(t2), str(L),
                                      ','.join(map(str, s1)), ','.join(map(str, s2)), '1', str(na)], capture_output=True, text=True).stdout
                dbf = int(out.strip().split('brute_mindist=')[1]); tot += 1
                if dbf != dmine:
                    bad += 1; print(f'  MISMATCH q={q} m={m} k={k} d1={d1} d2={d2} L={L} na={na} mine={dmine} brute={dbf} s1={s1} s2={s2}', flush=True)
            print(f'  cfg k={k} Qp={b3.Q} (U: {b3.U.Q}) d1={d1} t1={t1} d2={d2} t2={t2}: ok so far bad={bad}/{tot}', flush=True)
    print(f'TEST q={q}: bad={bad} of {tot}')
