"""sa_struct.py -- si20-closure-audit (own code, standard library only, exact Fractions).

Independent re-derivation of the si 20 structure (holes H = {(1,1),(2,2)}) used for the TYPING:
  * W14 core-corner bounds from Fix + W1 + W2 row/column chains (longest paths on the acyclic
    same-row / same-column order; every bound is a sum of valid constraints, so it is implied);
  * the guaranteed-coverage count c_g(x) and the open set X4 = {c_g >= 4} (Theorem X14);
  * the components of [0,V] minus X4, dead/live classification by exact (len+gamma)^2 < 2
    (a component of length < sqrt2 - gamma cannot hold a fat interval A_i of length f >= sqrt2-gamma);
  * the hole bands met by each live component; the sub-label pieces; exhaustiveness of labels;
  * symmetry facts: x -> V-x maps C_k -> C_{3-k}, J -> J; the hole set is D- and H-invariant.
No import from any producer or auditor.  Prints SA STRUCT PASS or raises."""
from fractions import Fraction as Q
import json, os, sys

V = Q(11689, 2500); s = Q(3937, 4000); d = V - 4 * s; gam = V - 4
iota = (1 - s) / 2; sig0 = 1 - d / 64
HOLES = [(1, 1), (2, 2)]
OCC = [(k, l) for k in range(4) for l in range(4) if (k, l) not in HOLES]


def lt_sqrt2_minus_gam(L):
    """exact test L < sqrt2 - gamma  (L >= 0)."""
    return (L + gam) ** 2 < 2


def w14(axis):
    """bounds (Pm, Pp) of the core corner coordinate along axis (0: p, 1: q) from Fix, W1, W2 chains."""
    lo = {c: max(c[axis] * s, iota) for c in OCC}
    hi = {c: min(c[axis] * s + d, V - s - iota) for c in OCC}
    Pm, Pp = {}, {}
    for c in sorted(OCC, key=lambda c: c[axis]):          # increasing index: lower bounds
        prev = [e for e in OCC if e[1 - axis] == c[1 - axis] and e[axis] < c[axis]]
        Pm[c] = max([lo[c]] + [Pm[e] + sig0 for e in prev])
    for c in sorted(OCC, key=lambda c: -c[axis]):         # decreasing index: upper bounds
        nxt = [e for e in OCC if e[1 - axis] == c[1 - axis] and e[axis] > c[axis]]
        Pp[c] = min([hi[c]] + [Pp[e] - sig0 for e in nxt])
    for c in OCC:
        assert Pm[c] <= Pp[c]
    return Pm, Pp


def cover_count(Pm, Pp, x):
    return sum(1 for c in OCC if Pp[c] < x < Pm[c] + s)


def components(axis):
    Pm, Pp = w14(axis)
    pts = sorted(set([Q(0), V] + [Pp[c] for c in OCC] + [Pm[c] + s for c in OCC]))
    pts = [p for p in pts if 0 <= p <= V]
    # classify elementary open intervals and breakpoints: in X4 iff count >= 4
    inX4 = []
    for a, b in zip(pts, pts[1:]):
        inX4.append(((a, b), cover_count(Pm, Pp, (a + b) / 2) >= 4))
    # breakpoints: a breakpoint p lies in X4 iff count(p) >= 4 (counts use strict inequalities)
    X4 = []
    for (a, b), g in inX4:
        if g:
            if X4 and X4[-1][1] == a and cover_count(Pm, Pp, a) >= 4:
                X4[-1] = (X4[-1][0], b)
            else:
                X4.append((a, b))
    comps, cur = [], Q(0)
    for a, b in X4:
        comps.append((cur, a)); cur = b
    comps.append((cur, V))
    return Pm, Pp, X4, comps


def main():
    out = {}
    K = sorted(set(h[0] for h in HOLES)); L = sorted(set(h[1] for h in HOLES))
    assert K == [1, 2] and L == [1, 2]
    for axis in (0, 1):
        Pm, Pp, X4, comps = components(axis)
        live, dead = [], []
        for a, b in comps:
            if lt_sqrt2_minus_gam(b - a):
                dead.append((a, b))
            else:
                live.append((a, b))
        assert len(live) == 1, live
        eL, eR = live[0]
        assert eL == s + iota and eR == 3 * s + d - iota, (eL, eR)
        assert eL == Q(7937, 8000) and eR == Q(147339, 40000)
        assert dead == [(Q(0), d), (4 * s, V)], dead
        bands = [k for k in range(4) if max(eL, k * s + d) < min(eR, (k + 1) * s)]
        assert bands == [1, 2]
        # every non-hole band lies in X4 (sample the whole band against the X4 intervals)
        for k in (0, 3):
            a, b = k * s + d, (k + 1) * s
            assert any(x0 <= a and b <= x1 for x0, x1 in X4), ("non-hole band not in X4", k)
        # sub-label pieces (g = 2s): label 1 (misses C2) -> the alternative piece [3s, eR] is dead;
        # label 2 (misses C1) -> the alternative piece [eL, s+d] is dead; missing both is impossible.
        g = 2 * s
        pieces = {"alt1": (3 * s, eR), "alt2": (eL, s + d), "mid": (g, g + d)}
        for nm, (a, b) in pieces.items():
            assert lt_sqrt2_minus_gam(b - a), nm
        # f is decreasing in w on [1, sqrt2] (f' = 1 - 2 gam w < 0 for w >= 1), so f >= sqrt2 - gam
        assert 1 - 2 * gam < 0
        # reflection x -> V - x maps J to J and C_1 <-> C_2
        assert V - eL == eR and V - (s + d) == 3 * s and V - 2 * s == 2 * s + d
        out["axis%d" % axis] = {"X4": [[str(a), str(b)] for a, b in X4], "J": [str(eL), str(eR)],
                                "dead": [[str(a), str(b)] for a, b in dead], "bands": bands,
                                "Pm": {f"{c[0]}{c[1]}": str(Pm[c]) for c in OCC},
                                "Pp": {f"{c[0]}{c[1]}": str(Pp[c]) for c in OCC}}
    # dead margin eps = sqrt2 - gamma - d > 0 exactly: (gamma+d)^2 < 2
    assert (gam + d) ** 2 < 2 and gam + d == Q(7071, 5000)
    # hole set invariant under D (k,l)->(l,k) and H (k,l)->(3-k,3-l); x->V-x maps it to {(2,1),(1,2)}
    Hs = set(HOLES)
    assert set((l, k) for k, l in Hs) == Hs and set((3 - k, 3 - l) for k, l in Hs) == Hs
    assert set((3 - k, l) for k, l in Hs) == {(2, 1), (1, 2)}
    assert len(OCC) == 14
    out["cells"] = [f"0{a}0{b}" for a in "12B" for b in "12B"]
    out["types"] = len(out["cells"]) * 2
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "sa_struct.json"), "w"), indent=1)
    print("J (both axes) =", out["axis0"]["J"], " X4 =", out["axis0"]["X4"], " dead =", out["axis0"]["dead"])
    print("cells", out["cells"], "types", out["types"])
    print("SA STRUCT PASS")


if __name__ == "__main__":
    main()
