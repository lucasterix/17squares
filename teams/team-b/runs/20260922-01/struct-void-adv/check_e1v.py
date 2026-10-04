"""Independent exact E1V / E1R control for TEAM-B-R01-VOIDBUDGET (Corollary 5 negative control,
Theorem 4 value on E1V).  Own kernel (adv_geom.py); nothing imported from struct-void.

Replay: python teams/team-b/runs/20260922-01/struct-void-adv/check_e1v.py
"""
import json
import os
from fractions import Fraction as F
from adv_geom import (rot_from_half_tan, square, tilt_SC, area, clip_convex, inter_area,
                      interiors_disjoint, meets_interior, corner_triangle, shrunk_triangle,
                      clip_halfplane, chord)

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
V = F(11689, 2500)
HS = F(6686, 10000)
P_TAU, Q_TAU = 1, 64


def load_e1v():
    d = json.load(open(os.path.join(RUN, "struct-extremal", "e1v_certificate.json")))
    assert F(d["V"]) == V
    out = []
    for r in d["squares_E1V"]:
        c, s = rot_from_half_tan(F(r["half_angle_tangent"]))
        out.append((F(r["cx"]), F(r["cy"]), c, s))
    return out


def load_e1r():
    d = json.load(open(os.path.join(RUN, "lp-branch", "e1_rational_at_V.json")))
    assert F(d["L"]) == V
    return [(F(r["x"]), F(r["y"]), F(r["cos"]), F(r["sin"])) for r in d["squares"]]


def admissible(sq, L):
    for P in sq:
        for x, y in P:
            if not (0 <= x <= L and 0 <= y <= L):
                return False
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            if not interiors_disjoint(sq[i], sq[j]):
                return False
    return True


def wall_maps(L):
    return {"b": lambda p: (p[0], p[1]), "t": lambda p: (p[0], L - p[1]),
            "l": lambda p: (p[1], p[0]), "r": lambda p: (p[1], L - p[0])}


def mw(sq, L, h):
    """Lemma 3 bound (D = all eligible) and actual void of T_b(h) (floor coordinates)."""
    Tb = [(F(0), F(0)), (L, F(0)), (L - h, h), (h, h)]
    meet = [P for P in sq if min(p[1] for p in P) < h]
    hyp = True
    ints, dsum, esum = [], F(0), F(0)
    for P in meet:
        b = min(p[1] for p in P)
        S, C = tilt_SC(P[1][0] - P[0][0], P[1][1] - P[0][1])
        hyp = hyp and (h <= b + C)
        I = chord(P, h)
        ints.append(I)
        d = h * (I[1] - I[0]) - area(clip_halfplane(P, F(0), F(1), h))
        if I[0] >= h and I[1] <= L - h:
            dsum += d
        e = max(F(0), h - b - S)
        esum += 2 * (S / C) * e * (h - e / 2)
    segs = sorted((max(a, h), min(b2, L - h)) for a, b2 in ints if min(b2, L - h) > max(a, h))
    cov, cur = F(0), None
    for a, b2 in segs:
        if cur is None or a > cur[1]:
            if cur:
                cov += cur[1] - cur[0]
            cur = [a, b2]
        else:
            cur[1] = max(cur[1], b2)
    if cur:
        cov += cur[1] - cur[0]
    g = (L - 2 * h) - cov
    bound = h * g + dsum - esum
    void = area(Tb) - sum(inter_area(P, Tb) for P in sq)
    return hyp, bound, void


def all_apex(sq, h):
    meet = [P for P in sq if min(p[1] for p in P) < h]
    return all(tilt_SC(P[1][0] - P[0][0], P[1][1] - P[0][1])[0] >= h for P in meet)


def trapezoids(L, heights):
    """Closed wall trapezoids in container coordinates."""
    hb, ht, hl, hr = heights
    return [[(F(0), F(0)), (L, F(0)), (L - hb, hb), (hb, hb)],
            [(F(0), L), (L, L), (L - ht, L - ht), (ht, L - ht)],
            [(F(0), F(0)), (hl, hl), (hl, L - hl), (F(0), L)],
            [(L, F(0)), (L, L), (L - hr, L - hr), (L - hr, hr)]]


