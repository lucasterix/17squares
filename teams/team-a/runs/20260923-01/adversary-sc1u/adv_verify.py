#!/usr/bin/env python3
"""adversary-sc1u: own exact leaf verifier for TEAM-A-R02-SC1U.

Written from SAME_CELL.tex only.  Imports nothing from the producer (family-B)
or from sc1-audit.  Standard library, fractions.Fraction only; no float enters
any decision (floats appear only in printed summaries, marked as such).

For one leaf  B = [a1,b1] x [a2,b2]  (u = tan(theta/2)) of cell (k,r) it computes
an exact rational M(B) such that

  for all theta_j with u_j in [a_j,b_j], all z_j in R_j(theta_j) (the
  individual-condition set of SAME_CELL.tex, including for k,r in {1,2} the
  Lemma-2 quadrants), every edge normal n of Q_1 or Q_2 and sigma = +-1:
        c_n - sigma n.(z_1 - z_2) >= M(B),   c_n = 1/2 + W(theta_1-theta_2)/2.

(M(B) = +inf if some R_j^out is empty.)  Enclosures, all proved in PROOFS.md:

 E1 outer region R_j^out (valid for every theta_j of the u-interval):
    X  = [max(wmin/2, ks+fmin/2), min(V-wmin/2, (k+1)s+d-fmin/2)] x (same, r)
    minus the open polygons R (+) int K for the 24 open rectangles R, with the
    common kernel K = c (Q_{theta_a} cap Q_{theta_b}),  c = (1+cos Dth)/2,
    Dth = theta_b - theta_a  (K subset Q_theta for all theta in [theta_a,theta_b]),
    minus (interior cells) the open Lemma-2 quadrants written with wmin.
 E2 exact support: sup of a linear functional over R_j^out is attained at a
    vertex; the vertex set is contained in {corners of X} u {vertices of the
    removed polygons} u {intersections of non-parallel boundary segments};
    candidates are filtered by EXACT membership (closed X, open removed sets).
 E3 normals: n_e(theta) = cos(phi) m + sin(phi) m_perp with m the centre-frame
    normal and phi in [phi_-, phi_+] (0 inside); (cos phi, sin phi) lies in the
    box [min(cos phi_-, cos phi_+), 1] x [sin phi_-, sin phi_+]; a linear
    function of (cos,sin) is maximal at a box corner -> 4 exact functionals.
 E4 c_n >= (1 + Wmin)/2, Wmin = exact min of W over the difference interval
    (=1 if it contains a multiple of pi/2, else min of the two endpoint values;
    W is concave between consecutive multiples of pi/2).
 E5 regime filter: fmax_1 + fmax_2 <= D  (fmax = f(wmin), f decreasing on
    [1, oo)) certifies F <= D on the whole closed leaf.

Usage:  python3 adv_verify.py <k> <r> [outdir]     (one cell, checkpoint JSON)
"""
import sys, os, json, time, hashlib
from fractions import Fraction as Fr

V = Fr(11689, 2500)
SS = Fr(3937, 4000)
DD = V - 4 * SS            # d = 7386/10000
GAM = V - 4                # gamma = 1689/2500
DREG = SS + DD             # D = 34457/20000
UMAX = Fr(41422, 100000)
Q2P = Fr(141421357, 10 ** 8)   # > sqrt(2)
THRESH = Fr(47, 10000)

assert DD == Fr(3693, 5000) and GAM == Fr(1689, 2500) and DREG == Fr(34457, 20000)
assert Q2P * Q2P > 2

SRC = "archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B"


# ---------------------------------------------------------------- basics
def npt(u):
    """(cos theta, sin theta) for theta = 2 atan(u); exact rational."""
    den = 1 + u * u
    return ((1 - u * u) / den, 2 * u / den)


def dot(p, q):
    return p[0] * q[0] + p[1] * q[1]


def cross(p, q):
    return p[0] * q[1] - p[1] * q[0]


