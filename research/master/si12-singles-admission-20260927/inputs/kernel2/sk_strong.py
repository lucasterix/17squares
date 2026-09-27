"""sk_strong.py -- si20-kernel-check (Team A run 20260924-04): my OWN implementation of the strengthening
rows of DERIVATION_STRONG.md (Lemma W+ 'wl', Lemma S1 'aa', Lemma S2 'ta'), written on top of a COPY of
the non-author coupled kernel c14r2-kernelA-coupled (kernel/kc_coupled.py on kernel/xa_lib.py; byte-identical
copies of commit ece1cd5, sha256 pinned in kernel/KERNEL_SHA256.txt).

Disclosure: the kernel lineage already contains kc_strong.py (same derivation, other author).  I read it; this
file is a separate implementation (generic ">= form" centring, one-pass longest-path W+ bounds) and does NOT
import it.  kernel/kc_strong.py is used only by sk_rowcmp.py for an informational row-by-row comparison.
Nothing from the producer (o20_verify.py, c14x/, o20_*.py) is imported or run.

Direction: every row is "actual packing of the class => row" (DERIVATION_STRONG.md ss1-3, re-derived in
REPORT.txt s2).  Exact Fractions only.  Never run with python -O (explicit raises are used for checks, but the
copied kernel uses assert).
"""
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kernel"))
import xa_lib as X          # noqa: E402  (copy of kernel A, unchanged)
import kc_coupled as KC     # noqa: E402  (copy of the coupled kernel, unchanged)

V, S, SIG0 = X.V, X.S, X.SIG0
EPS = Fr(1, 64)
ONE = Fr(1)


class Bad(Exception):
    """structural problem found by this layer (reported as FAIL)."""


def need(cond, msg):
    if not cond:
        raise AssertionError(msg)


# ------------------------------------------------------------------ Lemma W+ (DERIVATION_STRONG s2)
def check_holes(holes):
    hs = []
    need(isinstance(holes, list) and len(holes) == 2, "holes: need exactly two cells")
    for h in holes:
        need(isinstance(h, list) and len(h) == 2 and all(type(v) is int and 0 <= v <= 3 for v in h),
             "holes: bad cell")
        hs.append((h[0], h[1]))
    need(hs[0] != hs[1], "holes: duplicate cell")
    return hs


def wplus_bounds(holes):
    """own computation.  Start: kernel A's W14 corner bounds (Fix, W1 walls, W2 chains), in the token order
    of X.const_struct.  Add, per line (row l for p, column k for q), for the occupied cells in increasing
    order c_0 < ... < c_{n-1}:
      walls      x_{c_i} >= i,  x_{c_i} + s <= V - (n-1-i)
      pairwise   x_{c_j} - x_{c_i} >= s + (j - i - 1)          (W+)
      chains     x_{c_{i+1}} - x_{c_i} >= sigma0                (W2, kernel A's chain constraint)
    All constraints go from smaller to larger index, so ONE forward pass gives the longest-path lower bounds
    and ONE backward pass the upper bounds (exact fixpoint of the propagation rule)."""
    hs = [tuple(h) for h in holes]
    st = X.const_struct(hs)
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in hs]
    need(len(occ) == 14, "14 occupied cells")
    keys = [f"{k}{l}" for k, l in occ]
    need(sorted(keys) == sorted(st.cores), "token order")
    Plo, Phi, Qlo, Qhi = [list(b) for b in st.bounds]
    # consistency of my reading of st.bounds with st.cores
    for q, k in enumerate(keys):
        need(st.cores[k] == (Plo[q] + S / 2, Phi[q] + S / 2, Qlo[q] + S / 2, Qhi[q] + S / 2), "bounds/cores")
    for axis, lo, hi in ((0, Plo, Phi), (1, Qlo, Qhi)):
        for line in range(4):
            idx = [q for q, c in enumerate(occ) if c[1 - axis] == line]
            idx.sort(key=lambda q: occ[q][axis])
            n = len(idx)
            for i, q in enumerate(idx):
                lo[q] = max(lo[q], Fr(i))
                hi[q] = min(hi[q], V - S - (n - 1 - i))

            def gap(i, j):
                g = S + (j - i - 1)
                if j == i + 1:
                    g = max(g, SIG0)
                return g
            for j in range(n):                      # forward: lower bounds
                for i in range(j):
                    lo[idx[j]] = max(lo[idx[j]], lo[idx[i]] + gap(i, j))
            for i in range(n - 1, -1, -1):          # backward: upper bounds
                for j in range(i + 1, n):
                    hi[idx[i]] = min(hi[idx[i]], hi[idx[j]] - gap(i, j))
    for q in range(14):
        need(Plo[q] <= Phi[q] and Qlo[q] <= Qhi[q], "W+ bounds empty")
    return st, keys, (Plo, Phi, Qlo, Qhi)