def beta(S, C):
    s2t, c2t = 2 * S * C, C * C - S * S
    n = P_TAU ** 2 + Q_TAU ** 2
    s2u, c2u = F(2 * P_TAU * Q_TAU, n), F(Q_TAU ** 2 - P_TAU ** 2, n)
    if c2t * c2u - s2t * s2u <= 0:
        return F(1, 8)
    return (s2t * c2u + c2t * s2u) / 8


def union_area(polys, clipper=None):
    """|union of convex polys (optionally intersected with convex clipper)| by pruned
    inclusion-exclusion; returns (area, max depth)."""
    base = [clip_convex(P, clipper) if clipper is not None else P for P in polys]
    tot = F(0)
    depth = 0

    def rec(start, cur, k):
        nonlocal tot, depth
        for j in range(start, len(base)):
            Pj = clip_convex(cur, base[j]) if cur is not None else base[j]
            a = area(Pj)
            if a > 0:
                tot += a if k % 2 == 1 else -a
                depth = max(depth, k)
                rec(j + 1, Pj, k + 1)
    rec(0, None, 1)
    return tot, depth


def analyse(name, rows):
    L = V
    sq = [square(*r) for r in rows]
    assert admissible(sq, L), name + " not admissible"
    SC = [tilt_SC(r[2], r[3]) for r in rows]
    print(f"== {name}: admissible (exact), n={len(sq)}, L=V")
    # --- k: all-apex walls at h*
    maps = wall_maps(L)
    k = 0
    for w, f in maps.items():
        sw = [[f(p) for p in P] for P in sq]
        ap = all_apex(sw, HS)
        k += ap
        bad = [i for i, P in enumerate(sw) if min(p[1] for p in P) < HS
               and tilt_SC(P[1][0] - P[0][0], P[1][1] - P[0][1])[0] < HS]
        print(f"  wall {w}: all-apex at h* = {ap}; squares in strip with sin t < h*: {bad}")
    near = [i for i, (S, C) in enumerate(SC) if Q_TAU * S <= P_TAU * C]
    big = [i for i, (S, C) in enumerate(SC) if 4 * S >= 3 * C]
    print(f"  k = {k}; near-axis (tan t<=1/64): {near}; tilt>=t0 (tan t>=3/4): {big}")
    # --- triangles
    tri = []
    for i, (S, C) in enumerate(SC):
        cond = (1 - C) > 0 and F(16 * P_TAU ** 2, P_TAU ** 2 + Q_TAU ** 2) < (1 - C) ** 2
        if not cond:
            continue
        for ei in range(4):
            A, B, O = corner_triangle(sq[i], ei)
            Dm = list(shrunk_triangle(A, B, O, P_TAU, Q_TAU))
            others = [j for j in range(len(sq)) if j != i and meets_interior(sq[j], Dm)]
            clean = all(j in near for j in others)
            tri.append(dict(owner=i, edge=ei, D=Dm, others=others, clean=clean,
                            big=(i in big), beta=beta(S, C), S=S, C=C))
    cleanbig = [t for t in tri if t["clean"] and t["big"]]
    half = [t for t in cleanbig if t["others"]]
    untouched = [t for t in cleanbig if not t["others"]]
    print(f"  triangles with cos t+4 sin tau<1: {len(tri)}; clean: {sum(t['clean'] for t in tri)}; "
          f"clean with owner tilt>=t0: {len(cleanbig)} (half-filled {len(half)}, untouched {len(untouched)})")
    print("   clean>=t0 list:", [(t['owner'], t['edge'], tuple(t['others'])) for t in cleanbig])
    # pairwise disjointness among the clean>=t0 ones
    ov = [(a['owner'], a['edge'], b['owner'], b['edge']) for x, a in enumerate(cleanbig)
          for b in cleanbig[x + 1:] if meets_interior(a['D'], b['D'])]
    print("   overlapping pairs among them:", ov)
    v0 = F(87831, 819400)
    ve = F(23782, 102425)
    val = len(half) * v0 + len(untouched) * ve
    # crude upper bound independent of the classification: 4*(#squares tilt>=t0)*ve
    crude = 4 * len(big) * ve
    print(f"  Corollary 5 value (k=0): {len(half)} v0 + {len(untouched)} ve = {float(val):.6f}; "
          f"crude max 4*{len(big)}*ve = {float(crude):.6f}; V^2-17 = {float(V * V - 17):.6f}; "
          f"outside all branches (k=0 and value <= V^2-17): {k == 0 and val <= V * V - 17}")
    # --- Theorem 4 on E1: frame with heights (7/10, h*, 3/4, h*)
    heights = (F(7, 10), HS, F(3, 4), HS)
    frame_b, frame_v = F(0), F(0)
    for (w, f), h in zip(maps.items(), heights):
        sw = [[f(p) for p in P] for P in sq]
        hyp, b, v = mw(sw, L, h)
        frame_b += b
        frame_v += v
        print(f"  MW wall {w} h={float(h)}: hyp={hyp} bound={float(b):.5f} actual void={float(v):.5f}")
    print(f"  frame total bound={float(frame_b):.5f} actual={float(frame_v):.5f}")
    # clean triangles (all tilts) for the Theorem-4 triangle term
    Ts = trapezoids(L, heights)
    C11 = [t for t in tri if t["clean"]]
    U = [t["D"] for t in C11]
    aU, dep = union_area(U)
    aUT = sum(union_area(U, Tw)[0] for Tw in Ts)
    UmT = aU - aUT
    sub = F(0)
    for t in C11:
        dmt = area(t["D"]) - sum(inter_area(t["D"], Tw) for Tw in Ts)
        if t["others"]:
            sub += min(t["beta"], dmt)
    tri_b = UmT - sub
    # producer's conservative variant: min term also for untouched triangles (Theorem 4 allows dropping it)
    sub_all = sum(min(t["beta"], area(t["D"]) - sum(inter_area(t["D"], Tw) for Tw in Ts)) for t in C11)
    print(f"  triangle term, min(beta,.) also subtracted for untouched triangles: {float(UmT - sub_all):.5f}")
    # void in the union of ALL 28 triangles outside T (for the producer's decomposition)
    U28 = [t["D"] for t in tri]
    a28 = union_area(U28)[0] - sum(union_area(U28, Tw)[0] for Tw in Ts)
    cov28 = F(0)
    for P in sq:
        pcs = [clip_convex(D, P) for D in U28]
        cov28 += union_area(pcs)[0] - sum(union_area(pcs, Tw)[0] for Tw in Ts)
    print(f"  void in (union of all {len(tri)} Delta^-) minus T = {float(a28 - cov28):.5f}; "
          f"elsewhere = {float(V*V - 17 - frame_v - (a28 - cov28)):.5f}")
    # robustness of the classification for E1 itself: smallest intrusion area into a touched triangle
    # of a square with tilt >= t0 (float report; E1 differs from E1V by < 1e-4 in positions)
    mins = min(inter_area(sq[j], t["D"]) for t in tri if t["big"] for j in t["others"])
    print(f"  smallest intrusion area into a touched triangle of a tilt>=t0 square: {float(mins):.5f}")
    touched = sum(1 for t in tri if t["big"] and t["others"])
    print(f"  touched triangles among the {4*len(big)} of tilt>=t0 squares: {touched}")
    # actual void in U\T
    cov = F(0)
    for P in sq:
        cU = union_area([clip_convex(D, P) for D in U])[0]
        cUT = sum(union_area([clip_convex(D, P) for D in U], Tw)[0] for Tw in Ts)
        cov += cU - cUT
    print(f"  Theorem 4 triangles: |C|={len(C11)} (owners {sorted(set(t['owner'] for t in C11))}), "
          f"|U\\T|={float(UmT):.5f}, bound={float(tri_b):.5f}, actual void={float(UmT - cov):.5f}, "
          f"overlap depth {dep}")
    print(f"  Theorem 4 total certified={float(frame_b + tri_b):.5f}; total void V^2-17={float(V*V-17):.5f}")
    return k, val, frame_b, tri_b


if __name__ == "__main__":
    ok = True
    for name, rows in (("E1V", load_e1v()), ("E1R", load_e1r())):
        k, val, fb, tb = analyse(name, rows)
        ok = ok and k == 0 and val <= V * V - 17 and fb + tb <= V * V - 17
    print("VERDICT:", "PASS (E1 outside every branch of Corollary 5)" if ok else "FAIL")
