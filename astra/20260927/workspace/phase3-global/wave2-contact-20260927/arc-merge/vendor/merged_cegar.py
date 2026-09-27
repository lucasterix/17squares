"""
n2-cegar-arch prototype v2: CEGAR / lazy-clause-learning search for packings of n closed unit
squares with FREE angles in [0,L]^2.  Search in float (HiGHS); every closure is logged with
rational data (boxes, t-intervals) and float Farkas multipliers that the independent exact
checker (check_proof.py) re-verifies in rational arithmetic.

Abstraction (all sound, see tex/cegar_lemmas.tex):
  * centres: k x k closed tiles of [1/2, L-1/2]^2 with tile diagonal < 1  => <= 1 centre per tile;
    a CUBE is an n-set of tiles (one representative per D4 orbit).  Inside a cube, a square's
    centre box may be refined (sub-boxes of its tile).
  * orientation: theta in [-45deg, 45deg] (normal form mod 90), t = tan(theta/2) in [-T0, T0],
    T0 = 4143/10000 > sqrt2 - 1.  A CELL gives each square a rational box and t-interval.
  * container: centre in [r_min, L - r_min]^2, r_min = min over the interval of omega/2.
  * pair (i,j): disjoint interiors => some face normal n (of i or j) has
    n.(c_j - c_i) >= (1 + omega(theta_i - theta_j))/2 >= h_min(cell).  Per quadrant m, the
    normal arcs of both owners are merged (t-interval union); each merged arc [a,b] is covered by
    its 2 endpoint half-planes (offset h_min) and K chords (offset h_min (1+u.v)),
    K = max(2, ceil((b-a)/CW)), CW = 1/10, subdivision points a + q(b-a)/K.
  * oracle = disjunctive LP (DFS over pair disjuncts, FBBT-guided fail-first, phase-1 LP
    min sigma); infeasible leaves carry Farkas multipliers y >= 0.
  * conflict analysis: support squares of the refutation = NOGOOD {(tile, box, t-interval)};
    its 8 D4 images prune later cells in every cube (containment).
  * refinement: relaxed-feasible -> concretise at midpoint angles (fixed-angle oracle; real packing
    => FOUND, verified exactly); else split the widest t-interval among violating squares.
    Inner node limit hit (UNK) -> split (widest angle if > 45 deg, else largest centre box).
"""
import sys, os, json, math, time, itertools, argparse
from fractions import Fraction as Fr
import numpy as np
import highspy

T0 = Fr(4143, 10000)
CW = Fr(1, 10)
T45 = Fr(41421356237, 10 ** 11)   # tan(22.5 deg) rounded down: theta just below 45 deg
TOL_SIG = 1e-9
TOL_V = 1e-9
PRUNE_EPS = 1e-9
IMPL_EPS = 1e-12
ROT = [(1, 0, 0, 1), (0, -1, 1, 0), (-1, 0, 0, -1), (0, 1, -1, 0)]


def cs_f(t):
    d = 1.0 + t * t
    return (1.0 - t * t) / d, 2.0 * t / d


def theta_deg(t):
    return math.degrees(2.0 * math.atan(float(t)))


def r_min_f(a, b):
    if a <= 0.0 <= b:
        return 0.5
    ca, sa = cs_f(a)
    cb, sb = cs_f(b)
    return 0.5 * min(abs(ca) + abs(sa), abs(cb) + abs(sb))


def hmin_f(ai, bi, aj, bj):
    if ai <= bj and aj <= bi:
        return 1.0
    cia, sia = cs_f(ai); cib, sib = cs_f(bi)
    cja, sja = cs_f(aj); cjb, sjb = cs_f(bj)
    c_lo = cia * cjb + sia * sjb; s_lo = sia * cjb - cia * sjb
    c_hi = cib * cja + sib * sja; s_hi = sib * cja - cib * sja
    if c_lo <= 0.0 or c_hi <= 0.0:
        return 1.0
    return 0.5 * (1.0 + min(abs(c_lo) + abs(s_lo), abs(c_hi) + abs(s_hi)))


def merged_arcs(ivi, ivj):
    (a1, b1), (a2, b2) = sorted([tuple(ivi), tuple(ivj)])
    if a2 <= b1:
        return [(a1, max(b1, b2))]
    return [(a1, b1), (a2, b2)]


def arc_points(a, b):
    """exact subdivision points (Fractions) of the t-interval [a,b]."""
    if a == b:
        return [a]
    K = max(2, math.ceil((b - a) / CW))
    return [a + (b - a) * q / K for q in range(K + 1)]


_DCACHE = {}


def rot_f(m, x, y):
    r00, r01, r10, r11 = ROT[m]
    return r00 * x + r01 * y, r10 * x + r11 * y


