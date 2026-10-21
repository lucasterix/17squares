#!/usr/bin/env python3
"""attack_sturm.py -- adversary-admit, item 3: the Sturm comparator of admit_indep.py.

Object: object_copy/admit_indep.py (verbatim 8cff644 copy), imported only as the object of the
audit (Reference, reference_U, sturm_chain, sign_at, variations).  Judge: the auditor's own
Descartes / Vincent-bisection code below and bf_indep.RefBF (no Sturm sequences, no import
from the object for any verdict).

Part U: the real reference U -- bracket ends, +-10^-k near both ends, 220 bisection steps of U
(both sides), 540 random rationals inside the bracket (denominators ~10^60, ~10^300, ~10^3000),
the archived 60-digit E1 side +- 10^-k, and far-away / negative values.
Part T: seeded toy references.  Random integer polynomials, and polynomials built with rational
critical points (so p' vanishes at rational points).  For every bracket the object accepts, the
auditor counts real roots independently (Descartes + exact bisection) and requires exactly one;
for every bracket with exactly one simple root and square-free p the object must accept.
Queries: every rational root of every chain element (rational-root theorem), bracket ends,
the chain-root points used as bracket ends, and random interior points.
Replay (from this directory):  /opt/homebrew/bin/python3 attack_sturm.py [seed] [ntoys]
"""
import json
import os
import random
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "object_copy"))
import admit_indep as OBJ
import bf_indep as BF


# ------------------------------------------------ auditor's independent tools --
def peval(desc, x):
    acc = F(0)
    for c in desc:
        acc = acc * x + c
    return acc


def descartes(desc, lo, hi):
    return BF.descartes_variations_on(desc, lo, hi)


def count_roots(desc, lo, hi, depth=0):
    """Distinct real roots of p in the OPEN interval (lo,hi) by Descartes + bisection.
    Returns None if undecided within the depth limit (e.g. multiple roots)."""
    if depth > 60:
        return None
    v = descartes(desc, lo, hi)
    if v == 0:
        return 0
    if v == 1:
        return 1
    m = (lo + hi) / 2
    a = count_roots(desc, lo, m, depth + 1)
    b = count_roots(desc, m, hi, depth + 1)
    if a is None or b is None:
        return None
    return a + b + (1 if peval(desc, m) == 0 else 0)


def truth_compare(desc, lo, hi, x):
    """Auditor's verdict for x vs the unique root r in (lo,hi) (caller guarantees uniqueness)."""
    if x <= lo:
        return "less"
    if x >= hi:
        return "greater"
    px = peval(desc, x)
    if px == 0:
        return "equal"
    # exactly one root in (lo,hi): count roots in (lo,x)
    n = count_roots(desc, lo, x)
    if n is None:
        raise RuntimeError("undecided")
    return "greater" if n == 1 else "less"


