"""Exact checks of the DTL facts and exact counterexamples to mis-stated conventions.
dtl-audit worker.  Exact Fraction arithmetic only; every decision is an exact
comparison.  Replay:  python -B check_facts.py      (expected last line: ALL CHECKS PASSED)

Part 1  Fact 1 (chord profile) against a brute-force polygon/line intersection,
        for Pythagorean folded angles, a = 0, and a = pi/4 (side-sqrt2 model).
Part 2  window endpoints, window length lambda = w - h sin 2a, open window at a = 0,
        empty strict-window at h = 1/cos a (why '>= h' and not '> h').
Part 3  universal admissibility: min_a lambda(a,h) = min(1, sqrt2 - h), 0 < h <= 1
        (spot checks; the proof is in DTL_REPAIRED.tex).
Part 4  exact counterexamples:
        C1  rho = lambda (non-strict) is false for open windows (n = 1).
        C2  closed chords violate Fact 3 (4 squares in [0,2]^2, line x = 1).
        C3  admissibility computed from UNSIGNED tilts is false: a square of angle
            -a is missed by a progression that is 'admissible' for +a.
"""
from fractions import Fraction as Fr
from math import floor
from dtl_exact import (pyth, unit_chord, window, lam, polygon_chord_horizontal,
                       square_vertices, dtl_count, sqrt2_bounds, rel_cs, fold_cs,
                       lattice_ks)

FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("  FAIL:", msg)


TAUS = [Fr(0), Fr(1, 50), Fr(1, 10), Fr(1, 7), Fr(1, 5), Fr(1, 4), Fr(3, 10),
        Fr(1, 3), Fr(2, 5), Fr(41, 99)]          # tan(a/2); 41/99 < tan(pi/8) = 0.41421...


def part1():
    print("Part 1: Fact 1 chord profile vs exact polygon chords")
    for tau in TAUS:
        c, s = pyth(tau)
        assert c >= s >= 0 and c * c + s * s == 1
        V = square_vertices(c, s)
        w = c + s
        special = {Fr(0), s, c, w, s / 2, (s + c) / 2, (c + w) / 2, -Fr(1, 3), w + Fr(1, 7)}
        grid = {w * Fr(j, 97) for j in range(-3, 101)}
        npts = 0
        for t in sorted(special | grid):
            f_poly = polygon_chord_horizontal(V, t)
            f_form = unit_chord(t, c, s)
            check(f_poly == f_form, f"tau={tau} t={t}: polygon {f_poly} vs formula {f_form}")
            npts += 1
        # supporting lines: interior chord vanishes (STATUS correction 9)
        check(unit_chord(0, c, s) == 0 and unit_chord(w, c, s) == 0, "supporting lines")
        # area identity  int_0^w f = 1  (exact, piecewise linear with breaks s, c)
        if s > 0:
            area = s * (1 / c) / 2 + (c - s) * (1 / c) + s * (1 / c) / 2
        else:
            area = Fr(1)
        check(area == 1, f"area tau={tau}")
        print(f"  tau={str(tau):6s} a~{float(2*__import__('math').atan(tau))*57.29578:6.3f} deg:"
              f" {npts} offsets agree; plateau 1/c={float(1/c):.5f}, width w={float(w):.5f}")
    # a = pi/4 exactly: square of side sqrt2 with vertices (0,0),(1,1),(0,2),(-1,1)
    D = [(Fr(0), Fr(0)), (Fr(1), Fr(1)), (Fr(0), Fr(2)), (Fr(-1), Fr(1))]
    for j in range(-2, 43):
        t = Fr(j, 20)
        expect = 2 * min(t, 2 - t) if 0 < t < 2 else Fr(0)
        check(polygon_chord_horizontal(D, t) == expect, f"45deg t={t}")
    print("  a = pi/4 (side-sqrt2 model): chord = 2 min(t, 2-t) = sqrt2 * f(t/sqrt2) on 45 offsets")


