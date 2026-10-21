"""Exact checks for the resolution of objection X-DTL-1 (DTL-DRAFT audit, counterexample C3).

Own code, standard library only.  Every decision uses fractions.Fraction; floats appear
only inside printed labels.  Nothing is imported from Team B, from the master or from
the auditor's directory.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f0/check_resolution.py
Expected last line:
  X-DTL-1 RESOLUTION CHECKS: ALL EXPECTATIONS MET

Conventions (PROBLEM.tex): closed unit squares Q = z + R_theta[-1/2,1/2]^2, container
[0,L]^2, interiors disjoint, boundary contact allowed.  Chords are INTERIOR chords
(open segments), so a supporting line carries chord 0.  A line family is
{x : <x,u> = c0 + k rho}, u a unit normal.  fold(t) = dist(t, (pi/2)Z) in [0, pi/4];
we represent a fold by the pair (cos, sin) or by tan(fold) = sin/cos in [0, 1].
"""
import json

import os
import random
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))
fails = []


def expect(name, cond):
    print(("  ok   " if cond else "  FAIL ") + name)
    if not cond:
        fails.append(name)


# ----------------------------------------------------------------- exact primitives
def pyth(tau):
    """(cos, sin) of 2*atan(tau), exact rationals."""
    d = 1 + tau * tau
    return (1 - tau * tau) / d, 2 * tau / d


def rot_diff(c1, s1, c2, s2):
    """(cos, sin) of (t1 - t2), up to the common positive scale of the inputs."""
    return c1 * c2 + s1 * s2, s1 * c2 - c1 * s2


def reduce_quadrant(c, s):
    """Rotate (c, s) by multiples of -pi/2 until c > 0, s >= 0 (vector not zero)."""
    for _ in range(4):
        if c > 0 and s >= 0:
            return c, s
        c, s = s, -c
    raise AssertionError("zero vector")


def fold_tan(c, s):
    """tan(fold(t)) in [0,1] for the angle t of the (possibly unnormalised) vector (c, s)."""
    c, s = reduce_quadrant(c, s)
    return s / c if s <= c else c / s


def fold_cs(c, s):
    """(cos fold, sin fold) for a UNIT vector (c, s) with rational entries."""
    c, s = reduce_quadrant(c, s)
    return (c, s) if s <= c else (s, c)


def sign_class(c, s):
    """+1 if t mod pi/2 lies in (0, pi/4), -1 if in (pi/4, pi/2), 0 if t in (pi/4)Z."""
    c, s = reduce_quadrant(c, s)
    if s == 0 or s == c:
        return 0
    return 1 if s < c else -1


def lam(ca, sa, h):
    """lambda(alpha, h) = w(alpha) - h sin(2 alpha) for exact (cos alpha, sin alpha)."""
    return ca + sa - 2 * h * sa * ca


def open_chord(center, e1, e2, h1, h2, u, t):
    """Length of {x : <x,u> = t} intersected with the OPEN rectangle
    {x : |<x-center,e1>| < h1, |<x-center,e2>| < h2}; u, e1, e2 unit, e1 orthogonal to e2."""
    up = (-u[1], u[0])
    lo, hi = None, None
    for e, hw in ((e1, h1), (e2, h2)):
        A = t * (u[0] * e[0] + u[1] * e[1]) - (center[0] * e[0] + center[1] * e[1])
        B = up[0] * e[0] + up[1] * e[1]
        if B == 0:
            if not (-hw < A < hw):
                return Fr(0)
            continue
        a1, a2 = (-hw - A) / B, (hw - A) / B
        a1, a2 = min(a1, a2), max(a1, a2)
        lo = a1 if lo is None else max(lo, a1)
        hi = a2 if hi is None else min(hi, a2)
    return max(Fr(0), hi - lo)


def square(center, c, s):
    """Unit square of rotation (c, s): data for open_chord and its vertices."""
    e1, e2 = (c, s), (-s, c)
    verts = [(center[0] + p * e1[0] + q * e2[0], center[1] + p * e1[1] + q * e2[1])
             for p in (Fr(-1, 2), Fr(1, 2)) for q in (Fr(-1, 2), Fr(1, 2))]
    return {"center": center, "e1": e1, "e2": e2, "h1": Fr(1, 2), "h2": Fr(1, 2), "verts": verts}