def family_f(a, b, m, H, dxmin, dxmax, dymin, dymax):
    """cover of {Delta: exists theta in arc(a,b): <Delta, R_m e(theta)> >= H} (float).
    returns (code, [(nx, ny, h)]).  code 'P' point, 'Tab' tangent-pair (a/b = sa/sb included),
    'C' chord fallback."""
    if a == b:
        c, s = cs_f(float(a))
        ex, ey = rot_f(m, c, s)
        return 'P', [(ex, ey, H)]
    fa, fb, fm = float(a), float(b), float((a + b) / 2)
    ca, sa = cs_f(fa); cb, sb = cs_f(fb); cm, sm = cs_f(fm)
    sda = sa * cm - ca * sm
    sdb = sb * cm - cb * sm
    ex, ey = rot_f(m, cm, sm)
    px, py = -ey, ex
    P_hi = (px * dxmax if px > 0 else px * dxmin) + (py * dymax if py > 0 else py * dymin)
    P_lo = (px * dxmin if px > 0 else px * dxmax) + (py * dymin if py > 0 else py * dymax)
    Bmax = max(P_hi * sdb, P_lo * sda)
    if Bmax <= H - 1e-6:
        out = []
        ia = P_lo < 1e-9
        ib = P_hi > -1e-9
        if ia:
            out.append((ex + sda * px, ey + sda * py, H))
        if ib:
            out.append((ex + sdb * px, ey + sdb * py, H))
        return 'T%d%d' % (ia, ib), out
    pts = [rot_f(m, *cs_f(float(t))) for t in arc_points(a, b)]
    out = [(pts[0][0], pts[0][1], H), (pts[-1][0], pts[-1][1], H)]
    for q in range(len(pts) - 1):
        (c0, s0), (c1, s1) = pts[q], pts[q + 1]
        out.append((c0 + c1, s0 + s1, H * (1.0 + c0 * c1 + s0 * s1)))
    return 'C', out


def pair_disjuncts(ivi, ivj, off):
    """off = (dxmin, dxmax, dymin, dymax) offset box of c_j - c_i.  Returns (codes, list):
    families in order m = 0..3, owner i then j; constraint nx (x_j-x_i) + ny (y_j-y_i) >= h."""
    key = (ivi, ivj, off)
    r = _DCACHE.get(key)
    if r is not None:
        return r
    H = hmin_f(float(ivi[0]), float(ivi[1]), float(ivj[0]), float(ivj[1]))
    codes = []
    out = []
    for m in range(4):
        for (a, b) in merged_arcs(ivi, ivj):
            code, lst = family_f(a, b, m, H, *off)
            codes.append(code)
            out.extend(lst)
    if len(_DCACHE) > 1000000:
        _DCACHE.clear()
    r = (codes, out)
    _DCACHE[key] = r
    return r


# ---------------------------------------------------------------- tiles / D4
class Tiling:
    def __init__(self, L, k):
        self.L = Fr(L); self.k = k
        self.w = (self.L - 1) / k
        assert 2 * self.w * self.w < 1, 'tile diagonal must be < 1'
        self.edges = [Fr(1, 2) + i * self.w for i in range(k + 1)]

    def box(self, tile):
        i, j = tile % self.k, tile // self.k
        e = self.edges
        return (e[i], e[i + 1], e[j], e[j + 1])

    def d4_tile(self, g, tile):
        k = self.k
        i, j = tile % k, tile // k
        for _ in range(g % 4):
            i, j = k - 1 - j, i
        if g >= 4:
            i, j = j, i
        return j * k + i

    def d4_box(self, g, box):
        xlo, xhi, ylo, yhi = box
        L = self.L
        for _ in range(g % 4):
            xlo, xhi, ylo, yhi = L - yhi, L - ylo, xlo, xhi
        if g >= 4:
            xlo, xhi, ylo, yhi = ylo, yhi, xlo, xhi
        return (xlo, xhi, ylo, yhi)

    @staticmethod
    def d4_iv(g, a, b):
        return (a, b) if g < 4 else (-b, -a)

    def canon(self, tiles):
        best = None
        for g in range(8):
            img = tuple(sorted(self.d4_tile(g, t) for t in tiles))
            if best is None or img < best:
                best = img
        return best


# ---------------------------------------------------------------- inner LP
class InnerLP:
    def __init__(self, lo, hi):
        self.nv = len(lo)
        h = highspy.Highs()
        h.silent()
        h.setOptionValue('presolve', 'off')
        h.setOptionValue('threads', 1)
        h.setOptionValue('solver', 'simplex')
        h.setOptionValue('primal_feasibility_tolerance', 1e-10)
        h.setOptionValue('dual_feasibility_tolerance', 1e-10)
        self.inf = highspy.kHighsInf
        h.addCols(self.nv, np.zeros(self.nv), np.array(lo, dtype=float), np.array(hi, dtype=float), 0,
                  np.array([], dtype=np.int32), np.array([], dtype=np.int32), np.array([]))
        h.addCol(1.0, 0.0, self.inf, 0, np.array([], dtype=np.int32), np.array([]))
        self.sig = self.nv
        self.h = h
        self.nrows = 0
        self.nlp = 0

    def push(self, i, j, n, nx, ny, hval):
        cols = [i, n + i, j, n + j, self.sig]
        vals = [-nx, -ny, nx, ny, 1.0]
        self.h.addRow(hval, self.inf, 5, np.array(cols, dtype=np.int32), np.array(vals, dtype=float))
        self.nrows += 1

    def pop(self):
        self.h.deleteRows(1, np.array([self.nrows - 1], dtype=np.int32))
        self.nrows -= 1

    def solve(self):
        self.nlp += 1
        h = self.h
        h.run()
        st = h.getModelStatus()
        if st != highspy.HighsModelStatus.kOptimal:
            h.clearSolver(); h.run(); st = h.getModelStatus()
            if st != highspy.HighsModelStatus.kOptimal:
                raise RuntimeError('HiGHS status ' + h.modelStatusToString(st))
        sol = h.getSolution()
        z = sol.col_value[:self.nv]
        sig = sol.col_value[self.sig]
        y = [max(0.0, v) for v in sol.row_dual] if self.nrows else []
        return sig, z, y


