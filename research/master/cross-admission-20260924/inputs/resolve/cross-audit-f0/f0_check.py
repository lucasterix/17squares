#!/usr/bin/env python3
"""cross-audit-f0: resolution checks for the cross-audit finding W3
(sac-decision REPORT.txt section 1.2, Identity, third bullet: "If z lies in the closure of the obstacle's chord on
that line, then Lemma ATC with the common signed angle tau = alpha implies the row").

Own code (Python 3.14 standard library, exact Fractions).  No producer or auditor module is imported.
Floats appear only in printed summaries.  Never run with python -O (assertions are not used; check() raises).

Conventions: closed unit squares, disjoint interiors, boundary contact allowed; chords are OPEN intervals
l cap int Q; J(x,y)=(-y,x); R_tau = cos I + sin J; A = a + R_tau[-1/2,1/2]^2 with signed angle |tau| <= eps=1/64
(representative mod quarter turns); s=3937/4000 (ATC core side).  For n0 in {+-e_x,+-e_y} the moving-owned row is
    row(n0):  <n0,z-a> cos(tau) + <Jn0,z-a> sin(tau) >= 1/2.
A "core line" for (A,n0) through z means |<Jn0,z-a>| < s/2 (the line through z parallel to n0 meets the open core).

Sections
  C1  the unsided reading is false: exact 2-square counterexample (+ tilted A variants, all four n0), and exact
      instances inside the actual rational packing E1V at L=V.
  C2  the repaired statement R (proved in RESOLUTION.txt) on exact random and boundary instances:
      z on a core line, z not in int A  ==>  exactly one of row(n0), row(-n0) holds, and
      row(n0) <=> <n0,z-a> >= 0 <=> <n0,z-a> > 0;  plus A's open chord in the n0-parameter is exactly (r_-, r_+).
  C3  the downstream uses: E-C/VS3 fixed pose and VS3-R (rho = 1/100000) satisfy the side condition; the repaired
      statement plus Lemma VS algebra gives the opposite sign demands.
  C4  controls: E1V exact admissibility (own SAT), the rule on E1V and on E1 (60-digit decimals as rationals).
"""
import hashlib
import json
import os
import random
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
EPS = Fr(1, 64)
S_CORE = Fr(3937, 4000)
HALF = Fr(1, 2)
V = Fr(11689, 2500)
N_CHECKS = 0
RESULTS = {}

PINNED = {
    "inputs/e1v.json": "80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70",
    "inputs/e1_rational_at_V.teamb.json": "80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70",
    "inputs/e1_candidate_data.json": "3928c7e56f612e1aa44228ba4c20013e3cc2d9d84ba4b8ef60407cbff7496f53",
}