def container(L):
    return {"center": (L / 2, L / 2), "e1": (Fr(1), Fr(0)), "e2": (Fr(0), Fr(1)),
            "h1": L / 2, "h2": L / 2,
            "verts": [(Fr(0), Fr(0)), (L, Fr(0)), (Fr(0), L), (L, L)]}


def chord(body, u, t):
    return open_chord(body["center"], body["e1"], body["e2"], body["h1"], body["h2"], u, t)


def support_range(body, u):
    vals = [v[0] * u[0] + v[1] * u[1] for v in body["verts"]]
    return min(vals), max(vals)


def floor_fr(x):
    return x.numerator // x.denominator


def lattice_ks(body, u, rho, c0):
    lo, hi = support_range(body, u)
    return range(floor_fr((lo - c0) / rho) - 1, floor_fr((hi - c0) / rho) + 2)


def N_count(L, u, h, rho, c0):
    B = container(L)
    return sum(floor_fr(chord(B, u, c0 + k * rho) / h) for k in lattice_ks(B, u, rho, c0))


# ----------------------------------------------------------------- Part 1
def part1():
    print("== Part 1: C3 is an exact counterexample to the UNSIGNED admissibility/covering statement")
    ca, sa = pyth(Fr(1, 10))                   # a = 2 atan(1/10): cos a = 99/101, sin a = 20/101
    expect("cos a = 99/101, sin a = 20/101", (ca, sa) == (Fr(99, 101), Fr(20, 101)))
    wa = ca + sa
    L = wa                                     # minimal container side for one square of tilt a
    sq = square((L / 2, L / 2), ca, -sa)       # ONE square of SIGNED angle -a
    u = (ca, sa)                               # line normal at phi = +a
    # unsigned reading: alpha~ = fold(fold(-a) - a) = fold(0) = 0
    fc, fs = fold_cs(ca, -sa)                  # (cos, sin) of fold(-a) = a
    ua = fold_cs(*rot_diff(fc, fs, *u))
    expect("unsigned reading: alpha~ = 0", ua == (Fr(1), Fr(0)))
    lam_u = lam(ua[0], ua[1], Fr(1))
    rho, h = Fr(99, 100), Fr(1)
    expect("unsigned reading: h = 1 <= 1/cos(alpha~) and rho = 99/100 < lambda(0,1) = 1",
           h * ua[0] <= 1 and rho < lam_u == 1)
    # true (signed) fold: fold(-a - a) = 2a
    tc, ts = fold_cs(*rot_diff(ca, -sa, *u))
    c2, s2 = ca * ca - sa * sa, 2 * sa * ca
    expect("true fold is 2a: (cos, sin) = (9401/10201, 3960/10201)",
           (tc, ts) == (c2, s2) == (Fr(9401, 10201), Fr(3960, 10201)))
    lam_t = lam(tc, ts, h)
    expect("true lambda(2a,1) = 61839641/104060401 < 99/100",
           lam_t == Fr(61839641, 104060401) and lam_t < rho)
    mQ, MQ = support_range(sq, u)
    expect("square's extent along u equals w(2a) = 13361/10201", MQ - mQ == tc + ts == Fr(13361, 10201))
    sig2 = ts * tc
    c0 = mQ + sig2 - Fr(1, 1000)
    chords = {k: chord(sq, u, c0 + k * rho) for k in lattice_ks(sq, u, rho, c0)}
    best = max(chords.values())
    pos = [k for k, v in chords.items() if v > 0]
    print("  lattice lines meeting int Q: k in %s; chords %s" % (pos, [round(float(chords[k]), 6) for k in pos]))
    expect("only k = 0 meets int Q and its chord is exactly (sigma2 - 1/1000)/sigma2 < 1",
           pos == [0] and best == (sig2 - Fr(1, 1000)) / sig2 and best < 1)
    print("  best lattice chord = %s ~ %.6f  (< h = 1)" % (best, float(best)))
    # Team B's tex writes c0 = m_Q + h sin(2a)/2 - 1/1000; with the literal a (not the true fold 2a)
    # the covering step fails as well:
    c0_lit = mQ + sa * ca - Fr(1, 1000)
    best_lit = max(chord(sq, u, c0_lit + k * rho) for k in lattice_ks(sq, u, rho, c0_lit))
    expect("literal-a offset m_Q + sin(a)cos(a) - 1/1000 also has no lattice chord >= 1 (max %.4f)"
           % float(best_lit), best_lit < 1)
    # direct confirmation of the ramp formula at the window endpoint (chord exactly 1 there)
    expect("chord at the true window endpoint mQ + sigma2 is exactly 1", chord(sq, u, mQ + sig2) == 1)
    # the pair (+a, -a) has the same unsigned multiset {a} but different admissibility
    sq_plus = square((L / 2, L / 2), ca, sa)
    pc, ps = fold_cs(*rot_diff(ca, sa, *u))
    expect("for the mirror square (+a) the same (phi,h,rho) are truly admissible (alpha = 0)",
           (pc, ps) == (1, 0) and rho < lam(pc, ps, h))
    got = max(chord(sq_plus, u, c0 + k * rho) for k in lattice_ks(sq_plus, u, rho, c0))
    expect("... and the +a square IS covered by the same lattice (a chord equals 1)", got == 1)
    return {"a": (ca, sa), "L": L, "sq": sq, "u": u, "rho": rho, "c0": c0}