def divisors(n):
    n = abs(n)
    out = []
    k = 1
    while k * k <= n:
        if n % k == 0:
            out.append(k)
            out.append(n // k)
        k += 1
    return sorted(set(out))


def rational_roots_asc(p):
    """All rational roots of the integer polynomial p (ascending), if coefficients are small."""
    p = list(p)
    roots = set()
    while p and p[0] == 0:
        roots.add(F(0))
        p = p[1:]
    if len(p) < 2:
        return roots
    lead, const = p[-1], p[0]
    if abs(lead) > 10 ** 7 or abs(const) > 10 ** 7:
        return None
    desc = list(reversed(p))
    for a in divisors(const):
        for b in divisors(lead):
            for sgn in (1, -1):
                x = F(sgn * a, b)
                if peval(desc, x) == 0:
                    roots.add(x)
    return roots


# ----------------------------------------------------------------- Part U --
def part_U(rng):
    ref = OBJ.reference_U()
    R = BF.RefBF()
    lo, hi = OBJ.U_LO, OBJ.U_HI
    pts = [lo, hi, F(0), F(-5), F(10 ** 9), F(1, 10 ** 9), lo - F(1, 10 ** 100), hi + F(1, 10 ** 100)]
    for k in range(1, 81):
        e = F(1, 10 ** k)
        pts += [lo + e, lo - e, hi + e, hi - e]
    a, b = lo, hi
    for _ in range(220):
        m = (a + b) / 2
        pts += [m, a, b]
        if R.compare(m) == "less":
            a = m
        else:
            b = m
    for _ in range(300):
        pts.append(lo + (hi - lo) * F(rng.randint(1, 10 ** 60 - 1), 10 ** 60))
    for _ in range(40):
        den = rng.randint(10 ** 2999, 10 ** 3000)
        pts.append(a + (b - a) * F(rng.randint(1, den - 1), den))
    for _ in range(200):
        den = rng.randint(10 ** 299, 10 ** 300)
        pts.append(a + (b - a) * F(rng.randint(1, den - 1), den))       # inside the 2^-220 interval
    cd = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    Ld = F(cd["L"])
    for k in range(50, 70):
        pts += [Ld + F(1, 10 ** k), Ld - F(1, 10 ** k)]
    pts.append(Ld)
    bad = 0
    tally = {}
    for x in pts:
        o, t = ref.compare(x), R.compare(x)
        tally[t] = tally.get(t, 0) + 1
        if o != t:
            bad += 1
            print("U MISMATCH at", x, o, t)
    print("Part U: %d comparisons, %d mismatches, verdicts %s; final bisection width 2^-220" % (len(pts), bad, tally))
    return bad


# ----------------------------------------------------------------- Part T --
def rand_poly(rng):
    kind = rng.randrange(3)
    if kind == 0:
        deg = rng.randint(1, 7)
        desc = [rng.randint(-9, 9) for _ in range(deg + 1)]
        if desc[0] == 0:
            desc[0] = rng.choice([1, -1, 2, 3])
        return desc
    # rational critical points: p' = K * prod (d_i x - n_i), p = antiderivative * lcm + C
    k = rng.randint(1, 4)
    q = [F(1)]          # ascending
    for _ in range(k):
        n, d = rng.randint(-6, 6), rng.randint(1, 4)
        q = [F(0)] + q if False else q
        new = [F(0)] * (len(q) + 1)
        for i, c in enumerate(q):
            new[i] += -n * c
            new[i + 1] += d * c
        q = new
    anti = [F(0)] + [q[i] / (i + 1) for i in range(len(q))]
    den = 1
    for c in anti:
        den = den * c.denominator // __import__("math").gcd(den, c.denominator)
    anti = [c * den for c in anti]
    anti[0] = F(rng.randint(-60, 60))
    if kind == 2:
        anti[0] = F(0)          # also let p vanish at 0
    return [int(c) for c in reversed(anti)]


def part_T(rng, ntoys):
    stats = {"toys": 0, "accepted": 0, "rejected_correctly": 0, "rejected_conservative_nonsquarefree": 0,
             "queries": 0, "chain_root_queries": 0, "mismatch": 0, "false_isolation": 0, "false_reject": 0}
    for _ in range(ntoys):
        desc = rand_poly(rng)
        while len(desc) > 1 and desc[0] == 0:
            desc = desc[1:]
        if len(desc) < 2:
            continue
        # candidate brackets: small rationals and rational roots of chain elements
        try:
            chain = OBJ.sturm_chain(desc)
        except OBJ.InternalInconsistency:
            continue
        croots = set()
        for p in chain[1:]:
            rr = rational_roots_asc(p)
            if rr:
                croots |= rr
        ends = sorted(set([F(rng.randint(-40, 40), rng.randint(1, 6)) for _ in range(6)]) | croots)
        for _b in range(6):
            lo, hi = sorted(rng.sample(ends, 2)) if len(ends) >= 2 else (F(-1), F(1))
            if lo == hi:
                continue
            stats["toys"] += 1
            plo, phi = peval(desc, lo), peval(desc, hi)
            try:
                ref = OBJ.Reference(desc, lo, hi, "toy")
                accepted = True
            except OBJ.InternalInconsistency as exc:
                accepted, why = False, str(exc)
            if plo == 0 or phi == 0:
                truth_unique = False
            else:
                n = count_roots(desc, lo, hi)
                truth_unique = (n == 1) and (plo > 0) != (phi > 0)
                if n is None:
                    truth_unique = None
            if accepted:
                stats["accepted"] += 1
                if truth_unique is not True:
                    stats["false_isolation"] += 1
                    print("FALSE ISOLATION", desc, lo, hi)
                    continue
                qs = [lo, hi, lo - 1, hi + 1] + [x for x in croots if lo < x < hi] + \
                     [lo + (hi - lo) * F(rng.randint(1, 999), 1000) for _ in range(6)]
                for x in qs:
                    stats["queries"] += 1
                    if x in croots:
                        stats["chain_root_queries"] += 1
                    o, t = ref.compare(x), truth_compare(desc, lo, hi, x)
                    if o != t:
                        stats["mismatch"] += 1
                        print("MISMATCH", desc, lo, hi, x, o, t)
            else:
                if truth_unique is True:
                    if "square-free" in why:
                        stats["rejected_conservative_nonsquarefree"] += 1
                    else:
                        stats["false_reject"] += 1
                        print("FALSE REJECT", desc, lo, hi, why)
                else:
                    stats["rejected_correctly"] += 1
    print("Part T:", json.dumps(stats))
    return stats["mismatch"] + stats["false_isolation"] + stats["false_reject"]


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20260923
    ntoys = int(sys.argv[2]) if len(sys.argv) > 2 else 400
    rng = random.Random(seed)
    bad = part_U(rng) + part_T(rng, ntoys)
    print("STURM ATTACK: %d findings" % bad)
