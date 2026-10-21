#!/usr/bin/env python3
"""verify-x5-repair: own exact (Fraction) checker for the repair of STRUCT Theorem X(5).

Author: worker verify-x5-repair (Team A run 20260923-01). Written from scratch; it
imports nothing from STRUCT, adversary-struct or resolve/adversary-struct-f0.

Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/verify-x5-repair/check_x5_repair.py
Writes check_x5_repair.json next to this file and prints a short summary ending in
"ALL CHECKS PASS".

Scope of each part:
  A  exact constants (s and s'), exact sign facts used by the proofs      EXACT
  B  GAP example: kappa == 1, U_1 = m_1 = d, realised by an abstract row-r
     core triple with p^(1) = U_1 exactly                                  EXACT (one example)
  C  strictness: the two kappa cases, exact interval inclusions            EXACT (symbolic facts at both scales)
  D  Y_4 extras for r = 0..3 from an own W5 implementation                  EXACT
  E  grid of step functions kappa: classical pieces inside (U_i, L_i+s) and
     G_k, extra length of X_4 over the classical set >= iota               EXACT ARITHMETIC ON A SAMPLE (not a continuum proof)
  F  abstract row-r core triples (exact rational positions): geometric probe
     indices, the finite nongeneric set N, local constancy of k_i between
     consecutive points of N, and x = ks+a in the open strip (U_i, L_i+s)   EXACT ARITHMETIC ON A SAMPLE
All proofs are in REPORT.md; parts E and F are consistency samples only.
"""
from fractions import Fraction as Fr
import json, os, random

V = Fr(11689, 2500)
GAMMA = V - 4


def consts(s):
    d = V - 4 * s
    iota = (1 - s) / 2
    sigma0 = 1 - d / 64
    delta0 = sigma0 - s
    return dict(s=s, d=d, iota=iota, sigma0=sigma0, delta0=delta0)


SCALES = {"s": Fr(3937, 4000), "s_prime": Fr(12303, 12500)}
checks = []


def ok(name, cond, info=None):
    checks.append({"check": name, "pass": bool(cond), **({"info": info} if info is not None else {})})
    if not cond:
        print("FAIL:", name, info)


def ivl_union(ivs):
    ivs = sorted((a, b) for a, b in ivs if a < b)
    out = []
    for a, b in ivs:
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def ivl_inter(A, B):
    out = []
    for a, b in A:
        for c, e in B:
            lo, hi = max(a, c), min(b, e)
            if lo < hi:
                out.append((lo, hi))
    return ivl_union(out)


def ivl_minus(A, B):
    """A minus B (open intervals; endpoints are measure zero)."""
    out = []
    for a, b in A:
        pieces = [(a, b)]
        for c, e in B:
            new = []
            for x, y in pieces:
                if e <= x or c >= y:
                    new.append((x, y))
                else:
                    if x < c:
                        new.append((x, c))
                    if e < y:
                        new.append((e, y))
            pieces = new
        out += pieces
    return ivl_union(out)


def meas(A):
    return sum((b - a for a, b in A), Fr(0))


def inside(inner, outer_list):
    a, b = inner
    return any(c <= a and b <= e for c, e in outer_list)


def full_rows(c):
    s, d, iota, delta0 = c["s"], c["d"], c["iota"], c["delta0"]
    Pm = [k * s + iota + k * delta0 for k in range(4)]
    Pp = [k * s + d - iota - (3 - k) * delta0 for k in range(4)]
    G = [(Pp[k], Pm[k] + s) for k in range(4)]
    return Pm, Pp, G


def k_index(i, cval):
    """W4(i): i-th smallest element (i = 1,2,3) of {0,1,2,3} minus {cval}."""
    return i - 1 if cval >= i else i