# ----------------------------------------------------------------- Part 2
def part2(d):
    print("== Part 2: the C3 configuration does NOT violate the unsigned BOUND (n = 1)")
    ca, sa = d["a"]
    L, u, rho, c0 = d["L"], d["u"], d["rho"], d["c0"]
    B = container(L)
    # containment of the -a square in [0, L]^2 with contact on all four sides
    vs = d["sq"]["verts"]
    expect("the -a square lies in [0, w(a)]^2 and touches all four sides",
           all(0 <= x <= L and 0 <= y <= L for x, y in vs)
           and min(x for x, _ in vs) == 0 and max(x for x, _ in vs) == L
           and min(y for _, y in vs) == 0 and max(y for _, y in vs) == L)
    n_c3 = N_count(L, u, Fr(1), rho, c0)
    print("  N(w(a); phi=a, h=1, rho=99/100, c0 of C3) = %d" % n_c3)
    expect("N >= 1 = n at the C3 offset", n_c3 >= 1)
    # proof for EVERY c0: container window {S >= 1} = m_B + [sigma_a, L w(a) - sigma_a]
    siga = sa * ca
    mB, _ = support_range(B, u)
    lo, hi = mB + siga, mB + L * (ca + sa) - siga
    expect("container window length L w(a) - sin 2a = w(a)^2 - sin(2a) = 1 exactly at L = w(a)",
           hi - lo == 1 and (ca + sa) ** 2 - 2 * sa * ca == 1)
    expect("S = 1 at both window endpoints (exact container chords)",
           chord(B, u, lo) == 1 and chord(B, u, hi) == 1)
    eps = Fr(1, 10 ** 6)
    expect("S < 1 just outside the window, S > 1 just inside (sanity)",
           chord(B, u, lo - eps) < 1 and chord(B, u, hi + eps) < 1 and chord(B, u, lo + eps) > 1)
    expect("closed window of length 1 > rho = 99/100: every progression c0 + rho Z meets it", rho < hi - lo)
    # sampled sweep (sanity only; the proof is the line above)
    ok = True
    for j in range(0, 990, 7):
        if N_count(L, u, Fr(1), rho, mB + Fr(j, 1000)) < 1:
            ok = False
    expect("sampled sweep of 142 offsets c0 in [m_B, m_B + rho): N >= 1 in every case", ok)
    # sharpness for n = 1: slightly below w(a) the one-sign DTL certificate works (N = 0)
    Lp = L - Fr(1, 10000)
    rho_p = Fr(99995, 100000)
    c0p = siga - Fr(1, 100000)
    Np = N_count(Lp, u, Fr(1), rho_p, c0p)
    expect("at L' = w(a) - 1/10000, (phi=a, h=1, rho'=99995/100000) admissible for {+a}, N(L') = 0",
           Np == 0 and rho_p < 1)
    print("  so Phi_1({+a}) >= w(a) - 1/10000, while a one-square packing needs L >= w(a):")
    print("  for n = 1 the (signed = unsigned) bound is essentially sharp and holds for the -a square.")


