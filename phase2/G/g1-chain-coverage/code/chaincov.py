"""g1-chain-coverage: layered-chain value c(P) of an ARBITRARY configuration of unit squares (FLOAT tool).

Conventions
  P = array (n,3) of (x_i, y_i, phi_i): closed unit square with centre z_i=(x_i,y_i), orientation phi_i (radians,
  any real; only phi mod pi/2 matters).  Container [0,L]^2 (P must lie in it: callers normalise P so that the
  bounding box touches x=0 and y=0; then L_P = bbox side).
  For a unit direction d(theta): a_i(d) = min_{p in Q_i} d.p, b_i(d) = max, w_i(d) = b_i - a_i = |cos(theta-phi_i)|+|sin(theta-phi_i)|.
  m(d) = min(0,d_x) + min(0,d_y)  (so min over the container of d.p = L m(d)), wf(d) = |d_x| + |d_y|.

Rules (all valid for EVERY family of unit squares in [0,L]^2, disjointness not needed;
       B1 chain_lemma.tex Thm 5.2 and b4 forcing.tex Thm 2.2, both BEWIESEN and refereed in rev-b1-b4):
  potential q_i(d) = certified lower bound on a_i(d); kept affine in L: q = q0 + L q1.
  R0 base   : q_i(d) >= L m(d)
  R1 prop   : q_i(d) >= q_j(d) + w_j(d) + min(0, a_i(d) - b_j(d))     (admitted iff a_i(d) - b_j(d) >= -tol at P;
              the correction uses the ACTUAL gap of P, so the rule is an identity-based valid inequality)
  R2 corner : q_i(d) >= al q_i(d1) + be q_i(d2),  d = al d1 + be d2, al,be > 0   (b4 corner turn, level 0)
              implemented as the exact closure: per square, the support function of the polygon
              K_i = {p : d_k.p >= q_i(d_k) for all k} (convex hull of polar points around the square's own centre,
              which lies strictly inside K_i with margin >= 1/2 whenever the q are valid for P at L = L_P).
  R3a bend  : (optional, B1's bent rule, = b4 exact turn restricted to the two axis directions of d's quadrant)
              q_i(d) >= al q_i(e1) + be q_i(e2) + (al w_i(e1) + be w_i(e2) - w_i(d))/2.
  R3 exact  : (optional, exact=True; general exact turns = square used as a rigid body, 'level infinity')
              computed as the R2 closure of the CENTRE potentials p = q + w/2 - xeps (xeps = 1e-6 keeps the centre strictly
              inside; valid because p - xeps are valid lower bounds on d.z_i).
  Admission masks: robust=True -> R1 only along a face normal of Q_i or Q_j (SAT separations);
                   gen_gap=gamma -> additionally any direction whose gap at P is >= gamma (gap-robust links).
  final     : L (|d_x|+|d_y|) >= q0_i(d)+q0_i(-d)+w_i(d) + L (q1_i(d)+q1_i(-d)+wf(d))  ->  L >= num/den.
  c(P) = max over squares i and directions d in D(P) of num/den, with the tree chosen at L = L_P (one Dinkelbach step;
  any tree gives a valid bound, the choice only affects optimality).

Direction set D(P): axes, all face normals, uniform grid (grid_deg), and 'critical directions' = zeros of the
pair gap functions g_ji(theta) = d.(z_i - z_j) - (w_i + w_j)/2 for pairs with centre distance < dmax
(endpoints of the separating arcs), closed under antipodes and de-duplicated at 1e-9 rad.

Box version: same DP with interval inputs over the box {|x'-x|,|y'-y| <= r_pos, |phi'-phi| <= r_ang}:
  weights w_lo + min(0, a_lo(i) - b_hi(j)), final/bend with w_lo / w_hi; admission and tree order from P.
  Valid because every rule is monotone in its inputs (FLOAT: no directed rounding).
"""
import math
import numpy as np
import numba

TWO_PI = 2.0 * math.pi
HALF_PI = 0.5 * math.pi


