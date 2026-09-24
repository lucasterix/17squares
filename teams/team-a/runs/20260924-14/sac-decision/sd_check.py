"""sd_check.py -- exact checks for the sac-decision worker (Team A run 20260924-14, task A-20260924-015).

Own code, Python standard library, fractions.Fraction only.  No float enters any decision; decimals are
printed for reading only.  No producer or auditor code is imported.  Never run with python -O.

Parts
  P1  Lemma BS (b-sign): all four edge normals of one frame share w and b, and sign(b) = -sign(signed tilt).
  P2  SAC17 versus Lemma ATC: with ALL ten near-axis angles 0, the only overlapping pairs are (3,15), (7,15);
      the ATC cross of square 15 (union of its chords on lines through its open core) misses squares 3 and 7
      with margins far above 6*rho; every square is contained.  Hence every conclusion of Lemma ATC holds
      uniformly on the SAC17 rho-domain while SHARED-ANGLE excludes it.
  P3  si12 (0102,0102) constants at the pilot tilt point and strip: w, |b|, the monotone margin of Theorem 2,
      a rational bracket for m_crit, the slab ceilings eta_max (obstacle-owned) and (s/2) eps (vertex), Fix width.
  P4  Own eight-branch common-sine kernel (fixed poses) with rational cosine contraction; controls
      (Prop. 3 fixture, SAC17 {3,7} two passes, E1V retention of t = 0), and the fixture VS3: two T squares
      of the SAME sign class (-,-) at the pilot tilt m0, each pair exactly realizable, no common angle
      (kernel empty), obstacle-owned rows silent (same b sign), only moving-owned branches survive.
  P5  Lemma VS / signed-ATC identity on the fixture: the moving-owned row at an obstacle point on a line
      through the open core equals the signed ATC chord inequality on that line (exact, at sample angles).

Replay (from this directory):  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 sd_check.py
Expected last line:            SAC-DECISION EXACT CHECKS PASS <N>   (N printed; see REPORT)
"""
import hashlib
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
EPS = Fr(1, 64)
CSTAR = 1 - EPS * EPS / 2          # 8191/8192 <= cos(alpha) for |alpha| <= eps
V = Fr(11689, 2500)
SCORE = Fr(3937, 4000)             # core side s
DFIX = V - 4 * SCORE               # d = 3693/5000 (Fix range width)
HALF = Fr(1, 2)
RHO17 = Fr(1, 10 ** 8)
NCHECK = [0]
RESULTS = {}


def check(cond, msg):
    NCHECK[0] += 1
    if not cond:
        print("FAIL:", msg)
        sys.exit(1)