# ----------------------------------------------------------------- Part 3
def part3():
    print("== Part 3: diagonal reflection sigma(x,y) = (y,x): exact sanity of the symmetry lemma")
    random.seed(20260923)
    taus = [Fr(0), Fr(1, 10), Fr(-1, 10), Fr(3, 7), Fr(-2, 9), Fr(5, 13), Fr(-7, 17), Fr(2, 5)]
    L = Fr(9, 2)
    bad_chord = bad_fold = bad_cont = 0
    checks = 0
    for tq in taus:
        c, s = pyth(tq)
        z = (Fr(random.randint(10, 35), 10), Fr(random.randint(10, 35), 10))
        Q = square(z, c, s)
        Qs = square((z[1], z[0]), s, c)          # sigma R_theta Q = R_(pi/2 - theta) Q
        # vertex sets must correspond
        vset = sorted((y, x) for x, y in Q["verts"])
        expect_ok = sorted(Qs["verts"]) == vset
        if not expect_ok:
            bad_chord += 1
        for tu in [Fr(1, 3), Fr(-1, 4), Fr(2, 11), Fr(1, 10)]:
            uc, us = pyth(tu)
            u, us_ = (uc, us), (us, uc)                # sigma u, i.e. phi -> pi/2 - phi
            if fold_tan(*rot_diff(c, s, *u)) != fold_tan(*rot_diff(s, c, *us_)):
                bad_fold += 1
            for j in range(-30, 90, 3):
                t = Fr(j, 13)
                checks += 1
                if chord(Q, u, t) != chord(Qs, us_, t):
                    bad_chord += 1
                if chord(container(L), u, t) != chord(container(L), us_, t):
                    bad_cont += 1
    expect("fold(theta - phi) = fold((pi/2 - theta) - (pi/2 - phi)) on 32 exact pairs", bad_fold == 0)
    expect("chord of Q on (phi, c) = chord of sigma(Q) on (pi/2 - phi, c): %d exact lines" % checks,
           bad_chord == 0)
    expect("container chord S_phi(c) = S_(pi/2 - phi)(c): %d exact lines" % checks, bad_cont == 0)
    uc, us = pyth(Fr(2, 11))
    same = all(N_count(L, (uc, us), h, r, c0) == N_count(L, (us, uc), h, r, c0)
               for h in (Fr(1), Fr(3, 4)) for r in (Fr(9, 10), Fr(1, 2)) for c0 in (Fr(0), Fr(1, 7)))
    expect("N(L; phi, h, rho, c0) = N(L; pi/2 - phi, h, rho, c0) on 8 exact parameter sets", same)


# ----------------------------------------------------------------- Part 4
def part4():
    print("== Part 4: for phi in (pi/4)Z the signed and unsigned folds coincide; otherwise not")
    taus = [Fr(k, 23) for k in range(-9, 10)]          # signed angles 2 atan(k/23), |angle| < 43 deg
    bad0 = bad45 = 0
    for tq in taus:
        c, s = pyth(tq)
        fc, fs = fold_cs(c, s)                         # rotation of the unsigned tilt fold(theta)
        for (uc, us), tag in (((Fr(1), Fr(0)), 0), ((Fr(1), Fr(1)), 45)):
            if fold_tan(*rot_diff(c, s, uc, us)) != fold_tan(*rot_diff(fc, fs, uc, us)):
                if tag == 0:
                    bad0 += 1
                else:
                    bad45 += 1
    expect("phi = 0: fold(theta - phi) = fold(fold(theta) - phi) for 19 signed angles", bad0 == 0)
    expect("phi = pi/4: fold(theta - phi) = fold(fold(theta) - phi) for 19 signed angles", bad45 == 0)
    uc, us = pyth(Fr(1, 10))
    diff = sum(1 for tq in taus if tq < 0 and
               fold_tan(*rot_diff(*pyth(tq), uc, us)) != fold_tan(*rot_diff(*fold_cs(*pyth(tq)), uc, us)))
    expect("phi = 2 atan(1/10) (not in (pi/4)Z): the folds differ for all 9 negative angles", diff == 9)


