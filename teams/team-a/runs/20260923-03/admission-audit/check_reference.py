#!/usr/bin/env python3
"""Exact checks of the reference number U used by both admission checkers.

Team A 20260923-03 admission-audit.  Standard library, exact integers/Fractions.
Imports only this worker's admit_indep (Sturm routines).  Reads, read-only:
  producer_copy/reference_U.json                 (git show 00050cf:..., verbatim)
  archive/legacy_workspace/root_exact3.py        (archived E1 root definition; parsed with ast, not executed)
  archive/legacy_workspace/candidate_data.json   (E1 60-digit decimals)
Run from this directory:  /opt/homebrew/bin/python3 check_reference.py
Checks (each prints PASS/FAIL; exit 0 iff all pass):
  R1 coefficient/bracket identity: admit_indep.PL_DESC == reference_U.json == archive PL_c;
     archive file sha256 equals reference_U.json source_sha256.
  R2 own Sturm isolation: PL has exactly one real root in (9351/2000, 11689/2500);
     PL square-free; sign change across the bracket.  Total real-root count of PL.
  R3 no rational number equals U (rational-root theorem over the bracket).
  R4 resultant identity Res_t(P_t(t), (L+1)t^2+(6-2L)t+(5-L)) = kappa * PL(L), kappa != 0,
     computed as det of multiplication by g in Q[t]/(P_t) at 19 nodes + interpolation.
  R5 t0 = unique root of P_t in [3/8,1/2]; L(t)=(t+1)(t+5)/(1+2t-t^2) is increasing there;
     L(t0) lies in the bracket, so U = L(t0) (archived E1 side parametrization).
  R6 archived decimal L of E1 agrees with U to 1e-58; producer test decimals compare as stated.
"""
import ast
import hashlib
import json
import os
import sys
from fractions import Fraction as F

import admit_indep as A

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
ARCH = os.path.join(ROOT, "archive", "legacy_workspace")
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print("%s %s %s" % ("PASS" if ok else "FAIL", name, detail))


def archive_lists():
    tree = ast.parse(open(os.path.join(ARCH, "root_exact3.py")).read())
    found = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in ("PL_c", "Pt_c"):
                found[node.targets[0].id] = ast.literal_eval(node.value)
    return found


def peval(desc, x):
    out = F(0)
    for c in desc:
        out = out * x + c
    return out


def polymulmod(a, b, mod):
    """a*b mod monic mod; ascending lists of Fractions/ints."""
    prod = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                prod[i + j] += x * y
    n = len(mod) - 1
    for k in range(len(prod) - 1, n - 1, -1):
        c = prod[k]
        if c:
            for j in range(n + 1):
                prod[k - n + j] -= c * mod[j]
    return (prod + [0] * n)[:n]


def det(M):
    M = [[F(x) for x in row] for row in M]
    n = len(M)
    d = F(1)
    for col in range(n):
        piv = next((r for r in range(col, n) if M[r][col] != 0), None)
        if piv is None:
            return F(0)
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
            d = -d
        d *= M[col][col]
        for r in range(col + 1, n):
            f = M[r][col] / M[col][col]
            if f:
                for c in range(col, n):
                    M[r][c] -= f * M[col][c]
    return d


def interpolate(xs, ys):
    """Coefficients (ascending) of the unique poly of degree < len(xs) through the points."""
    n = len(xs)
    coef = [F(0)] * n
    for i in range(n):
        basis = [F(1)]
        denom = F(1)
        for j in range(n):
            if j != i:
                basis = [F(0)] + basis
                for k in range(len(basis) - 1):
                    basis[k] -= xs[j] * basis[k + 1]
                denom *= xs[i] - xs[j]
        for k in range(n):
            coef[k] += ys[i] * basis[k] / denom
    return coef