# ----------------------------------------------------------------------------------------------- geometry
def normalise(P):
    """translate so that the bounding box touches x=0 and y=0; return (P', L_P)."""
    P = np.array(P, float)
    h = 0.5 * (np.abs(np.cos(P[:, 2])) + np.abs(np.sin(P[:, 2])))
    P[:, 0] -= (P[:, 0] - h).min()
    P[:, 1] -= (P[:, 1] - h).min()
    L = max((P[:, 0] + h).max(), (P[:, 1] + h).max())
    return P, float(L)


@numba.njit(cache=True)
def _wfun(x):
    return abs(math.cos(x)) + abs(math.sin(x))


@numba.njit(cache=True)
def critical_dirs(P, dmax, gshift=0.0):
    """zeros theta in [0, 2pi) of g_ji(theta) - gshift for all pairs j<i with |z_i - z_j| < dmax
    (gshift = 0: endpoints of the separating arcs; gshift = gamma > 0: directions where the gap equals gamma)."""
    n = P.shape[0]
    out = np.empty(64 * n * n)
    cnt = 0
    kinks = np.empty(9)
    for j in range(n):
        for i in range(j + 1, n):
            dx = P[i, 0] - P[j, 0]
            dy = P[i, 1] - P[j, 1]
            if dx * dx + dy * dy >= dmax * dmax:
                continue
            pi_, pj = P[i, 2], P[j, 2]
            for t in range(4):
                kinks[t] = (pi_ + t * HALF_PI) % TWO_PI
                kinks[4 + t] = (pj + t * HALF_PI) % TWO_PI
            ks = np.sort(kinks[:8])
            for t in range(8):
                lo = ks[t]
                hi = ks[t + 1] if t < 7 else ks[0] + TWO_PI
                if hi - lo < 1e-14:
                    continue
                tm = 0.5 * (lo + hi)
                A = dx
                B = dy
                for (ph) in (pi_, pj):
                    s1 = 1.0 if math.cos(tm - ph) >= 0 else -1.0
                    s2 = 1.0 if math.sin(tm - ph) >= 0 else -1.0
                    A -= 0.5 * (s1 * math.cos(ph) - s2 * math.sin(ph))
                    B -= 0.5 * (s1 * math.sin(ph) + s2 * math.cos(ph))
                # g = A cos th + B sin th = R cos(th - alpha); zeros of g - gshift: alpha +- acos(gshift/R)
                R = math.sqrt(A * A + B * B)
                if R < 1e-15 or abs(gshift) >= R:
                    continue
                al = math.atan2(B, A)
                ac = math.acos(gshift / R)
                for z in (al + ac, al - ac):
                    zz = (z - lo) % TWO_PI + lo
                    if zz >= lo - 1e-13 and zz <= hi + 1e-13:
                        out[cnt] = zz % TWO_PI
                        cnt += 1
    return out[:cnt]


