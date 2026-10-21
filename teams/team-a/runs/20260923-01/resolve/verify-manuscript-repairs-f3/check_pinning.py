#!/usr/bin/env python3
"""Exact checks for objection M7 (pinning step of thm:threetilted, SOLUTION.tex 899-903).

Resolver: Team A, run 20260923-01, resolve/verify-manuscript-repairs-f3.
All arithmetic is fractions.Fraction or int. No floats are used in any assertion.
Do not run with python -O (assertions are the certificate).

What is checked (the proof is the algebra in REPORT.txt; these are exact confirmations):

 P1  Telescoping identities (exact, symbolic in the sense of linear forms with
     Fraction coefficients): for a 5-chain in coordinate order with p1 >= w1/2,
     p_{k+1}-p_k >= (b_k+b_{k+1})/2, p5 <= L-w5/2, the lower and upper bounds
     p_j >= 1 + (2j-3) bmin/2 and p_j <= L0 - 1 - (9-2j) bmin/2 (j=2,3,4) follow
     with the explicit nonnegative slack decomposition printed below.
 P2  Tightness: an exact interval configuration attains every bound with equality
     (a 1-D relaxation, NOT a packing), so no constant in the pinning is wasteful.
 P3  Load-bearing clauses: (a) without L <= L0 the upper bounds fail (exact
     interval instance with L = L0 + 1/100); (b) without b_k >= bmin for interior
     members the lower bounds fail (exact instance). Both are 1-D relaxation
     instances showing each clause of the repair is used, not packings.
 P5  Statement of lem:chain alone does not give positions (translated tight
     configuration satisfies every sub-chain cost inequality but violates p2 bound).
 P4  Negative control (actual packings): Team B's exact rational E1 packing at
     L = V (commit 49d4f23) and the archived E1 at U (60-digit decimals read as
     exact rationals). Every x- and y-5-chain in coordinate order satisfies the
     pinning bounds with bmin = min_i 1/w_i (a valid choice: it equals 1/w(b) for
     b = the maximal tilt). Minimum slacks are reported.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f3/check_pinning.py
"""
import hashlib
import itertools
import json
import os
import subprocess
import sys
from fractions import Fraction as F

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", ".."))
L0 = F(11689, 2500)

fails = 0


def check(name, cond, detail=""):
    global fails
    tag = "PASS" if cond else "FAIL"
    if not cond:
        fails += 1
    print(f"[{tag}] {name}" + (f"  {detail}" if detail else ""))


# ---------------------------------------------------------------- P1
# Linear forms over the symbols below, with Fraction coefficients.
# Symbols: s1 = p1 - w1/2 >= 0 (containment, left end),
#          g1..g4 = (p_{k+1}-p_k) - (b_k+b_{k+1})/2 >= 0 (chain gaps),
#          e1 = (w1+1/w1)/2 - 1 >= 0 (AM-GM, left end),
#          d2..d4 = b_k - bmin >= 0 (interior box sides),
#          s5 = L - w5/2 - p5 >= 0, lam = L0 - L >= 0, e5 = (w5+1/w5)/2 - 1 >= 0.
# Lower bound for p_j: p_j = w1/2 + s1 + sum_{k<j} [g_k + (b_k+b_{k+1})/2]
#   = (w1+b1)/2 + s1 + sum_{k<j} g_k + sum_{k=2}^{j-1} b_k + b_j/2
#   = 1 + e1 + s1 + sum g + sum_{k=2}^{j-1}(bmin + d_k) + (bmin + d_j)/2.
# So p_j - (1 + (2j-3) bmin/2) = e1 + s1 + sum_{k<j} g_k + sum_{k=2}^{j-1} d_k + d_j/2,
# a nonnegative combination. We verify the identity exactly by evaluating both
# sides as Fractions on a grid of exact rational inputs (the identity is affine in
# the positions and in b_k; we check it at enough points to pin an affine form,
# and additionally at random points).


