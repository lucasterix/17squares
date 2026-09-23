"""w14_struct.py -- Lemma W14 / Theorem X14 / Proposition G14 data for the
21 orbits of CONSTANT hole structures of fourteen near-axis cores.

Exact (Fraction) computation of, for every hole pair H (orbit representative):
  * the tightest core-position bounds P-_{kl} <= p_{kl} <= P+_{kl} (and Q for
    q) implied by: Fix (p in [ks, ks+d]), W1 (p >= iota, p+s <= V-iota) and
    W2-row (same row, k<k' present: p_{k'} - p_k >= sigma0); W2-col for q;
  * the guaranteed vertical coverage count c_g(x) = #{(k,l) occupied :
    P+_{kl} < x < P-_{kl} + s} as a step function, the sets X4 = {c_g >= 4},
    X3 = {c_g >= 3}, and the horizontal analogues Y4, Y3;
  * the components of [0,V] minus X4 (closed intervals), their lengths and the
    hole bands they meet; 'dead' = length < sqrt2 - gamma (no fat interval fits);
  * Prop G14: for each gap G_k the end pieces covered by X4 and their lengths.
The mathematical statements and proofs are in C14X.md (sections 1-2); this
program is the exact evaluation of the stated formulas, plus self-checks.

Replay: /opt/homebrew/bin/python3 w14_struct.py   -> writes w14_struct.json,
prints W14_STRUCT PASS.
"""
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c14x_common import (V, S, D, GAMMA, H, IOTA, SIGMA0, DELTA0, SQ2_LO,  # noqa: E402
                         band, gap, CELLS, hole_orbits)

FMIN_LO = SQ2_LO - GAMMA        # lower bound of every fat length f = w - gamma(w^2-1) >= sqrt2 - gamma


def row_bounds(present):
    """present: sorted list of column indices occupied in one row.
    Returns {k: (Pminus, Pplus)} tightest bounds of the difference system
    lo_k <= p_k <= hi_k, p_k' - p_k >= sigma0 (k < k' both present)."""
    lo = {k: max(k * S, IOTA) for k in present}
    hi = {k: min(k * S + D, V - S - IOTA) for k in present}
    Pm, Pp = {}, {}
    for k in present:                       # forward pass (longest path)
        v = lo[k]
        for k2 in present:
            if k2 < k:
                v = max(v, Pm[k2] + SIGMA0)
        Pm[k] = v
    for k in reversed(present):             # backward pass
        v = hi[k]
        for k2 in present:
            if k2 > k:
                v = min(v, Pp[k2] - SIGMA0)
        Pp[k] = v
    for k in present:
        assert Pm[k] <= Pp[k], ("infeasible row", present)
    # feasibility witness: p = Pm satisfies all constraints
    for k in present:
        for k2 in present:
            if k < k2:
                assert Pm[k2] - Pm[k] >= SIGMA0
    return {k: (Pm[k], Pp[k]) for k in present}


def bounds(holes):
    occ = [c for c in CELLS if c not in holes]
    P, Q = {}, {}
    for l in range(4):
        present = sorted(k for (k, ll) in occ if ll == l)
        for k, b in row_bounds(present).items():
            P[(k, l)] = b
    for k in range(4):
        present = sorted(l for (kk, l) in occ if kk == k)
        for l, b in row_bounds(present).items():
            Q[(k, l)] = b
    return occ, P, Q


def coverage(occ, P):
    """guaranteed open x-intervals of the cores and the step function c_g."""
    ivs = {c: (P[c][1], P[c][0] + S) for c in occ}     # (P+, P- + s)
    pts = sorted(set([F(0), V] + [a for a, b in ivs.values()] + [b for a, b in ivs.values()]))
    pts = [p for p in pts if 0 <= p <= V]
    pieces = []                                          # (a, b, count) on open (a,b)
    for a, b in zip(pts, pts[1:]):
        m = (a + b) / 2
        cnt = sum(1 for (lo, hi) in ivs.values() if lo < m < hi)
        pieces.append((a, b, cnt))
    return ivs, pieces


def union_where(pieces, pred):
    """maximal open intervals where pred(count) holds (merging adjacent pieces;
    a shared breakpoint is included when both neighbours satisfy pred, since a
    point strictly inside the union of two open core intervals that overlap is
    covered: we merge only if the breakpoint itself is covered, checked below)."""
    out = []
    for a, b, c in pieces:
        if pred(c):
            if out and out[-1][1] == a:
                out[-1] = (out[-1][0], b)
            else:
                out.append((a, b))
    return out


def count_at(ivs, x):
    return sum(1 for (lo, hi) in ivs.values() if lo < x < hi)


def exact_sets(ivs, pieces, level):
    """open set {x : c_g(x) >= level} as a list of maximal open intervals,
    with correct treatment of breakpoints (a breakpoint x is in the set iff
    count_at(x) >= level)."""
    raw = union_where(pieces, lambda c: c >= level)
    res = []
    for a, b in raw:
        # split at interior breakpoints where the count drops below level
        cuts = sorted(set(p for (lo, hi) in ivs.values() for p in (lo, hi) if a < p < b))
        cur = a
        for p in cuts:
            if count_at(ivs, p) < level:
                res.append((cur, p))
                cur = p
        res.append((cur, b))
    return res


