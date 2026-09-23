"""binding_check.py -- resolver adversary-rks1-f1 (own code; standard library + Fraction only; imports
nothing from the producer or the kernels).  Exact checks behind the resolution of G4-1:

 A  constants: w(r) < W0, w increasing on [0, r], near-axis width 1 + 1/64 < W0, MMIN < r < MMAX.
 B  class-count lemma: with e exceptional squares (tilt > 1/64) and 17 - e near-axis squares, H16-R3
    (at least two widths > W0) leaves at most max(0, e - 2) exceptional squares of width <= W0; the
    cut E'_N = {at least two of the N job coordinates <= r} is implied for every choice of N job squares
    iff min(N, e - 2) <= 1.  Exhaustive over e = 2..6, N = 2..3, all narrow/wide patterns and all choices.
    Exact width profile for e = 4 (C13) showing why H16-R3 does not yield the cut there.
 C  hole-binding lemma: for every hole list over U = {-1..4}^2 of length 0..3, occ is computed with the
    host kernels' expression [(k,l) in {0..3}^2 : (k,l) not in [tuple(h) for h in holes]]; the repaired
    predicate (exactly two entries, ints in 0..3, distinct) implies |occ| = 14, and for two-entry int
    lists it is equivalent to |occ| = 14.  The adversary's D5/D6 and other unbound headers are listed.
 D  rk-leaf containment: a closed box with at least two coordinates having upper end <= r lies in E'_N;
    the declared cut pieces lie in E'_N (exact, on a breakpoint grid including r and r +- 2^-40).
Prints 'BINDING CHECK PASS' or raises.  Explicit raises only (valid under python -O)."""
import itertools
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True


def need(c, msg):
    if not c:
        raise SystemExit("FAIL: " + msg)


W0 = F(5479, 5000)
R = F(54310919, 2 ** 30)
MMIN, MMAX = F(1, 128), F(41422, 100000)


def w(m):
    return (1 - m * m + 2 * m) / (1 + m * m)


# ---------------------------------------------------------------- A
need(w(R) < W0, "w(r) < W0")
need(1 - 2 * R - R * R > 0, "w' > 0 on [0, r]  (w' = 2(1-2m-m^2)/(1+m^2)^2, and 1-2m-m^2 decreasing)")
need(1 + F(1, 64) < W0, "near-axis width: cos t + sin t <= 1 + t <= 65/64 < W0")
need(MMIN < R < MMAX and MMAX * MMAX + 2 * MMAX - 1 > 0, "domain constants")
print("A constants: W0 - w(r) =", W0 - w(R), "> 0")

# ---------------------------------------------------------------- B
table = {}
for e in range(2, 7):
    for N in (2, 3):
        if N > e:
            continue
        worst = 0
        for pat in itertools.product((0, 1), repeat=e):          # 1 = narrow (width <= W0)
            if e - sum(pat) < 2:                                   # H16-R3: >= 2 wide, all among the exceptional
                continue
            for S in itertools.combinations(range(e), N):
                worst = max(worst, sum(pat[i] for i in S))
        valid = worst <= 1
        need(valid == (min(N, e - 2) <= 1), "lemma B formula")
        table[(e, N)] = (worst, valid)
need(table[(3, 2)][1] and table[(3, 3)][1], "cut valid in C14 (e = 3) for pairs and triples")
need(not table[(4, 2)][1] and not table[(4, 3)][1], "cut NOT implied in C13 (e = 4)")
need(table[(2, 2)][1], "pair cut implied in C15 (e = 2)")
print("B max #narrow among N job squares (e, N): worst, cut implied:",
      {"%d,%d" % k: v for k, v in sorted(table.items())})
