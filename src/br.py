#!/usr/bin/env python3
"""Exact best-response search for quasi-twisted codes.

For a fixed configuration (field, block length m, check polynomial h = h1 or h1*h2) the weight of a
block only depends on an element of a finite abelian group Q (see qt.cpp).  A QT code with L blocks
is a choice of L elements ("shifts") of Q, and its weight function is F(e) = sum_j W(e + s_j).
For one block j, the number of codeword classes of weight < c obtained for EVERY possible shift s
at once is a sum of cross-correlations over Q, computed here with FFTs:
    cnt_c(s) = sum_b ( 1[B = b] * 1[W < c-b] )(s),      B = F - W(. + s_j).
So each step examines all |Q| candidates for one block exactly.
"""
import sys, os, subprocess, time, struct, random
import numpy as np
import scipy.fft as sf

HERE = os.path.dirname(os.path.abspath(__file__))
QT = os.path.join(HERE, os.environ.get('QTBIN', 'qt'))


def load_tables(q, m, alpha, r, d1, t1, d2, t2, tmpdir):
    fn = os.path.join(tmpdir, f'tab_{q}_{m}_{alpha}_{r}_{d1}_{t1}_{d2}_{t2}_{os.getpid()}.bin')
    subprocess.run([QT, str(q), 'dump', str(m), str(alpha), str(r), str(d1), str(t1), str(d2), str(t2), fn], check=True)
    with open(fn, 'rb') as f:
        hdr = struct.unpack('16q', f.read(128))
        N1, N2p, N2, Delta1 = hdr[6], hdr[7], hdr[8], hdr[9]
        Wtop = np.frombuffer(f.read(N1 * N2p), dtype=np.uint8).reshape(N1, N2p).astype(np.int16)
        W1 = W2 = None
        if r == 2:
            W1 = np.frombuffer(f.read(N1), dtype=np.uint8).astype(np.int16)
            W2 = np.frombuffer(f.read(N2), dtype=np.uint8).astype(np.int16)
    os.remove(fn)
    return dict(N1=N1, N2p=N2p, N2=N2, Delta1=Delta1, Wtop=Wtop, W1=W1, W2=W2, r=r)