def recursion(c, pieces):
    """pieces: list of (cval, lo, hi) nonempty open kappa-pieces covering I minus finitely many points."""
    s, iota, sigma0 = c["s"], c["iota"], c["sigma0"]
    m, M = {}, {}
    for i in (1, 2, 3):
        m[i] = min(k_index(i, cv) * s + lo for cv, lo, hi in pieces)
        M[i] = max(k_index(i, cv) * s + hi for cv, lo, hi in pieces)
    L, U = {}, {}
    L[1] = max(M[1] - s, iota)
    L[2] = max(M[2] - s, L[1] + sigma0)
    L[3] = max(M[3] - s, L[2] + sigma0)
    U[3] = min(m[3], V - s - iota)
    U[2] = min(m[2], U[3] - sigma0)
    U[1] = min(m[1], U[2] - sigma0)
    return m, M, L, U


def X4_and_classical(c, pieces, L, U):
    s = c["s"]
    _, _, G = full_rows(c)
    strips = ivl_union([(U[i], L[i] + s) for i in (1, 2, 3)])
    X4 = ivl_inter(ivl_union(G), strips)
    classical = ivl_union([(k * s + lo, k * s + hi) for cv, lo, hi in pieces for k in range(4) if k != cv])
    return X4, classical, strips


# ---------------- Part A: constants ----------------
A = {}
for nm, s in SCALES.items():
    c = consts(s)
    A[nm] = {k: str(v) for k, v in c.items()}
    ok(f"A:{nm}:0<iota<d<s", 0 < c["iota"] < c["d"] < s)
    ok(f"A:{nm}:delta0>0", c["delta0"] > 0)
    ok(f"A:{nm}:sigma0>s (cores of W2-separated squares are disjoint)", c["sigma0"] > s)
    ok(f"A:{nm}:s-iota-2delta0>0 (so U_1=d when kappa==1)", s - c["iota"] - 2 * c["delta0"] > 0)
    ok(f"A:{nm}:V-s-iota-2sigma0 = s+d-iota-2delta0", V - s - c["iota"] - 2 * c["sigma0"] == s + c["d"] - c["iota"] - 2 * c["delta0"])
c0 = consts(SCALES["s"])
ok("A:eps = sqrt2 - gamma - d >= 339/25000000 (exact square comparison)",
   (GAMMA + c0_d_tmp + Fr(339, 25000000)) ** 2 <= 2 if (c0_d_tmp := consts(SCALES["s"])["d"]) is not None else False)
ok("A:official constants",(c0["d"], c0["iota"], c0["sigma0"], c0["delta0"]) ==
   (Fr(3693, 5000), Fr(63, 8000), Fr(316307, 320000), Fr(1347, 320000)))

# ---------------- Part B: the GAP example ----------------
B = {}
for nm, s in SCALES.items():
    c = consts(s)
    d, iota, sigma0 = c["d"], c["iota"], c["sigma0"]
    pieces = [(1, d, s)]  # kappa == 1
    m, M, L, U = recursion(c, pieces)
    ok(f"B:{nm}:kappa==1 gives U_1 = m_1 = d", U[1] == m[1] == d)
    # abstract row-r core triple realising p^(1) = U_1 = d, with k_1 == 0, k_2 == 2, k_3 == 3
    p = [d, 2 * s, 3 * s + c["delta0"]]
    ok(f"B:{nm}:triple satisfies W4(iii)", p[0] >= iota and p[1] - p[0] >= sigma0 and p[2] - p[1] >= sigma0 and p[2] + s <= V - iota)
    ok(f"B:{nm}:triple satisfies W4(ii) and L_i<=p^(i)<=U_i", all(p[i - 1] <= m[i] and p[i - 1] + s >= M[i] and L[i] <= p[i - 1] <= U[i] for i in (1, 2, 3)))
    # every a in (d,s) lies in core 1 = (d, d+s) and a+s does not: probe index 0 for every a
    ok(f"B:{nm}:core 1 has index 0 at every a in I", p[0] <= d and s <= p[0] + s and p[0] + s <= s + d)
    # closed weak interval contains x = U_1 = p^(1), which is NOT in the open core
    weak_contains = U[1] <= d <= L[1] + s
    open_core_contains = p[0] < d < p[0] + s
    ok(f"B:{nm}:weak chain admits x=U_1 but x=U_1 is not in the open core", weak_contains and not open_core_contains)
    # the classical points approach U_1: for a = d + 1/n, x = a is in (U_1, L_1+s), distance 1/n
    ok(f"B:{nm}:classical points x=d+1/n in open strip for n=10..10^6",
       all(U[1] < d + Fr(1, n) < L[1] + s for n in (10, 1000, 10 ** 6)))
    B[nm] = {"m": {i: str(m[i]) for i in m}, "M": {i: str(M[i]) for i in M},
             "L": {i: str(L[i]) for i in L}, "U": {i: str(U[i]) for i in U},
             "core_triple_p": [str(x) for x in p]}