def lower_identity_holds(w, bmin, p):
    """w: widths w1..w5 (Fractions), p: positions p1..p5; returns (ok, slacks)."""
    b = [1 / x for x in w]
    s1 = p[0] - w[0] / 2
    g = [(p[k + 1] - p[k]) - (b[k] + b[k + 1]) / 2 for k in range(4)]
    e1 = (w[0] + 1 / w[0]) / 2 - 1
    d = [b[k] - bmin for k in range(5)]
    ok = True
    for j in (2, 3, 4):
        lhs = p[j - 1] - (1 + F(2 * j - 3, 2) * bmin)
        rhs = e1 + s1 + sum(g[: j - 1]) + sum(d[1 : j - 1]) + d[j - 1] / 2
        ok = ok and (lhs == rhs)
    return ok


def upper_identity_holds(w, bmin, p, L):
    b = [1 / x for x in w]
    s5 = L - w[4] / 2 - p[4]
    lam = L0 - L
    e5 = (w[4] + 1 / w[4]) / 2 - 1
    g = [(p[k + 1] - p[k]) - (b[k] + b[k + 1]) / 2 for k in range(4)]
    d = [b[k] - bmin for k in range(5)]
    ok = True
    for j in (2, 3, 4):
        # p_j = p5 - sum_{k=j}^{4} [g_k + (b_k+b_{k+1})/2]  (1-based k)
        # L0-1-(9-2j)bmin/2 - p_j = lam + s5 + e5 + sum_{k=j}^{4} g_k + sum_{k=j+1}^{4} d_k + d_j/2
        lhs = (L0 - 1 - F(9 - 2 * j, 2) * bmin) - p[j - 1]
        rhs = lam + s5 + e5 + sum(g[j - 1 : 4]) + sum(d[j : 4]) + d[j - 1] / 2
        ok = ok and (lhs == rhs)
    return ok


def p1_identities():
    import random

    rnd = random.Random(20260923)
    ws = [F(1), F(21, 20), F(11, 10), F(6, 5), F(13, 10), F(7, 5), F(141, 100)]
    n = 0
    ok = True
    for _ in range(4000):
        w = [rnd.choice(ws) for _ in range(5)]
        bmin = min(1 / x for x in w[1:4]) - F(rnd.randint(0, 50), 1000)
        # arbitrary rational positions (identity is algebraic, valid for any reals)
        p = [F(rnd.randint(-5000, 50000), 10000) for _ in range(5)]
        L = L0 - F(rnd.randint(0, 3000), 10000)
        ok = ok and lower_identity_holds(w, bmin, p) and upper_identity_holds(w, bmin, p, L)
        n += 1
    check("P1 lower/upper slack decompositions are exact identities", ok, f"({n} exact rational instances)")


# ---------------------------------------------------------------- P2 / P3


def extremal_left(w, L):
    b = [1 / x for x in w]
    p = [w[0] / 2]
    for k in range(4):
        p.append(p[-1] + (b[k] + b[k + 1]) / 2)
    return p


def extremal_right(w, L):
    b = [1 / x for x in w]
    p = [L - w[4] / 2]
    for k in range(3, -1, -1):
        p.insert(0, p[0] - (b[k] + b[k + 1]) / 2)
    return p


def pin_bounds(bmin, L0v):
    lo = {j: 1 + F(2 * j - 3, 2) * bmin for j in (2, 3, 4)}
    hi = {j: L0v - 1 - F(9 - 2 * j, 2) * bmin for j in (2, 3, 4)}
    return lo, hi


