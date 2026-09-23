"""Independent box-refutation of the relaxed ('refined') system of M5_THEOREM.tex, Sections 5-8.
NO producer code is imported.  Floats are used ONLY to decide which exact test to try; every
pruning (discarded box, shaved slice) is justified by one exact Fraction inequality.

The system for a case (pattern J(T) for T = P1,P2,P3,X_1..X_{m-3}; pair vector a) is, at a point
x = (x_T) (all tests are necessary conditions for a packing, by the lemmas cited):
  walls/width   w_delta^-/2 <= x_T <= V - w_delta^-/2,  w_T <= W(x_T) = min(w_beta^+, 2x_T, 2(V-x_T))
                                                                         [Lemma radii (i)]
  J-membership  L in J(T)  => min_c |x_T - L(c)| <  lRin  = ell_R(w_delta^-)/2
                L not in J => max_c |x_T - L(c)| >= lRout = ell_R(w_beta^+)/2   [Lemma radii (ii)]
  pins/chain    Pm_k <= x_{P_k} <= Pp_k ,  x_{P2}-x_{P1} >= b , x_{P3}-x_{P2} >= b   [D1/D3]
  line budget   H n_a(L) + sum_T lam_T(L) <= V ,  lam_T(L) = min_c g(W(x_T), |x_T - L(c)|),
                raised to R if L in J(T)                                        [Lemma g, cap]
  midpoint gap  if (x_{Pi}+x_{Pi+1})/2 lies strictly inside gap k for every c:
                H a_k + 2 g(w_beta^+, (x_{Pi+1}-x_{Pi})/2) + sum_{other T} g(W(x_T), |x_T - mu|) <= V
                                                                              [Lemma gap]
  dense probes  (only if dense=True, i.e. m >= 10): 7 fixed points s per gap k, strictly inside
                the gap for every c:  H a_k + sum_T lam_T(s) <= V, lam raised to R if L_k, L_{k+1}
                in J(T)                                                      [Lemma dense]
  g(W,u) = min(1, (W-2u)/(W^2-1)) for u < 1/2, 0 for u >= 1/2 (nonincreasing in W on (1,sqrt2]
  and in u on [0,1/2); re-derived in the audit).

Box lower bound (own design, not the producer's monotone wall pieces): split [p,q] at the wall
breakpoints w_beta^+/2, V - w_beta^+/2 and into NSUB equal parts; on a part [s,e] use
g(min(w_beta^+, 2e, 2(V-s)), max corner distance).  Sound since W(x) <= min(w_beta^+,2e,2(V-s))
and |x-L| <= max corner distance on the part, and g is nonincreasing in both arguments.
"""
from fractions import Fraction as F
import adv_kernel as AK

V = AK.V
HALF = F(1, 2)
ONE = F(1)
GRID = 2 ** 44
FRACS = [F(1, 32), F(1, 8), F(1, 4), F(1, 2), F(3, 4), F(7, 8), F(31, 32)]