def wplus_struct(holes):
    st, keys, (Plo, Phi, Qlo, Qhi) = wplus_bounds(holes)
    new = X.Struct.__new__(X.Struct)
    new.__dict__.update(st.__dict__)          # X4, Y4, cx, cy (typing, ends) stay W14, as derived
    new.cores = {keys[q]: (Plo[q] + S / 2, Phi[q] + S / 2, Qlo[q] + S / 2, Qhi[q] + S / 2) for q in range(14)}
    new.bounds = (Plo, Phi, Qlo, Qhi)
    new.tag = ("sk-wl",) + tuple(tuple(h) for h in holes)
    for k in st.cores:                         # W+ box inside the W14 box
        a, b = st.cores[k], new.cores[k]
        need(a[0] <= b[0] <= b[1] <= a[1] and a[2] <= b[2] <= b[3] <= a[3], "W+ box outside W14 box")
    return new


_ST = {}


def struct_for(holes, wl):
    key = (tuple(tuple(h) for h in holes), bool(wl))
    if key not in _ST:
        _ST[key] = wplus_struct(holes) if wl else X.const_struct([tuple(h) for h in holes])
    return _ST[key]


# ------------------------------------------------------------------ generic centred ">=" rows
def ge_row(zeta, terms, beta_lo):
    """row  sum_k g_k v_k >= beta  (g_k an INTERVAL (lo, hi) containing the true coefficient, the same true
    coefficient multiplying the whole group; beta_lo <= beta).  Centred v = zeta + delta:
        sum_k (-g_k) delta_k <= sum_k g_k zeta_k - beta.
    Returns (coef, rhs_hi) with rhs_hi >= max over the coefficient box of sum_k g_k zeta_k - beta_lo."""
    coef = {}
    rhs = -beta_lo
    for v, g in terms:
        glo, ghi = g
        c = coef.get(v, (Fr(0), Fr(0)))
        coef[v] = (c[0] - ghi, c[1] - glo)
        zv = zeta[v]
        rhs += max(glo * zv, ghi * zv)
    return coef, rhs


def ge_row_grouped(zeta, groups, beta_lo):
    """row  sum_r n_r * (sum_k e_rk v_k) >= beta  with n_r an interval (true value shared by the group) and
    e_rk exact.  Coefficients per variable: n_r * e_rk (interval); the constant part is bounded by
    max_{n_r in box} n_r * (sum_k e_rk zeta_k)  (ONE product per group, valid because the true n_r is the same
    for all k of the group)."""
    coef = {}
    rhs = -beta_lo
    for (nlo, nhi), lin in groups:
        s0 = Fr(0)
        for v, e in lin:
            lo_, hi_ = (nlo * e, nhi * e) if e >= 0 else (nhi * e, nlo * e)
            c = coef.get(v, (Fr(0), Fr(0)))
            coef[v] = (c[0] - hi_, c[1] - lo_)
            s0 += e * zeta[v]
        rhs += max(nlo * s0, nhi * s0)
    return coef, rhs


def pnt(q):
    return (q, q)


AXIS_OPTS = [f"{pr}{s1}{s2}" for pr in "xy" for s1 in "+-" for s2 in "+-"]
TNORM_OPTS = ["u+", "u-", "v+", "v-"]


def axis_terms(opt, var_first, var_second, sgn_pair):
    """S1/S2 axis option  A*D_pr + B*D_oth/64 >= K,  D = P_second - P_first  (P = (x, y) variables).
    var_first/var_second: (xvar, yvar).  sgn_pair unused placeholder for clarity."""
    need(len(opt) == 3 and opt[0] in "xy" and opt[1] in "+-" and opt[2] in "+-", "bad axis option " + opt)
    A = ONE if opt[1] == "+" else -ONE
    B = (ONE if opt[2] == "+" else -ONE) * EPS
    pr = 0 if opt[0] == "x" else 1
    ot = 1 - pr
    return [(var_second[pr], pnt(A)), (var_first[pr], pnt(-A)), (var_second[ot], pnt(B)), (var_first[ot], pnt(-B))]