class Abort(Exception):
    pass


# ---------------------------------------------------------------- oracle
class Oracle:
    def __init__(self, L, node_limit=4000):
        self.L = float(L)
        self.node_limit = node_limit
        self.stats = dict(calls=0, lp=0, inner_nodes=0, unk=0)

    def solve(self, boxes, ivs):
        """boxes: list of Fraction 4-tuples; ivs: list of Fraction pairs.
        Returns ('INF', proof) | ('FEAS', z) | ('UNK', None)."""
        self.stats['calls'] += 1
        n = len(boxes)
        L = self.L
        lo = [0.0] * (2 * n); hi = [0.0] * (2 * n)
        for s in range(n):
            r = r_min_f(float(ivs[s][0]), float(ivs[s][1]))
            xlo, xhi, ylo, yhi = [float(v) for v in boxes[s]]
            lo[s] = max(xlo, r); hi[s] = min(xhi, L - r)
            lo[n + s] = max(ylo, r); hi[n + s] = min(yhi, L - r)
            if lo[s] > hi[s] + PRUNE_EPS or lo[n + s] > hi[n + s] + PRUNE_EPS:
                return 'INF', ['X', s]
            if lo[s] > hi[s]:
                hi[s] = lo[s]
            if lo[n + s] > hi[n + s]:
                hi[n + s] = lo[n + s]
        pairs = []
        pidx = 0
        for i in range(n):
            for j in range(i + 1, n):
                dxmax = hi[j] - lo[i]; dxmin = lo[j] - hi[i]
                dymax = hi[n + j] - lo[n + i]; dymin = lo[n + j] - hi[n + i]
                codes, D = pair_disjuncts(ivs[i], ivs[j], (dxmin, dxmax, dymin, dymax))
                keep = []
                implied = False
                for k, (nx, ny, hh) in enumerate(D):
                    vmax = (nx * dxmax if nx > 0 else nx * dxmin) + (ny * dymax if ny > 0 else ny * dymin)
                    vmin = (nx * dxmin if nx > 0 else nx * dxmax) + (ny * dymin if ny > 0 else ny * dymax)
                    if vmin >= hh + IMPL_EPS:
                        implied = True
                        break
                    if vmax >= hh - PRUNE_EPS:
                        keep.append((k, nx, ny, hh))
                if not implied:
                    if not keep:
                        return 'INF', ['E', pidx, codes]
                    pairs.append((pidx, i, j, keep, codes))
                pidx += 1
        self._n = n
        self._lo0 = lo; self._hi0 = hi
        self._lp = InnerLP(lo, hi)
        self._pairs = pairs
        self._rows = []
        self._nodes = 0
        try:
            res = self._dfs(set())
        except Abort:
            self.stats['lp'] += self._lp.nlp
            self.stats['unk'] += 1
            return 'UNK', None
        self.stats['lp'] += self._lp.nlp
        return res

    def _fbbt(self):
        """interval propagation of the current rows; returns (lo, hi) or None if empty."""
        n = self._n
        lo = list(self._lo0); hi = list(self._hi0)
        rows = self._rows
        if not rows:
            return lo, hi
        for _ in range(4):
            changed = False
            for (i, j, nx, ny, hh) in rows:
                terms = ((i, -nx), (n + i, -ny), (j, nx), (n + j, ny))
                mx = [(c * hi[v] if c > 0 else c * lo[v]) for v, c in terms]
                tot = sum(mx)
                for q, (v, c) in enumerate(terms):
                    if c == 0.0:
                        continue
                    rest = tot - mx[q]
                    bnd = (hh - rest) / c
                    if c > 0:
                        if bnd > lo[v] + 1e-12:
                            lo[v] = bnd; changed = True
                    else:
                        if bnd < hi[v] - 1e-12:
                            hi[v] = bnd; changed = True
                    if lo[v] > hi[v] + 1e-9:
                        return None
            if not changed:
                break
        return lo, hi

    def _dfs(self, assigned):
        self._nodes += 1
        self.stats['inner_nodes'] += 1
        if self._nodes > self.node_limit:
            raise Abort()
        lp = self._lp
        n = self._n
        sig, z, y = lp.solve()
        if sig > TOL_SIG:
            return ('INF', ['L', [float(v) for v in y]])
        fb = self._fbbt()
        if fb is None:
            fb = (self._lo0, self._hi0)
        lo, hi = fb
        best = None
        for (pidx, i, j, keep, codes) in self._pairs:
            if pidx in assigned:
                continue
            dx = z[j] - z[i]; dy = z[n + j] - z[n + i]
            dxmax = hi[j] - lo[i]; dxmin = lo[j] - hi[i]
            dymax = hi[n + j] - lo[n + i]; dymin = lo[n + j] - hi[n + i]
            mx = -1e18
            cnt = 0
            for (k, nx, ny, hh) in keep:
                v = nx * dx + ny * dy - hh
                if v > mx:
                    mx = v
                vmax = (nx * dxmax if nx > 0 else nx * dxmin) + (ny * dymax if ny > 0 else ny * dymin)
                if vmax >= hh - 1e-9:
                    cnt += 1
            viol = mx < -TOL_V
            if cnt == 0 or viol or cnt == 1 and mx < 1e-7:
                key = (0 if cnt == 0 else 1, cnt, mx)
                if best is None or key < best[0]:
                    best = (key, pidx, i, j, keep, dx, dy, codes)
        if best is None:
            return ('FEAS', list(z))
        _, pidx, i, j, keep, dx, dy, codes = best
        order = sorted(keep, key=lambda kk: -(kk[1] * dx + kk[2] * dy - kk[3]))
        children = []
        assigned.add(pidx)
        for (k, nx, ny, hh) in order:
            lp.push(i, j, n, nx, ny, hh)
            self._rows.append((i, j, nx, ny, hh))
            try:
                r = self._dfs(assigned)
            finally:
                lp.pop()
                self._rows.pop()
            if r[0] == 'FEAS':
                assigned.discard(pidx)
                return r
            children.append([k, r[1]])
        assigned.discard(pidx)
        return ('INF', ['B', pidx, codes, children])