class BR:
    def __init__(self, T, L, rng):
        self.T = T; self.L = L; self.rng = rng
        self.N1, self.N2p, self.N2, self.D1, self.r = T['N1'], T['N2p'], T['N2'], T['Delta1'], T['r']
        self.W = T['Wtop']; self.W1 = T['W1']; self.W2 = T['W2']
        self.Q = self.N1 * self.N2p
        self.off = 0   # Construction X: extra weight for all codewords whose first component is nonzero
        self.off2 = 0  # extra weight for the stratum where only the second component is nonzero (three-component codes)
        self.wmin = int(self.W.min()); self.wmax = int(self.W.max())
        a = np.arange(self.N1, dtype=np.int64)[:, None]; v = np.arange(self.N2p, dtype=np.int64)[None, :]
        if self.D1 % self.N2p != 0:
            ph = (a * self.D1 * v) % self.Q
            self.tw = np.exp(2j * np.pi * ph / self.Q)[:, :self.N2p // 2 + 1].copy()
            self.twc = np.conj(self.tw)
        else:
            self.tw = None
        self.Uhat = {}
        for w in range(self.wmin + 1, self.wmax + 2):
            self.Uhat[w] = self.fwd((self.W < w).astype(np.float64))
        if self.r == 2:
            self.w1min, self.w1max = int(self.W1.min()), int(self.W1.max())
            self.w2min, self.w2max = int(self.W2.min()), int(self.W2.max())
            self.U1hat = {w: np.fft.fft((self.W1 < w).astype(np.float64)) for w in range(self.w1min + 1, self.w1max + 2)}
            self.U2hat = {w: np.fft.fft((self.W2 < w).astype(np.float64)) for w in range(self.w2min + 1, self.w2max + 2)}

    def fwd(self, f):
        G = sf.rfft(f, axis=1)
        if self.tw is not None: G = G * self.tw
        return sf.fft(G, axis=0)

    def inv(self, Fh):
        H = sf.ifft(Fh, axis=0)
        if self.tw is not None: H = H * self.twc
        return sf.irfft(H, n=self.N2p, axis=1)

    def shifted(self, s1, s2):
        N1, N2p = self.N1, self.N2p
        rows = np.arange(N1) + s1; wrap = rows >= N1; rows = rows % N1
        out = np.empty_like(self.W)
        nw = ~wrap
        if nw.any(): out[nw] = np.roll(self.W[rows[nw]], -s2, axis=1)
        if wrap.any(): out[wrap] = np.roll(self.W[rows[wrap]], -((s2 - self.D1) % N2p), axis=1)
        return out

    # ---- state
    def start_empty(self):
        self.s1 = [0]; self.s2 = [0]
        self.C = [self.shifted(0, 0)]
        self.F = self.C[0].copy()
        if self.r == 2:
            self.F1 = self.W1.copy(); self.F2 = self.W2.copy()

    def cur_min(self):
        mn = int(self.F.min()) + self.off
        if self.r == 2: mn = min(mn, int(self.F1.min()) + self.off, int(self.F2.min()) + self.off2)
        return mn

    def count_below(self, c):
        n = int((self.F < c - self.off).sum())
        if self.r == 2: n += int((self.F1 < c - self.off).sum()) + int((self.F2 < c - self.off2).sum())
        return n

    def _counts_top(self, B, Ihat, c):
        S = None
        for b, Ih in Ihat.items():
            w = c - b
            if w <= self.wmin: continue
            w = min(w, self.wmax + 1)
            term = np.conj(Ih) * self.Uhat[w]
            S = term if S is None else S + term
        if S is None: return np.zeros((self.N1, self.N2p), dtype=np.int64)
        return np.rint(self.inv(S)).astype(np.int64)

    @staticmethod
    def _counts_1d(B, Uhat, wmin, wmax, c):
        N = len(B); S = None
        for b in np.unique(B):
            w = c - int(b)
            if w <= wmin: continue
            w = min(w, wmax + 1)
            term = np.conj(np.fft.fft((B == b).astype(np.float64))) * Uhat[w]
            S = term if S is None else S + term
        if S is None: return np.zeros(N, dtype=np.int64)
        return np.rint(np.fft.ifft(S).real).astype(np.int64)

    def best_response(self, B, B1, B2, mu, cur=None, plateau=True):
        """B: top-level sums without the block. mu: value the minimum must not go below.
        Returns (newmin, count_at_newmin, s1, s2, improved)"""
        # levels needed up to threshold mu+2 at least; compute lazily
        Ihat = {}
        def need(c):
            lim = c - self.wmin
            vals = np.unique(B[B < lim]) if lim > int(B.min()) else []
            for b in vals:
                b = int(b)
                if b not in Ihat: Ihat[b] = self.fwd((B == b).astype(np.float64))
        def counts(c):
            need(c - self.off)
            cnt = self._counts_top(B, Ihat, c - self.off)
            if self.r == 2:
                k1 = self._counts_1d(B1, self.U1hat, self.w1min, self.w1max, c - self.off)
                k2 = self._counts_1d(B2, self.U2hat, self.w2min, self.w2max, c - self.off2)
                cnt = cnt + k1[:, None] + k2[np.arange(self.N2p) % self.N2][None, :]
            return cnt
        c = mu
        feas = counts(c) == 0          # shifts for which the minimum stays >= mu
        if not feas.any():
            return None
        while True:
            c += 1
            cn = counts(c)
            ok = feas & (cn == 0)
            if ok.any():
                feas = ok; continue
            # choose among feas the minimum of cn
            vals = np.where(feas, cn, np.iinfo(np.int64).max)
            best = vals.min()
            idx = np.flatnonzero(vals.ravel() == best)
            pick = int(idx[self.rng.integers(len(idx))])
            return (c - 1, int(best), pick // self.N2p, pick % self.N2p, len(idx))

    def without(self, j):
        B = self.F - self.C[j]
        if self.r == 2:
            B1 = self.F1 - np.roll(self.W1, -self.s1[j]); B2 = self.F2 - np.roll(self.W2, -(self.s2[j] % self.N2))
        else: B1 = B2 = None
        return B, B1, B2

    def set_block(self, j, s1, s2, B, B1, B2):
        Cn = self.shifted(s1, s2)
        if j == len(self.C):
            self.C.append(Cn); self.s1.append(s1); self.s2.append(s2)
        else:
            self.C[j] = Cn; self.s1[j] = s1; self.s2[j] = s2
        self.F = B + Cn
        if self.r == 2:
            self.F1 = B1 + np.roll(self.W1, -s1); self.F2 = B2 + np.roll(self.W2, -(s2 % self.N2))

    def greedy_build(self, randomize=0):
        self.start_empty()
        for j in range(1, self.L):
            if randomize and self.rng.random() < randomize:
                s1 = int(self.rng.integers(self.N1)); s2 = int(self.rng.integers(self.N2p))
            else:
                B, B1, B2 = self.F, (self.F1 if self.r == 2 else None), (self.F2 if self.r == 2 else None)
                res = self.best_response(B, B1, B2, 0)
                s1, s2 = res[2], res[3]
            B, B1, B2 = self.F, (self.F1 if self.r == 2 else None), (self.F2 if self.r == 2 else None)
            self.set_block(j, s1, s2, B, B1, B2)

    def counts_at(self, B, B1, B2, c, Ihat):
        """exact number of classes with weight < c for every shift; Ihat caches level transforms between calls"""
        lim = c - self.off - self.wmin
        if lim > int(B.min()):
            for b in np.unique(B[B < lim]):
                b = int(b)
                if b not in Ihat: Ihat[b] = self.fwd((B == b).astype(np.float64))
        cnt = self._counts_top(B, Ihat, c - self.off)
        if self.r == 2:
            k1 = self._counts_1d(B1, self.U1hat, self.w1min, self.w1max, c - self.off)
            k2 = self._counts_1d(B2, self.U2hat, self.w2min, self.w2max, c - self.off2)
            cnt = cnt + k1[:, None] + k2[np.arange(self.N2p) % self.N2][None, :]
        return cnt

    def counts_for(self, B, B1, B2, cs):
        """exact number of classes with weight < c, for every shift, for each c in cs"""
        Ihat = {}
        out = []
        for c in cs:
            lim = c - self.off - self.wmin
            if lim > int(B.min()):
                for b in np.unique(B[B < lim]):
                    b = int(b)
                    if b not in Ihat: Ihat[b] = self.fwd((B == b).astype(np.float64))
            cnt = self._counts_top(B, Ihat, c - self.off)
            if self.r == 2:
                k1 = self._counts_1d(B1, self.U1hat, self.w1min, self.w1max, c - self.off)
                k2 = self._counts_1d(B2, self.U2hat, self.w2min, self.w2max, c - self.off2)
                cnt = cnt + k1[:, None] + k2[np.arange(self.N2p) % self.N2][None, :]
            out.append(cnt)
        return out

    def improve(self, budget, target, log=None, tenure=None):
        """tabu search with exact neighbourhoods"""
        t0 = time.time(); L = self.L
        mu = self.cur_min(); cnt = self.count_below(mu + 1)
        bestkey = (mu, -cnt); beststate = (list(self.s1), list(self.s2))
        if tenure is None: tenure = 3 * (L - 1) + 4
        tabu = {}
        steps = 0; BIG = 10 ** 6
        while time.time() - t0 < budget and L > 1:
            steps += 1
            j = 1 + int(self.rng.integers(L - 1))
            B, B1, B2 = self.without(j)
            c0, c1 = self.counts_for(B, B1, B2, [mu, mu + 1])
            if (c1 == 0).any():
                # the minimum can be raised: climb as far as possible
                feas = (c1 == 0); c = mu + 1
                while True:
                    c += 1
                    cn = self.counts_for(B, B1, B2, [c])[0]
                    ok = feas & (cn == 0)
                    if ok.any(): feas = ok; continue
                    vals = np.where(feas, cn, np.iinfo(np.int64).max); b = vals.min()
                    idx = np.flatnonzero(vals.ravel() == b); pick = int(idx[self.rng.integers(len(idx))])
                    break
                old = (j, self.s1[j], self.s2[j])
                self.set_block(j, pick // self.N2p, pick % self.N2p, B, B1, B2)
                mu = c - 1; cnt = int(b); tabu[old] = steps + tenure
            else:
                score = c1 + BIG * c0
                score[self.s1[j], self.s2[j]] = np.iinfo(np.int64).max
                for (jj, a1, a2), exp in list(tabu.items()):
                    if exp < steps: del tabu[(jj, a1, a2)]
                    elif jj == j: score[a1, a2] = np.iinfo(np.int64).max
                b = score.min(); idx = np.flatnonzero(score.ravel() == b); pick = int(idx[self.rng.integers(len(idx))])
                old = (j, self.s1[j], self.s2[j])
                self.set_block(j, pick // self.N2p, pick % self.N2p, B, B1, B2)
                tabu[old] = steps + tenure
                if b >= BIG:
                    mu = self.cur_min(); cnt = self.count_below(mu + 1)
                else:
                    cnt = int(b)
            if (mu, -cnt) > bestkey:
                bestkey = (mu, -cnt); beststate = (list(self.s1), list(self.s2))
                if log: log(f'   t={time.time()-t0:.1f}s steps={steps} min={mu} cnt={cnt}')
        if log: log(f'   steps={steps} in {time.time()-t0:.1f}s')
        return bestkey, beststate, steps


def run(q, m, alpha, r, d1, t1, d2, t2, L, target, budget, seed, tmpdir, verbose=True):
    rng = np.random.default_rng(seed)
    T = load_tables(q, m, alpha, r, d1, t1, d2, t2, tmpdir)
    br = BR(T, L, rng)
    log = (lambda s: print(s, flush=True)) if verbose else None
    t0 = time.time(); overall = None
    while time.time() - t0 < budget:
        br.greedy_build(randomize=0.5 if overall is not None else 0.0)
        if verbose: print(f'  greedy start: min={br.cur_min()} cnt={br.count_below(br.cur_min()+1)} Q={br.Q}', flush=True)
        key, state, steps = br.improve(min(budget - (time.time() - t0), max(20.0, budget / 4)), target, log)
        if overall is None or key > overall[0]: overall = (key, state)
        if overall[0][0] >= target and time.time() - t0 > budget / 2: break
    return overall


if __name__ == '__main__':
    a = sys.argv[1:]
    q, m, alpha, r, d1, t1, d2, t2, L, target = [int(x) for x in a[:10]]
    budget = float(a[10]); seed = int(a[11]); tmpdir = a[12] if len(a) > 12 else '/tmp'
    (key, state) = run(q, m, alpha, r, d1, t1, d2, t2, L, target, budget, seed, tmpdir)
    k = d1 + (d2 if r == 2 else 0)
    print(f'BR q={q} n={m*L} k={k} d={key[0]} cnt={-key[1]} target={target} | m={m} alpha={alpha} r={r} d1={d1} t1={t1} d2={d2} t2={t2} | s1={",".join(map(str,state[0]))} s2={",".join(map(str,state[1]))}')