# ------------------------------------------------------------------ strengthened coupled instance
class SKInst(KC.CInst):
    def __init__(self, st, regions, boxes, signs, strong, splits=()):
        KC.CInst.__init__(self, st, regions, boxes, signs, splits=splits)
        self.strong = frozenset(strong)
        self.skbase = (st, regions, boxes, signs, strong)

    def child(self, j, c, side):
        return SKInst(*self.skbase, splits=self.csplits + ((j, c, side),))

    def cvar(self, key):
        need(key in self.st.cores, "unknown core " + str(key))
        return (self.cv[key], self.cv[key] + 1)

    def tvar(self, i):
        need(0 <= i < self.N, "bad T index")
        return (2 * i, 2 * i + 1)

    # S2 constant K = (1 + W)/2,  W = w_lo (1 - eps^2/2) - |c - a|_hi eps
    def s2_K(self, i):
        T = self.T[i]
        c, a = T.c, T.a                          # kernel A enclosures: c = (c(m1), c(m0)), a = (a(m0), a(m1))
        dlo, dhi = c[0] - a[1], c[1] - a[0]      # interval enclosure of c - a
        need(dlo <= dhi, "c - a enclosure")
        cma_hi = max(abs(dlo), abs(dhi))
        wlo = T.w[0]
        need(wlo > 0, "w_lo > 0")
        W = wlo * (1 - EPS * EPS / 2) - cma_hi * EPS
        return (1 + W) / 2

    def _row(self, name):
        p = name.split(":")
        if p[0] == "aa":
            need("aa" in self.strong, "aa row without 'aa' strengthening")
            need(len(p) == 4 and p[1] != p[2], "bad aa row name")
            ca, cb = self.cvar(p[1]), self.cvar(p[2])
            need(p[3] in AXIS_OPTS, "bad aa option")
            # Delta = C_b - C_a ;  A*D_pr + B*D_oth/64 >= 1
            return ge_row(self.zeta, axis_terms(p[3], ca, cb, None), ONE)
        if p[0] == "ta":
            need("ta" in self.strong, "ta row without 'ta' strengthening")
            need(len(p) == 4, "bad ta row name")
            i = int(p[1])
            need(str(i) == p[1], "bad ta index")
            z, C = self.tvar(i), self.cvar(p[2])
            K = self.s2_K(i)
            opt = p[3]
            if opt in TNORM_OPTS:
                T = self.T[i]
                n = T.u if opt[0] == "u" else T.v
                sg = ONE if opt[1] == "+" else -ONE
                # sg * n.(C - z) >= K ;  groups: n_x * (sg*(X_c - x_i)), n_y * (sg*(Y_c - y_i))
                groups = [(n[0], [(C[0], sg), (z[0], -sg)]), (n[1], [(C[1], sg), (z[1], -sg)])]
                return ge_row_grouped(self.zeta, groups, K)
            need(opt in AXIS_OPTS, "bad ta option")
            # Delta = C - z ;  A*D_pr + B*D_oth/64 >= K
            return ge_row(self.zeta, axis_terms(opt, z, C, None), K)
        return KC.CInst._row(self, name)

    def options(self, dname):
        p = dname.split(":")
        if p[0] == "aa":
            need("aa" in self.strong, "aa disjunction without 'aa' strengthening")
            need(len(p) == 3 and p[1] != p[2], "bad aa disjunction")
            self.cvar(p[1])
            self.cvar(p[2])
            return {o: [f"{dname}:{o}"] for o in AXIS_OPTS}
        if p[0] == "ta":
            need("ta" in self.strong, "ta disjunction without 'ta' strengthening")
            need(len(p) == 3, "bad ta disjunction")
            i = int(p[1])
            need(str(i) == p[1], "bad ta index")
            self.tvar(i)
            self.cvar(p[2])
            return {o: [f"{dname}:{o}"] for o in TNORM_OPTS + AXIS_OPTS}
        if p[0] in ("ad", "rk", "rkclip"):
            raise KC.Unsupported("rank-cut / reduced-S1 device " + dname + " (not in this kernel)")
        return KC.CInst.options(self, dname)


def parse_cell(c):
    """'0102' -> (0, '1', 0, '2')  (constant structures: component index, label in {'1','2','B'} for si 20)."""
    need(isinstance(c, str) and len(c) == 4 and c[0].isdigit() and c[2].isdigit(), "bad cell " + str(c))
    return (int(c[0]), c[1], int(c[2]), c[3])


def cell_universe(holes):
    """own enumeration of the typed cells for a constant structure from kernel A's live components:
    a component meeting two consecutive bands k, k+1 has labels str(k), str(k+1), 'B'."""
    st = X.const_struct([tuple(h) for h in holes])
    labs = []
    for comps in (st.cx, st.cy):
        axl = []
        for ci, (a, b, bands) in enumerate(comps):
            need(len(bands) == 2 and bands[1] == bands[0] + 1, "component with other band pattern")
            for lab in (str(bands[0]), str(bands[1]), "B"):
                axl.append(f"{ci}{lab}")
        labs.append(axl)
    return [x + y for x in labs[0] for y in labs[1]], st


STRONG_OK = {"aa", "ta", "wl"}


def check_record(holes, cells, signs, box, strong, tree):
    for s_ in strong:
        if s_ not in STRONG_OK:
            raise KC.Unsupported("strengthening " + str(s_))
    need(len(set(strong)) == len(strong), "duplicate strong entry")
    st = struct_for(holes, "wl" in strong)
    regions = [parse_cell(c) for c in cells]
    need(len(box) == len(cells) == len(signs) and len(cells) in (1, 2), "dimensions")
    bx = []
    for b in box:
        need(isinstance(b, list) and len(b) == 2, "box entry")
        m0, m1 = Fr(b[0]), Fr(b[1])
        need(0 < m0 <= m1 < 1, "tilt box outside (0,1)")
        bx.append((m0, m1))
    for g in signs:
        need(g in (1, -1), "bad sign")
    inst = SKInst(st, regions, bx, list(signs), strong)
    stats = KC.new_stats()
    KC.check_tree_c(inst, tree, frozenset(), stats)
    return stats