def complement_components(opens):
    """closed components of [0,V] minus a union of disjoint open intervals."""
    comps = []
    cur = F(0)
    for a, b in sorted(opens):
        if a > cur or (a == cur and False):
            comps.append((cur, a))
        elif a == cur:
            comps.append((cur, cur))
        cur = max(cur, b)
    if cur <= V:
        comps.append((cur, V))
    return comps


def analyse(holes):
    occ, P, Q = bounds(holes)
    K = sorted(k for (k, l) in holes)
    L = sorted(l for (k, l) in holes)
    out = {"holes": [list(c) for c in holes], "K": K, "Lambda": L}
    for axis, BND, hole_idx in (("x", P, K), ("y", Q, L)):
        # for the y axis the roles of k and l are swapped: coverage of a
        # horizontal line y by cores whose y-range (Q+, Q- + s) contains y
        ivs, pieces = coverage(occ, BND)
        X4 = exact_sets(ivs, pieces, 4)
        X3 = exact_sets(ivs, pieces, 3)
        comps = complement_components(X4)
        clist = []
        for a, b in comps:
            meets = [k for k in sorted(set(hole_idx)) if max(a, band(k)[0]) < min(b, band(k)[1])]
            clist.append({"lo": str(a), "hi": str(b), "len": str(b - a),
                          "len_f": float(b - a), "hole_bands_met": meets,
                          "dead": b - a < FMIN_LO})
            if not meets:
                # a component meeting no hole band must be dead: its bands are
                # all full, so it lies inside one gap (checked here)
                assert b - a < FMIN_LO, ("live component without hole band", holes, a, b)
        # Prop G14: covered end pieces of every gap G_k
        gaps = []
        for k in range(5):
            g0, g1 = gap(k)
            left = next((b - g0 for a, b in X4 if a <= g0 < b), F(0))
            right = next((g1 - a for a, b in X4 if a < g1 <= b), F(0))
            gaps.append({"k": k, "left_cover": str(max(F(0), min(left, D))),
                         "right_cover": str(max(F(0), min(right, D))),
                         "left_f": float(left), "right_f": float(right)})
        out[axis] = {"X4": [[str(a), str(b)] for a, b in X4],
                     "X3": [[str(a), str(b)] for a, b in X3],
                     "components": clist, "gaps": gaps,
                     "bounds": {f"{c[0]}{c[1]}": [str(BND[c][0]), str(BND[c][1])] for c in occ}}
        # sanity: every full band (index not in hole_idx) lies in X4
        for k in range(4):
            if k not in hole_idx:
                lo, hi = band(k)
                assert any(a <= lo and hi <= b for a, b in X4), ("full band not covered", holes, axis, k)
        # sanity: hole band with single multiplicity lies in X3
        for k in set(hole_idx):
            lo, hi = band(k)
            if hole_idx.count(k) == 1:
                assert any(a <= lo and hi <= b for a, b in X3), ("hole band not 3-covered", holes, axis, k)
    return out


def check_core_side():
    """ell(1/64) >= s, with ell(t) = cos t + sin t - sin 2t >= 1 - t^2/2 + t - t^3/6 - 2t."""
    t = F(1, 64)
    lower = 1 - t - t * t / 2 - t ** 3 / 6
    assert lower > S, "core side check failed"
    return lower - S


def main():
    marg = check_core_side()
    print("ell(1/64) - s >=", marg, "~", float(marg))
    res = []
    for rep, members in hole_orbits():
        a = analyse(rep)
        a["orbit_size"] = len(members)
        res.append(a)
    # summary
    print("hole structure | x-live components (lo,hi,len,bands) | y-live components")
    for a in res:
        xs = [(c["len_f"], c["hole_bands_met"]) for c in a["x"]["components"] if not c["dead"]]
        ys = [(c["len_f"], c["hole_bands_met"]) for c in a["y"]["components"] if not c["dead"]]
        print(a["holes"], [(round(u, 4), v) for u, v in xs], [(round(u, 4), v) for u, v in ys])
    # Prop G14 summary: gaps whose both ends are uncovered in x
    print("gaps without X4 end cover (x-axis): structure -> gap indices")
    for a in res:
        bad = [g["k"] for g in a["x"]["gaps"] if 1 <= g["k"] <= 3 and g["left_f"] == 0 and g["right_f"] == 0]
        if bad:
            print(" ", a["holes"], bad)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "w14_struct.json"), "w") as fh:
        json.dump({"constants": {"V": str(V), "s": str(S), "d": str(D), "gamma": str(GAMMA),
                                 "iota": str(IOTA), "sigma0": str(SIGMA0), "delta0": str(DELTA0),
                                 "fmin_lo": str(FMIN_LO)},
                   "structures": res}, fh, indent=1)
    print("W14_STRUCT PASS")


if __name__ == "__main__":
    main()
