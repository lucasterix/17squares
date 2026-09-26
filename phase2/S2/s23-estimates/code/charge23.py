"""
Variant (d): static charge table (FLOAT node test built on EXACT frozen-weight minima).

Data and charge semantics: Kleddamag/17-squares-certified-bound v1.1.0 (commit 13821dd), MIT licence,
Copyright (c) 2026 Kleddamag and contributors (licence text: s8_copy/data/KLEDDAMAG_LICENSE).  The exact minimum-
charge engine is S8's own implementation (phase2/S8/s8-kleddamag/src: cert_a.py, engine_a.py, charge_engine.py,
probe.py), copied unchanged into code/s8_copy/src (hashes in MANIFEST.json).  Kleddamag's code is not used.

Scaling: a packing of unit squares in [0, L]^2 scaled by s = L_K / L (L_K = 4613/1000, the certificate's container)
is a packing of parents of side A_T = L_K / T with T = L.  The certificate's interval I (half-angle chain) with
core B_I(T) = (A_T - 1e-11)/gmax_I covers every parent orientation in I; its centre envelope is
[r_I, L_K - r_I]^2.  The frozen weights are those of v1.1.0 (tuned for T = 232001/50000), so at other T the values
are exact for these weights but say nothing about re-optimised weights.

Table: for every profile angle |a| (a folded to (-45,45]; a < 0 is handled by the reflection x -> L_K - x, which
maps angle -a to a; the weight system is D4-invariant, checked by S8), the interval I containing |a| and a k x k
grid of closed cells on I's envelope; T_a[ix, iy] = EXACT min over centres in the cell of the charge
(engine_a.min_over_polys, one sweep for all cells).  Node test: m_i = min of T_{a_i} over the cells meeting the
scaled FBBT box of square i (cells within 1e-9 of the box counted: conservative); close iff sum_i m_i > M.
Control anchor: at L = T = 232001/50000 every cell value is >= Gamma = 998727933 and 17 Gamma - M = 5629 > 0, so the
root closes for every profile.
"""
import os, sys, json, math, time, hashlib
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 's8_copy', 'src'))
import numpy as np

BASE = os.path.dirname(HERE)
TABDIR = os.path.join(BASE, 'tables')
LK = Fr(4613, 1000)
T_TAGS = {'4.640020': Fr(232001, 50000), '4.66': Fr(233, 50),
          'Um2e-3': Fr(4673530093604551, 10 ** 15), 'Um1e-4': Fr(4675430093604551, 10 ** 15),
          'U': Fr(4675530093604551, 10 ** 15),          # >= U (S8's E1-control target; tests only)
          '4.645': Fr(929, 200), '4.65': Fr(93, 20), '4.655': Fr(931, 200), '4.665': Fr(933, 200), '4.67': Fr(467, 100)}
# note: U - 1e-4 = 4.675430093604550951..., U - 0.002 = 4.673530093604550951...; the rationals above differ from
# the engine's float side L by < 1e-15.  A relative change of 1e-15 in the parent side A_T = L_K/T is absorbed by
# the certificate's core margin A_T - B_I gmax_I = 1e-11, so the table is valid for the engine's L (FLOAT test).

_BUNDLE = None


def bundle():
    global _BUNDLE
    if _BUNDLE is None:
        from charge_engine import load_bundle
        _BUNDLE = load_bundle(os.path.join(HERE, 's8_copy', 'data', 'certificate.json'))
    return _BUNDLE


def interval_for_angle(rows, deg):
    u = math.tan(math.radians(deg) / 2)
    for r in rows:
        if float(r['a']) <= u <= float(r['b']):
            return r['idx']
    return rows[-1]['idx']


def table_path(Ttag, deg, k):
    return os.path.join(TABDIR, 'T%s_a%.6f_k%d.npz' % (Ttag, deg, k))


def build_table(Ttag, deg, k, log=print):
    from charge_engine import _rows
    from engine_a import envelope_poly
    b = bundle()
    T = T_TAGS[Ttag]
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
    tab = np.array(mins, dtype=np.int64).reshape(k, k)          # [ix, iy]
    env_min = int(tab.min())
    meta = dict(Ttag=Ttag, T=str(T), deg=deg, k=k, interval=int(idx), a=str(row['a']), b=str(row['b']),
                t=str(row['t']), B=str(row['B']), r=str(r), grid_lo=float(lo), cell=float((hi - lo) / k),
                M=int(b['M']), env_min=env_min, env_ratio=17 * env_min / b['M'],
                median_ratio=float(np.median(tab) * 17 / b['M']), frac_cells_above_M17=float(np.mean(tab * 17 > b['M'])),
                cpu_s=cpu, n_rects=info['n_rects'], cert_sha=b.get('sha', None))
    os.makedirs(TABDIR, exist_ok=True)
    np.savez_compressed(table_path(Ttag, deg, k), tab=tab, meta=json.dumps(meta))
    log('  table T=%s deg=%.4f k=%d interval %d: env_min ratio %.4f, median %.4f, frac>M/17 %.3f, cpu %.1fs' %
        (Ttag, deg, k, idx, meta['env_ratio'], meta['median_ratio'], meta['frac_cells_above_M17'], cpu))
    return tab, meta