def pair_index_list(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]


def proof_support(pf, pairs_of):
    S = set()
    stack = [pf]
    while stack:
        p = stack.pop()
        if p[0] == 'X':
            S.add(p[1])
        elif p[0] == 'E':
            S.update(pairs_of[p[1]])
        elif p[0] == 'B':
            S.update(pairs_of[p[1]])
            for k, sub in p[3]:
                stack.append(sub)
    return S


def remap_proof(pf, sqm, pm):
    if pf[0] == 'X':
        return ['X', sqm[pf[1]]]
    if pf[0] == 'E':
        return ['E', pm[pf[1]], pf[2]]
    if pf[0] == 'L':
        return pf
    return ['B', pm[pf[1]], pf[2], [[k, remap_proof(s, sqm, pm)] for k, s in pf[3]]]


def proof_size(pf):
    if pf[0] in ('X', 'E', 'L'):
        return 1
    return 1 + sum(proof_size(s) for k, s in pf[3])


# ---------------------------------------------------------------- real packing check
def real_violations(z, ts, L, n):
    L = float(L)
    bad = []
    cs = [cs_f(t) for t in ts]
    for s in range(n):
        r = 0.5 * (abs(cs[s][0]) + abs(cs[s][1]))
        v = max(r - z[s], z[s] - (L - r), r - z[n + s], z[n + s] - (L - r))
        if v > 1e-9:
            bad.append((v, (s,)))
    for i in range(n):
        for j in range(i + 1, n):
            ci, si = cs[i]; cj, sj = cs[j]
            cphi = ci * cj + si * sj; sphi = si * cj - ci * sj
            hh = 0.5 * (1.0 + abs(cphi) + abs(sphi))
            dx = z[j] - z[i]; dy = z[n + j] - z[n + i]
            mx = -1e18
            for (c, s_) in ((ci, si), (cj, sj)):
                for (ux, uy) in ((c, s_), (-s_, c), (-c, -s_), (s_, -c)):
                    mx = max(mx, ux * dx + uy * dy - hh)
            if mx < -1e-9:
                bad.append((-mx, (i, j)))
    return bad


def certify_packing(z, ts_fr, L_fr, n):
    L = float(L_fr)
    ts = [float(t) for t in ts_fr]
    h = highspy.Highs(); h.silent(); h.setOptionValue('presolve', 'off')
    inf = highspy.kHighsInf
    nv = 2 * n
    h.addCols(nv, np.zeros(nv), np.full(nv, -inf), np.full(nv, inf), 0,
              np.array([], dtype=np.int32), np.array([], dtype=np.int32), np.array([]))
    h.addCol(-1.0, -inf, 1.0, 0, np.array([], dtype=np.int32), np.array([]))
    mu = nv
    cs = [cs_f(t) for t in ts]
    for s in range(n):
        r = 0.5 * (abs(cs[s][0]) + abs(cs[s][1]))
        for c in (s, n + s):
            h.addRow(r, inf, 2, np.array([c, mu], dtype=np.int32), np.array([1.0, -1.0]))
            h.addRow(-inf, L - r, 2, np.array([c, mu], dtype=np.int32), np.array([1.0, 1.0]))
    for i in range(n):
        for j in range(i + 1, n):
            ci, si = cs[i]; cj, sj = cs[j]
            cphi = ci * cj + si * sj; sphi = si * cj - ci * sj
            hh = 0.5 * (1.0 + abs(cphi) + abs(sphi))
            dx = z[j] - z[i]; dy = z[n + j] - z[n + i]
            best = None
            for (c, s_) in ((ci, si), (cj, sj)):
                for (ux, uy) in ((c, s_), (-s_, c), (-c, -s_), (s_, -c)):
                    v = ux * dx + uy * dy - hh
                    if best is None or v > best[0]:
                        best = (v, ux, uy)
            _, ux, uy = best
            h.addRow(hh, inf, 5, np.array([i, n + i, j, n + j, mu], dtype=np.int32),
                     np.array([-ux, -uy, ux, uy, -1.0]))
    h.run()
    zz = np.array(h.getSolution().col_value)
    marg = zz[mu]
    Z = [Fr(float(v)).limit_denominator(10 ** 12) for v in zz[:nv]]
    ok = exact_packing_check(Z, ts_fr, Fr(L_fr), n)
    return ok, float(marg), [str(v) for v in Z]