def p2_tightness():
    bmin = F(7071, 10000)  # any rational <= 1/sqrt2 < 1/w(b) for b<=pi/4 would do; here b_k := bmin exactly
    w = [F(1), 1 / bmin, 1 / bmin, 1 / bmin, F(1)]
    lo, hi = pin_bounds(bmin, L0)
    pl = extremal_left(w, L0)
    pr = extremal_right(w, L0)
    check("P2 lower bounds attained with equality (1-D relaxation)",
          all(pl[j - 1] == lo[j] for j in (2, 3, 4)))
    check("P2 upper bounds attained with equality at L = L0 (1-D relaxation)",
          all(pr[j - 1] == hi[j] for j in (2, 3, 4)))
    # chain property of the extremal configurations (consecutive touching, open intervals disjoint)
    b = [1 / x for x in w]
    okc = all(pl[k] + b[k] / 2 <= pl[k + 1] - b[k + 1] / 2 for k in range(4))
    okc = okc and all(pr[k] + b[k] / 2 <= pr[k + 1] - b[k + 1] / 2 for k in range(4))
    okc = okc and pl[0] - w[0] / 2 == 0 and pr[4] + w[4] / 2 == L0
    check("P2 extremal interval configurations satisfy chain + containment", okc)


def p3_load_bearing():
    bmin = F(7071, 10000)
    w = [F(1), 1 / bmin, 1 / bmin, 1 / bmin, F(1)]
    L = L0 + F(1, 100)
    lo, hi = pin_bounds(bmin, L0)
    pr = extremal_right(w, L)
    viol = [j for j in (2, 3, 4) if pr[j - 1] > hi[j]]
    check("P3a without L <= L0 the upper pinning fails (L = L0+1/100, interval instance)",
          viol == [2, 3, 4], f"violated j={viol}, excess={pr[3] - hi[4]}")
    # interior member with b_k < bmin: lower pinning fails
    w2 = [F(1), F(3, 2), 1 / bmin, 1 / bmin, F(1)]  # b_2 = 2/3 < bmin (w=3/2 > sqrt2 is not a tilt width:
    # this instance only shows the clause b_k >= bmin is used; it is outside the theorem's hypotheses)
    pl = extremal_left(w2, L0)
    check("P3b without b_2 >= bmin the lower pinning fails (interval instance outside hypotheses)",
          pl[1] < lo[2], f"p2 - lower = {pl[1] - lo[2]}")


# ---------------------------------------------------------------- P5
# The STATEMENT of lem:chain ("L >= cost of the chain", for every sub-chain) does
# not constrain positions. Translate the tight left configuration by -1/2: the
# chain property, the coordinate order and every sub-chain cost inequality
# L0 >= cost(S) still hold (they are translation invariant / position free), yet
# p2 < 1 + bmin/2. Hence the literal inference "chain inequality applied to
# sub-chains gives p2 >= 1 + bmin/2" is not valid from the statement alone; the
# containment p1 >= w1/2 inside the PROOF is the missing ingredient.


def cost(ws):
    mu = lambda w: (w - 1 / w) / 2
    return sum(1 / w for w in ws) + mu(ws[0]) + mu(ws[-1])


def p5_statement_insufficient():
    bmin = F(7071, 10000)
    w = [F(1), 1 / bmin, 1 / bmin, 1 / bmin, F(1)]
    b = [1 / x for x in w]
    p = [x - F(1, 2) for x in extremal_left(w, L0)]
    ischain = all(p[k] + b[k] / 2 <= p[k + 1] - b[k + 1] / 2 for k in range(4))
    order = all(p[k] < p[k + 1] for k in range(4))
    subok = all(cost([w[i] for i in S]) <= L0
                for m in range(1, 6) for S in itertools.combinations(range(5), m))
    lo, _ = pin_bounds(bmin, L0)
    check("P5 statement of lem:chain on all 31 sub-chains holds, chain+order hold, yet p2 < lower pin "
          "(containment dropped)", ischain and order and subok and p[1] < lo[2] and p[0] - w[0] / 2 < 0,
          f"p2 - lower = {p[1] - lo[2]}")


# ---------------------------------------------------------------- P4


def load_team_b_e1():
    rel = "teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"
    out = subprocess.run([GIT, "-C", ROOT, "show", f"49d4f23:{rel}"], capture_output=True, check=True).stdout
    h = hashlib.sha256(out).hexdigest()
    d = json.loads(out)
    L = F(d["L"])
    sq = [(F(s["x"]), F(s["y"]), F(s["cos"]), F(s["sin"])) for s in d["squares"]]
    return f"TeamB e1_rational_at_V @49d4f23 sha256={h[:16]}", L, sq