# ----------------------------------------------------------------- Part 5
def part5():
    print("== Part 5: E1 (negative control): its signed angle classes are MIXED-sign")
    path = os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")
    with open(path) as f:
        data = json.load(f)
    cls = {1: 0, -1: 0, 0: 0}
    for sqd in data["squares"]:
        cls[sign_class(Fr(sqd["cos"]), Fr(sqd["sin"]))] += 1
    print("  E1 signed classes mod pi/2: positive %d, negative %d, in (pi/4)Z %d" % (cls[1], cls[-1], cls[0]))
    expect("E1 has squares of both signs (so the one-sign corollary does not apply to it)",
           cls[1] > 0 and cls[-1] > 0 and sum(cls.values()) == 17)
    Ld = Fr(data["L"])
    expect("E1 side (60-digit data) < V = 11689/2500", Ld < Fr(11689, 2500))
    print("  (float label) E1 L ~ %.12f" % float(Ld))


# ----------------------------------------------------------------- Part 6
def interiors_disjoint(P, Q):
    """Separating-axis test for two unit squares with exact data: interiors are disjoint iff
    on some edge normal of P or Q the two closed projections overlap in at most one point."""
    for e in (P["e1"], P["e2"], Q["e1"], Q["e2"]):
        a = [v[0] * e[0] + v[1] * e[1] for v in P["verts"]]
        b = [v[0] * e[0] + v[1] * e[1] for v in Q["verts"]]
        if max(a) <= min(b) or max(b) <= min(a):
            return True
    return False


def part6():
    print("== Part 6: what 'open' means, n = 5: the unsigned bound for tilts {b}^5 is a packing inequality")
    cb, sb = pyth(Fr(1, 10))                   # b = 2 atan(1/10)
    w = cb + sb
    Ls = w + 2 / w
    expect("L* = w(b) + 2/w(b) = 34563/12019 and L* < 3 cos b (plateau condition)",
           Ls == Fr(34563, 12019) and Ls < 3 * cb)
    # (i) an exact one-sign packing of five squares at signed angle +b in [0, L*]^2
    cs = [(w / 2, w / 2), (Ls - w / 2, w / 2), (w / 2, Ls - w / 2), (Ls - w / 2, Ls - w / 2), (Ls / 2, Ls / 2)]
    sqs = [square(z, cb, sb) for z in cs]
    inside = all(0 <= x <= Ls and 0 <= y <= Ls for q in sqs for x, y in q["verts"])
    disj = all(interiors_disjoint(sqs[i], sqs[j]) for i in range(5) for j in range(i + 1, 5))
    expect("four corner squares + centre square, all at +b, form an admissible packing in [0, L*]^2",
           inside and disj)
    # (ii) below L*, parameters admissible for {+b} give N <= 4 (DTL certificate, one-sign)
    Lp = Ls - Fr(1, 10000)
    u = (cb, sb)
    ell = Lp * w - 2 * sb * cb
    rho = Fr(99999, 100000)
    eps = Fr(1, 10 ** 7)
    expect("window length l = L'w - sin 2b < 3 rho - eps with rho < 1", ell < 3 * rho - eps and rho < 1)
    mB, _ = support_range(container(Lp), u)
    c0 = mB + sb * cb - eps
    Np = N_count(Lp, u, Fr(1), rho, c0)
    print("  N(L* - 1/10000; phi=b, h=1, rho=99999/100000) = %d" % Np)
    expect("N <= 4 < 5 at L' = L* - 1/10000", Np <= 4)
    print("  => Phi_5({+b}) = L* exactly (lower side: analytic, every L < L*; upper side: packing (i)).")
    print("  => for 5-packings whose unsigned tilts all equal b, the UNSIGNED bound says L >= L*;")
    print("     for mixed-sign (+b/-b) packings this is an undecided packing inequality (not claimed).")


if __name__ == "__main__":
    d = part1()
    part2(d)
    part3()
    part4()
    part5()
    part6()
    print()
    if fails:
        print("FAILED EXPECTATIONS: %d" % len(fails))
        for f in fails:
            print("  - " + f)
        raise SystemExit(1)
    print("X-DTL-1 RESOLUTION CHECKS: ALL EXPECTATIONS MET")