# ---------------- Part C: strictness, both kappa cases ----------------
C = {}
for nm, s in SCALES.items():
    c = consts(s)
    d, iota, sigma0, delta0 = c["d"], c["iota"], c["sigma0"], c["delta0"]
    Pm, Pp, G = full_rows(c)
    bands = [(k * s + d, (k + 1) * s) for k in range(4)]
    # G_k strictly contains C_k on both sides
    ok(f"C:{nm}:C_k strictly inside G_k", all(G[k][0] < bands[k][0] and bands[k][1] < G[k][1] for k in range(4)))
    # case 1: some generic a' with kappa(a')>=1 -> m_1 <= a' < s; U_1 <= m_1 < s; L_1 + s >= s + iota
    E1 = (s, s + iota)
    ok(f"C:{nm}:case1 (s,s+iota) inside G_0", G[0][0] <= E1[0] and E1[1] <= G[0][1])
    ok(f"C:{nm}:case1 (s,s+iota) in gap [s,s+d], disjoint from all C_k", E1[1] <= s + d and all(E1[1] <= b0 or E1[0] >= b1 for b0, b1 in bands))
    # case 2: kappa == 0: U_1 <= V-s-iota-2 sigma0, M_1 = 2s
    m, M, L, U = recursion(c, [(0, d, s)])
    E2 = (s + d - iota, s + d)
    ok(f"C:{nm}:case2 U_1 = s+d-iota-2delta0 and L_1+s >= 2s", U[1] == s + d - iota - 2 * delta0 and L[1] + s >= 2 * s)
    ok(f"C:{nm}:case2 (s+d-iota,s+d) inside strip 1 and G_1", U[1] <= E2[0] and E2[1] <= L[1] + s and G[1][0] <= E2[0] and E2[1] <= G[1][1])
    ok(f"C:{nm}:case2 interval in gap, disjoint from all C_k", E2[0] >= s and all(E2[1] <= b0 or E2[0] >= b1 for b0, b1 in bands))
    C[nm] = {"G": [[str(a), str(b)] for a, b in G], "case1_interval": [str(x) for x in E1], "case2_interval": [str(x) for x in E2]}