def perp(p):
    return (-p[1], p[0])


def fw(w):
    return w - GAM * (w * w - 1)


def wval(n):
    return abs(n[0]) + abs(n[1])


def clip(poly, nrm, b):
    """Sutherland-Hodgman: poly cap {z : nrm.z <= b}; exact; poly as vertex list."""
    out = []
    L = len(poly)
    if L == 0:
        return out
    for i in range(L):
        p = poly[i]
        q = poly[(i + 1) % L]
        vp = b - dot(nrm, p)
        vq = b - dot(nrm, q)
        if vp >= 0:
            out.append(p)
        if (vp > 0 and vq < 0) or (vp < 0 and vq > 0):
            t = vp / (vp - vq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def hull(points):
    """Andrew monotone chain, exact; returns CCW strictly convex vertex list."""
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    lower = []
    for p in pts:
        while len(lower) >= 2 and cross((lower[-1][0] - lower[-2][0], lower[-1][1] - lower[-2][1]),
                                        (p[0] - lower[-2][0], p[1] - lower[-2][1])) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross((upper[-1][0] - upper[-2][0], upper[-1][1] - upper[-2][1]),
                                        (p[0] - upper[-2][0], p[1] - upper[-2][1])) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


# ---------------------------------------------------------------- per u-interval data
class IData:
    __slots__ = ("a", "b", "na", "nb", "nc", "cmin", "sm", "sp", "wmin", "wmax",
                 "fmin", "fmax", "K", "Kbox")


def interval_data(a, b):
    assert a < b and -UMAX <= a and b <= UMAX
    I = IData()
    I.a, I.b = a, b
    na, nb = npt(a), npt(b)
    nc = npt((a + b) / 2)
    I.na, I.nb, I.nc = na, nb, nc
    # phi_- = theta_a - theta_c <= 0 <= phi_+ = theta_b - theta_c ; |phi| < pi/2
    cm, sm = dot(nc, na), cross(nc, na)
    cp, sp = dot(nc, nb), cross(nc, nb)
    assert sm <= 0 <= sp and cm > 0 and cp > 0
    I.cmin, I.sm, I.sp = min(cm, cp), sm, sp
    # theta in (-pi/2, pi/2) on [-UMAX, UMAX] (|u| < 1), so cos > 0.
    assert na[0] > 0 and nb[0] > 0
    if a <= 0 <= b:
        wmin = Fr(1)
    else:
        wmin = min(wval(na), wval(nb))
    pk_pos = (a + 1) ** 2 <= 2 <= (b + 1) ** 2        # sqrt2-1 in [a,b]
    pk_neg = (1 - a) ** 2 >= 2 >= (1 - b) ** 2        # 1-sqrt2 in [a,b]
    wmax = Q2P if (pk_pos or pk_neg) else max(wval(na), wval(nb))
    I.wmin, I.wmax = wmin, wmax
    I.fmin, I.fmax = fw(wmax), fw(wmin)
    # kernel K = c (Q_a cap Q_b)
    half = Fr(1, 2)
    na_p, nb_p = perp(na), perp(nb)
    sq = [((na[0] + na_p[0]) * half, (na[1] + na_p[1]) * half),
          ((-na[0] + na_p[0]) * half, (-na[1] + na_p[1]) * half),
          ((-na[0] - na_p[0]) * half, (-na[1] - na_p[1]) * half),
          ((na[0] - na_p[0]) * half, (na[1] - na_p[1]) * half)]
    poly = sq
    for nrm in (nb, (-nb[0], -nb[1]), nb_p, (-nb_p[0], -nb_p[1])):
        poly = clip(poly, nrm, half)
    c = (1 + dot(na, nb)) / 2
    K = hull([(c * p[0], c * p[1]) for p in poly])
    assert len(K) >= 3
    for v in K:          # K subset Q_a and Q_b (sanity; the proof is in PROOFS.md)
        for nrm in (na, na_p, nb, nb_p):
            assert abs(dot(nrm, v)) <= half
    I.K = K
    I.Kbox = (min(v[0] for v in K), max(v[0] for v in K), min(v[1] for v in K), max(v[1] for v in K))
    return I


# ---------------------------------------------------------------- rectangles of a cell
def band(k):
    return (k * SS + DD, (k + 1) * SS)


def window(i):
    return (i + GAM, Fr(i + 1))


def rectangles(k, r):
    rects = []
    for kp in range(4):
        if kp == k:
            continue
        for i in range(4):
            rects.append((band(kp), window(i)))
    for l in range(4):
        if l == r:
            continue
        for i in range(4):
            rects.append((window(i), band(l)))
    assert len(rects) == 24
    return rects


# ---------------------------------------------------------------- outer region
def region_points(k, r, I, use_rects=True, use_quads=True):
    """Exact hull vertices of R^out (list), [] if R^out is empty."""
    xlo = max(I.wmin / 2, k * SS + I.fmin / 2)
    xhi = min(V - I.wmin / 2, (k + 1) * SS + DD - I.fmin / 2)
    ylo = max(I.wmin / 2, r * SS + I.fmin / 2)
    yhi = min(V - I.wmin / 2, (r + 1) * SS + DD - I.fmin / 2)
    if xlo > xhi or ylo > yhi:
        return []
    Xc = [(xlo, ylo), (xhi, ylo), (xhi, yhi), (xlo, yhi)]
    removed = []   # list of CCW convex polygons (their interiors are removed)
    if use_rects:
        kx0, kx1, ky0, ky1 = I.Kbox
        for (x0, x1), (y0, y1) in rectangles(k, r):
            # open bbox of R (+) int K must meet closed X, otherwise irrelevant
            if not (x0 + kx0 < xhi and x1 + kx1 > xlo and y0 + ky0 < yhi and y1 + ky1 > ylo):
                continue
            pts = []
            for cx in (x0, x1):
                for cy in (y0, y1):
                    for v in I.K:
                        pts.append((cx + v[0], cy + v[1]))
            removed.append(hull(pts))
    if use_quads and k in (1, 2) and r in (1, 2):
        big_hi = V + 1
        big_lo = Fr(-1)
        ax_hi = (k + 1) * SS + DD - I.wmin / 2   # x > ax_hi
        ax_lo = k * SS + I.wmin / 2               # x < ax_lo
        ay_hi = (r + 1) * SS + DD - I.wmin / 2
        ay_lo = r * SS + I.wmin / 2
        for (x0, x1) in ((ax_hi, big_hi), (big_lo, ax_lo)):
            for (y0, y1) in ((ay_hi, big_hi), (big_lo, ay_lo)):
                removed.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    # boundary segments
    segs = []
    for i in range(4):
        segs.append((Xc[i], Xc[(i + 1) % 4]))
    cands = list(Xc)
    for P in removed:
        L = len(P)
        for i in range(L):
            segs.append((P[i], P[(i + 1) % L]))
            cands.append(P[i])
    # segment bounding boxes
    sb = [(min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1])) for p, q in segs]
    ns = len(segs)
    for i in range(ns):
        p, q = segs[i]
        bi = sb[i]
        dpx, dpy = q[0] - p[0], q[1] - p[1]
        for j in range(i + 1, ns):
            bj = sb[j]
            if bi[1] < bj[0] or bj[1] < bi[0] or bi[3] < bj[2] or bj[3] < bi[2]:
                continue
            r0, r1 = segs[j]
            dqx, dqy = r1[0] - r0[0], r1[1] - r0[1]
            den = dpx * dqy - dpy * dqx
            if den == 0:
                continue          # parallel: endpoints are already candidates
            wx, wy = r0[0] - p[0], r0[1] - p[1]
            t = (wx * dqy - wy * dqx) / den
            if t < 0 or t > 1:
                continue
            u = (wx * dpy - wy * dpx) / den
            if u < 0 or u > 1:
                continue
            cands.append((p[0] + t * dpx, p[1] + t * dpy))
    # exact membership: closed X, not in any open removed polygon
    rem = []
    for P in removed:
        L = len(P)
        edges = [(P[i], (P[(i + 1) % L][0] - P[i][0], P[(i + 1) % L][1] - P[i][1])) for i in range(L)]
        bx = (min(v[0] for v in P), max(v[0] for v in P), min(v[1] for v in P), max(v[1] for v in P))
        rem.append((bx, edges))
    good = []
    for z in set(cands):
        if not (xlo <= z[0] <= xhi and ylo <= z[1] <= yhi):
            continue
        inside_some = False
        for bx, edges in rem:
            if not (bx[0] < z[0] < bx[1] and bx[2] < z[1] < bx[3]):
                continue
            ok = True
            for p, e in edges:
                if e[0] * (z[1] - p[1]) - e[1] * (z[0] - p[0]) <= 0:
                    ok = False
                    break
            if ok:
                inside_some = True
                break
        if not inside_some:
            good.append(z)
    H = hull(good)
    # the support values are read off H: assert that H really contains every
    # surviving candidate (so max over H = max over all members of R^out found)
    Hs = set(H)
    L = len(H)
    for z in good:
        if z in Hs:
            continue
        if L >= 3:
            assert all(cross((H[(i + 1) % L][0] - H[i][0], H[(i + 1) % L][1] - H[i][1]),
                             (z[0] - H[i][0], z[1] - H[i][1])) >= 0 for i in range(L))
        else:
            assert L == 2 and cross((H[1][0] - H[0][0], H[1][1] - H[0][1]), (z[0] - H[0][0], z[1] - H[0][1])) == 0
    return H


