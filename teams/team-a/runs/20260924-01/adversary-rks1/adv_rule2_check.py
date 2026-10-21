"""adv_rule2_check.py -- adversary-rks1: own exact checks for the pair cut, the triple cut E'_3 and
closure Rule 2 of TEAM-A-R02-C14RKS1 (c14-rev5-lemmas REPORT.txt 1.3, INTEGRATION.txt 5).
Imports nothing from the producer.  Exact integers / Fractions; explicit raises (valid under -O).

  R0  threshold: w(m) = (1 - m^2 + 2m)/(1 + m^2); w(r) < W0 = 5479/5000; w'(m) = 2(1-2m-m^2)/(1+m^2)^2 > 0
      on [0, r] (1 - 2r - r^2 > 0); m0 = (5000 - sqrt(19980559))/10479 (smaller root of w = W0)
      satisfies r < m0 <= r + 2^-32 (integer squaring);  near-axis width 1 + sin t <= 65/64 < W0.
  R1  pair: [MMIN,M]^2 = cut [MMIN,r]^2  U  [r,M]x[MMIN,M]  U  [MMIN,M]x[r,M]   (closed sets).
  R2  triple: [MMIN,M]^3 = E'_3 U K_3, E'_3 = U_{i<j} {m_i <= r, m_j <= r},
      K_3 = U_{i<j} {m_i >= r, m_j >= r}   (the kept cover; Rule 2's wide-wide boxes).
  R3  Rule 2 case analysis: for each of the 8 patterns (m_i <= r or m_i > r), either the pattern has
      two small coordinates (point in E'_3, excluded by H16-R3) or some pair has both coordinates in
      (r, M] subset of [r, M]  (excluded by that pair's wide-wide certificate).
  R4  exact random + boundary points (coordinates exactly r, MMIN, M) agree with R2/R3.
Coverage method (independent of the producer's exact_cover): all sets are unions of closed boxes
aligned with the breakpoints {MMIN, r, M}; a closed aligned box contains an open elementary cell
iff it contains the cell's midpoint; a finite union of closed sets is closed, so covering every open
elementary cell covers the closed domain.
Prints 'ADV RULE2 CHECK PASS'.
"""
import itertools
import random
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
W0 = F(5479, 5000)
R = F(54310919, 2 ** 30)
MMIN, M = F(1, 128), F(41422, 100000)


def fail(msg):
    raise SystemExit("ADV RULE2 CHECK FAIL: " + msg)


def w(m):
    return (1 - m * m + 2 * m) / (1 + m * m)


def R0():
    if not w(R) < W0:
        fail("w(r) < W0")
    if not 1 - 2 * R - R * R > 0:
        fail("monotone on [0,r]")
    # m0 = (5000 - sqrt(19980559))/10479 ; r < m0  <=>  5000 - 10479 r > sqrt(19980559)
    t = 5000 - 10479 * R
    if not (t > 0 and t * t > 19980559):
        fail("r < m0")
    t2 = 5000 - 10479 * (R + F(1, 2 ** 32))
    if not (t2 > 0 and t2 * t2 <= 19980559):
        fail("m0 <= r + 2^-32")
    # w(m) = W0 <=> 10479 m^2 - 10000 m + 479 = 0  (check the quadratic)
    for mm in (F(0), F(1, 7), R, F(2, 5)):
        lhs = w(mm) - W0
        rhs = -(10479 * mm * mm - 10000 * mm + 479) / (5000 * (1 + mm * mm))
        if lhs != rhs:
            fail("quadratic identity")
    if not F(65, 64) < W0:
        fail("near-axis width")
    if not (MMIN < R < M and M * M + 2 * M - 1 > 0):
        fail("domain constants")
    return str(W0 - w(R))


BP = [MMIN, R, M]
CELLS1 = [(BP[0], BP[1]), (BP[1], BP[2])]


def covered(domain_dim, boxes):
    """every open elementary cell of [MMIN,M]^n lies in some closed box (midpoint test)."""
    for cell in itertools.product(CELLS1, repeat=domain_dim):
        mid = [(a + b) / 2 for a, b in cell]
        if not any(all(bx[i][0] <= mid[i] <= bx[i][1] for i in range(domain_dim)) for bx in boxes):
            return False, cell
    return True, None


def R1():
    cut = [((MMIN, R), (MMIN, R))]
    keep = [((R, M), (MMIN, M)), ((MMIN, M), (R, M))]
    ok, c = covered(2, cut + keep)
    if not ok:
        fail("pair cover")
    ok2, _ = covered(2, keep)
    if ok2:
        fail("keep alone should not cover (sanity)")
    return True


def R2():
    E3 = [tuple((MMIN, R) if i in S else (MMIN, M) for i in range(3)) for S in itertools.combinations(range(3), 2)]
    K3 = [tuple((R, M) if i in S else (MMIN, M) for i in range(3)) for S in itertools.combinations(range(3), 2)]
    ok, c = covered(3, E3 + K3)
    if not ok:
        fail("triple cover")
    for drop in range(3):
        ok2, _ = covered(3, E3 + K3[:drop] + K3[drop + 1:])
        if ok2:
            fail("dropping a kept wide-wide box should lose coverage (sanity)")
    return True


def R3():
    n = 0
    for pat in itertools.product((True, False), repeat=3):      # True: m_i <= r
        small = sum(pat)
        pairs = [(i, j) for i, j in itertools.combinations(range(3), 2) if not pat[i] and not pat[j]]
        if small >= 2:
            continue
        if not pairs:
            fail("pattern without a wide pair: %s" % (pat,))
        n += 1
    return n


def inE3(p):
    return sum(1 for x in p if x <= R) >= 2


def R4(rng):
    pts = []
    special = [MMIN, R, M, R + F(1, 2 ** 40), R - F(1, 2 ** 40)]
    for p in itertools.product(special, repeat=3):
        pts.append(p)
    for _ in range(3000):
        pts.append(tuple(MMIN + (M - MMIN) * F(rng.randint(0, 10 ** 9), 10 ** 9) for _ in range(3)))
    for p in pts:
        wide_pairs = [(i, j) for i, j in itertools.combinations(range(3), 2) if R <= p[i] <= M and R <= p[j] <= M]
        if not inE3(p) and not wide_pairs:
            fail("point neither in E'_3 nor in a wide-wide pair box: %s" % (p,))
        # the H16-R3 consequence: at most one m_i <= r for an actual C14 packing; E'_3 is exactly the violation
        narrow = sum(1 for x in p if w(x) <= W0 and x <= R)
        if inE3(p) != (narrow >= 2):
            fail("E'_3 membership vs two narrow coordinates")
    return len(pts)


def main():
    rng = random.Random(924)
    g = R0()
    R1()
    R2()
    n3 = R3()
    n4 = R4(rng)
    print("R0 threshold ok; W0 - w(r) =", g)
    print("R1 pair cover by cut + two rectangles: exact (elementary cells); rectangles alone do not cover")
    print("R2 triple cover by E'_3 + three wide-wide slabs: exact; dropping any slab loses coverage")
    print("R3 Rule-2 patterns with at most one small coordinate:", n3, "(each has a wide pair)")
    print("R4 exact points checked:", n4)
    print("ADV RULE2 CHECK PASS")


if __name__ == "__main__":
    main()