# ---------------- Part D: Y_4 extras (own W5) ----------------
D = {}
expected = {0: Fr(7821, 160000), 1: Fr(5127, 160000), 2: Fr(5127, 160000), 3: Fr(7821, 160000)}
for nm, s in SCALES.items():
    c = consts(s)
    d, iota, sigma0 = c["d"], c["iota"], c["sigma0"]
    D[nm] = {}
    for r in range(4):
        full = [l for l in range(4) if l != r]
        Qm, Qp = {}, {}
        for l in full:  # bottom-up
            if l == 0:
                Qm[l] = iota
            elif l - 1 == r:
                Qm[l] = l * s
            else:
                Qm[l] = max(l * s, Qm[l - 1] + sigma0)
        for l in sorted(full, reverse=True):  # top-down
            if l == 3:
                Qp[l] = V - s - iota
            elif l + 1 == r:
                Qp[l] = l * s + d
            else:
                Qp[l] = min(l * s + d, Qp[l + 1] - sigma0)
        Gp = [(Qp[l], Qm[l] + s) for l in full]
        Cl = [(l * s + d, (l + 1) * s) for l in full]
        ok(f"D:{nm}:r={r}: C_l inside G'_l", all(Gp[j][0] <= Cl[j][0] and Cl[j][1] <= Gp[j][1] for j in range(3)))
        Y4 = ivl_union(Gp)
        extra = meas(ivl_minus(Y4, ivl_union(Cl)))
        D[nm][r] = str(extra)
        ok(f"D:{nm}:r={r}: extra >= iota", extra >= iota)
        if nm == "s":
            ok(f"D:s:r={r}: extra == {expected[r]}", extra == expected[r])
    if nm == "s":
        ok("D:s: symbolic forms 3iota+6delta0 (r in {0,3}), 3iota+2delta0 (r in {1,2})",
           expected[0] == 3 * iota + 6 * c["delta0"] and expected[1] == 3 * iota + 2 * c["delta0"])

# ---------------- Part E: grid of step kappa (sample) ----------------
E = {}
for nm, s in SCALES.items():
    c = consts(s)
    d, iota = c["d"], c["iota"]
    npts = 13
    grid = [d + (s - d) * Fr(j, npts - 1) for j in range(npts)]
    n_tot = n_feas = 0
    min_extra = None
    worst_margin_ok = True
    for i1 in range(npts):
        for i2 in range(i1, npts):
            for i3 in range(i2, npts):
                a = [d, grid[i1], grid[i2], grid[i3], s]
                pieces = [(k, a[k], a[k + 1]) for k in range(4) if a[k] < a[k + 1]]
                m, M, L, U = recursion(c, pieces)
                n_tot += 1
                X4, classical, strips = X4_and_classical(c, pieces, L, U)
                _, _, G = full_rows(c)
                # containment of each open classical piece in the open strip of its core and in G_k
                for cv, lo, hi in pieces:
                    for k in range(4):
                        if k == cv:
                            continue
                        i = [ii for ii in (1, 2, 3) if k_index(ii, cv) == k]
                        good = len(i) == 1 and U[i[0]] <= k * s + lo and k * s + hi <= L[i[0]] + s \
                            and G[k][0] <= k * s + lo and k * s + hi <= G[k][1] and inside((k * s + lo, k * s + hi), X4)
                        if not good:
                            worst_margin_ok = False
                extra = meas(ivl_minus(X4, classical))
                if all(L[i] <= U[i] for i in (1, 2, 3)):
                    n_feas += 1
                    if min_extra is None or extra < min_extra:
                        min_extra = extra
                if extra < iota:
                    worst_margin_ok = False
    ok(f"E:{nm}: every classical piece inside its open strip, G_k and X_4; extra >= iota (all {n_tot} grid kappa)", worst_margin_ok)
    E[nm] = {"grid_points": npts, "kappa_tested": n_tot, "W4_feasible": n_feas,
             "min_extra_over_feasible": str(min_extra), "min_extra_over_iota": str(min_extra / iota)}

