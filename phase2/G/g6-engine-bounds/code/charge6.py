"""
(h) localised charge table as a node test (FLOAT node test on EXACT frozen-weight cell minima).

Data and charge semantics: Kleddamag/17-squares-certified-bound v1.1.0 (commit 13821dd), MIT licence, Copyright (c)
2026 Kleddamag and contributors (licence text: s8_copy/data/KLEDDAMAG_LICENSE).  Exact engine: S8's own code
(phase2/S8/s8-kleddamag/src: cert_a.py, engine_a.py, charge_engine.py), copied unchanged into code/s8_copy/src.
Kleddamag's code is not used.  The table builder follows S2.3's charge23.py (same semantics; own copy):

  scaling: a packing of unit squares in [0,L]^2 scaled by L_K/L (L_K = 4613/1000) is a packing of parents of side
  A = L_K/L in [0,L_K]^2.  The table is built at T' >= L (T' = L rounded UP to 1e-12), i.e. for parents of side
  A' = L_K/T' <= A: the certificate core of side (A' - 1e-11)/gmax lies inside the true parent, the envelope
  [r', L_K - r']^2 contains the true one, and every rule is monotone in the captured site set, so every table
  entry is a lower bound for the true parents (T' > L only lowers charges).
  cell (ix,iy) of a k x k grid on the envelope: exact min over centres in the closed cell of the charge
  (engine_a.min_over_polys); node test: sum_i min over the cells meeting square i's scaled box > M.
  angles: a in (-45,45] folded; a < 0 via the reflection x -> L_K - x (D4-invariant weights, checked by S8).
For n = 17 at L = U - 1e-4 the S2.3 tables (tables17/, built by S2.3 with the same S8 engine) are used.
"""
import os, sys, json, math, time
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 's8_copy', 'src'))
import numpy as np
from numba import njit

G = os.path.dirname(HERE)
TABDIR = os.path.join(G, 'tables')
TAB17 = os.path.join(G, 'tables17')
LK = Fr(4613, 1000)
UM1E4 = 4.675430093604551
_BUNDLE = None


def bundle():
    global _BUNDLE
    if _BUNDLE is None:
        from charge_engine import load_bundle
        _BUNDLE = load_bundle(os.path.join(HERE, 's8_copy', 'data', 'certificate.json'))
    return _BUNDLE


def t_up(L):
    """T' = L rounded up to a multiple of 1e-12 (exact rational >= the float L)."""
    q = Fr(L)
    k = math.ceil(q * 10 ** 12)
    T = Fr(k, 10 ** 12)
    assert T >= q
    return T


def interval_for_angle(rows, deg):
    u = math.tan(math.radians(deg) / 2)
    for r in rows:
        if float(r['a']) <= u <= float(r['b']):
            return r['idx']
    return rows[-1]['idx']


def table_path(T, deg, k):
    return os.path.join(TABDIR, 'T%s_a%.6f_k%d.npz' % (str(T).replace('/', 'o'), deg, k))


def build_table(T, deg, k, log=print):
    from charge_engine import _rows
    from engine_a import envelope_poly
    b = bundle()
    rows = _rows(b, T)
    idx = interval_for_angle(rows, deg)
    row = rows[idx]
    r = row['r']
    lo, hi = r, LK - r
    edges = [lo + (hi - lo) * Fr(i, k) for i in range(k + 1)]
    polys = []
    for ix in range(k):
        for iy in range(k):
            polys.append(envelope_poly(r, LK, box=(edges[ix], edges[ix + 1], edges[iy], edges[iy + 1])))
    t0 = time.process_time()
    mins, info = b['eng'].min_over_polys(row['t'], row['B'], polys)
    cpu = time.process_time() - t0
    tab = np.array(mins, dtype=np.int64).reshape(k, k)
    meta = dict(T=str(T), deg=deg, k=k, interval=int(idx), grid_lo=float(lo), cell=float((hi - lo) / k),
                M=int(b['M']), env_min=int(tab.min()), median=float(np.median(tab)), cpu_s=cpu)
    os.makedirs(TABDIR, exist_ok=True)
    np.savez_compressed(table_path(T, deg, k), tab=tab, meta=json.dumps(meta))
    log('  table T=%.9f deg=%.4f k=%d: env_min/M %.4f median/M %.4f cpu %.1fs' % (
        float(T), deg, k, meta['env_min'] / meta['M'], meta['median'] / meta['M'], cpu))
    return tab, meta