# ---------------------------------------------------------------- leaf margin
def functionals(I):
    """For the 2 base rotations e=0,1 of the square's normal: the 4 exact functionals
    covering n_e(theta), theta in the interval (E3).  e=2,3 are the negatives."""
    out = []
    m0 = I.nc
    for m in (m0, perp(m0)):
        mp = perp(m)
        fl = []
        for C in (I.cmin, Fr(1)):
            for S in (I.sm, I.sp):
                fl.append((C * m[0] + S * mp[0], C * m[1] + S * mp[1]))
        out.append(fl)
    return out


def wmin_diff(I1, I2):
    """Exact min of W(theta1 - theta2) over the box (E4)."""
    # Delta_- = theta1_a - theta2_b, Delta_+ = theta1_b - theta2_a, both in (-pi, pi)
    cm, sm = dot(I1.na, I2.nb), cross(I2.nb, I1.na)
    cp, sp = dot(I1.nb, I2.na), cross(I2.na, I1.nb)
    contains_zero = (sm <= 0 <= sp)
    contains_p = (sp > 0 and cp <= 0)      # Delta_+ >= pi/2
    contains_m = (sm < 0 and cm <= 0)      # Delta_- <= -pi/2
    if contains_zero or contains_p or contains_m:
        return Fr(1)
    return min(abs(cm) + abs(sm), abs(cp) + abs(sp))