def load_archive_e1():
    path = os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")
    raw = open(path, "rb").read()
    h = hashlib.sha256(raw).hexdigest()
    d = json.loads(raw)
    L = F(d["L"])
    sq = [(F(s["x"]), F(s["y"]), F(s["cos"]), F(s["sin"])) for s in d["squares"]]
    return f"archive E1 candidate_data.json sha256={h[:16]}", L, sq


def control(label, L, sq, exact_trig):
    n = len(sq)
    check(f"P4 [{label}] 17 squares, L <= L0", n == 17 and L <= L0, f"L-L0={float(L - L0):.3e} (display only)")
    unit = [c * c + s * s for (_, _, c, s) in sq]
    if exact_trig:
        check(f"P4 [{label}] cos^2+sin^2 == 1 exactly", all(u == 1 for u in unit))
    else:
        dev = max(abs(u - 1) for u in unit)
        print(f"       [{label}] decimals: max |cos^2+sin^2-1| = {float(dev):.3e} (display only; rounding of the archive)")
    w = [abs(c) + abs(s) for (_, _, c, s) in sq]
    b = [1 / x for x in w]
    # containment of the axis projections (this is what p1 >= w1/2, p5 <= L - w5/2 use)
    cont = min(min(x - wi / 2, L - wi / 2 - x, y - wi / 2, L - wi / 2 - y) for (x, y, _, _), wi in zip(sq, w))
    if exact_trig:
        check(f"P4 [{label}] projections contained in [0,L] exactly", cont >= 0, f"min slack={float(cont):.3e}")
    else:
        print(f"       [{label}] min containment slack = {float(cont):.3e} (display only)")
    bmin = min(b)
    nchains = 0
    worst = None
    allok = True
    for axis in (0, 1):
        for idx in itertools.combinations(range(n), 5):
            ordered = sorted(idx, key=lambda i: sq[i][axis])
            p = [sq[i][axis] for i in ordered]
            bb = [b[i] for i in ordered]
            # chain = pairwise disjoint open intervals (p-b/2, p+b/2)
            ischain = all(
                (p[u] + bb[u] / 2 <= p[v] - bb[v] / 2) or (p[v] + bb[v] / 2 <= p[u] - bb[u] / 2)
                for u in range(5) for v in range(u + 1, 5)
            )
            if not ischain:
                continue
            nchains += 1
            if not all(p[k] < p[k + 1] for k in range(4)):
                allok = False
            for Lref in (L, L0):
                lo, hi = pin_bounds(bmin, Lref)
                for j in (2, 3, 4):
                    s_lo = p[j - 1] - lo[j]
                    s_hi = hi[j] - p[j - 1]
                    m = min(s_lo, s_hi)
                    if worst is None or m < worst:
                        worst = m
                    if exact_trig and m < 0:
                        allok = False
    check(f"P4 [{label}] five-chains exist (Theorem fivechain)", nchains > 0, f"#5-chains (x and y) = {nchains}")
    if exact_trig:
        check(f"P4 [{label}] every 5-chain satisfies the pinning bounds (with L and with L0)", allok,
              f"min slack = {float(worst):.6e} (display)")
    else:
        print(f"       [{label}] min pinning slack over all 5-chains = {float(worst):.6e} "
              f"(display; decimal data, see containment slack above)")
        check(f"P4 [{label}] pinning slack exceeds the data's rounding scale", worst > F(1, 10 ** 40),
              f"min slack = {float(worst):.6e}")


def main():
    print("M7 pinning checks (exact Fractions)")
    p1_identities()
    p2_tightness()
    p3_load_bearing()
    p5_statement_insufficient()
    lab, L, sq = load_team_b_e1()
    control(lab, L, sq, exact_trig=True)
    lab, L, sq = load_archive_e1()
    control(lab, L, sq, exact_trig=False)
    print(f"TOTAL FAIL = {fails}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