def exact_packing_check(Z, ts, L, n):
    def csr(t):
        d = 1 + t * t
        return (1 - t * t) / d, 2 * t / d
    cs = [csr(Fr(t)) for t in ts]
    for s in range(n):
        c, sn = cs[s]
        r = (abs(c) + abs(sn)) / 2
        if not (r <= Z[s] <= L - r and r <= Z[n + s] <= L - r):
            return False
    for i in range(n):
        for j in range(i + 1, n):
            ci, si = cs[i]; cj, sj = cs[j]
            cphi = ci * cj + si * sj; sphi = si * cj - ci * sj
            hh = (1 + abs(cphi) + abs(sphi)) / 2
            dx = Z[j] - Z[i]; dy = Z[n + j] - Z[n + i]
            ok = False
            for (c, s) in ((ci, si), (cj, sj)):
                for (ux, uy) in ((c, s), (-s, c), (-c, -s), (s, -c)):
                    if ux * dx + uy * dy >= hh:
                        ok = True
                        break
                if ok:
                    break
            if not ok:
                return False
    return True


# ---------------------------------------------------------------- nogood store
class NogoodStore:
    def __init__(self, tiling, enabled=True):
        self.T = tiling
        self.enabled = enabled
        self.by_key = {}
        self.count = 0
        self.sizes = {}
        self.hits = 0
        self.hits_cross = 0
        self.hit_sizes = {}
        self.origin = []

    def add(self, members, cube):
        """members: list of (tile, box, iv)."""
        nid = self.count
        self.count += 1
        self.origin.append(cube)
        sz = len(members)
        self.sizes[sz] = self.sizes.get(sz, 0) + 1
        if not self.enabled:
            return nid
        seen = set()
        for g in range(8):
            img = {}
            for (tile, box, iv) in members:
                img[self.T.d4_tile(g, tile)] = (self.T.d4_box(g, box), Tiling.d4_iv(g, *iv))
            sig = tuple(sorted(img.items()))
            if sig in seen:
                continue
            seen.add(sig)
            self.by_key.setdefault(frozenset(img), []).append((nid, g, img))
        return nid

    def match(self, cell, cube):
        """cell: dict tile -> (box, iv)."""
        if not self.enabled:
            return None
        tiles = frozenset(cell)
        n = len(tiles)
        if len(self.by_key) <= (1 << n):
            keys = [k for k in self.by_key if k <= tiles]
        else:
            keys = []
            for r in range(1, n + 1):
                for sub in itertools.combinations(sorted(tiles), r):
                    fk = frozenset(sub)
                    if fk in self.by_key:
                        keys.append(fk)
        for key in keys:
            for (nid, g, img) in self.by_key[key]:
                ok = True
                for t, (nb, niv) in img.items():
                    cb, civ = cell[t]
                    if not (niv[0] <= civ[0] and civ[1] <= niv[1] and nb[0] <= cb[0] and cb[1] <= nb[1]
                            and nb[2] <= cb[2] and cb[3] <= nb[3]):
                        ok = False
                        break
                if ok:
                    self.hits += 1
                    sz = len(img)
                    self.hit_sizes[sz] = self.hit_sizes.get(sz, 0) + 1
                    if self.origin[nid] != cube:
                        self.hits_cross += 1
                    return nid, g
        return None


# ---------------------------------------------------------------- CEGAR driver
def fs(x):
    return str(x)