def leaf_margin(H1, H2, I1, I2):
    if not H1 or not H2:
        return None
    cmin = (1 + wmin_diff(I1, I2)) / 2
    worst = None
    for I in (I1, I2):
        for fl in functionals(I):
            bpos = None
            bneg = None
            for (lx, ly) in fl:
                v1 = [lx * p[0] + ly * p[1] for p in H1]
                v2 = [lx * p[0] + ly * p[1] for p in H2]
                pos = max(v1) - min(v2)     # sigma = +1 : l.(z1 - z2)
                neg = max(v2) - min(v1)     # sigma = -1 : -l.(z1 - z2)
                bpos = pos if bpos is None or pos > bpos else bpos
                bneg = neg if bneg is None or neg > bneg else bneg
            for bb in (bpos, bneg):
                mg = cmin - bb
                if worst is None or mg < worst:
                    worst = mg
    return worst


# ---------------------------------------------------------------- driver
def floor_dec(x, digits=12):
    q = 10 ** digits
    n = (x.numerator * q) // x.denominator
    return Fr(n, q)


def run_cell(k, r, outdir):
    fn = os.path.join(SRC, "cert_k%dr%d.jsonl" % (k, r))
    raw = open(fn, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    leaves = [json.loads(l) for l in raw.decode().splitlines() if l.strip()]
    t0 = time.time()
    icache, hcache = {}, {}

    def get(a, b):
        key = (a, b)
        if key not in icache:
            I = interval_data(Fr(a), Fr(b))
            icache[key] = I
            hcache[key] = region_points(k, r, I)
        return icache[key], hcache[key]

    n_ok = n_fled = n_empty = 0
    mism = []
    fails = []
    minm = None
    argmin = None
    margins = []
    for idx, L in enumerate(leaves):
        assert L["k"] == k and L["r"] == r
        I1, H1 = get(*L["u1"])
        I2, H2 = get(*L["u2"])
        if I1.fmax + I2.fmax <= DREG:
            n_fled += 1
            mine = "F<=D"
        else:
            m = leaf_margin(H1, H2, I1, I2)
            if m is None:
                n_empty += 1
                mine = "EMPTY"
            else:
                mine = "OK" if m >= THRESH else "BELOW"
                if m >= THRESH:
                    n_ok += 1
                else:
                    fails.append((idx, str(floor_dec(m)), L["u1"], L["u2"]))
                margins.append((m, idx))
                if minm is None or m < minm:
                    minm, argmin = m, idx
        # consistency with the file's status (information only)
        if L["status"] == "F<=D" and mine != "F<=D":
            mism.append((idx, L["status"], mine))
        if L["status"] == "OK" and mine == "F<=D":
            mism.append((idx, L["status"], mine))
    margins.sort()
    near = [{"idx": i, "u1": leaves[i]["u1"], "u2": leaves[i]["u2"],
             "margin_floor12": str(floor_dec(m)), "margin_float_eye": float(m)} for m, i in margins[:12]]
    res = {
        "cell": [k, r], "file": fn, "sha256": sha, "leaves": len(leaves),
        "certified_margin_ge_47e-4": n_ok, "certified_F_le_D": n_fled, "empty_region": n_empty,
        "below_threshold": len(fails), "below_list": fails[:50],
        "status_mismatches_vs_file": mism[:50], "n_status_mismatches": len(mism),
        "min_margin_floor12": (str(floor_dec(minm)) if minm is not None else None),
        "min_margin_ge_47e-4_exact": (minm >= THRESH if minm is not None else None),
        "min_margin_exact_num_digits": (len(str(minm.numerator)) if minm is not None else None),
        "min_margin_exact": (str(minm) if minm is not None else None),
        "argmin_idx": argmin, "argmin_leaf": (leaves[argmin] if argmin is not None else None),
        "near_minimal_12": near,
        "distinct_intervals": len(icache),
        "seconds": round(time.time() - t0, 1),
    }
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "cell_k%dr%d.json" % (k, r)), "w") as fh:
        json.dump(res, fh, indent=1)
    print("cell (%d,%d): leaves %d, margin>=47/10000 %d, F<=D %d, empty %d, BELOW %d, mism %d, min %s, %.0fs"
          % (k, r, len(leaves), n_ok, n_fled, n_empty, len(fails), len(mism),
             res["min_margin_floor12"], time.time() - t0))
    return res


if __name__ == "__main__":
    k, r = int(sys.argv[1]), int(sys.argv[2])
    outdir = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    run_cell(k, r, outdir)
