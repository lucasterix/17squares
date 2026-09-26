"""g1-chain-coverage: closable radii of chain bounds around sample configurations (FLOAT).

(a) r_cont : joint box {|x'-x|,|y'-y| <= r, |phi'-phi| <= r rad}, containment-only interval DP (full grammar,
             chaincov.box_value); r_cont = sup{r : lower bound over the box > U}.  Compared with
    r_triv : the same for the trivial containment bound L >= max_i max(b_i(x), b_i(y)) over the box.
(b) r_type : type-fixed ANGLE box (positions free, the SAT separations used by the robust grammar fixed):
             F(phi') = robust DP value at angles phi' where every link direction is the ROTATED face normal and link
             gaps are >= 0 by type (no position dependence).  r1 = (F - U)/||grad F||_1 (first order), then bisection
             along the sign corner phi - r sign(grad F) -> r_type.
"""
import sys, math, time, json
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from chaincov import (normalise, prepare, box_value, chain_value, solve, direction_set, projections, width_range,
                      _axes_idx, normal_mask, HALF_PI, TWO_PI)

U = 4.675530093604550951634


# ------------------------------------------------------------------------------------------- (a)
def trivial_box(P, r):
    wlo, whi = width_range(P[:, 2], np.array([0.0]), r)
    b_lo = np.maximum(P[:, 0], P[:, 1]) - r + 0.5 * wlo[0]
    return float(b_lo.max())


def r_cont(P, L, rmax=0.2, it=18, grid_deg=2.0):
    pr = prepare(P, grid_deg=grid_deg, crit=True, dmax=2.3)
    c0, ok0 = box_value(pr, L, 0.0, 0.0, maxsweep=15)
    if c0 <= U:
        return 0.0, c0
    lo, hi = 0.0, rmax
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        v, ok = box_value(pr, L, mid, mid, maxsweep=15)
        if v > U:
            lo = mid
        else:
            hi = mid
    return lo, c0


def r_triv(P, rmax=0.2, it=30):
    if trivial_box(P, 0.0) <= U:
        return 0.0
    lo, hi = 0.0, rmax
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        if trivial_box(P, mid) > U:
            lo = mid
        else:
            hi = mid
    return lo


# ------------------------------------------------------------------------------------------- (b)
def face_dirs(phi):
    """(n, 4) directions of the 4 outer face normals of each square."""
    return (phi[:, None] + HALF_PI * np.arange(4)[None, :]) % TWO_PI


def type_at(P, tol=1e-7):
    """T[j, i, s, f] (s in {0: j, 1: i}) : j is below i along face normal f of square (j if s==0 else i) at P."""
    n = len(P)
    FD = face_dirs(P[:, 2])
    T = np.zeros((n, n, 2, 4), bool)
    c, s_ = np.cos(P[:, 2]), np.sin(P[:, 2])
    ex = np.array([.5, -.5, -.5, .5]); ey = np.array([.5, .5, -.5, -.5])
    VX = P[:, 0, None] + ex[None] * c[:, None] - ey[None] * s_[:, None]
    VY = P[:, 1, None] + ex[None] * s_[:, None] + ey[None] * c[:, None]
    for q in range(n):
        for f in range(4):
            t = FD[q, f]
            pr = np.cos(t) * VX + np.sin(t) * VY          # (n, 4)
            a = pr.min(1); b = pr.max(1)
            gap = a[None, :] - b[:, None]                 # [j, i] = a_i - b_j
            # square q as j (s=0): links q -> i ; as i (s=1): links j -> q
            T[q, :, 0, f] |= gap[q, :] >= -tol
            T[:, q, 1, f] |= gap[:, q] >= -tol
    idx = np.arange(n)
    T[idx, idx] = False
    return T