class Cegar:
    def __init__(self, n, L, k, learn=True, log=None, max_cells=10 ** 9, min_width_deg=1e-5,
                 time_limit=1e18, concretize=True, node_limit=4000):
        self.n = n
        self.L = Fr(L)
        self.T = Tiling(self.L, k)
        self.oracle = Oracle(self.L, node_limit=node_limit)
        self.store = NogoodStore(self.T, enabled=learn)
        self.log = log
        self.max_cells = max_cells
        self.min_width = min_width_deg
        self.time_limit = time_limit
        self.concretize = concretize
        self.st = dict(cubes=0, cubes_root_closed=0, cells=0, angle_splits=0, box_splits=0,
                       closed_new=0, closed_hit=0, concretize=0, found=0, maxdepth=0,
                       min_width_deg=90.0, unresolved=0, unk=0, oracle_time=0.0,
                       proof_nodes=0, cube_cells_max=0, closed_vol=0.0, closed_pb=0,
                       gen_calls=0, gen_box=0, gen_levels=0)
        self.charge = None
        self.generalize = False
        self.found = None
        self.t0 = time.process_time()
        self.cube_cells = []

    @staticmethod
    def parent_iv(a, b):
        w = b - a
        if w <= 0 or (a == -T0 and b == T0):
            return None
        k = (a + T0) / w
        if k.denominator != 1:
            return None
        return (a, b + w) if int(k) % 2 == 0 else (a - w, b)

    def _generalize(self, members, pf):
        """inductive generalisation: widen boxes to full tiles and intervals to dyadic ancestors while the
        subset stays refuted by the oracle; returns widened members and the proof of the widened subset."""
        mem = list(members)
        best_pf = pf
        for q in range(len(mem)):
            tile, box, iv = mem[q]
            tb = self.T.box(tile)
            if box != tb:
                trial = list(mem); trial[q] = (tile, tb, iv)
                self.st['gen_calls'] += 1
                r = self.oracle.solve([m[1] for m in trial], [m[2] for m in trial])
                if r[0] == 'INF':
                    mem = trial; best_pf = r[1]; self.st['gen_box'] += 1
            while True:
                tile, box, iv = mem[q]
                par = self.parent_iv(*iv)
                if par is None:
                    break
                trial = list(mem); trial[q] = (tile, box, par)
                self.st['gen_calls'] += 1
                r = self.oracle.solve([m[1] for m in trial], [m[2] for m in trial])
                if r[0] != 'INF':
                    break
                mem = trial; best_pf = r[1]; self.st['gen_levels'] += 1
        return mem, best_pf

    def emit(self, rec):
        if self.log is not None:
            self.log.write(json.dumps(rec, separators=(',', ':')) + '\n')

    def run_cube(self, cid, tiles):
        n = len(tiles)
        pairs_of = pair_index_list(n)
        root = tuple((self.T.box(t), (-T0, T0)) for t in tiles)
        self.emit({'t': 'cube', 'id': cid, 'tiles': list(tiles)})
        stack = [(root, 0, -1)]
        ctr = 0
        cells0 = self.st['cells']
        while stack:
            if self.st['cells'] >= self.max_cells or time.process_time() - self.t0 > self.time_limit:
                self.st['unresolved'] += len(stack)
                return 'LIMIT'
            cell, depth, par = stack.pop()
            my = ctr; ctr += 1
            self.st['cells'] += 1
            self.st['maxdepth'] = max(self.st['maxdepth'], depth)
            enc = [[[fs(v) for v in b], [fs(iv[0]), fs(iv[1])]] for (b, iv) in cell]
            cmap = {tiles[s]: cell[s] for s in range(n)}
            m = self.store.match(cmap, cid)
            if m is not None:
                self.st['closed_hit'] += 1
                self.st['closed_vol'] += 0.5 ** depth
                self.emit({'t': 'cell', 'c': cid, 'id': my, 'p': par, 'x': enc, 'st': 'ng', 'ng': m[0],
                           'g': m[1]})
                continue
            if self.charge is not None and self.charge.kills(tiles, cell):
                self.st['closed_pb'] += 1
                self.st['closed_vol'] += 0.5 ** depth
                self.emit({'t': 'cell', 'c': cid, 'id': my, 'p': par, 'x': enc, 'st': 'pb'})
                continue
            boxes = [b for (b, iv) in cell]
            ivs = [iv for (b, iv) in cell]
            t1 = time.process_time()
            res = self.oracle.solve(boxes, ivs)
            self.st['oracle_time'] += time.process_time() - t1
            if res[0] == 'INF':
                if depth == 0:
                    self.st['cubes_root_closed'] += 1
                pf = res[1]
                S = sorted(proof_support(pf, pairs_of))
                sqm = {s: q for q, s in enumerate(S)}
                sub_index = {pq: q for q, pq in enumerate(pair_index_list(len(S)))}
                pm = {}
                for p, (i, j) in enumerate(pairs_of):
                    if i in sqm and j in sqm:
                        pm[p] = sub_index[(sqm[i], sqm[j])]
                pf2 = remap_proof(pf, sqm, pm)
                self.st['proof_nodes'] += proof_size(pf2)
                members = [(tiles[s], cell[s][0], cell[s][1]) for s in S]
                if self.generalize:
                    members, pf2 = self._generalize(members, pf2)
                ngid = self.store.add(members, cid)
                self.emit({'t': 'ng', 'id': ngid,
                           'm': [[t, [fs(v) for v in b], [fs(iv[0]), fs(iv[1])]] for (t, b, iv) in members],
                           'pf': pf2})
                self.st['closed_new'] += 1
                self.st['closed_vol'] += 0.5 ** depth
                self.emit({'t': 'cell', 'c': cid, 'id': my, 'p': par, 'x': enc, 'st': 'ng', 'ng': ngid,
                           'g': 0})
                continue
            widths = [theta_deg(iv[1]) - theta_deg(iv[0]) for iv in ivs]
            if res[0] == 'UNK':
                self.st['unk'] += 1
                s = max(range(n), key=lambda q: widths[q])
                if widths[s] > 45.0:
                    kind = 'a'
                else:
                    def bsize(q):
                        b = boxes[q]
                        return max(b[1] - b[0], b[3] - b[2])
                    s = max(range(n), key=bsize)
                    kind = 'b'
            else:
                z = res[1]
                mids = [(iv[0] + iv[1]) / 2 for iv in ivs]
                fm = [float(t) for t in mids]
                bad = real_violations(z, fm, self.L, n)
                if not bad:
                    self.found = (z, mids)
                    self.st['found'] += 1
                    self.emit({'t': 'found', 'c': cid, 'id': my})
                    return 'FOUND'
                if self.concretize:
                    cands = [mids]
                    snap = []
                    for (a_, b_) in ivs:
                        if a_ <= 0 <= b_:
                            snap.append(Fr(0))
                        elif b_ >= T45:
                            snap.append(T45)
                        elif a_ <= -T45:
                            snap.append(-T45)
                        else:
                            snap.append((a_ + b_) / 2)
                    if snap != mids:
                        cands.append(snap)
                    for cand_t in cands:
                        self.st['concretize'] += 1
                        t1 = time.process_time()
                        r2 = self.oracle.solve(boxes, [(t, t) for t in cand_t])
                        self.st['oracle_time'] += time.process_time() - t1
                        if r2[0] == 'FEAS':
                            self.found = (r2[1], cand_t)
                            self.st['found'] += 1
                            self.emit({'t': 'found', 'c': cid, 'id': my})
                            return 'FOUND'
                cand = set()
                for v, sq in bad:
                    cand.update(sq)
                s = max(cand, key=lambda q: (widths[q], -q))
                kind = 'a'
                if widths[s] < self.min_width:
                    s2 = max(range(n), key=lambda q: widths[q])
                    if widths[s2] < self.min_width:
                        self.st['unresolved'] += 1
                        self.emit({'t': 'cell', 'c': cid, 'id': my, 'p': par, 'x': enc, 'st': 'unres'})
                        continue
                    s = s2
            b, (a0, b0) = cell[s]
            if kind == 'a':
                mid = (a0 + b0) / 2
                self.st['angle_splits'] += 1
                self.st['min_width_deg'] = min(self.st['min_width_deg'], widths[s] / 2)
                c1 = list(cell); c1[s] = (b, (a0, mid))
                c2 = list(cell); c2[s] = (b, (mid, b0))
                self.emit({'t': 'cell', 'c': cid, 'id': my, 'p': par, 'x': enc, 'st': 'sa', 'sq': s,
                           'mid': fs(mid)})
            else:
                xlo, xhi, ylo, yhi = b
                self.st['box_splits'] += 1
                if xhi - xlo >= yhi - ylo:
                    mid = (xlo + xhi) / 2
                    c1 = list(cell); c1[s] = ((xlo, mid, ylo, yhi), (a0, b0))
                    c2 = list(cell); c2[s] = ((mid, xhi, ylo, yhi), (a0, b0))
                    ax = 0
                else:
                    mid = (ylo + yhi) / 2
                    c1 = list(cell); c1[s] = ((xlo, xhi, ylo, mid), (a0, b0))
                    c2 = list(cell); c2[s] = ((xlo, xhi, mid, yhi), (a0, b0))
                    ax = 1
                self.emit({'t': 'cell', 'c': cid, 'id': my, 'p': par, 'x': enc, 'st': 'sb', 'sq': s,
                           'ax': ax, 'mid': fs(mid)})
            stack.append((tuple(c2), depth + 1, my))
            stack.append((tuple(c1), depth + 1, my))
        nc = self.st['cells'] - cells0
        self.cube_cells.append(nc)
        self.st['cube_cells_max'] = max(self.st['cube_cells_max'], nc)
        return 'CLOSED'

    def run(self, cubes=None):
        n, T = self.n, self.T
        K2 = T.k * T.k
        if cubes is None:
            reps = sorted({T.canon(c) for c in itertools.combinations(range(K2), n)})
        else:
            reps = cubes
        self.emit({'t': 'hdr', 'n': n, 'L': str(self.L), 'k': T.k, 'T0': str(T0), 'CW': str(CW),
                   'ncubes': len(reps), 'cubes_given': cubes is not None})
        status = 'CLOSED'
        for cid, tiles in enumerate(reps):
            self.st['cubes'] += 1
            r = self.run_cube(cid, list(tiles))
            if r in ('FOUND', 'LIMIT'):
                status = r
                break
        if status == 'CLOSED' and self.st['unresolved']:
            status = 'UNRESOLVED'
        self.emit({'t': 'end', 'status': status})
        return status


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, required=True)
    ap.add_argument('--L', type=str, required=True)
    ap.add_argument('--k', type=int, required=True)
    ap.add_argument('--nolearn', action='store_true')
    ap.add_argument('--noconc', action='store_true')
    ap.add_argument('--log', type=str, default=None)
    ap.add_argument('--out', type=str, default=None)
    ap.add_argument('--max_cells', type=int, default=10 ** 9)
    ap.add_argument('--time_limit', type=float, default=1e18)
    ap.add_argument('--node_limit', type=int, default=4000)
    ap.add_argument('--cubes', type=str, default=None)
    ap.add_argument('--generalize', action='store_true')
    args = ap.parse_args()
    import gzip
    logf = (gzip.open(args.log, 'wt', compresslevel=6) if args.log.endswith('.gz') else open(args.log, 'w')) if args.log else None
    cubes = [tuple(c) for c in json.loads(args.cubes)] if args.cubes else None
    C = Cegar(args.n, Fr(args.L), args.k, learn=not args.nolearn, log=logf, max_cells=args.max_cells,
              time_limit=args.time_limit, concretize=not args.noconc, node_limit=args.node_limit)
    C.generalize = args.generalize
    t0 = time.process_time()
    status = C.run(cubes)
    cpu = time.process_time() - t0
    cc = sorted(C.cube_cells)
    out = dict(n=args.n, L=args.L, Lf=float(Fr(args.L)), k=args.k, learn=not args.nolearn,
               node_limit=args.node_limit, status=status, cpu_s=round(cpu, 3), **C.st,
               oracle_calls=C.oracle.stats['calls'], lp=C.oracle.stats['lp'],
               inner_nodes=C.oracle.stats['inner_nodes'], nogoods=C.store.count,
               nogood_sizes=C.store.sizes, nogood_hits=C.store.hits,
               nogood_hits_cross=C.store.hits_cross, nogood_hit_sizes=C.store.hit_sizes,
               cube_cells_median=(cc[len(cc) // 2] if cc else None))
    out['oracle_time'] = round(out['oracle_time'], 3)
    if C.found is not None:
        z, mids = C.found
        ok, marg, Z = certify_packing(z, mids, C.L, args.n)
        out['found_exact_ok'] = ok
        out['found_margin'] = marg
        out['found_centres'] = Z
        out['found_t'] = [str(t) for t in mids]
        out['found_theta_deg'] = [round(theta_deg(t), 6) for t in mids]
    if logf:
        logf.close()
    s = json.dumps(out)
    print(s)
    if args.out:
        with open(args.out, 'w') as f:
            f.write(s + '\n')


if __name__ == '__main__':
    main()


# ---------------------------------------------------------------- charge PB layer (pilot only)
class ChargeTable:
    """g9 exact table (per_interval[I][q], 6x6, M): lower bound on the core charge of a square with centre in
    tile (i,j) and t-interval [a,b] (normal form theta in [-45,45]); a cell is killed if the sum over its
    squares exceeds M (g9 Proposition 'localised charge test', Corollary boxes/windows).  Chain: 2048 uniform
    intervals of u = tan(phi/2) over [0, TOP]; phi = theta for theta >= 0 (cell (i,j)); phi = theta + 90 for
    theta < 0 -> transposed cell (j,i) with orientation -theta.  Near +-45 deg both variants are included."""

    def __init__(self, path):
        tab = json.load(open(path))
        self.M = int(tab['M'])
        t6 = tab['n6']
        self.n = int(t6['n'])
        self.per = [[(0 if v is None else int(v)) for v in t6['per_interval'][str(I)]] for I in range(2048)]
        self.TOP = Fr(207107, 500000)
        self.NI = 2048
        self.cache = {}

    def q_of(self, i, j):
        n = self.n
        c = (i, j)
        for _ in range(4):
            if c[0] < n // 2 and c[1] < n // 2:
                return c[1] * (n // 2) + c[0]
            c = (n - 1 - c[1], c[0])
        raise AssertionError

    def idx(self, u):
        return min(self.NI - 1, max(0, int(u * self.NI / self.TOP)))

    def value(self, tile, a, b):
        key = (tile, a, b)
        v = self.cache.get(key)
        if v is not None:
            return v
        n = self.n
        i, j = tile % n, tile // n
        qd, qt = self.q_of(i, j), self.q_of(j, i)
        near = self.idx(Fr(4141, 10000))
        cand = []
        if b >= 0:
            lo = self.idx(max(a, Fr(0))); hi = self.idx(min(b, self.TOP))
            cand += [self.per[I][qd] for I in range(lo, hi + 1)]
            if b > Fr(41421, 100000):
                cand += [self.per[I][qt] for I in range(near, self.NI)]
        if a < 0:
            lo = self.idx(max(-b, Fr(0))); hi = self.idx(min(-a, self.TOP))
            cand += [self.per[I][qt] for I in range(lo, hi + 1)]
            if -a > Fr(41421, 100000):
                cand += [self.per[I][qd] for I in range(near, self.NI)]
        v = min(cand)
        self.cache[key] = v
        return v

    def kills(self, tiles, cell):
        s = 0
        for tile, (box, iv) in zip(tiles, cell):
            s += self.value(tile, iv[0], iv[1])
        return s > self.M