def get_table(L, deg, k):
    if abs(L - UM1E4) < 1e-12:
        z = np.load(os.path.join(TAB17, 'TUm1e-4_a%.6f_k%d.npz' % (deg, k)))
        meta = json.loads(str(z['meta']))
        return z['tab'], meta
    T = t_up(L)
    pth = table_path(T, deg, k)
    if not os.path.exists(pth):
        return build_table(T, deg, k)
    z = np.load(pth)
    return z['tab'], json.loads(str(z['meta']))


def _pyramid(t):
    levels = [np.asarray(t, dtype=np.float64)]
    while True:
        a = levels[-1]
        s = 1 << (len(levels) - 1)
        if a.shape[0] <= s or a.shape[1] <= s:
            break
        levels.append(np.minimum(np.minimum(a[:-s, :-s], a[s:, :-s]), np.minimum(a[:-s, s:], a[s:, s:])))
    return levels


@njit(cache=True)
def _box_min_bf(tab, g0, cell, X0, X1, Y0, Y1):
    """min over the cells meeting [X0,X1]x[Y0,Y1] (cells within 1e-9 counted); brute force (k <= 64)."""
    k = tab.shape[0]
    i0 = max(0, int(math.floor((X0 - g0) / cell - 1e-9)))
    i1 = min(k - 1, int(math.floor((X1 - g0) / cell + 1e-9)))
    j0 = max(0, int(math.floor((Y0 - g0) / cell - 1e-9)))
    j1 = min(k - 1, int(math.floor((Y1 - g0) / cell + 1e-9)))
    if i1 < i0 or j1 < j0:
        return 1e300
    m = 1e300
    for a in range(i0, i1 + 1):
        for b in range(j0, j1 + 1):
            v = tab[a, b]
            if v < m:
                m = v
    return m


@njit(cache=True)
def _charge_sum(lo, hi, n, s, LKf, tabs, g0s, cells, sqtab, sqrefl, M):
    tot = 0.0
    for i in range(n):
        t = sqtab[i]
        x0 = s * lo[i]
        x1 = s * hi[i]
        if sqrefl[i]:
            x0, x1 = LKf - x1, LKf - x0
        tot += _box_min_bf(tabs[t], g0s[t], cells[t], x0, x1, s * lo[n + i], s * hi[n + i])
        if tot > M:
            return tot
    return tot


class ChargeClosure6:
    name = 'h'

    def __init__(self, prof, k=64):
        from engine6 import fold90
        b = bundle()
        self.M = float(b['M'])
        self.n = prof.n
        self.s = float(LK) / prof.L
        self.LKf = float(LK)
        keys = []
        tabs = []
        g0s = []
        cells = []
        sqtab = np.zeros(prof.n, dtype=np.int64)
        sqrefl = np.zeros(prof.n, dtype=np.bool_)
        for i in range(prof.n):
            af = fold90(float(prof.angles_deg[i]))
            deg = round(abs(af), 6)
            if deg not in keys:
                tab, meta = get_table(prof.L, deg, k)
                keys.append(deg)
                tabs.append(tab.astype(np.float64))
                g0s.append(meta['grid_lo'])
                cells.append(meta['cell'])
            sqtab[i] = keys.index(deg)
            sqrefl[i] = af < 0
        # numba needs a homogeneous container
        kk = max(t.shape[0] for t in tabs)
        self.tabs = np.stack(tabs)          # all k x k
        self.g0s = np.array(g0s)
        self.cells = np.array(cells)
        self.sqtab = sqtab
        self.sqrefl = sqrefl
        self.cpu = 0.0
        self.calls = 0
        self.closed = 0

    def node_sum(self, lo, hi):
        return _charge_sum(lo, hi, self.n, self.s, self.LKf, self.tabs, self.g0s, self.cells, self.sqtab,
                           self.sqrefl, 1e300)

    def test(self, eng, lo, hi):
        t0 = time.process_time()
        tot = _charge_sum(lo, hi, self.n, self.s, self.LKf, self.tabs, self.g0s, self.cells, self.sqtab,
                          self.sqrefl, self.M)
        self.cpu += time.process_time() - t0
        self.calls += 1
        if tot > self.M:
            self.closed += 1
            return True
        return False

    close = test