def load_table(Ttag, deg, k):
    z = np.load(table_path(Ttag, deg, k))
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


class ChargeClosure:
    def __init__(self, prof, Ttag, k):
        b = bundle()
        self.M = float(b['M'])
        self.n = prof.n
        self.s = float(LK) / prof.L
        self.LKf = float(LK)
        self.Ttag = Ttag
        T = float(T_TAGS[Ttag])
        assert abs(T - prof.L) < 1e-12, (T, prof.L)
        self.sq = []
        self.tabs = {}
        for i in range(prof.n):
            a = float(prof.angles_deg[i])
            from engine import fold90
            af = fold90(a)
            deg = abs(af)
            key = round(deg, 9)
            if key not in self.tabs:
                tab, meta = load_table(Ttag, deg, k)
                self.tabs[key] = (_pyramid(tab), meta['grid_lo'], meta['cell'], tab.shape[0], meta)
            self.sq.append((key, af < 0))
        self.fires = 0
        self.root_sum = None

    def box_min(self, key, X0, X1, Y0, Y1):
        lev, g0, cell, k, meta = self.tabs[key]
        i0 = max(0, int(math.floor((X0 - g0) / cell - 1e-9)))
        i1 = min(k - 1, int(math.floor((X1 - g0) / cell + 1e-9)))
        j0 = max(0, int(math.floor((Y0 - g0) / cell - 1e-9)))
        j1 = min(k - 1, int(math.floor((Y1 - g0) / cell + 1e-9)))
        if i1 < i0 or j1 < j0:
            return math.inf          # box outside the envelope (cannot happen for boxes inside the container)
        w = i1 - i0 + 1; h = j1 - j0 + 1
        l = min(int(math.floor(math.log2(min(w, h)))), len(lev) - 1)
        sz = 1 << l
        a = lev[l]
        ii = list(range(i0, i1 - sz + 2, sz))
        if ii[-1] != i1 - sz + 1:
            ii.append(i1 - sz + 1)
        jj = list(range(j0, j1 - sz + 2, sz))
        if jj[-1] != j1 - sz + 1:
            jj.append(j1 - sz + 1)
        return float(a[np.ix_(ii, jj)].min())

    def node_sum(self, lo, hi):
        n = self.n; s = self.s
        tot = 0.0
        for i in range(n):
            key, refl = self.sq[i]
            x0, x1 = s * lo[i], s * hi[i]
            if refl:
                x0, x1 = self.LKf - x1, self.LKf - x0
            tot += self.box_min(key, x0, x1, s * lo[n + i], s * hi[n + i])
        return tot

    def close(self, eng, lo, hi):
        tot = 0.0
        n = self.n; s = self.s
        for i in range(n):
            key, refl = self.sq[i]
            x0, x1 = s * lo[i], s * hi[i]
            if refl:
                x0, x1 = self.LKf - x1, self.LKf - x0
            tot += self.box_min(key, x0, x1, s * lo[n + i], s * hi[n + i])
        if tot > self.M:
            self.fires += 1
            return True
        return False


def make_charge_closer(eng, c, profs):
    k = int(c.get('k', 32))
    cl = ChargeClosure(eng.p, c['Ltag'], k)
    eng.closers.append(cl)
    rs = cl.node_sum(eng.lo0.copy(), eng.hi0.copy())
    return 'ChargeClosure (Kleddamag v1.1.0 frozen weights, MIT; S8 engine) T=%s k=%d; root sum/M = %.6f' % (
        c['Ltag'], k, rs / cl.M)


def main_task(t, profs, log):
    """runq 'py' task: build the tables listed in t['tables'] = [[Ttag, deg, k], ...] (skips existing)."""
    done = []
    for Ttag, deg, k in t['tables']:
        if os.path.exists(table_path(Ttag, deg, k)):
            continue
        tab, meta = build_table(Ttag, float(deg), int(k), log=log)
        done.append(meta)
    return dict(built=len(done))