def part2():
    print("Part 2: windows W(h) = {t : f(t) >= h}")
    for tau in TAUS:
        c, s = pyth(tau)
        for h in [Fr(1, 10), Fr(1, 2), Fr(7, 10), Fr(1), 1 / c]:
            if h * c > 1:
                continue
            lo, hi, closed = window(c, s, h)
            check(hi - lo == lam(c, s, h), f"length tau={tau} h={h}")
            if s > 0:
                check(closed and unit_chord(lo, c, s) >= h and unit_chord(hi, c, s) >= h,
                      f"closed endpoints tau={tau} h={h}")
                eps = Fr(1, 10 ** 9)
                check(unit_chord(lo - eps, c, s) < h and unit_chord(hi + eps, c, s) < h,
                      f"maximality tau={tau} h={h}")
                check(0 < lo and hi < c + s, f"window strictly inside (0,w) tau={tau} h={h}")
            else:
                check(not closed and unit_chord(0, c, s) == 0 and unit_chord(1, c, s) == 0
                      and unit_chord(Fr(1, 10 ** 9), c, s) == 1, "a=0 open window")
        if s > 0 and s < c:
            # strict version {f > h} is EMPTY at h = 1/c although {f >= h} has length c - s > 0
            h = 1 / c
            lo, hi, _ = window(c, s, h)
            check(lo == s and hi == c and all(unit_chord(t, c, s) <= h for t in
                                              [s, (s + c) / 2, c, s / 2, c + s / 2]),
                  "strict window empty at h = M(a)")
    print("  window endpoints exact, lengths = w - h sin2a, a=0 window open (0,1),"
          " {f > 1/c} empty while {f >= 1/c} = [s, c]")


def part3():
    print("Part 3: universal admissibility  min_a lambda(a,h) = min(1, sqrt2 - h), 0 < h <= 1")
    s2lo, s2hi = sqrt2_bounds()
    for h in [Fr(j, 20) for j in range(1, 21)]:
        lmin = min(lam(*pyth(tau), h) for tau in [Fr(j, 1000) for j in range(0, 415)])
        # lambda(pi/4,h) = sqrt2 - h lies in [s2lo - h, s2hi - h]; lambda(0,h) = 1
        bound_hi = min(Fr(1), s2hi - h)
        check(lmin >= min(Fr(1), s2lo - h) - Fr(1, 10 ** 4), f"lower h={h}")  # grid stops at tau=0.414
        check(lmin <= Fr(1), f"upper h={h}")
    # monotonicity for h >= 1/2: lambda nonincreasing along the Pythagorean grid
    for h in [Fr(1, 2), Fr(3, 4), Fr(1)]:
        vals = [lam(*pyth(Fr(j, 1000)), h) for j in range(0, 415)]
        check(all(vals[i + 1] <= vals[i] for i in range(len(vals) - 1)), f"monotone h={h}")
    # for h < 1/2 lambda is NOT monotone (interior maximum), min still at an endpoint
    h = Fr(2, 5)
    vals = [lam(*pyth(Fr(j, 1000)), h) for j in range(0, 415)]
    check(max(vals) > vals[0] and max(vals) > vals[-1], "h=2/5 interior max")
    print("  spot checks pass (h >= 1/2 monotone; h = 2/5 has an interior maximum,"
          " endpoints still minimal)")