def main():
    # R1 ------------------------------------------------------------------
    ref = json.load(open(os.path.join(HERE, "producer_copy", "reference_U.json")))
    arch = archive_lists()
    sha = hashlib.sha256(open(os.path.join(ARCH, "root_exact3.py"), "rb").read()).hexdigest()
    same = (list(A.PL_DESC) == [int(c) for c in ref["coefficients_descending"]] == list(arch["PL_c"]))
    br = [F(x) for x in ref["isolating_interval"]]
    check("R1 coefficients identical (admit_indep / reference_U.json / archive PL_c)", same, "degree %d" % (len(A.PL_DESC) - 1))
    check("R1 bracket equals archive bracket [46755/10000, 46756/10000]",
          br == [A.U_LO, A.U_HI] == [F(46755, 10000), F(46756, 10000)], str([str(x) for x in br]))
    check("R1 archive sha256 matches reference_U.json source_sha256", sha == ref["source_sha256"], sha[:16])
    # R2 ------------------------------------------------------------------
    R = A.reference_U()                               # raises unless isolation/square-free/sign change hold
    check("R2 own Sturm: exactly one root of PL in (lo,hi); square-free; sign change", True,
          "chain length %d, signs at lo/hi %d/%d" % (len(R.chain), R.s_lo, R.s_hi))
    B = 1 + max(abs(F(c, A.PL_DESC[0])) for c in A.PL_DESC[1:])      # Cauchy root bound
    total = A.variations(R.chain, -B) - A.variations(R.chain, B)
    check("R2 total number of distinct real roots of PL (information)", True, str(total))
    # R3 ------------------------------------------------------------------
    lead = A.PL_DESC[0]
    divs = [d for d in range(1, lead + 1) if lead % d == 0]
    hits = []
    for b in divs:
        a_lo = (A.U_LO * b).__floor__() + 1
        a = a_lo
        while F(a, b) < A.U_HI:
            if peval(A.PL_DESC, F(a, b)) == 0:
                hits.append(F(a, b))
            a += 1
    check("R3 no rational root of PL in the bracket, so U is irrational and 'equal' is impossible for rational L",
          not hits, "denominators checked: %s" % divs)
    # R4 ------------------------------------------------------------------
    Pt = list(reversed(arch["Pt_c"]))                  # ascending, monic degree 18
    n = len(Pt) - 1
    xs, ys = [], []
    for Lv in range(19):
        g = [5 - Lv, 6 - 2 * Lv, Lv + 1]
        cols = []
        tk = [1] + [0] * (n - 1)
        for k in range(n):
            cols.append(polymulmod(tk, g, Pt))
            tk = polymulmod(tk, [0, 1], Pt)
        M = [[cols[c][r] for c in range(n)] for r in range(n)]
        xs.append(F(Lv))
        ys.append(det(M))
    res = interpolate(xs, ys)                           # ascending, degree <= 18
    PL_asc = list(reversed(A.PL_DESC))
    kappa = res[-1] / PL_asc[-1]
    prop = kappa != 0 and all(res[k] == kappa * PL_asc[k] for k in range(len(PL_asc)))
    check("R4 Res_t(P_t, (L+1)t^2+(6-2L)t+(5-L)) = kappa*PL(L)", prop, "kappa = %s" % kappa)
    # R5 ------------------------------------------------------------------
    Pt_desc = list(arch["Pt_c"])
    T = A.Reference(Pt_desc, F(3, 8), F(1, 2), "t0")
    a, b = T.lo, T.hi
    s_a = A.sign_at(T.chain[0], a)
    for _ in range(220):
        m = (a + b) / 2
        sm = A.sign_at(T.chain[0], m)
        if sm == 0:
            a = b = m
            break
        if sm == s_a:
            a = m
        else:
            b = m
    Lt = lambda t: (t + 1) * (t + 5) / (1 + 2 * t - t * t)
    mono = (2 * F(3, 8) ** 2 + 3 * F(3, 8) - 1) > 0 and all(1 + 2 * t - t * t > 0 for t in (F(3, 8), F(1, 2)))
    La, Lb = Lt(a), Lt(b)
    inside = A.U_LO < La <= Lb < A.U_HI
    check("R5 t0 isolated in [3/8,1/2]; L(t) increasing (L' numerator 4(2t^2+3t-1)>0); L(t0) in bracket => U = L(t0)",
          mono and inside, "width of L(t0) enclosure %s" % ("<1e-60" if Lb - La < F(1, 10 ** 60) else str(float(Lb - La))))
    # R6 ------------------------------------------------------------------
    cd = json.load(open(os.path.join(ARCH, "candidate_data.json")))
    Ldec, tdec = F(cd["L"]), F(cd["t0"])
    tol = F(1, 10 ** 58)
    check("R6 archived E1 decimal L within 1e-58 of U; decimal t0 within 1e-58 of t0",
          La - tol < Ldec < Lb + tol and a - tol < tdec < b + tol, "")
    check("R6 compare(4.67553009360455)=less and compare(4.67553009360456)=greater",
          R.compare(F("4.67553009360455")) == "less" and R.compare(F("4.67553009360456")) == "greater", "")
    ok = all(r for _, r in results)
    print("check_reference: %d checks, %s" % (len(results), "ALL PASS" if ok else "FAILURES"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