# exact e = 4 width profile: 13 near-axis (m = 0), two exceptional narrow m = 1/64, two wide m = 1/4.
# m = 1/64 is exceptional: t = 2 atan(1/64) > 1/64 since tan(1/128) <= 2/128 = 1/64 (tan x <= 2x on [0,1]).
prof = [F(0)] * 13 + [F(1, 64)] * 2 + [F(1, 4)] * 2
need(sum(1 for m in prof if w(m) > W0) >= 2, "profile satisfies the H16-R3 conclusion")
need(all(MMIN <= m <= R for m in prof[13:15]), "the two narrow exceptional squares lie in [1/128, r]^2")
print("B C13 profile: widths > W0:", sum(1 for m in prof if w(m) > W0), "; pair (1/64,1/64) in the cut box;",
      "w(1/64) =", float(w(F(1, 64))), "w(1/4) =", w(F(1, 4)), "(a width profile, NOT a packing)")

# ---------------------------------------------------------------- C
GRID = [(k, l) for k in range(4) for l in range(4)]


def occ_of(holes):
    hl = [tuple(h) for h in holes]
    return [c for c in GRID if c not in hl]


def repaired_pred(holes):
    if not (isinstance(holes, list) and len(holes) == 2):
        return False
    for h in holes:
        if not (isinstance(h, (list, tuple)) and len(h) == 2 and all(type(x) is int and 0 <= x <= 3 for x in h)):
            return False
    return tuple(holes[0]) != tuple(holes[1])


U = [[k, l] for k in range(-1, 5) for l in range(-1, 5)]
nacc = n14 = 0
for n in range(0, 4):
    for H in itertools.product(U, repeat=n):
        H = [list(h) for h in H]
        o = len(occ_of(H))
        p = repaired_pred(H)
        if p:
            nacc += 1
            need(o == 14, "repaired predicate implies 14 cores")
        if n == 2 and o == 14:
            n14 += 1
            need(p, "two-entry int lists: 14 cores implies the predicate")
need(nacc == 16 * 15, "accepted = ordered pairs of distinct grid cells (240)")
extra = {
    "D5 [[1,1],[2,2],[0,0]]": [[1, 1], [2, 2], [0, 0]],
    "D6 [[1,1]]": [[1, 1]],
    "dup [[1,1],[1,1]]": [[1, 1], [1, 1]],
    "off-grid [[1,1],[9,9]]": [[1, 1], [9, 9]],
    "junk third [[1,1],[2,2],[9,9]]": [[1, 1], [2, 2], [9, 9]],
    "float [[1.0,1],[2,2]]": [[1.0, 1], [2, 2]],
    "bool [[True,True],[2,2]]": [[True, True], [2, 2]],
    "genuine [[1,1],[2,2]]": [[1, 1], [2, 2]],
}
rows = {k: (len(occ_of(v)), repaired_pred(v)) for k, v in extra.items()}
need(rows["D5 [[1,1],[2,2],[0,0]]"] == (13, False) and rows["D6 [[1,1]]"] == (15, False), "D5/D6")
need(rows["dup [[1,1],[1,1]]"] == (15, False) and rows["off-grid [[1,1],[9,9]]"] == (15, False), "dup/off-grid")
need(rows["genuine [[1,1],[2,2]]"] == (14, True), "genuine")
print("C hole lists checked over {-1..4}^2, length 0..3; accepted:", nacc, "; (|occ|, accepted):", rows)

# ---------------------------------------------------------------- D
tiny = F(1, 2 ** 40)
pts = [MMIN, R - tiny, R, R + tiny, F(1, 8), MMAX]
for N in (2, 3):
    ivs = [(a, b) for a in pts for b in pts if a < b]
    for box in itertools.product(ivs, repeat=N):
        if sum(1 for (lo, hi) in box if hi <= R) >= 2:
            # every point of the closed box has those coordinates <= hi <= r: inside E'_N
            corners = itertools.product(*[(lo, hi) for lo, hi in box])
            need(all(sum(1 for x in c if x <= R) >= 2 for c in corners), "rk box corners in E'_N")
    for S in itertools.combinations(range(N), 2):
        piece = [(F(0), R) if i in S else (F(0), MMAX) for i in range(N)]
        need(all(sum(1 for x in c if x <= R) >= 2 for c in itertools.product(*piece)), "cut piece in E'_N")
print("D rk boxes and cut pieces inside E'_N (N = 2, 3)")
print("BINDING CHECK PASS")