def direction_set(P, grid_deg=2.0, crit=True, dmax=2.3, extra_rad=(), dedup=1e-9, gcrit=()):
    """sorted angles th in [0, 2pi), closed under +pi; returns th and neg index.
    De-duplication keeps, inside each cluster of angles closer than `dedup` (mod pi), the element of highest
    priority: exact axes (0, pi/2) > face normals > extra > critical > grid.  The axes are therefore EXACT, which
    the B1 bend rule (R3a) needs."""
    Pa = np.asarray(P, float)
    vals = [0.0, HALF_PI]; pri = [0, 0]
    fn = Pa[:, 2] % HALF_PI
    vals += list(fn) + list(fn + HALF_PI); pri += [1] * (2 * len(fn))
    ex = list(np.asarray(extra_rad, float) % math.pi); vals += ex; pri += [2] * len(ex)
    if crit:
        cd = list(critical_dirs(Pa, dmax) % math.pi); vals += cd; pri += [3] * len(cd)
    for gam in gcrit:
        cd = list(critical_dirs(Pa, dmax, float(gam)) % math.pi); vals += cd; pri += [3] * len(cd)
    if grid_deg:
        gd = list(np.radians(np.arange(0.0, 180.0, grid_deg))); vals += gd; pri += [4] * len(gd)
    vals = np.asarray(vals) % math.pi
    pri = np.asarray(pri)
    o = np.lexsort((pri, vals))
    vals, pri = vals[o], pri[o]
    clusters = []   # list of (best_val, best_pri)
    start = 0
    for t in range(1, len(vals) + 1):
        if t == len(vals) or vals[t] - vals[t - 1] > dedup:
            seg = slice(start, t)
            j = start + int(np.argmin(pri[seg]))
            clusters.append([vals[j], pri[j]])
            start = t
    # wrap-around cluster (near pi and near 0)
    if len(clusters) > 1 and math.pi - clusters[-1][0] + clusters[0][0] <= dedup:
        if clusters[-1][1] < clusters[0][1]:
            clusters[0] = [clusters[-1][0] - math.pi, clusters[-1][1]]
        clusters.pop()
    S = np.array(sorted(c[0] % math.pi for c in clusters))
    assert S[0] == 0.0 and np.any(S == HALF_PI), 'axes must be exact'
    th = np.concatenate([S, S + math.pi])
    K = len(th)
    neg = (np.arange(K) + K // 2) % K
    return th, neg


def projections(P, th):
    """a, b, w arrays (K, n) by vertex projection."""
    P = np.asarray(P, float)
    c, s = np.cos(P[:, 2]), np.sin(P[:, 2])
    ex = np.array([.5, -.5, -.5, .5]); ey = np.array([.5, .5, -.5, -.5])
    VX = P[:, 0, None] + ex[None] * c[:, None] - ey[None] * s[:, None]
    VY = P[:, 1, None] + ex[None] * s[:, None] + ey[None] * c[:, None]
    D = np.stack([np.cos(th), np.sin(th)], 1)
    D[np.abs(D) < 1e-15] = 0.0
    pr = D[:, 0, None, None] * VX[None] + D[:, 1, None, None] * VY[None]   # (K, n, 4)
    a = pr.min(2); b = pr.max(2)
    return a, b, b - a, D


def width_range(phi, th, r):
    """exact range of w(th - phi') for phi' in [phi - r, phi + r]; arrays (K, n)."""
    x = (th[:, None] - phi[None, :])
    lo_x, hi_x = x - r, x + r
    f_lo = np.abs(np.cos(lo_x)) + np.abs(np.sin(lo_x))
    f_hi = np.abs(np.cos(hi_x)) + np.abs(np.sin(hi_x))
    wmin = np.minimum(f_lo, f_hi)
    wmax = np.maximum(f_lo, f_hi)
    # contains a multiple of pi/2 -> min 1; contains pi/4 + k pi/2 -> max sqrt2
    k0 = np.ceil(lo_x / HALF_PI - 1e-15)
    has0 = k0 * HALF_PI <= hi_x
    k1 = np.ceil((lo_x - 0.25 * math.pi) / HALF_PI - 1e-15)
    has1 = k1 * HALF_PI + 0.25 * math.pi <= hi_x
    wmin = np.where(has0, 1.0, wmin)
    wmax = np.where(has1, math.sqrt(2.0), wmax)
    return wmin, wmax


# ----------------------------------------------------------------------------------------------- DP core
@numba.njit(cache=True)
def _closure(th, Dx, Dy, v, q0, q1, zx, zy, eps, hull, pts_x, pts_y, typ, arg1, arg2, i):
    """exact corner-turn closure for one square. returns (changed, ok)."""
    K = th.shape[0]
    for k in range(K):
        vp = v[k] - (Dx[k] * zx + Dy[k] * zy)
        if vp > -1e-9:
            return False, False
        pts_x[k] = Dx[k] / vp
        pts_y[k] = Dy[k] / vp
    # start at the farthest point (a hull vertex)
    s = 0
    best = -1.0
    for k in range(K):
        r2 = pts_x[k] * pts_x[k] + pts_y[k] * pts_y[k]
        if r2 > best:
            best = r2
            s = k
    top = 0
    hull[0] = s
    for t in range(1, K + 1):
        idx = (s + t) % K
        while top >= 1:
            o = hull[top - 1]; p = hull[top]
            cr = (pts_x[p] - pts_x[o]) * (pts_y[idx] - pts_y[o]) - (pts_y[p] - pts_y[o]) * (pts_x[idx] - pts_x[o])
            if cr <= 1e-15:
                top -= 1
            else:
                break
        if t < K:
            top += 1
            hull[top] = idx
    nh = top + 1   # hull[0..top], closing back to s
    changed = False
    # walk: for each hull edge (h1 -> h2) the directions strictly between them (angularly, CCW) are closed
    for e in range(nh):
        h1 = hull[e]
        h2 = hull[(e + 1) % nh]
        span = (h2 - h1) % K
        if span <= 1:
            continue
        t1 = th[h1]; t2 = th[h2]
        d21 = (t2 - t1) % TWO_PI
        sd = math.sin(d21)
        if sd <= 1e-15:
            continue
        for u in range(1, span):
            k = (h1 + u) % K
            dk1 = (th[k] - t1) % TWO_PI
            al = math.sin(d21 - dk1) / sd
            be = math.sin(dk1) / sd
            cand = al * v[h1] + be * v[h2]
            if cand > v[k] + eps:
                v[k] = cand
                q0[k] = al * q0[h1] + be * q0[h2]
                q1[k] = al * q1[h1] + be * q1[h2]
                typ[k, i] = 2
                arg1[k, i] = h1
                arg2[k, i] = h2
                changed = True
    return changed, True


@numba.njit(cache=True)
def solve(th, neg, Wt, order, wfin_lo, wbend_lo, wbend_hi, zc, Lval, bend, corner, kax, maxsweep, eps, conv=1e-9, exact=False, xeps=1e-6):
    """Wt[k, j, i] = prop weight (or -inf), order[k] = topological order of squares in direction k.
    wfin_lo[k,i]: width used in the final rule; wbend_lo/hi for R3a.  kax = indices of th = 0, pi/2, pi, 3pi/2.
    returns best, kbest, ibest, q0, q1, typ, arg1, arg2, ok, nsweep"""
    K = th.shape[0]
    n = zc.shape[0]
    Dx = np.cos(th); Dy = np.sin(th)
    for k in range(K):
        if abs(Dx[k]) < 1e-15:
            Dx[k] = 0.0
        if abs(Dy[k]) < 1e-15:
            Dy[k] = 0.0
    m = np.minimum(0.0, Dx) + np.minimum(0.0, Dy)
    wf = np.abs(Dx) + np.abs(Dy)
    q0 = np.zeros((K, n)); q1 = np.empty((K, n)); v = np.empty((K, n))
    typ = np.zeros((K, n), np.int64); arg1 = np.full((K, n), -1, np.int64); arg2 = np.full((K, n), -1, np.int64)
    for k in range(K):
        for i in range(n):
            q1[k, i] = m[k]
            v[k, i] = Lval * m[k]
    hull = np.empty(K + 2, np.int64)
    typx = np.zeros((K, n), np.int64); a1x = np.full((K, n), -1, np.int64); a2x = np.full((K, n), -1, np.int64)
    px = np.empty(K); py = np.empty(K)
    vcol = np.empty(K); q0c = np.empty(K); q1c = np.empty(K)
    ok = True
    nsweep = 0
    vold = np.empty((K, n))
    for sweep in range(maxsweep):
        nsweep += 1
        changed = False
        for k in range(K):
            for i in range(n):
                vold[k, i] = v[k, i]
        # R1 propagation (one pass in topological order is exact per direction)
        for k in range(K):
            for ii in range(n):
                i = order[k, ii]
                for jj in range(ii):
                    j = order[k, jj]
                    wt = Wt[k, j, i]
                    if wt > -1e300:
                        cand = v[k, j] + wt
                        if cand > v[k, i] + eps:
                            v[k, i] = cand
                            q0[k, i] = q0[k, j] + wt
                            q1[k, i] = q1[k, j]
                            typ[k, i] = 1
                            arg1[k, i] = j
                            changed = True
        # R3a bend (B1)
        if bend:
            for k in range(K):
                t = th[k]
                if k == kax[0] or k == kax[1] or k == kax[2] or k == kax[3]:
                    continue
                qd = int(t // HALF_PI) % 4
                e1 = kax[qd]; e2 = kax[(qd + 1) % 4]
                al = abs(Dx[k]) if qd % 2 == 0 else abs(Dy[k])
                be = abs(Dy[k]) if qd % 2 == 0 else abs(Dx[k])
                for i in range(n):
                    ex = 0.5 * (al * wbend_lo[e1, i] + be * wbend_lo[e2, i] - wbend_hi[k, i])
                    cand = al * v[e1, i] + be * v[e2, i] + ex
                    if cand > v[k, i] + eps:
                        v[k, i] = cand
                        q0[k, i] = al * q0[e1, i] + be * q0[e2, i] + ex
                        q1[k, i] = al * q1[e1, i] + be * q1[e2, i]
                        typ[k, i] = 3
                        arg1[k, i] = e1
                        arg2[k, i] = e2
                        changed = True
        # R2 corner closure
        if corner:
            for i in range(n):
                for k in range(K):
                    vcol[k] = v[k, i]; q0c[k] = q0[k, i]; q1c[k] = q1[k, i]
                ch, okc = _closure(th, Dx, Dy, vcol, q0c, q1c, zc[i, 0], zc[i, 1], eps, hull, px, py, typ, arg1, arg2, i)
                if not okc:
                    ok = False
                if ch:
                    changed = True
                    for k in range(K):
                        v[k, i] = vcol[k]; q0[k, i] = q0c[k]; q1[k, i] = q1c[k]
        # R3 general exact turns (level infinity): corner closure of the CENTRE potentials p = q + w/2 - xeps
        # (p - xeps are valid lower bounds on d.z_i; the square's centre is strictly inside with margin xeps)
        if exact:
            for i in range(n):
                for k in range(K):
                    vcol[k] = v[k, i] + 0.5 * wbend_hi[k, i] - xeps
                    q0c[k] = q0[k, i] + 0.5 * wbend_hi[k, i] - xeps
                    q1c[k] = q1[k, i]
                # scratch back-pointers: only accepted exact turns overwrite the certificate pointers (diagnostics only)
                ch, okc = _closure(th, Dx, Dy, vcol, q0c, q1c, zc[i, 0], zc[i, 1], eps, hull, px, py, typx, a1x, a2x, i)
                if ch:
                    for k in range(K):
                        nv = vcol[k] - 0.5 * wbend_hi[k, i]
                        if nv > v[k, i] + eps:
                            v[k, i] = nv; q0[k, i] = q0c[k] - 0.5 * wbend_hi[k, i]; q1[k, i] = q1c[k]
                            typ[k, i] = 5
                            arg1[k, i] = a1x[k, i]; arg2[k, i] = a2x[k, i]
                            changed = True
        if not changed:
            break
        dmax = 0.0
        for k in range(K):
            for i in range(n):
                if v[k, i] - vold[k, i] > dmax:
                    dmax = v[k, i] - vold[k, i]
        if dmax < conv:
            break
    best = -1e300
    kb = -1
    ib = -1
    for k in range(K):
        kn = neg[k]
        if kn < k:
            continue
        for i in range(n):
            den = -(q1[k, i] + q1[kn, i])
            if den > 1e-3:
                num = q0[k, i] + q0[kn, i] + wfin_lo[k, i]
                bd = num / den
                if bd > best:
                    best = bd
                    kb = k
                    ib = i
    return best, kb, ib, q0, q1, typ, arg1, arg2, ok, nsweep


# ----------------------------------------------------------------------------------------------- drivers
def _axes_idx(th):
    kax = np.array([int(np.argmin(np.abs(((th - t) + math.pi) % TWO_PI - math.pi))) for t in (0.0, HALF_PI, math.pi, 1.5 * math.pi)])
    return kax


def normal_mask(P, th, tol=1e-8):
    """isn[k, s] = direction k is a face normal of square s (angle difference mod pi/2 below tol rad)."""
    x = (th[:, None] - np.asarray(P, float)[None, :, 2]) % HALF_PI
    return np.minimum(x, HALF_PI - x) < tol


def prepare(P, grid_deg=2.0, crit=True, dmax=2.3, extra_rad=(), tol=1e-7, robust=False, gen_gap=None):
    """robust=True: a link j->i along d is admitted only if d is a face normal of i or of j (a SAT separation
    that a type-fixed node can force); otherwise every direction of D(P) may carry links."""
    P = np.asarray(P, float)
    th, neg = direction_set(P, grid_deg, crit, dmax, extra_rad, gcrit=(() if gen_gap is None else (gen_gap,)))
    a, b, w, D = projections(P, th)
    gap = a[:, None, :] - b[:, :, None]          # [k, j, i] = a_i - b_j
    adm = gap >= -tol
    n = P.shape[0]
    idx = np.arange(n)
    adm[:, idx, idx] = False
    if robust:
        isn = normal_mask(P, th)
        if gen_gap is None:
            adm &= (isn[:, :, None] | isn[:, None, :])
        else:
            # gap-robust: face-normal links (SAT) or general links whose gap is >= gen_gap - 1e-12
            adm &= (isn[:, :, None] | isn[:, None, :] | (gap >= gen_gap - 1e-12))
    order = np.argsort(a, axis=1).astype(np.int64)
    return dict(P=P, th=th, neg=neg, a=a, b=b, w=w, gap=gap, adm=adm, order=order, kax=_axes_idx(th), tol=tol, robust=robust)


def chain_value(P, L=None, grid_deg=2.0, crit=True, dmax=2.3, extra_rad=(), tol=1e-7, bend=True, corner=True,
                maxsweep=100, eps=1e-12, prep=None, negctl=None, robust=False, conv=1e-9, exact=False, xeps=1e-6, gen_gap=None):
    """c(P) for a configuration P inside [0,L]^2 (L defaults to the anchored bbox side of P as given).
    negctl: None | 'nocorr' (drop the min(0,gap) correction; INVALID) | 'bend2' (double the bend term; INVALID)"""
    P = np.asarray(P, float)
    if L is None:
        h = 0.5 * (np.abs(np.cos(P[:, 2])) + np.abs(np.sin(P[:, 2])))
        L = max((P[:, 0] + h).max(), (P[:, 1] + h).max())
    pr = prep if prep is not None else prepare(P, grid_deg, crit, dmax, extra_rad, tol, robust, gen_gap)
    w, gap, adm = pr['w'], pr['gap'], pr['adm']
    if negctl == 'nocorr':
        Wt = np.where(adm, w[:, :, None] + 0.0 * gap, -np.inf)
    else:
        Wt = np.where(adm, w[:, :, None] + np.minimum(0.0, gap), -np.inf)
    if negctl == 'bend2':
        wb_lo = 2.0 * w; wb_hi = 2.0 * w     # bend term doubled: INVALID rule (negative control)
    else:
        wb_lo = w; wb_hi = w
    zc = np.ascontiguousarray(P[:, :2])
    res = solve(pr['th'], pr['neg'], np.ascontiguousarray(Wt), pr['order'], w, wb_lo, wb_hi, zc, float(L),
                bool(bend), bool(corner), pr['kax'], maxsweep, eps, conv, bool(exact), float(xeps))
    best, kb, ib, q0, q1, typ, arg1, arg2, ok, nsweep = res
    return dict(c=float(best), L=float(L), slack=float(L - best), dir_deg=float(math.degrees(pr['th'][kb])) if kb >= 0 else None,
                centre=int(ib), ok=bool(ok), nsweep=int(nsweep), K=len(pr['th']),
                _state=(pr, q0, q1, typ, arg1, arg2, kb, ib))


def box_value(prep, L, r_pos, r_ang, bend=True, corner=True, maxsweep=100, eps=1e-12, fixed_type=False, conv=1e-9):
    """lower bound of the DP value over the box around prep['P'] (positions +-r_pos, angles +-r_ang).
    fixed_type=True: links admitted at P are assumed to keep gap >= 0 (type-fixed node: relation persists),
    links with negative gap at P keep their (box-lowered) correction; positions then enter only through those."""
    P = prep['P']; th = prep['th']
    wlo, whi = width_range(P[:, 2], th, r_ang)
    D = np.stack([np.cos(th), np.sin(th)], 1)
    D[np.abs(D) < 1e-15] = 0.0
    dz = D @ P[:, :2].T                          # (K, n) centre projections
    wfac = np.abs(D[:, 0]) + np.abs(D[:, 1])
    a_lo = dz - r_pos * wfac[:, None] - 0.5 * whi
    b_hi = dz + r_pos * wfac[:, None] + 0.5 * whi
    gap_lo = a_lo[:, None, :] - b_hi[:, :, None]
    if fixed_type:
        g0 = prep['gap']
        gl = np.where(g0 >= 0.0, 0.0, np.minimum(0.0, gap_lo))
    else:
        gl = np.minimum(0.0, gap_lo)
    Wt = np.where(prep['adm'], wlo[:, :, None] + gl, -np.inf)
    zc = np.ascontiguousarray(P[:, :2])
    res = solve(th, prep['neg'], np.ascontiguousarray(Wt), prep['order'], wlo, wlo, whi, zc, float(L),
                bool(bend), bool(corner), prep['kax'], maxsweep, eps, conv)
    return float(res[0]), bool(res[8])


def trace_tree(res):
    """back-trace the certificate (diagnostics only; cycles cut by a visited set)."""
    pr, q0, q1, typ, arg1, arg2, kb, ib = res['_state']
    th = pr['th']; gap = pr['gap']
    seen = set(); links = []; turns = []; squares = set(); bends = []

    def rec(k, i, depth=0):
        if (k, i) in seen or depth > 300:
            return
        seen.add((k, i)); squares.add(int(i))
        t = typ[k, i]
        if t == 1:
            j = int(arg1[k, i])
            links.append((int(j), int(i), round(math.degrees(th[k]), 6), float(gap[k, j, i])))
            rec(k, j, depth + 1)
        elif t == 2:
            turns.append((int(i), round(math.degrees(th[arg1[k, i]]), 4), round(math.degrees(th[arg2[k, i]]), 4), round(math.degrees(th[k]), 4)))
            rec(int(arg1[k, i]), i, depth + 1); rec(int(arg2[k, i]), i, depth + 1)
        elif t == 3:
            bends.append((int(i), round(math.degrees(th[k]), 4)))
            rec(int(arg1[k, i]), i, depth + 1); rec(int(arg2[k, i]), i, depth + 1)
        elif t == 5:
            exacts.append((int(i), round(math.degrees(th[arg1[k, i]]), 4), round(math.degrees(th[arg2[k, i]]), 4), round(math.degrees(th[k]), 4)))
            rec(int(arg1[k, i]), i, depth + 1); rec(int(arg2[k, i]), i, depth + 1)
    exacts = []
    rec(kb, ib); rec(int(pr['neg'][kb]), ib)
    return dict(links=links, turns=turns, bends=bends, exacts=exacts, squares=sorted(squares),
                exact_squares=sorted(set(e[0] for e in exacts)))