def typefixed_value(P0, T, phi, L, grid_deg=2.0, bend=True, maxsweep=40, conv=1e-10, eps=1e-12, return_state=False, exact=False):
    """robust DP at angles phi (centres of P0 kept), links = types T along rotated face normals, gap >= 0 by type."""
    P = P0.copy(); P[:, 2] = phi
    n = len(P)
    th, neg = direction_set(P, grid_deg=grid_deg, crit=False)
    a, b, w, D = projections(P, th)
    K = len(th)
    FD = face_dirs(phi)
    # map each face-normal direction to its index in th
    kidx = np.searchsorted(th, FD)
    kidx = np.clip(kidx, 0, K - 1)
    km1 = np.clip(kidx - 1, 0, K - 1)
    d0 = np.abs(((th[kidx] - FD) + math.pi) % TWO_PI - math.pi)
    d1 = np.abs(((th[km1] - FD) + math.pi) % TWO_PI - math.pi)
    kk = np.where(d0 <= d1, kidx, km1)
    dd = np.minimum(d0, d1)
    adm = np.zeros((K, n, n), bool)
    for q in range(n):
        for f in range(4):
            if dd[q, f] > 1e-8:
                continue      # direction merged away (should not happen: face normals have priority)
            k = kk[q, f]
            adm[k, q, :] |= T[q, :, 0, f]
            adm[k, :, q] |= T[:, q, 1, f]
    idx = np.arange(n)
    adm[:, idx, idx] = False
    Wt = np.where(adm, np.broadcast_to(w[:, :, None], (K, n, n)), -np.inf)
    cz = D @ P[:, :2].T                                    # centre projections -> topological order
    order = np.argsort(cz, axis=1).astype(np.int64)
    zc = np.ascontiguousarray(P[:, :2])
    res = solve(th, neg, np.ascontiguousarray(Wt), order, w, w, w, zc, float(L), bool(bend), True, _axes_idx(th),
                maxsweep, eps, conv, bool(exact), 1e-6)
    if return_state:
        return float(res[0]), res, th
    return float(res[0])


def r_type(P, L, h=1e-4, rmax=0.3, it=14, grid_deg=2.0):
    T = type_at(P)
    phi0 = P[:, 2].copy()
    F0 = typefixed_value(P, T, phi0, L, grid_deg)
    out = dict(F0=F0)
    if F0 <= U:
        out.update(r1=0.0, r_type=0.0, gnorm=float('nan'), nact=0)
        return out
    n = len(P)
    g = np.zeros(n)
    for s in range(n):
        e = np.zeros(n); e[s] = h
        g[s] = (typefixed_value(P, T, phi0 + e, L, grid_deg) - typefixed_value(P, T, phi0 - e, L, grid_deg)) / (2 * h)
    gn = float(np.abs(g).sum())
    r1 = (F0 - U) / gn if gn > 1e-12 else rmax
    sg = np.sign(g)
    # bisection along the sign corner (the first-order worst corner of the max-norm box)
    lo, hi = 0.0, min(rmax, 4.0 * r1)
    if typefixed_value(P, T, phi0 - hi * sg, L, grid_deg) > U:
        lo = hi
    else:
        for _ in range(it):
            mid = 0.5 * (lo + hi)
            if typefixed_value(P, T, phi0 - mid * sg, L, grid_deg) > U:
                lo = mid
            else:
                hi = mid
    out.update(r1=float(r1), r_type=float(lo), gnorm=gn, nact=int((np.abs(g) > 1e-6).sum()), grad=g.tolist())
    return out