def dyadic_cut(lo, hi, f):
    x = lo + (hi - lo) * f
    y = F((x.numerator * GRID) // x.denominator, GRID)
    return y if lo < y < hi else x


class Row:
    def __init__(self, name, nsub=3):
        K = AK.row_constants(name)
        assert K['ok'], name
        self.K = K
        self.name = name
        self.H, self.R, self.b = K['H'], K['R'], K['b']
        self.wb, self.wd = K['wb_hi'], K['wd_lo']
        self.hw = self.wb / 2
        self.lRin, self.lRout = K['lRin'], K['lRout']
        self.Pm, self.Pp = K['Pm'], K['Pp']
        self.LINT = K['LINT']
        self.nsub = nsub
        # dense probe points (tex Sec. 'dense'): relative positions FRACS of (max_c L_k, min_c L_{k+1}),
        # rounded down to the 2^-40 grid when that stays strictly inside
        self.PROBES = []
        for k in range(7):
            lo, hi = self.LINT[k][1], self.LINT[k + 1][0]
            assert lo < hi
            pts = []
            for f in FRACS:
                x = lo + (hi - lo) * f
                y = F((x.numerator * 2 ** 40) // x.denominator, 2 ** 40)
                pts.append(y if lo < y < hi else x)
            assert all(lo < s < hi for s in pts)
            self.PROBES.append(pts)
        # static targets: 8 lines then 49 probe points (as degenerate intervals)
        self.TGT = list(self.LINT) + [(s, s) for k in range(7) for s in self.PROBES[k]]
        self.TGTf = [(float(a), float(b)) for a, b in self.TGT]
        self.f = dict(wb=float(self.wb), hw=float(self.hw), V=float(V), H=float(self.H), R=float(self.R))

    # ---------------------------------------------------------------- lower bounds
    def pieces(self, p, q):
        cuts = [p]
        for bp in (self.hw, V - self.hw):
            if p < bp < q:
                cuts.append(bp)
        cuts.append(q)
        out = []
        n = self.nsub
        for s0, e0 in zip(cuts, cuts[1:]):
            if s0 == e0:
                out.append((s0, e0))
                continue
            st = (e0 - s0) / n
            for t in range(n):
                out.append((s0 + t * st, e0 if t == n - 1 else s0 + (t + 1) * st))
        return out

    def lb_exact(self, p, q, l1, l2):
        best = ONE
        wb = self.wb
        for s, e in self.pieces(p, q):
            W = min(wb, 2 * e, 2 * (V - s))
            u = max(abs(s - l1), abs(s - l2), abs(e - l1), abs(e - l2))
            if u >= HALF:
                return F(0)
            v = (W - 2 * u) / (W * W - 1)
            if v < best:
                best = v
        return best

    def lb_float(self, p, q, l1, l2):
        best = 1.0
        wb = self.f['wb']; Vf = self.f['V']; hw = self.f['hw']
        cuts = [p]
        for bp in (hw, Vf - hw):
            if p < bp < q:
                cuts.append(bp)
        cuts.append(q)
        n = self.nsub
        for s0, e0 in zip(cuts, cuts[1:]):
            st = (e0 - s0) / n
            for t in range(n if e0 > s0 else 1):
                s = s0 + t * st; e = e0 if t == n - 1 or e0 == s0 else s0 + (t + 1) * st
                W = min(wb, 2 * e, 2 * (Vf - s))
                u = max(abs(s - l1), abs(s - l2), abs(e - l1), abs(e - l2))
                if u >= 0.5:
                    return 0.0
                v = (W - 2 * u) / (W * W - 1)
                if v < best:
                    best = v
        return best


class Case:
    def __init__(self, row, Js, a, dense):
        self.row = row
        self.Js = [frozenset(J) for J in Js]
        self.m = len(Js)
        self.a = tuple(a)
        self.dense = dense
        nA = [0] * 8
        for k, v in enumerate(a):
            nA[k] += v; nA[k + 1] += v
        self.nA = nA
        R = row
        ntg = 8 + (49 if dense else 0)
        self.ntg = ntg
        # budget base (H * count) and raise-to-R flags per target
        self.base = [R.H * nA[L] for L in range(8)] + [R.H * a[t // 7] for t in range(49 if dense else 0)]
        self.basef = [float(x) for x in self.base]
        self.raise_ = []
        for J in self.Js:
            fl = [L in J for L in range(8)]
            if dense:
                fl += [(t // 7) in J and (t // 7 + 1) in J for t in range(49)]
            self.raise_.append(fl)
        self.cf = {}   # float LB cache: (i, p, q) -> list over targets
        self.ce = {}   # exact LB cache: (i, p, q, t) -> Fraction

    def init_box(self):
        R = self.row
        box = []
        for i, J in enumerate(self.Js):
            lo, hi = R.wd / 2, V - R.wd / 2
            if i < 3:
                lo, hi = max(lo, R.Pm[i]), min(hi, R.Pp[i])
            for L in J:
                lo = max(lo, R.LINT[L][0] - R.lRin)
                hi = min(hi, R.LINT[L][1] + R.lRin)
            box.append((lo, hi))
        return box

    # ---------------------------------------------------------------- per-T contributions
    def contrib_f(self, i, p, q):
        key = (i, p, q)
        v = self.cf.get(key)
        if v is None:
            R = self.row
            pf, qf = float(p), float(q)
            Rf = R.f['R']
            v = []
            for t in range(self.ntg):
                l1, l2 = R.TGTf[t]
                x = R.lb_float(pf, qf, l1, l2)
                if self.raise_[i][t] and x < Rf:
                    x = Rf
                v.append(x)
            self.cf[key] = v
        return v

    def contrib_e(self, i, p, q, t):
        key = (i, p, q, t)
        v = self.ce.get(key)
        if v is None:
            R = self.row
            l1, l2 = R.TGT[t]
            v = R.lb_exact(p, q, l1, l2)
            if self.raise_[i][t] and v < R.R:
                v = R.R
            self.ce[key] = v
        return v

    # ---------------------------------------------------------------- tests
    def dead(self, box):
        """exact certificate that the box contains no solution, or None.  Returns a short
        reason string (the exact test used) when dead."""
        R = self.row
        for i, (lo, hi) in enumerate(box):
            if lo > hi:
                return 'empty'
        for i, J in enumerate(self.Js):
            lo, hi = box[i]
            for L in range(8):
                l1, l2 = R.LINT[L]
                dmin = max(F(0), l1 - hi, lo - l2)
                dmax = max(abs(hi - l1), abs(l2 - lo))
                if L in J and dmin >= R.lRin:
                    return 'Jin'
                if L not in J and dmax < R.lRout:
                    return 'Jout'
        if box[1][1] - box[0][0] < R.b or box[2][1] - box[1][0] < R.b:
            return 'chain'
        # float screening of the budget tests, exact confirmation
        tot = list(self.basef)
        for i in range(self.m):
            c = self.contrib_f(i, box[i][0], box[i][1])
            for t in range(self.ntg):
                tot[t] += c[t]
        Vf = R.f['V']
        cand = sorted((t for t in range(self.ntg) if tot[t] - Vf > -1e-9), key=lambda t: -tot[t])
        for t in cand:
            s = self.base[t]
            for i in range(self.m):
                s += self.contrib_e(i, box[i][0], box[i][1], t)
                if s > V:
                    return 'budget%d' % t
        # midpoint gap probes of the pinned pairs
        for i1, i2 in ((0, 1), (1, 2)):
            mlo = (box[i1][0] + box[i2][0]) / 2
            mhi = (box[i1][1] + box[i2][1]) / 2
            k = None
            for kk in range(7):
                if R.LINT[kk][1] < mlo and mhi < R.LINT[kk + 1][0]:
                    k = kk
            if k is None:
                continue
            half = (box[i2][1] - box[i1][0]) / 2
            # float screen
            ftot = float(R.H) * self.a[k] + 2 * _gf(R, float(half))
            mlf, mhf = float(mlo), float(mhi)
            for i in range(self.m):
                if i not in (i1, i2):
                    ftot += R.lb_float(float(box[i][0]), float(box[i][1]), mlf, mhf)
            if ftot - Vf > -1e-9:
                s = R.H * self.a[k] + 2 * _ge(R, half)
                for i in range(self.m):
                    if i not in (i1, i2):
                        s += R.lb_exact(box[i][0], box[i][1], mlo, mhi)
                if s > V:
                    return 'mid%d' % i1
        return None

    # ---------------------------------------------------------------- search
    def propagate(self, box):
        b = self.row.b
        box = list(box)
        for _ in range(2):
            (l0, h0), (l1, h1), (l2, h2) = box[0], box[1], box[2]
            l1 = max(l1, l0 + b); l2 = max(l2, l1 + b)
            h1 = min(h1, h2 - b); h0 = min(h0, h1 - b)
            box[0], box[1], box[2] = (l0, h0), (l1, h1), (l2, h2)
        return box

    def shave(self, box):
        box = list(box)
        for _ in range(4):
            changed = False
            for i in range(self.m):
                for side in (0, 1):
                    f = HALF
                    while f >= F(1, 16):
                        lo, hi = box[i]
                        if lo > hi:
                            return None
                        if hi - lo < F(1, 10 ** 10):
                            break
                        cpt = dyadic_cut(lo, hi, f if side == 0 else 1 - f)
                        tb = list(box)
                        tb[i] = (lo, cpt) if side == 0 else (cpt, hi)
                        if self.dead(tb):
                            box[i] = (cpt, hi) if side == 0 else (lo, cpt)
                            changed = True
                        else:
                            f = f / 2
            if not changed:
                break
            box = self.propagate(box)
        return box

    def refute(self, max_nodes=4000):
        stack = [self.propagate(self.init_box())]
        nodes = 0
        reasons = {}
        while stack:
            box = stack.pop()
            nodes += 1
            if nodes > max_nodes:
                return False, nodes, reasons, box
            r = self.dead(box)
            if r:
                reasons[r] = reasons.get(r, 0) + 1
                continue
            box = self.shave(box)
            if box is None:
                reasons['shave-empty'] = reasons.get('shave-empty', 0) + 1
                continue
            r = self.dead(box)
            if r:
                reasons[r] = reasons.get(r, 0) + 1
                continue
            i = max(range(self.m), key=lambda j: box[j][1] - box[j][0])
            lo, hi = box[i]
            if hi - lo < F(1, 10 ** 9):
                return False, nodes, reasons, box
            mid = dyadic_cut(lo, hi, HALF)
            b1 = list(box); b1[i] = (lo, mid)
            b2 = list(box); b2[i] = (mid, hi)
            stack.append(b2); stack.append(b1)
        return True, nodes, reasons, None


def _gf(R, u):
    if u >= 0.5:
        return 0.0
    W = R.f['wb']
    return min(1.0, (W - 2 * u) / (W * W - 1))


def _ge(R, u):
    if u >= HALF:
        return F(0)
    W = R.wb
    return min(ONE, (W - 2 * u) / (W * W - 1))


def point_violations(row, Js, a, dense, xs):
    """exact slacks of every test at a point xs (list of Fractions); negative = violated."""
    C = Case(row, Js, a, dense)
    R = row
    out = []
    for i, J in enumerate(C.Js):
        x = xs[i]
        out.append(('wall', i, min(x - R.wd / 2, V - R.wd / 2 - x)))
        for L in range(8):
            l1, l2 = R.LINT[L]
            if L in J:
                out.append(('Jin', i, L, R.lRin - max(F(0), l1 - x, x - l2)))
            else:
                out.append(('Jout', i, L, max(abs(x - l1), abs(x - l2)) - R.lRout))
    for k in range(3):
        out.append(('pin', k, min(xs[k] - R.Pm[k], R.Pp[k] - xs[k])))
    out.append(('chain', 1, xs[1] - xs[0] - R.b))
    out.append(('chain', 2, xs[2] - xs[1] - R.b))
    for t in range(C.ntg):
        s = C.base[t] + sum(C.contrib_e(i, xs[i], xs[i], t) for i in range(C.m))
        out.append(('line' if t < 8 else 'probe', t, V - s))
    for i1, i2 in ((0, 1), (1, 2)):
        mu = (xs[i1] + xs[i2]) / 2
        for kk in range(7):
            if R.LINT[kk][1] < mu < R.LINT[kk + 1][0]:
                s = R.H * a[kk] + 2 * _ge(R, (xs[i2] - xs[i1]) / 2)
                s += sum(R.lb_exact(xs[i], xs[i], mu, mu) for i in range(C.m) if i not in (i1, i2))
                out.append(('mid', i1, kk, V - s))
    return out