def part4():
    print("Part 4: exact counterexamples to mis-stated conventions")
    # C1: n = 1, L = 1, Q = [0,1]^2, phi = 0 (lines x = c), h = 1, rho = 1 = lambda, c0 = 0
    N = dtl_count(1, Fr(1), Fr(0), 1, 1, 0)
    check(N == 0, "C1 count")
    print(f"  C1: [0,1]^2 in [0,1]^2, h=1, rho=1=lambda, c0=0: lines x=0,1 carry interior "
          f"chord 0; N = {N} < n = 1.  Strict rho < lambda is necessary for a = 0.")
    # C2: closed chords.  squares [0,1]^2,[1,2]x[0,1],[0,1]x[1,2],[1,2]^2 in [0,2]^2; line x = 1
    sq = [(0, 0), (1, 0), (0, 1), (1, 1)]
    closed_chords = sum(1 for (x, y) in sq if x <= 1 <= x + 1)          # closed square meets x=1 in an edge of length 1
    open_chords = sum(1 for (x, y) in sq if x < 1 < x + 1)
    S = 2
    check(closed_chords == 4 and closed_chords > floor(Fr(S, 1)) and open_chords == 0, "C2")
    print(f"  C2: 4 unit squares tiling [0,2]^2, line x=1: {closed_chords} CLOSED chords of"
          f" length 1 > floor(S/h) = {floor(Fr(S,1))}; interior chords: {open_chords}.")
    # C3: unsigned-tilt admissibility.  a = 2 arctan(1/10) ~ 11.42 deg.
    ca, sa = pyth(Fr(1, 10))
    # square Q with angle -a;  direction phi = +a.  Unsigned reading: alpha = fold(|-a| - a) = 0.
    c_rel, s_rel = fold_cs(*rel_cs(ca, -sa, ca, sa))       # true alpha = fold(-2a) = 2a
    check((c_rel, s_rel) == fold_cs(ca * ca - sa * sa, 2 * sa * ca), "C3 relative angle = 2a")
    h = Fr(1)
    lam_true = lam(c_rel, s_rel, h)
    rho = Fr(99, 100)                                       # 'admissible' for alpha = 0 (rho < 1)
    check(lam_true < rho < 1, "C3 lam_true < rho < 1")
    lo, hi, closed = window(c_rel, s_rel, h)                # t-window of Q, t from Q's lowest line
    # choose c0 so that the progression c0 + rho Z has points lo - 1/1000 and lo - 1/1000 + rho > hi
    c0 = lo - Fr(1, 1000)
    check(c0 + rho > hi, "C3 progression jumps over window")
    ks = [k for k in lattice_ks(c0, rho, 0, c_rel + s_rel)]
    chords = [unit_chord(c0 + k * rho, c_rel, s_rel) for k in ks]
    check(all(ch < h for ch in chords), "C3 all chords < h")
    print(f"  C3: square of angle -a, lines of direction +a (a = 2atan(1/10) ~ 11.42 deg)."
          f" Unsigned reading gives alpha=0, lambda=1, so rho = 99/100 looks admissible;"
          f" true alpha = 2a, lambda = {lam_true} ~ {float(lam_true):.5f} < rho, and the"
          f" progression c0 = lo - 1/1000 meets the square's interior only in chords"
          f" {[float(x) for x in chords]} < h = 1.  Step 'every i is counted' fails.")


def part5():
    print("Part 5: container profile S(c) (rotated case beta > 0) vs exact polygon chords")
    from dtl_exact import container_S
    for tau_phi in [Fr(0), Fr(1, 9), Fr(1, 5), Fr(1, 3), Fr(2, 5), Fr(3, 5), Fr(1), Fr(3, 2), Fr(7, 3)]:
        cu, su = pyth(tau_phi)                       # normal u = (cu, su), any quadrant
        L = Fr(4675, 1000)
        B = [(Fr(0), Fr(0)), (L, Fr(0)), (L, L), (Fr(0), L)]
        Bf = [(-su * x + cu * y, cu * x + su * y) for (x, y) in B]   # (along, normal)
        cmin = min(p[1] for p in Bf)
        cb, sb = fold_cs(cu, su)
        for j in range(-5, 140):
            c = cmin + Fr(j, 20)
            check(polygon_chord_horizontal(Bf, c) == container_S(L, c - cmin, cb, sb),
                  f"container tau_phi={tau_phi} j={j}")
    print("  S(c) = L f(t/L; beta), t = c - min_B <x,u>, agrees exactly for 9 directions"
          " (all quadrants) x 145 offsets")


if __name__ == "__main__":
    part1(); part2(); part3(); part4(); part5()
    print("ALL CHECKS PASSED" if not FAILS else f"{len(FAILS)} FAILURES")