def r_type_sampled(P, L, h=1e-4, nsamp=12, seed=0, grid_deg=2.0, rmax=0.2, it=10):
    """type-fixed angle box (max-norm, radius r rad; positions free, used SAT separations fixed).
    r1     : first-order radius (F0-U)/||grad F||_1 (central differences, step h) -- meaningful where F is smooth;
             pessimistic where F is V-shaped (local minimum at phi0, as at KKT points).
    r_samp : bisection on r in [0, rmax] with the SAMPLED minimum of F over the box (sign corner, nsamp random corners,
             nsamp//2 random interior points, +-r on the steepest angle) > U.  Optimistic (sampling), FLOAT.
    also returns dF_min(r) at r = 1e-3 and 1e-2 rad (sampled min of F - F0)."""
    rng = np.random.default_rng(seed)
    T = type_at(P)
    phi0 = P[:, 2].copy()
    F0 = typefixed_value(P, T, phi0, L, grid_deg)
    out = dict(F0=F0)
    n = len(P)
    g = np.zeros(n)
    for s in range(n):
        e = np.zeros(n); e[s] = h
        g[s] = (typefixed_value(P, T, phi0 + e, L, grid_deg) - typefixed_value(P, T, phi0 - e, L, grid_deg)) / (2 * h)
    gn = float(np.abs(g).sum())
    sg = np.sign(g)
    smax = int(np.argmax(np.abs(g)))
    ex = np.zeros(n); ex[smax] = 1.0
    dirs = [-sg, ex, -ex] + [rng.choice([-1.0, 1.0], n) for _ in range(nsamp)] + [rng.uniform(-1, 1, n) for _ in range(nsamp // 2)]

    def fmin(r):
        return min(typefixed_value(P, T, phi0 + r * dvec, L, grid_deg) for dvec in dirs)
    d3 = fmin(1e-3) - F0
    d2 = fmin(1e-2) - F0
    if F0 <= U:
        out.update(r1=0.0, r_samp=0.0, gnorm=gn, nact=int((np.abs(g) > 1e-6).sum()), dF3=d3, dF2=d2)
        return out
    r1 = (F0 - U) / gn if gn > 1e-12 else rmax
    lo, hi = 0.0, rmax
    if fmin(hi) > U:
        lo = hi
    else:
        for _ in range(it):
            mid = np.sqrt(max(lo, 1e-5) * hi) if lo < 1e-5 else 0.5 * (lo + hi)
            if fmin(mid) > U:
                lo = mid
            else:
                hi = mid
    out.update(r1=float(min(r1, rmax)), r_samp=float(lo), gnorm=gn, nact=int((np.abs(g) > 1e-6).sum()), dF3=d3, dF2=d2)
    return out


def angle_groups(P, tol_deg=0.5):
    """clusters of phi mod 90 deg (wrap-around); returns list of index arrays, axis group first (may be empty)."""
    a = np.degrees(P[:, 2]) % 90.0
    ax = np.where(np.minimum(a, 90.0 - a) < tol_deg)[0]
    rest = [i for i in range(len(P)) if i not in set(ax)]
    rest = sorted(rest, key=lambda i: a[i])
    groups = []
    for i in rest:
        if groups and a[i] - a[groups[-1][-1]] <= tol_deg:
            groups[-1].append(i)
        else:
            groups.append([i])
    return [np.array(ax, int)] + [np.array(g, int) for g in groups]


def r_collective(P, L, h=1e-4, rmax=0.2, it=12, grid_deg=2.0, T=None):
    """type-fixed angle box restricted to COLLECTIVE rotations of the tilted angle groups (each group rotates
    rigidly; axis squares fixed).  gc = central-difference gradient in group space; r_c1 = (F0-U)/||gc||_1;
    r_coll = bisection along the collective sign corner -sum sign(gc_g) e_g (FLOAT)."""
    if T is None:
        T = type_at(P)
    phi0 = P[:, 2].copy()
    F0 = typefixed_value(P, T, phi0, L, grid_deg)
    grps = angle_groups(P)[1:]
    E = []
    for g in grps:
        e = np.zeros(len(P)); e[g] = 1.0; E.append(e)
    gc = np.array([(typefixed_value(P, T, phi0 + h * e, L, grid_deg) - typefixed_value(P, T, phi0 - h * e, L, grid_deg)) / (2 * h) for e in E])
    out = dict(F0=F0, ngroups=len(grps), gc=gc.tolist(), sizes=[len(g) for g in grps])
    if F0 <= U or len(E) == 0:
        out.update(r_c1=0.0 if F0 <= U else rmax, r_coll=0.0 if F0 <= U else rmax)
        return out
    gn = float(np.abs(gc).sum())
    r_c1 = (F0 - U) / gn if gn > 1e-12 else rmax
    dvec = -sum(np.sign(gc[k]) * E[k] for k in range(len(E)))
    lo, hi = 0.0, rmax
    if typefixed_value(P, T, phi0 + hi * dvec, L, grid_deg) > U:
        lo = hi
    else:
        for _ in range(it):
            mid = np.sqrt(max(lo, 1e-5) * hi) if lo < 1e-5 else 0.5 * (lo + hi)
            if typefixed_value(P, T, phi0 + mid * dvec, L, grid_deg) > U:
                lo = mid
            else:
                hi = mid
    out.update(r_c1=float(min(r_c1, rmax)), r_coll=float(lo))
    return out


def single_normal_types(P, T, tol=1e-9):
    """split T into two one-normal-per-direction variants: when the separating normals of j (s=0) and of i (s=1) coincide
    at P (same direction), variant A keeps only j's normal, variant B only i's.  A node of the covering fixes ONE SAT
    witness per pair, so the bound of such a node is >= min(F_A, F_B) only if ... (heuristic worst branch)."""
    FD = face_dirs(P[:, 2])
    n = len(P)
    TA = T.copy(); TB = T.copy()
    for j in range(n):
        for i in range(n):
            if i == j:
                continue
            for f in range(4):
                if not T[j, i, 0, f]:
                    continue
                for f2 in range(4):
                    if T[j, i, 1, f2]:
                        dd = abs(((FD[j, f] - FD[i, f2]) + math.pi) % TWO_PI - math.pi)
                        if dd < tol:
                            TA[j, i, 1, f2] = False
                            TB[j, i, 0, f] = False
    return TA, TB


def r_type_scan(P, L, seed=0, grid_deg=2.0, rmin=1e-5, rmax=0.2, fac=3.0, nbis=5, ncorner=4, nint=2):
    """type-fixed angle box, conservative w.r.t. the shared-normal ambiguity (value = min over the two one-normal
    variants A/B).  Sample directions: +-each tilted group rotated rigidly, the collective sign corner, the
    individual sign corner, ncorner random corners, nint random interior points.  Upward geometric scan of the
    radius (factor fac) until the sampled minimum is <= U, then nbis bisection steps.  Returns r_type (FLOAT,
    sampling-based: an upper estimate of the true closable radius) and diagnostics."""
    rng = np.random.default_rng(seed)
    n = len(P)
    T = type_at(P)
    TA, TB = single_normal_types(P, T)
    phi0 = P[:, 2].copy()

    def F(phi):
        return min(typefixed_value(P, TA, phi, L, grid_deg), typefixed_value(P, TB, phi, L, grid_deg))
    F0 = F(phi0)
    grps = angle_groups(P)[1:]
    E = []
    for g in grps:
        e = np.zeros(n); e[g] = 1.0; E.append(e)
    h = 1e-4
    gc = np.array([(F(phi0 + h * e) - F(phi0 - h * e)) / (2 * h) for e in E]) if E else np.zeros(0)
    gi = np.array([(F(phi0 + h * np.eye(n)[s]) - F(phi0 - h * np.eye(n)[s])) / (2 * h) for s in range(n)])
    dirs = []
    for e in E:
        dirs += [e, -e]
    if E:
        dirs.append(-sum(np.sign(gc[k]) * E[k] for k in range(len(E))))
    dirs.append(-np.sign(gi))
    dirs += [rng.choice([-1.0, 1.0], n) for _ in range(ncorner)] + [rng.uniform(-1, 1, n) for _ in range(nint)]
    out = dict(F0=F0, ngroups=len(grps), gc_norm=float(np.abs(gc).sum()), gi_norm=float(np.abs(gi).sum()))

    def fmin(r):
        return min(F(phi0 + r * d) for d in dirs)
    if F0 <= U:
        out.update(r_type=0.0, first_bad=0.0)
        return out
    lo, r = 0.0, rmin
    bad = None
    while r <= rmax * (1 + 1e-12):
        if fmin(r) > U:
            lo = r
            r *= fac
        else:
            bad = r
            break
    if bad is None:
        out.update(r_type=float(lo), first_bad=float('inf'))
        return out
    hi = bad
    for _ in range(nbis):
        mid = np.sqrt(lo * hi) if lo > 0 else hi / fac
        if fmin(mid) > U:
            lo = mid
        else:
            hi = mid
    out.update(r_type=float(lo), first_bad=float(hi))
    return out