def sha256(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def J(v):
    return (-v[1], v[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def sgn(x):
    return (x > 0) - (x < 0)


def wb(n):
    """w(n), b(n) of SHARED_ANGLE.tex Section 2 (n with no zero coordinate)."""
    assert n[0] != 0 and n[1] != 0
    return abs(n[0]) + abs(n[1]), n[1] * sgn(n[0]) - n[0] * sgn(n[1])


def frame_from_m(m, sigma):
    m = Fr(m)
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return (c, sigma * a)


class Rect:
    """Closed rectangle: centre p, unit frame u (exact), half-sides (hu, hv) along u and Ju."""

    def __init__(self, p, u, hu, hv):
        self.p = (Fr(p[0]), Fr(p[1]))
        self.u = (Fr(u[0]), Fr(u[1]))
        assert self.u[0] ** 2 + self.u[1] ** 2 == 1, "frame not unit"
        self.hu, self.hv = Fr(hu), Fr(hv)

    def support(self, n):
        return self.hu * abs(dot(n, self.u)) + self.hv * abs(dot(n, J(self.u)))

    def normals(self):
        return [self.u, J(self.u)]

    def vertices(self):
        u, v = self.u, J(self.u)
        out = []
        for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            out.append((self.p[0] + a * self.hu * u[0] + b * self.hv * v[0],
                        self.p[1] + a * self.hu * u[1] + b * self.hv * v[1]))
        return out


def unit_sq(p, u, side=1):
    return Rect(p, u, Fr(side) / 2, Fr(side) / 2)


def sat_margin(A, B):
    """max over edge normals n (all unit) of |<n, pB - pA>| - hA(n) - hB(n).
    Interiors are disjoint iff this is >= 0 (separating axis theorem for convex polygons)."""
    d = (B.p[0] - A.p[0], B.p[1] - A.p[1])
    best = None
    for n in A.normals() + B.normals():
        val = abs(dot(n, d)) - A.support(n) - B.support(n)
        best = val if best is None else max(best, val)
    return best


def wall_margin(R, L=V):
    return min(min(x, y, L - x, L - y) for (x, y) in R.vertices())


# ----------------------------------------------------------------------------------------------------------------
def part1():
    print("P1  Lemma BS (b-sign) on exact frames")
    C = Fr(320868544865, 501219115393)
    S = Fr(385050618168, 501219115393)
    P = Fr(376373021103, 468959811665)
    Q = Fr(279761780704, 468959811665)
    m0 = Fr(497689, 1280000)
    frames = {"SAC17 F=(C,S)": (C, S), "SAC17 H=(P,Q)": (P, Q),
              "si12 m0 sign -": frame_from_m(m0, -1), "si12 m0 sign +": frame_from_m(m0, 1),
              "Prop3 (4/5,3/5)": (Fr(4, 5), Fr(3, 5)), "Prop3 (4/5,-3/5)": (Fr(4, 5), Fr(-3, 5))}
    rows = {}
    for name, u in frames.items():
        check(u[0] ** 2 + u[1] ** 2 == 1, "unit frame " + name)
        ns = [u, J(u), (-u[0], -u[1]), (-J(u)[0], -J(u)[1])]
        vals = [wb(n) for n in ns]
        check(all(v == vals[0] for v in vals), "w,b invariant under J and -1: " + name)
        # representative with c > |s| (signed tilt in (-pi/4, pi/4)); its sign is the tilt sign
        rep = [n for n in ns if n[0] > abs(n[1])]
        check(len(rep) == 1, "unique representative " + name)
        theta_sign = sgn(rep[0][1])
        w, b = vals[0]
        check(sgn(b) == -theta_sign, "sign(b) = -sign(signed tilt) " + name)
        check(w == rep[0][0] + abs(rep[0][1]) and abs(b) == rep[0][0] - abs(rep[0][1]), "w=c+|s|, |b|=c-|s| " + name)
        rows[name] = {"signed_tilt_sign": theta_sign, "w": str(w), "b": str(b), "b_float": float(b),
                      "theorem2_demand_sign_of_alpha": theta_sign}
        print("   %-18s tilt sign %+d  b=%+.6f  -> Theorem 2 demand sign(alpha)=%+d" % (name, theta_sign, float(b), theta_sign))
    # SAC17 consistency with the audited demands: obstacle 3 (F) forces alpha<0, obstacle 7 (H) forces alpha>0
    check(rows["SAC17 F=(C,S)"]["theorem2_demand_sign_of_alpha"] == -1, "F demand negative")
    check(rows["SAC17 H=(P,Q)"]["theorem2_demand_sign_of_alpha"] == 1, "H demand positive")
    check(rows["si12 m0 sign -"]["theorem2_demand_sign_of_alpha"] == rows["si12 m0 sign -"]["signed_tilt_sign"] == -1,
          "si12 (-) demand negative")
    RESULTS["P1_bsign"] = rows


# ----------------------------------------------------------------------------------------------------------------
def load_sac17():
    path = os.path.join(HERE, "inputs", "SAC17_POSES.json")
    check(sha256(path) == "d8223b645c64e4d0a77203fb4222e47485cdb0da20d73bf14286acf7e333834f", "SAC17 sha256")
    with open(path) as fh:
        d = json.load(fh)
    sq = [(Fr(r["x"]), Fr(r["y"]), Fr(r["cos"]), Fr(r["sin"])) for r in d["squares"]]
    return d, sq


def part2():
    print("P2  SAC17 with all ten near-axis angles 0 versus Lemma ATC")
    d, sq = load_sac17()
    check(Fr(d["L"]) == V and Fr(d["epsilon"]) == EPS and Fr(d["uniform_coordinate_and_frame_radius"]) == RHO17,
          "SAC17 header")
    near = set(d["near_indices"])
    check(len(sq) == 17 and len(near) == 10, "17 squares, 10 near-axis")
    for i in near:
        check(sq[i][2] == 1 and sq[i][3] == 0, "near-axis reference angle 0")
    R = [unit_sq((x, y), (c, s)) for (x, y, c, s) in sq]
    bad, minpos = [], None
    for i in range(17):
        for j in range(i + 1, 17):
            mg = sat_margin(R[i], R[j])
            if mg < 0:
                bad.append((i, j, mg))
            else:
                minpos = mg if minpos is None else min(minpos, mg)
    check([(i, j) for (i, j, _) in bad] == [(3, 15), (7, 15)], "exactly (3,15),(7,15) overlap at all angles 0")
    check(minpos > 6 * RHO17, "all other pairs separated by > 6 rho at angles 0")
    wm = min(wall_margin(r) for r in R)
    check(wm > 2 * RHO17, "containment margin > 2 rho at angles 0")
    a = (sq[15][0], sq[15][1])
    cross_v = Rect(a, (1, 0), SCORE / 2, HALF)       # union of chords on vertical lines |x - a_x| < s/2
    cross_h = Rect(a, (1, 0), HALF, SCORE / 2)       # union of chords on horizontal lines |y - a_y| < s/2
    cm = {}
    for k in (3, 7):
        for nm, cr in (("vertical-line chords", cross_v), ("horizontal-line chords", cross_h)):
            mg = sat_margin(cr, R[k])
            cm["15_%s_vs_%d" % (nm.split('-')[0], k)] = (str(mg), float(mg))
            check(mg > 6 * RHO17, "ATC cross of 15 misses square %d (%s)" % (k, nm))
    # closed-form check of the obstacle-3 margins: S(1-s)/2 - eta and C(1-s)/2 - eta along n3 = (S,-C)
    C, S = sq[3][2], sq[3][3]
    eta = Fr(1, 10 ** 6)
    n3 = (S, -C)
    d3 = (sq[3][0] - a[0], sq[3][1] - a[1])
    check(dot(n3, d3) == (1 + C + S) / 2 - eta, "defining equation of centre 15 (obstacle 3)")
    along_v = dot(n3, d3) - cross_v.support(n3) - HALF
    along_h = dot(n3, d3) - cross_h.support(n3) - HALF
    check(along_v == S * (1 - SCORE) / 2 - eta and along_h == C * (1 - SCORE) / 2 - eta, "closed-form corner margins")
    print("   overlapping pairs at angles 0: %s (margins %s)" % ([(i, j) for i, j, _ in bad],
                                                                   ["%.3e" % float(m) for _, _, m in bad]))
    print("   min other pair margin %.4e, min wall margin %.4e (> 6 rho, 2 rho)" % (float(minpos), float(wm)))
    for k, v in cm.items():
        print("   %-34s margin %.6f" % (k, v[1]))
    RESULTS["P2_sac17_atc"] = {"overlapping_pairs_at_angle0": [(i, j, str(m)) for i, j, m in bad],
                               "min_other_pair_margin": str(minpos), "min_wall_margin": str(wm),
                               "cross_margins": cm,
                               "closed_form": {"n3_vertical": "S(1-s)/2-eta", "n3_horizontal": "C(1-s)/2-eta"}}
    return sq


# ----------------------------------------------------------------------------------------------------------------
def part3():
    print("P3  si12 (0102,0102) constants for Theorem 2 at the pilot tilt point and strip; slab ceilings")
    m0 = Fr(497689, 1280000)
    m_lo = m0 - Fr(1, 32)
    out = {}

    def consts(m):
        c = (1 - m * m) / (1 + m * m)
        a = 2 * m / (1 + m * m)
        w, bb = c + a, c - a          # w and |b| of every edge normal of a frame of tilt in (0, pi/4]
        mono = bb * CSTAR - w * EPS   # Theorem 2 hypothesis |b| c* > w eps
        # slab ceiling: if h_A(n) <= g (valid branch) then g >= (w c* - |b| eps)/2 (corner bound), so a strict
        # deficit w/2 - g of an individually feasible configuration is at most eta_max
        eta_max = (w * (1 - CSTAR) + bb * EPS) / 2
        return w, bb, mono, eta_max

    for name, m in (("m_lo = m0-1/32", m_lo), ("m0", m0)):
        w, bb, mono, eta_max = consts(m)
        out[name] = {"m": str(m), "w": float(w), "abs_b": float(bb), "monotone_margin": str(mono),
                     "eta_max": str(eta_max), "eta_max_float": float(eta_max)}
        check(mono > 0, "Theorem 2 monotone hypothesis holds at " + name)
        print("   %-15s w=%.6f |b|=%.6f mono=%.6f obstacle-owned slab ceiling eta_max=%.3e" % (
            name, float(w), float(bb), float(mono), float(eta_max)))
    # m_crit: f(m) = (c*-eps) - 2m(c*+eps) - m^2(c*-eps); Theorem 2 hypothesis <=> f(m) > 0 (m in (0, sqrt2-1])
    def f(m):
        return (CSTAR - EPS) - 2 * m * (CSTAR + EPS) - m * m * (CSTAR - EPS)
    lo, hi = Fr(40, 100), Fr(41, 100)
    check(f(lo) > 0 > f(hi), "bracket start")
    for _ in range(40):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    # the hypothesis fails for all m >= hi on (0, sqrt2 - 1]: f is decreasing for m > 0
    check(f(hi) <= 0 < f(lo), "m_crit bracket")
    out["m_crit_bracket"] = [str(lo), str(hi), float(lo)]
    j_crit = (lo - m_lo) * 256
    print("   Theorem 2 hypothesis fails for m >= %.8f (pilot tilt interval index about %.2f of 0..14)" % (
        float(hi), float(j_crit)))
    # eta_max is decreasing in the tilt (proof in REPORT); information check on a rational grid of the strip
    grid = [m_lo + (Fr(41422, 100000) - m_lo) * Fr(k, 64) for k in range(65)]
    vals = [consts(m)[3] for m in grid if f(m) > 0]
    check(all(vals[k] > vals[k + 1] for k in range(len(vals) - 1)), "eta_max decreasing on the strip grid")
    vert = SCORE / 2 * EPS          # moving-owned (vertex) slab ceiling on a core line: zeta <= |Y| sin eps < (s/2) eps
    out["vertex_slab_ceiling_core_line"] = str(vert)
    out["fix_width_d"] = str(DFIX)
    out["slab_over_fix_width"] = {"obstacle_owned_at_m_lo": float(consts(m_lo)[3] / DFIX),
                                  "vertex_on_core_line": float(vert / DFIX)}
    check(consts(m_lo)[3] / DFIX < Fr(1, 600) and vert / DFIX < Fr(1, 90), "slabs are thin relative to Fix width")
    print("   vertex slab ceiling (s/2) eps = %.6f; Fix width d = %.4f; slab/d = %.5f (obstacle, m_lo), %.5f (vertex)" % (
        float(vert), float(DFIX), float(consts(m_lo)[3] / DFIX), float(vert / DFIX)))
    RESULTS["P3_si12_constants"] = out


# ----------------------------------------------------------------------------------------------------------------
# Eight-branch common-sine kernel (SHARED_ANGLE.tex Section 3), own implementation.
def row_interval(A0, B0, D0, c, T):
    """necessary relaxation of A0 cos + B0 sin + D0 >= 0 with c <= cos <= 1, t = sin in [-T, T]."""
    k = D0 + (A0 if A0 >= 0 else A0 * c)
    lo, hi = -T, T
    if B0 > 0:
        lo = max(lo, -k / B0)
    elif B0 < 0:
        hi = min(hi, k / (-B0))
    elif k < 0:
        return None
    return (lo, hi) if lo <= hi else None


def branch_intervals(a, P, c, T):
    """list of (label, interval) for the eight branches of moving unit square at centre a vs fixed obstacle P."""
    out = []
    u = P.u
    for lab, n in (("O+u", u), ("O-u", (-u[0], -u[1])), ("O+Ju", J(u)), ("O-Ju", (-J(u)[0], -J(u)[1]))):
        iv = (-T, T)
        D0 = dot(n, (P.p[0] - a[0], P.p[1] - a[1])) - P.support(n)
        for v in ((HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF)):
            r = row_interval(-dot(n, v), -dot(n, J(v)), D0, c, T)
            if r is None:
                iv = None
                break
            iv = (max(iv[0], r[0]), min(iv[1], r[1]))
            if iv[0] > iv[1]:
                iv = None
                break
        out.append((lab, iv))
    for lab, n0 in (("M+x", (1, 0)), ("M-x", (-1, 0)), ("M+y", (0, 1)), ("M-y", (0, -1))):
        iv = (-T, T)
        for z in P.vertices():
            zz = (z[0] - a[0], z[1] - a[1])
            r = row_interval(dot(n0, zz), dot(J(n0), zz), -HALF, c, T)
            if r is None:
                iv = None
                break
            iv = (max(iv[0], r[0]), min(iv[1], r[1]))
            if iv[0] > iv[1]:
                iv = None
                break
        out.append((lab, iv))
    return out


def union(ivs):
    ivs = sorted(iv for iv in ivs if iv is not None)
    out = []
    for lo, hi in ivs:
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def intersect(A, B):
    out = []
    for (a0, a1) in A:
        for (b0, b1) in B:
            lo, hi = max(a0, b0), min(a1, b1)
            if lo <= hi:
                out.append((lo, hi))
    return union(out)


def kernel(a, obstacles, passes=6):
    """returns list of passes: each pass the set S (list of closed intervals) and the cosine floor used."""
    c, T = CSTAR, EPS
    Sset = [(-EPS, EPS)]
    hist = []
    for _ in range(passes):
        cur = Sset
        for P in obstacles:
            U = union(iv for (_, iv) in branch_intervals(a, P, c, T))
            cur = intersect(cur, U)
            if not cur:
                break
        hist.append((cur, c))
        if not cur:
            break
        T = max(max(abs(lo), abs(hi)) for (lo, hi) in cur)
        cnew = max(c, 1 - T * T / (1 + c))
        if cnew == c and cur == Sset:
            break
        c, Sset = cnew, cur
    return hist


def part4(sq17):
    print("P4  own eight-branch kernel: controls and the same-sign fixture VS3")
    res = {}
    # control (i): Prop. 3 reference (expected: empty at pass 1)
    c5, s5, Dp = Fr(4, 5), Fr(3, 5), Fr(1199, 1000)
    obs = [unit_sq((Dp * c5, Dp * s5), (c5, s5)), unit_sq((-Dp * c5, Dp * s5), (c5, -s5))]
    h = kernel((Fr(0), Fr(0)), obs)
    check(len(h) == 1 and h[0][0] == [], "Prop.3 reference empty at pass 1")
    res["prop3_passes_to_empty"] = len(h)
    # control (ii): SAC17, square 15 against {3,7}: pass 1 nonempty with the audited outer interval, pass 2 empty
    R = [unit_sq((x, y), (c, s)) for (x, y, c, s) in sq17]
    a15 = R[15].p
    h = kernel(a15, [R[3], R[7]])
    check(len(h) == 2 and h[0][0] != [] and h[1][0] == [], "SAC17 {3,7}: nonempty then empty")
    lo1, hi1 = h[0][0][0][0], h[0][0][-1][1]
    check(lo1 == Fr(-2026410513289627, 2473247754214400000) and hi1 == Fr(10901674828850017, 8215305382784000000),
          "SAC17 pass-1 outer interval equals the audited value")
    for k in (3, 7):
        hk = kernel(a15, [R[k]])
        check(hk[-1][0] != [], "SAC17 single obstacle %d leaves a nonempty set" % k)
    hall = kernel(a15, [R[k] for k in range(17) if k != 15])
    check(hall[-1][0] == [], "SAC17 all 16 obstacles: empty")
    res["sac17_pass1_outer"] = [str(lo1), str(hi1), float(lo1), float(hi1)]
    # control (iii): E1V retention (exact packing at V; every near-axis square keeps t = 0)
    path = os.path.join(HERE, "inputs", "e1v.json")
    check(sha256(path) == "80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70", "E1V sha256")
    with open(path) as fh:
        e = json.load(fh)
    E = [unit_sq((Fr(r["x"]), Fr(r["y"])), (Fr(r["cos"]), Fr(r["sin"]))) for r in e["squares"]]
    check(Fr(e["L"]) == V and len(E) == 17, "E1V header")
    for i in range(17):
        for j in range(i + 1, 17):
            check(sat_margin(E[i], E[j]) >= 0, "E1V pair %d,%d disjoint" % (i, j))
    check(min(wall_margin(r) for r in E) >= 0, "E1V contained")
    near = [i for i in range(17) if E[i].u == (1, 0)]
    check(len(near) == 10, "E1V has ten axis-parallel squares")
    for i in near:
        hk = kernel(E[i].p, [E[k] for k in range(17) if k != i])
        check(all(any(lo <= 0 <= hi for (lo, hi) in S) for (S, _) in hk), "E1V square %d retains t=0" % i)
    res["e1v_retained"] = near
    # fixture VS3: two T squares of the SAME sign class (-,-) at the si12 pilot tilt m0
    m0 = Fr(497689, 1280000)
    u = frame_from_m(m0, -1)
    Ju = J(u)
    zeta, Y0, X1 = Fr(1, 1000), Fr(1, 4), Fr(-1, 4)
    z0 = (-HALF + zeta, Y0)                                   # rightmost vertex of T0, poking A's left edge
    z1 = (X1, HALF - zeta)                                    # bottom vertex of T1, poking A's top edge
    q0 = (z0[0] - (u[0] + Ju[0]) / 2, z0[1] - (u[1] + Ju[1]) / 2)
    q1 = (z1[0] - (u[0] - Ju[0]) / 2, z1[1] - (u[1] - Ju[1]) / 2)
    T0, T1 = unit_sq(q0, u), unit_sq(q1, u)
    check(max(T0.vertices(), key=lambda z: z[0]) == z0, "z0 is T0's rightmost vertex")
    check(min(T1.vertices(), key=lambda z: z[1]) == z1, "z1 is T1's lowest vertex")
    check(sat_margin(T0, T1) > 0, "T0, T1 disjoint")
    mphi = Fr(1, 200)                                          # phi = 2 atan(1/200) < 1/64 since 1/200 < 1/128
    cphi, sphi = frame_from_m(mphi, 1)
    Aneg = unit_sq((0, 0), (cphi, -sphi))
    Apos = unit_sq((0, 0), (cphi, sphi))
    A0 = unit_sq((0, 0), (1, 0))
    mg0 = sat_margin(Aneg, T0)
    mg1 = sat_margin(Apos, T1)
    check(mg0 > 0 and mg1 > 0, "pair realizations (A at -phi, T0) and (A at +phi, T1)")
    check(sat_margin(Apos, T0) < 0 and sat_margin(Aneg, T1) < 0 and sat_margin(A0, T0) < 0 and sat_margin(A0, T1) < 0,
          "swapped angles and angle 0 overlap")
    wT, bT = wb(u)
    check(bT > 0 and wb(Ju) == (wT, bT), "both T frames have the same b > 0 (Theorem 2 demands both negative)")
    a = (Fr(0), Fr(0))
    h = kernel(a, [T0, T1])
    check(h[-1][0] == [], "VS3: common-sine kernel empty")
    passes = len(h)
    surv = {}
    for nm, P in (("T0", T0), ("T1", T1)):
        bi = branch_intervals(a, P, CSTAR, EPS)
        alive = [(lab, (float(iv[0]), float(iv[1]))) for (lab, iv) in bi if iv is not None]
        surv[nm] = alive
        check(all(lab.startswith("M") for lab, _ in alive) and len(alive) == 1,
              "VS3: only one moving-owned branch survives for " + nm)
        hk = kernel(a, [P])
        check(hk[-1][0] != [], "VS3: %s alone leaves a nonempty set" % nm)
    check(surv["T0"][0][0] == "M-x" and surv["T0"][0][1][1] < 0, "T0 forces the left-edge branch and alpha < 0")
    check(surv["T1"][0][0] == "M+y" and surv["T1"][0][1][0] > 0, "T1 forces the top-edge branch and alpha > 0")
    # a unit-square container: the fixture fits in [0,V]^2 after translation (information and control)
    shift = (Fr(2), Fr(1))
    for P in (T0, T1, Aneg, Apos):
        Pt = Rect((P.p[0] + shift[0], P.p[1] + shift[1]), P.u, P.hu, P.hv)
        check(wall_margin(Pt) > 0, "fixture fits in [0,V]^2 after translation (2,1)")
    print("   Prop.3 empty at pass 1; SAC17 {3,7} pass1 [%.9f, %.9f], pass 2 empty; all-16 empty" % (float(lo1), float(hi1)))
    print("   E1V: %d near-axis squares retain t = 0 in every pass" % len(near))
    print("   VS3 (m0, signs (-,-)): pair margins %.6f / %.6f, kernel empty after %d pass(es)" % (float(mg0), float(mg1), passes))
    print("   VS3 surviving branches: T0 %s ; T1 %s" % (surv["T0"], surv["T1"]))
    res["VS3"] = {"m0": str(m0), "sign_class": "(-,-)", "zeta": str(zeta), "Y0": str(Y0), "X1": str(X1),
                  "q0": [str(q0[0]), str(q0[1])], "q1": [str(q1[0]), str(q1[1])], "frame_u": [str(u[0]), str(u[1])],
                  "phi_m": str(mphi), "pair_margin_T0_at_minus_phi": str(mg0), "pair_margin_T1_at_plus_phi": str(mg1),
                  "T0T1_margin": str(sat_margin(T0, T1)), "b_T": str(bT), "kernel_passes_to_empty": passes,
                  "surviving_branches": surv}
    RESULTS["P4_kernel"] = res
    return T0, T1, z0, z1


# ----------------------------------------------------------------------------------------------------------------
def part5(T0, T1, z0, z1):
    print("P5  Lemma VS = signed ATC chord row on a core line (exact identities at sample angles)")
    # For A = unit square centre 0, angle alpha (rational frame), the chord of A on the horizontal line y = Y
    # (|Y| < s/2) is (x_L, x_R) with x_L = -Y tan(alpha) - 1/(2 cos alpha).  The moving-owned left-edge row at a
    # point z = (X, Y):  -X cos(alpha) - Y sin(alpha) >= 1/2   <=>   X <= x_L(Y).
    # Top edge, vertical line x = X (|X| < s/2):  y_T = X*(-tan)?  In the original frame the top endpoint of the
    # chord on x = X is y_T = X tan(alpha) + 1/(2 cos alpha); row  -X sin + Y cos >= 1/2  <=>  Y >= y_T(X).
    cnt = 0
    for mm in (Fr(0), Fr(1, 400), Fr(-1, 400), Fr(1, 200), Fr(-1, 200), Fr(1, 130), Fr(-1, 130)):
        c, s = frame_from_m(abs(mm), 1 if mm >= 0 else -1)
        tn = s / c
        for (X, Y) in ((z0[0], z0[1]), (Fr(-499, 1000), Fr(-1, 5)), (Fr(-1, 2), Fr(0))):
            xL = -Y * tn - 1 / (2 * c)
            lhs = -X * c - Y * s - HALF
            check(sgn(lhs) == sgn(xL - X), "left-edge row <=> X <= x_L(Y)")
            cnt += 1
        for (X, Y) in ((z1[0], z1[1]), (Fr(1, 5), Fr(499, 1000)), (Fr(0), Fr(1, 2))):
            yT = X * tn + 1 / (2 * c)
            lhs = -X * s + Y * c - HALF
            check(sgn(lhs) == sgn(Y - yT), "top-edge row <=> Y >= y_T(X)")
            cnt += 1
    # chord formula itself against an exact vertex-free computation: y_T(X) = sup{y : (X,y) in int A}
    for mm in (Fr(1, 200), Fr(-1, 130)):
        c, s = frame_from_m(abs(mm), 1 if mm >= 0 else -1)
        A = unit_sq((0, 0), (c, s))
        for X in (Fr(-1, 4), Fr(0), Fr(3, 10)):
            # int A = {|<p,u>| < 1/2, |<p,Ju>| < 1/2}; on x = X solve for y
            u, v = A.u, J(A.u)
            bounds = []
            for n in (u, v):   # |n_x X + n_y y| < 1/2 with n_y != 0
                lo = (-HALF - n[0] * X) / n[1]
                hi = (HALF - n[0] * X) / n[1]
                bounds.append((min(lo, hi), max(lo, hi)))
            top = min(b[1] for b in bounds)
            check(top == X * (s / c) + 1 / (2 * c), "chord top formula (ATC (v))")
            cnt += 1
    print("   %d exact identity checks" % cnt)
    RESULTS["P5_identity_checks"] = cnt


def part6(T0, T1):
    """VS3-R: uniform version of VS3 by Lemma VS-R (REPORT section 3.4), rho = 1/100000.
    Domain: centre of A within rho of (0,0) per coordinate, |alpha| <= eps; T_i centre within rho of q_i and
    cosine/sine within rho of the reference frame u (genuine unit frames).  Lemma inner (audited SOUND) gives the
    fixed inner square P_i = Q(q_i, u, 1-6 rho) inside int T_i."""
    print("P6  VS3-R: uniform exclusion and uniform pairwise feasibility at rho = 1/100000")
    rho = Fr(1, 100000)
    check(0 < rho < Fr(1, 6), "rho in (0,1/6)")
    ell = 1 - 6 * rho
    a0 = (Fr(0), Fr(0))
    out = {}
    forced = {}
    for nm, T, n0_expect in (("T0", T0, (-1, 0)), ("T1", T1, (0, 1))):
        P = Rect(T.p, T.u, ell / 2, ell / 2)
        verts = P.vertices()
        margins = {}
        # obstacle-owned branches: excluded if sup_a <n,p-a> < (w c* - |b| eps)/2 + ell/2
        u = P.u
        for lab, n in (("O+u", u), ("O-u", (-u[0], -u[1])), ("O+Ju", J(u)), ("O-Ju", (-J(u)[0], -J(u)[1]))):
            w, b = wb(n)
            sup_proj = dot(n, (P.p[0] - a0[0], P.p[1] - a0[1])) + rho * w
            need_low = (w * CSTAR - abs(b) * EPS) / 2 + ell / 2
            margins[lab] = need_low - sup_proj
        # moving-owned branches other than the forced one: excluded if some vertex z has
        #   sup_{a,alpha} <n0,z-a> cos + <Jn0,z-a> sin  <  1/2
        for lab, n0 in (("M+x", (1, 0)), ("M-x", (-1, 0)), ("M+y", (0, 1)), ("M-y", (0, -1))):
            if n0 == n0_expect:
                continue
            best = None
            for z in verts:
                zz = (z[0] - a0[0], z[1] - a0[1])
                Ahi = dot(n0, zz) + rho
                Bab = abs(dot(J(n0), zz)) + rho
                sup = (Ahi if Ahi >= 0 else Ahi * CSTAR) + Bab * EPS
                val = HALF - sup
                best = val if best is None else max(best, val)
            margins[lab] = best
        for lab, mg in margins.items():
            check(mg > 0, "VS3-R %s: branch %s excluded uniformly" % (nm, lab))
        # forced branch n0: vertex with uniform strict deficit and uniform sign of <Jn0, z - a>
        cand = []
        for z in verts:
            zz = (z[0] - a0[0], z[1] - a0[1])
            X0, Y0 = dot(n0_expect, zz), dot(J(n0_expect), zz)
            if X0 + rho < HALF and abs(Y0) > rho:
                cand.append((HALF - X0 - rho, sgn(Y0), z))
        check(len(cand) >= 1, "VS3-R %s: a vertex with uniform strict deficit exists" % nm)
        deficit, sign_demand, z = max(cand)
        forced[nm] = sign_demand
        out[nm] = {"min_exclusion_margin_other_branches": str(min(margins.values())),
                   "min_exclusion_margin_float": float(min(margins.values())),
                   "forced_branch": "M%s%s" % ('+' if sum(n0_expect) > 0 else '-', 'x' if n0_expect[0] else 'y'),
                   "uniform_deficit_lower_bound": str(deficit), "deficit_float": float(deficit),
                   "demanded_sign_of_alpha": sign_demand}
        print("   %s: other 7 branches excluded (min margin %.6f); forced %s, deficit >= %.6f, sign(alpha) = %+d" % (
            nm, float(min(margins.values())), out[nm]["forced_branch"], float(deficit), sign_demand))
    check(forced["T0"] == -1 and forced["T1"] == 1, "VS3-R: opposite strict demands -> no common angle")
    # uniform pairwise feasibility (fixed-normal Lipschitz: margin loss <= 6 rho) with the reference pair angles
    mphi = Fr(1, 200)
    cphi, sphi = frame_from_m(mphi, 1)
    mg0 = sat_margin(unit_sq((0, 0), (cphi, -sphi)), T0)
    mg1 = sat_margin(unit_sq((0, 0), (cphi, sphi)), T1)
    mg01 = sat_margin(T0, T1)
    check(min(mg0, mg1, mg01) > 6 * rho, "VS3-R: all three pair margins exceed 6 rho")
    out["pair_margins"] = [str(mg0), str(mg1), str(mg01)]
    out["rho"] = str(rho)
    # control: no E1V frame (any of its four rotations) lies within rho of the VS3-R tilted frame u
    with open(os.path.join(HERE, "inputs", "e1v.json")) as fh:
        e = json.load(fh)
    u = T0.u
    dmin = None
    for r in e["squares"]:
        f = (Fr(r["cos"]), Fr(r["sin"]))
        for g in (f, J(f), (-f[0], -f[1]), (-J(f)[0], -J(f)[1])):
            dd = max(abs(g[0] - u[0]), abs(g[1] - u[1]))
            dmin = dd if dmin is None else min(dmin, dd)
    check(dmin > rho, "E1V has no frame within rho of the VS3-R T frame")
    out["e1v_min_frame_distance"] = float(dmin)
    print("   pair margins %.6f, %.6f, %.6f > 6 rho = %.0e" % (float(mg0), float(mg1), float(mg01), float(6 * rho)))
    RESULTS["P6_VS3R"] = out


def main():
    part1()
    sq17 = part2()
    part3()
    T0, T1, z0, z1 = part4(sq17)
    part5(T0, T1, z0, z1)
    part6(T0, T1)
    RESULTS["n_checks"] = NCHECK[0]
    with open(os.path.join(HERE, "sd_results.json"), "w") as fh:
        json.dump(RESULTS, fh, indent=1, sort_keys=True, default=str)
    print("SAC-DECISION EXACT CHECKS PASS %d" % NCHECK[0])


if __name__ == "__main__":
    assert __debug__, "never run with python -O"
    main()