# ---------------- Part F: abstract row-r core triples (sample) ----------------
random.seed(20260923)
F = {}
for nm, s in SCALES.items():
    c = consts(s)
    d, iota, sigma0 = c["d"], c["iota"], c["sigma0"]
    lo_p, hi_p = iota, V - s - iota
    n_cfg = n_pts = 0
    fails = 0
    extremal = 0
    for trial in range(400):
        slack = hi_p - lo_p - 2 * sigma0
        u = sorted(Fr(random.randint(0, 10 ** 6), 10 ** 6) for _ in range(2))
        if trial % 10 == 0:
            u = [Fr(0), Fr(0)] if trial % 20 == 0 else [Fr(1), Fr(1)]  # extremal triples
            extremal += 1
        t0 = u[0] * slack
        t1 = u[1] * slack
        p = [lo_p + t0, lo_p + sigma0 + t1, None]
        rem = hi_p - (p[1] + sigma0)
        p[2] = p[1] + sigma0 + Fr(random.randint(0, 10 ** 6), 10 ** 6) * rem if trial % 10 else p[1] + sigma0 + (0 if trial % 20 == 0 else rem)
        # finite nongeneric set N within I (TKPG convention: probe = core endpoint)
        N = sorted({e - k * s for q in p for e in (q, q + s) for k in range(4) if d < e - k * s < s})
        pts = [d] + N + [s]
        pieces = []
        for j in range(len(pts) - 1):
            a0, a1 = pts[j], pts[j + 1]
            if a0 == a1:
                continue
            idx = []
            for sample in (a0 + (a1 - a0) / 3, (a0 + a1) / 2, a0 + 2 * (a1 - a0) / 3):
                row = []
                for q in p:
                    hits = [k for k in range(4) if q < k * s + sample < q + s]
                    row.append(tuple(hits))
                idx.append(tuple(row))
            if len(set(idx)) != 1 or any(len(h) != 1 for h in idx[0]):
                fails += 1  # local constancy or one-probe-per-core violated
                continue
            ks = [h[0] for h in idx[0]]
            if not (ks[0] < ks[1] < ks[2]):
                fails += 1
                continue
            cv = ({0, 1, 2, 3} - set(ks)).pop()
            if [k_index(i, cv) for i in (1, 2, 3)] != ks:
                fails += 1
                continue
            pieces.append((cv, a0, a1))
        # merge equal-kappa neighbours is unnecessary for m_i/M_i
        m, M, L, U = recursion(c, pieces)
        if not all(L[i] <= p[i - 1] <= U[i] for i in (1, 2, 3)):
            fails += 1
        X4, classical, strips = X4_and_classical(c, pieces, L, U)
        for cv, a0, a1 in pieces:
            for k in range(4):
                if k == cv:
                    continue
                i = [ii for ii in (1, 2, 3) if k_index(ii, cv) == k][0]
                for x in (k * s + a0 + (a1 - a0) / 7, k * s + (a0 + a1) / 2, k * s + a1 - (a1 - a0) / 7):
                    n_pts += 1
                    if not (U[i] < x < L[i] + s and p[i - 1] < x < p[i - 1] + s and inside((x, x), X4)):
                        fails += 1
        if meas(ivl_minus(X4, classical)) < iota:
            fails += 1
        n_cfg += 1
    ok(f"F:{nm}: {n_cfg} abstract triples, {n_pts} classical sample points, no failure", fails == 0, fails)
    F[nm] = {"configs": n_cfg, "extremal_configs": extremal, "classical_points": n_pts, "failures": fails}

allpass = all(ch["pass"] for ch in checks)
out = {"A_constants": A, "B_gap_example": B, "C_strictness": C, "D_Y4_extras": D,
       "E_grid_sample": E, "F_abstract_triples_sample": F,
       "n_checks": len(checks), "n_fail": sum(1 for ch in checks if not ch["pass"]),
       "all_pass": allpass, "checks": checks}
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "check_x5_repair.json"), "w") as fh:
    json.dump(out, fh, indent=1)
print("B (s): U =", B["s"]["U"], " m =", B["s"]["m"])
print("D (s): Y_4 extras r=0..3 =", [D["s"][r] for r in range(4)])
print("E:", {k: (v["kappa_tested"], v["W4_feasible"], v["min_extra_over_feasible"]) for k, v in E.items()})
print("F:", F)
print(f"{len(checks)} checks, {out['n_fail']} failures")
print("ALL CHECKS PASS" if allpass else "SOME CHECKS FAIL")