def check(cond, msg):
    global N_CHECKS
    if not cond:
        raise SystemExit("CHECK FAILED: " + msg)
    N_CHECKS += 1


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def J(v):
    return (-v[1], v[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def scl(k, a):
    return (k * a[0], k * a[1])


def frame_m(m):
    """exact unit frame (cos, sin) of the angle 2 atan(m)."""
    m = Fr(m)
    return ((1 - m * m) / (1 + m * m), 2 * m / (1 + m * m))


class Sq:
    """closed unit square: centre p, exact unit frame u = (cos, sin) (first edge normal)."""

    def __init__(self, p, u):
        self.p = (Fr(p[0]), Fr(p[1]))
        self.u = (Fr(u[0]), Fr(u[1]))

    def unit(self):
        return self.u[0] ** 2 + self.u[1] ** 2 == 1

    def normals(self):
        return [self.u, J(self.u)]

    def support(self, n):  # half-width along n
        return (abs(dot(n, self.u)) + abs(dot(n, J(self.u)))) / 2

    def vertices(self):
        u, v = self.u, J(self.u)
        return [add(self.p, add(scl(Fr(a, 2), u), scl(Fr(b, 2), v))) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]

    def in_int(self, z):
        d = sub(z, self.p)
        return abs(dot(self.u, d)) < HALF and abs(dot(J(self.u), d)) < HALF

    def open_chord(self, base, dvec):
        """open interval {r : base + r*dvec in int Q} as (lo, hi) or None (dvec a unit axis vector)."""
        lo, hi = None, None
        for n in self.normals():
            k = dot(n, dvec)
            c0 = dot(n, sub(base, self.p))
            if k == 0:
                if not abs(c0) < HALF:
                    return None
                continue
            a1, a2 = (-HALF - c0) / k, (HALF - c0) / k
            l1, h1 = min(a1, a2), max(a1, a2)
            lo = l1 if lo is None else max(lo, l1)
            hi = h1 if hi is None else min(hi, h1)
        if lo is None:  # impossible for a square (two independent normals)
            raise SystemExit("degenerate chord")
        return (lo, hi) if lo < hi else None


def sat_margin(A, B):
    """max over the four edge normals of |<n,pB-pA>| - hA(n) - hB(n); interiors disjoint iff >= 0 (SAT)."""
    d = sub(B.p, A.p)
    return max(abs(dot(n, d)) - A.support(n) - B.support(n) for n in A.normals() + B.normals())


def wall_margin(Q, L):
    return min(min(x, y, L - x, L - y) for (x, y) in Q.vertices())


AXES = {"+e_x": (Fr(1), Fr(0)), "-e_x": (Fr(-1), Fr(0)), "+e_y": (Fr(0), Fr(1)), "-e_y": (Fr(0), Fr(-1))}


def neg(v):
    return (-v[0], -v[1])


def row_val(a, cs, n0, z):
    """<n0,z-a> cos + <Jn0,z-a> sin - 1/2 ; row(n0) holds iff >= 0."""
    c, sn = cs
    d = sub(z, a)
    return dot(n0, d) * c + dot(J(n0), d) * sn - HALF


# ------------------------------------------------------------------------------------------------------------
def c1_counterexample():
    print("C1  the unsided reading is false")
    out = {}
    # (i) the cross-audit instance, verbatim
    A = Sq((0, 0), (1, 0))
    T = Sq((Fr(-11, 10), 0), (1, 0))
    check(A.unit() and T.unit(), "unit frames")
    mg = sat_margin(A, T)
    check(mg == Fr(1, 10), "A, T interiors disjoint with gap exactly 1/10")
    shift = (Fr(2), Fr(1))
    for Q in (A, T):
        check(wall_margin(Sq(add(Q.p, shift), Q.u), V) > 0, "the pair is an actual packing in [0,V]^2 after shift (2,1)")
    n0 = AXES["+e_x"]
    z = (Fr(-3, 5), Fr(0))
    base = (Fr(0), z[1])
    chT = T.open_chord(base, n0)
    chA = A.open_chord(base, n0)
    check(chT == (Fr(-8, 5), Fr(-3, 5)), "T's open chord on y=0 is (-8/5,-3/5)")
    check(chA == (Fr(-1, 2), Fr(1, 2)), "A's open chord on y=0 is (-1/2,1/2)")
    check(chT[1] <= chA[0], "ATC chord disjointness holds")
    check(chT[0] <= z[0] <= chT[1], "z in the closure of T's chord")
    check(abs(dot(J(n0), sub(z, A.p))) < S_CORE / 2, "line y=0 meets A's open core")
    v_plus = row_val(A.p, (Fr(1), Fr(0)), n0, z)
    v_minus = row_val(A.p, (Fr(1), Fr(0)), neg(n0), z)
    check(v_plus == Fr(-11, 10) and v_plus < 0, "row(+e_x) FAILS: value -3/5 - 1/2 = -11/10")
    check(v_minus == Fr(1, 10) and v_minus >= 0, "row(-e_x) holds: 3/5 - 1/2 = 1/10")
    check(dot(n0, sub(z, A.p)) < 0, "side condition <n0,z-a> >= 0 is violated in the counterexample")
    out["verbatim"] = {"A": "centre 0, angle 0", "T": "centre (-11/10,0), angle 0", "gap": str(mg), "z": "(-3/5,0)",
                       "T_chord": "(-8/5,-3/5)", "row(+e_x)-1/2": str(v_plus), "row(-e_x)-1/2": str(v_minus)}
    # (ii) tilted A variants and all four directions (quarter-turn images of the whole configuration)
    cnt = 0
    for m in (Fr(0), Fr(1, 400), Fr(-1, 400), Fr(1, 200), Fr(-1, 200), Fr(1, 128), Fr(-1, 128)):
        cs = frame_m(m)
        for k in range(4):  # rotate everything by k quarter turns: n0 -> J^k e_x
            def rot(v, k=k):
                for _ in range(k):
                    v = J(v)
                return v
            n0k = rot((Fr(1), Fr(0)))
            Ak = Sq((0, 0), rot(cs))
            Tk = Sq(rot((Fr(-11, 10), Fr(0))), rot((Fr(1), Fr(0))))
            check(Ak.unit() and Tk.unit(), "unit frames (rotated)")
            check(sat_margin(Ak, Tk) > 0, "tilted A and T disjoint")
            zk = rot((Fr(-3, 5), Fr(0)))
            ch = Tk.open_chord(zk, n0k)  # parameter r along n0k from zk: zk <-> r = 0
            check(ch is not None and ch[0] < 0 and ch[1] == 0, "z is the n0-side endpoint of T's chord closure")
            check(abs(dot(J(n0k), zk)) < S_CORE / 2, "core line")
            # the row of A for the direction n0k uses A's representative frame: rows are written in A's own frame,
            # i.e. <R n0k, z-a> with R the rotation by tau; the rotated frame rot(cs) = R_tau rot(e_x)
            R_n0 = rot(cs)  # = R_tau n0k
            val = dot(R_n0, zk) - HALF
            val_opp = -dot(R_n0, zk) - HALF
            check(val < 0, "row(n0) fails for the tilted/rotated variant")
            check(val_opp >= 0, "row(-n0) holds for the tilted/rotated variant")
            # consistency: same number by the row formula with n0k and (c, s) of tau
            check(val == row_val((0, 0), cs, n0k, zk), "row formula <n0,z-a>cos+<Jn0,z-a>sin matches <R n0, z-a>")
            cnt += 1
    out["tilted_and_rotated_variants"] = cnt
    print("   verbatim instance: row(+e_x) = -3/5 < 1/2 at z=(-3/5,0) in cl(T chord); %d tilted/rotated variants fail too" % cnt)
    RESULTS["C1"] = out


# ------------------------------------------------------------------------------------------------------------
def endpoints(a, cs, n0, y):
    c, sn = cs
    return (-HALF - y * sn) / c, (HALF - y * sn) / c   # r_-, r_+


def rule_instance(a, cs, n0, z, tag):
    """checks the repaired statement R at one point z on a core line; returns 1 if z not in int A else 0."""
    A = Sq(a, cs)
    d = sub(z, a)
    y = dot(J(n0), d)
    r = dot(n0, d)
    check(abs(y) < S_CORE / 2, tag + ": core line")
    rm, rp = endpoints(a, cs, n0, y)
    check(rm < 0 < rp, tag + ": r_- < 0 < r_+")
    ch = A.open_chord(sub(a, scl(-y, J(n0))), n0)  # base = a + y Jn0, parameter r along n0
    check(ch == (rm, rp), tag + ": A's open chord is exactly (r_-, r_+) (ATC endpoint formula)")
    rv = row_val(a, cs, n0, z) >= 0
    rvo = row_val(a, cs, neg(n0), z) >= 0
    check(rv == (r >= rp), tag + ": row(n0) <=> r >= r_+")
    check(rvo == (r <= rm), tag + ": row(-n0) <=> r <= r_-")
    if A.in_int(z):
        check(not rv and not rvo, tag + ": z in int A -> neither row")
        return 0
    check(rv != rvo, tag + ": z not in int A -> exactly one of row(n0), row(-n0)")
    check(rv == (r >= 0) and rv == (r > 0), tag + ": z not in int A -> (row(n0) <=> <n0,z-a> >= 0 <=> > 0)")
    check(r != 0, tag + ": <n0,z-a> != 0 when z not in int A")
    return 1


def rand_frac(rng, lo, hi, den=10 ** 6):
    return Fr(lo) + (Fr(hi) - Fr(lo)) * Fr(rng.randint(0, den), den)


def c2_repaired(rng):
    print("C2  repaired statement R: exact random and boundary instances")
    ms = [Fr(0), Fr(1, 128), Fr(-1, 128), Fr(1, 129), Fr(-1, 1000)]
    n_pts = n_out = 0
    # (a) abstract points z (any z not in int A; obstacle-free form of R)
    for trial in range(1500):
        m = ms[trial % len(ms)] if trial < 50 else rand_frac(rng, Fr(-1, 128), Fr(1, 128))
        cs = frame_m(m)
        a = (rand_frac(rng, 0, 5), rand_frac(rng, 0, 5))
        for nm, n0 in AXES.items():
            special_y = [Fr(0), S_CORE / 2 - Fr(1, 10 ** 9), -S_CORE / 2 + Fr(1, 10 ** 9)]
            y = special_y[trial % 3] if trial < 60 else rand_frac(rng, -S_CORE / 2 + Fr(1, 10 ** 6), S_CORE / 2 - Fr(1, 10 ** 6))
            rm, rp = endpoints(a, cs, n0, y)
            for r in (rp, rm, rp + Fr(1, 10 ** 12), rm - Fr(1, 10 ** 12), rp - Fr(1, 10 ** 12), Fr(0),
                      rand_frac(rng, -2, 2), rand_frac(rng, -2, 2)):
                z = add(a, add(scl(r, n0), scl(y, J(n0))))
                n_out += rule_instance(a, cs, n0, z, "C2a")
                n_pts += 1
    # (b) obstacle form: z in the closure of another square's open chord on a core line of A (interiors disjoint)
    n_obs = n_zc = n_fail_unsided = 0
    tries = 0
    while n_obs < 600 and tries < 200000:
        tries += 1
        m = rand_frac(rng, Fr(-1, 128), Fr(1, 128)) if tries % 7 else Fr(0)
        cs = frame_m(m)
        a = (Fr(0), Fr(0))
        A = Sq(a, cs)
        mt = rand_frac(rng, -1, 1) if tries % 5 else Fr(0)
        ut = frame_m(mt)
        dirn = frame_m(rand_frac(rng, -3, 3))
        dist = rand_frac(rng, Fr(1, 2), Fr(3, 2))
        T = Sq(scl(dist, dirn), ut)
        if sat_margin(A, T) < 0:
            continue
        n_obs += 1
        for nm, n0 in AXES.items():
            for k in range(1, 16):
                y = -S_CORE / 2 + S_CORE * Fr(k, 16)
                base = add(a, scl(y, J(n0)))
                ch = T.open_chord(base, n0)
                chA = A.open_chord(base, n0)
                if ch is None:
                    continue
                check(ch[1] <= chA[0] or chA[1] <= ch[0], "C2b: ATC chord disjointness (sanity)")
                for r in ch:  # both endpoints of the closure of T's chord
                    z = add(base, scl(r, n0))
                    check(rule_instance(a, cs, n0, z, "C2b") == 1, "C2b: closure point of an obstacle chord is outside int A")
                    n_zc += 1
                    if row_val(a, cs, n0, z) < 0:
                        n_fail_unsided += 1   # the unsided reading fails here (z on the -n0 side)
            for zv in T.vertices():  # obstacle vertices lying on core lines of (A, n0)
                if abs(dot(J(n0), sub(zv, a))) < S_CORE / 2:
                    check(rule_instance(a, cs, n0, zv, "C2b-vertex") == 1, "C2b: obstacle vertex outside int A")
                    n_zc += 1
    check(n_obs >= 600, "C2b: enough disjoint obstacle instances")
    check(n_fail_unsided > 0, "C2b: the unsided reading fails on many random obstacle instances")
    print("   (a) %d exact points (%d outside int A) incl. r=r_+-, y ~ +-s/2, tau in {0,+-2atan(1/128)}: R holds" % (n_pts, n_out))
    print("   (b) %d disjoint obstacle squares, %d closure/vertex points on core lines: R holds; unsided reading fails at %d"
          % (n_obs, n_zc, n_fail_unsided))
    RESULTS["C2"] = {"abstract_points": n_pts, "outside_intA": n_out, "obstacles": n_obs, "obstacle_points": n_zc,
                     "unsided_failures": n_fail_unsided}


# ------------------------------------------------------------------------------------------------------------
def c3_uses():
    print("C3  downstream uses: E-C / VS3 fixed pose and VS3-R uniform")
    m0 = Fr(497689, 1280000)
    c0, s0 = frame_m(m0)
    u = (c0, -s0)                      # frame u(m0, -)
    Ju = J(u)
    z0 = (-HALF + Fr(1, 1000), Fr(1, 4))   # T0's rightmost vertex
    z1 = (Fr(-1, 4), HALF - Fr(1, 1000))   # T1's lowest vertex
    q0 = sub(z0, scl(HALF, add(u, Ju)))
    q1 = sub(z1, scl(HALF, sub(u, Ju)))
    T0, T1 = Sq(q0, u), Sq(q1, u)
    check(T0.unit(), "genuine unit frame")
    check(max(T0.vertices(), key=lambda v: v[0]) == z0, "z0 is T0's rightmost vertex")
    check(min(T1.vertices(), key=lambda v: v[1]) == z1, "z1 is T1's lowest vertex")
    check(sat_margin(T0, T1) > 0, "T0, T1 disjoint")
    a = (Fr(0), Fr(0))
    uses = {"T0": (T0, z0, AXES["-e_x"]), "T1": (T1, z1, AXES["+e_y"])}
    out = {}
    for nm, (T, z, n0) in uses.items():
        base = add(a, scl(dot(J(n0), sub(z, a)), J(n0)))
        ch = T.open_chord(base, n0)
        rz = dot(n0, sub(z, a))
        check(ch is not None and (ch[0] == rz or ch[1] == rz), nm + ": z is an endpoint of the closure of T's open chord")
        check(abs(dot(J(n0), sub(z, a))) < S_CORE / 2, nm + ": core line (|1/4| < s/2)")
        check(rz == Fr(499, 1000) and rz >= 0, nm + ": side condition <n0,z-a> = 499/1000 >= 0 HOLDS")
        out[nm] = {"n0": [str(n0[0]), str(n0[1])], "X=<n0,z-a>": str(rz), "Y=<Jn0,z-a>": str(dot(J(n0), sub(z, a))),
                   "chord": [str(ch[0]), str(ch[1])]}
    # fixed pose: row(-e_x) at z0 reads (499/1000) c - (1/4) sin >= 1/2 ; row(+e_y) at z1 reads (499/1000) c + (1/4) sin >= 1/2.
    check(dot(J(AXES["-e_x"]), z0) == Fr(-1, 4) and dot(J(AXES["+e_y"]), z1) == Fr(1, 4), "Y values -1/4 and +1/4")
    # with 0 < c <= 1: sin <= 4(499c/1000 - 1/2) <= -1/250 and sin >= 4(1/2 - 499c/1000) >= 1/250: contradiction
    bnd = 4 * (Fr(499, 1000) - HALF)
    check(bnd == Fr(-1, 250), "T0 demand: sin <= -1/250")
    check(-bnd == Fr(1, 250), "T1 demand: sin >= +1/250")
    # exact spot check on rational angles: for every tested near-axis frame, at most one of the two rows holds
    for k in range(-128, 129):
        cs = frame_m(Fr(k, 128 * 128))
        r0 = row_val(a, cs, AXES["-e_x"], z0) >= 0
        r1 = row_val(a, cs, AXES["+e_y"], z1) >= 0
        check(not (r0 and r1), "no near-axis frame satisfies both rows")
        check((not r0) or cs[1] <= Fr(-1, 250), "row(-e_x) at z0 forces sin <= -1/250")
        check((not r1) or cs[1] >= Fr(1, 250), "row(+e_y) at z1 forces sin >= 1/250")
    # the audited pair realizations are consistent with R: (A at -phi, T0) disjoint and row(-e_x) holds there;
    # (A at +phi, T1) disjoint and row(+e_y) holds there
    cphi = frame_m(Fr(1, 200))
    Aneg, Apos = Sq(a, (cphi[0], -cphi[1])), Sq(a, cphi)
    check(sat_margin(Aneg, T0) == Fr(59001, 40001000), "pair margin (A at -phi, T0) = 59001/40001000")
    check(sat_margin(Apos, T1) == Fr(59001, 40001000), "pair margin (A at +phi, T1) = 59001/40001000")
    check(row_val(a, (cphi[0], -cphi[1]), AXES["-e_x"], z0) >= 0, "R at (A at -phi, T0): row(-e_x) holds")
    check(row_val(a, cphi, AXES["+e_y"], z1) >= 0, "R at (A at +phi, T1): row(+e_y) holds")
    # VS3-R uniform version, rho = 1/100000: a within rho per coordinate; T centres within rho; genuine unit frames
    # within rho per coordinate of u.  Each vertex moves <= 2 rho per coordinate (centre rho + frame rho, see
    # RESOLUTION.txt), so z-a moves <= 3 rho per coordinate.
    rho = Fr(1, 100000)
    Xhi, Xlo = Fr(499, 1000) + 3 * rho, Fr(499, 1000) - 3 * rho
    Ymax = Fr(1, 4) + 3 * rho
    check(Xlo > 0, "VS3-R: side condition uniform: 499/1000 - 3 rho > 0")
    check(Xhi < HALF, "VS3-R: X < 1/2 uniform (Lemma VS hypothesis)")
    check(Ymax < S_CORE / 2, "VS3-R: core line uniform: 1/4 + 3 rho < s/2")
    check(Fr(1, 4) - 3 * rho > 0, "VS3-R: |Y| bounded away from 0, sign of Y fixed")
    dem = (HALF - Xhi) / Ymax
    check(dem > 0, "VS3-R: |sin| >= (1/2 - X_hi)/(1/4 + 3 rho) > 0 with opposite signs for T0 and T1")
    out["VS3R"] = {"rho": str(rho), "X_range": [str(Xlo), str(Xhi)], "Y_abs_max": str(Ymax),
                   "sin_demand_abs_lower_bound": str(dem)}
    # sampled control (NOT proof): genuine rational frames/centres inside the rho-domain
    rng = random.Random(20260924)
    samples = 0
    for _ in range(300):
        dm = rand_frac(rng, Fr(-1, 10 ** 5), Fr(1, 10 ** 5))
        up = frame_m(m0 + dm)
        up = (up[0], -up[1])
        if max(abs(up[0] - u[0]), abs(up[1] - u[1])) > rho:
            continue
        ap = (rand_frac(rng, -rho, rho), rand_frac(rng, -rho, rho))
        for nm, (q, n0, sgnv) in {"T0": (q0, AXES["-e_x"], (1, 1)), "T1": (q1, AXES["+e_y"], (1, -1))}.items():
            qp = (q[0] + rand_frac(rng, -rho, rho), q[1] + rand_frac(rng, -rho, rho))
            Jup = J(up)
            zp = add(qp, add(scl(HALF * sgnv[0], up), scl(HALF * sgnv[1], Jup)))
            X, Y = dot(n0, sub(zp, ap)), dot(J(n0), sub(zp, ap))
            check(Xlo <= X <= Xhi and abs(Y) <= Ymax, "sampled: 3 rho displacement bound")
        samples += 1
    check(samples > 100, "sampled control ran")
    print("   side condition X=499/1000>0 holds for both pokes; demands sin<=-1/250 (T0), sin>=1/250 (T1); "
          "VS3-R uniform with rho=1e-5 (sampled control %d poses)" % samples)
    out["sampled_poses"] = samples
    RESULTS["C3"] = out


# ------------------------------------------------------------------------------------------------------------
def load_e1v():
    d = json.load(open(os.path.join(HERE, "inputs/e1v.json")))
    L = Fr(d["L"])
    sq = [Sq((Fr(q["x"]), Fr(q["y"])), (Fr(q["cos"]), Fr(q["sin"]))) for q in d["squares"]]
    return L, sq


def near_axis_rep(Q):
    """return the representative frame (c, s) with |tau| <= eps (checked exactly by |s| <= 1/64 * c, which implies
    |tan tau| <= 1/64, hence |tau| <= 1/64) and c > 0, or None."""
    u = Q.u
    for _ in range(4):
        if u[0] > 0 and abs(u[1]) * 64 <= u[0]:
            return u
        u = J(u)
    return None


def rule_on_packing(sq, label, exact_frames=True):
    n_inst = n_unsided_fail = n_skip = 0
    example = None
    for i, A in enumerate(sq):
        cs = near_axis_rep(A)
        if cs is None:
            continue
        a = A.p
        Arep = Sq(a, cs)
        for j, T in enumerate(sq):
            if j == i:
                continue
            for nm, n0 in AXES.items():
                pts = []
                for k in range(1, 32):
                    y = -S_CORE / 2 + S_CORE * Fr(k, 32)
                    base = add(a, scl(y, J(n0)))
                    ch = T.open_chord(base, n0) if exact_frames else None
                    if ch is not None:
                        pts += [add(base, scl(r, n0)) for r in ch]
                pts += [v for v in T.vertices() if abs(dot(J(n0), sub(v, a))) < S_CORE / 2]
                for z in pts:
                    if Arep.in_int(z):
                        n_skip += 1       # only possible for non-exact (decimal) data; see below
                        continue
                    rule_instance(a, cs, n0, z, label)
                    n_inst += 1
                    if row_val(a, cs, n0, z) < 0:
                        n_unsided_fail += 1
                        rz_abs = abs(dot(n0, sub(z, a)))
                        if example is None or rz_abs < example["_abs"]:
                            example = {"_abs": rz_abs, "A": i, "T": j, "n0": nm, "z": [str(z[0]), str(z[1])],
                                       "<n0,z-a>": str(dot(n0, sub(z, a))), "row_minus_half": str(row_val(a, cs, n0, z))}
    if example is not None:
        example.pop("_abs")
    return n_inst, n_unsided_fail, n_skip, example


def c4_controls():
    print("C4  controls: E1V (exact, L=V) and E1 (60-digit decimals as rationals)")
    for p, h in PINNED.items():
        check(sha256(os.path.join(HERE, p)) == h, "pinned input hash " + p)
    L, sq = load_e1v()
    check(L == V and len(sq) == 17, "E1V at L=V with 17 squares")
    check(all(Q.unit() for Q in sq), "E1V frames are exact unit frames")
    check(all(wall_margin(Q, L) >= 0 for Q in sq), "E1V containment")
    pm = min(sat_margin(sq[i], sq[j]) for i in range(17) for j in range(i + 1, 17))
    check(pm >= 0, "E1V: all 136 pairs have disjoint interiors (own SAT)")
    n_inst, n_fail, n_skip, ex = rule_on_packing(sq, "E1V")
    check(n_skip == 0, "E1V: every obstacle chord-closure point / vertex on a core line is outside int A")
    check(n_fail > 0 and ex is not None, "E1V: the unsided reading fails inside an actual packing at L=V")
    print("   E1V: actual packing (min pair SAT margin %.3e); R holds at %d exact instances; unsided reading fails at %d"
          % (float(pm), n_inst, n_fail))
    print("   E1V unsided failure example: %s" % json.dumps(ex))
    RESULTS["C4_E1V"] = {"min_pair_margin": str(pm), "instances": n_inst, "unsided_failures": n_fail, "example": ex}
    # E1: 60-digit decimals as exact rationals.  Axis squares have cos=1, sin=0 exactly; tilted squares' decimal
    # frames are not exactly unit, so only POINTS (vertices) of the obstacles are used, and chord endpoints only for
    # exactly-unit (axis) obstacles.  R is a statement about points outside int A, so no packing property of the
    # decimal data is needed; instances with a decimal vertex inside int A (contact rounding) are skipped and counted.
    d = json.load(open(os.path.join(HERE, "inputs/e1_candidate_data.json")))
    sqE = [Sq((Fr(q["x"]), Fr(q["y"])), (Fr(q["cos"]), Fr(q["sin"]))) for q in d["squares"]]
    n_inst = n_fail = n_skip = 0
    for i, A in enumerate(sqE):
        if not (A.u == (1, 0)):
            continue
        for j, T in enumerate(sqE):
            if j == i:
                continue
            for nm, n0 in AXES.items():
                pts = [v for v in T.vertices() if abs(dot(J(n0), sub(v, A.p))) < S_CORE / 2]
                if T.unit():
                    for k in range(1, 32):
                        y = -S_CORE / 2 + S_CORE * Fr(k, 32)
                        base = add(A.p, scl(y, J(n0)))
                        ch = T.open_chord(base, n0)
                        if ch is not None:
                            pts += [add(base, scl(r, n0)) for r in ch]
                for z in pts:
                    if A.in_int(z):
                        n_skip += 1
                        continue
                    rule_instance(A.p, (Fr(1), Fr(0)), n0, z, "E1")
                    n_inst += 1
                    if row_val(A.p, (Fr(1), Fr(0)), n0, z) < 0:
                        n_fail += 1
    check(n_fail > 0, "E1: the unsided reading fails inside E1 as well")
    print("   E1 (decimals): R holds at %d exact instances; unsided reading fails at %d; skipped (decimal vertex in int A) %d"
          % (n_inst, n_fail, n_skip))
    RESULTS["C4_E1"] = {"instances": n_inst, "unsided_failures": n_fail, "skipped_decimal_contacts": n_skip}


def main():
    if sys.flags.optimize:
        raise SystemExit("do not run with -O")
    rng = random.Random(15)
    c1_counterexample()
    c2_repaired(rng)
    c3_uses()
    c4_controls()
    RESULTS["n_checks"] = N_CHECKS
    with open(os.path.join(HERE, "f0_results.json"), "w") as fh:
        json.dump(RESULTS, fh, indent=1, sort_keys=True)
    print("F0 EXACT CHECKS PASS %d" % N_CHECKS)


if __name__ == "__main__":
    main()
