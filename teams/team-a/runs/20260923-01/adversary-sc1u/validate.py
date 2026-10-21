#!/usr/bin/env python3
"""adversary-sc1u: soundness validation of adv_verify.py (exact, Fractions).

At exact rational orientations u_j (inside a leaf) it computes the TRUE
individual-condition sets R_j(theta_j) of SAME_CELL.tex (exact w_j, f_j, exact
octagons R (+) int Q_theta, exact Lemma-2 quadrants) by a DIFFERENT algorithm
(convex-piece decomposition by closed half-plane clipping, facet normals of the
Minkowski sums from support functions, no hulls, no segment intersections), and

  V1  checks every vertex of every true piece lies in conv(H_j), where H_j is
      adv_verify's outer hull for the leaf's u-interval (outer-region soundness);
  V2  computes the TRUE minimum SAT slack
        m(theta_1,theta_2) = min_branches [ c - h_{R1}(sigma n) - h_{R2}(-sigma n) ]
      and checks m >= M(leaf), the leaf bound of adv_verify (end-to-end soundness);
  V3  checks the kernel K subset Q_theta at the sampled theta.

Samples: the 4 corners, the centre and 4 edge midpoints of each tested leaf.
Tested leaves: the 40 smallest-bound leaves of every cell (from out/cell_*.json
near-minimal lists are only 12, so the leaves are re-ranked here) plus a
deterministic stride sample of the others.
Usage: python3 validate.py <k> <r> [n_low] [stride]
"""
import sys, os, json, hashlib
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adv_verify as A

V, SS, DD, GAM = A.V, A.SS, A.DD, A.GAM


def clip_ge(poly, nrm, b):
    """poly cap {nrm.z >= b}"""
    return A.clip(poly, (-nrm[0], -nrm[1]), -b)


def true_region_pieces(k, r, u):
    n = A.npt(u)
    npp = A.perp(n)
    w = abs(n[0]) + abs(n[1])
    f = A.fw(w)
    xlo = max(w / 2, k * SS + f / 2); xhi = min(V - w / 2, (k + 1) * SS + DD - f / 2)
    ylo = max(w / 2, r * SS + f / 2); yhi = min(V - w / 2, (r + 1) * SS + DD - f / 2)
    if xlo > xhi or ylo > yhi:
        return [], n
    half = Fr(1, 2)
    Qv = [((s1 * n[0] + s2 * npp[0]) * half, (s1 * n[1] + s2 * npp[1]) * half)
          for s1, s2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    normals = [(1, 0), (-1, 0), (0, 1), (0, -1), n, (-n[0], -n[1]), npp, (-npp[0], -npp[1])]
    opens = []   # list of [(nrm, b)] : open set = cap {nrm.z < b}
    for (x0, x1), (y0, y1) in A.rectangles(k, r):
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        hs = []
        for nu in normals:
            b = max(A.dot(nu, c) for c in corners) + max(A.dot(nu, v) for v in Qv)
            hs.append((nu, b))
        opens.append(hs)
    if k in (1, 2) and r in (1, 2):
        ax_hi = (k + 1) * SS + DD - w / 2; ax_lo = k * SS + w / 2
        ay_hi = (r + 1) * SS + DD - w / 2; ay_lo = r * SS + w / 2
        opens.append([((-1, 0), -ax_hi), ((0, -1), -ay_hi)])   # x > ax_hi, y > ay_hi
        opens.append([((1, 0), ax_lo), ((0, 1), ay_lo)])       # x < ax_lo, y < ay_lo
        opens.append([((1, 0), ax_lo), ((0, -1), -ay_hi)])     # x < ax_lo, y > ay_hi
        opens.append([((-1, 0), -ax_hi), ((0, 1), ay_lo)])     # x > ax_hi, y < ay_lo
    pieces = [[(xlo, ylo), (xhi, ylo), (xhi, yhi), (xlo, yhi)]]
    for hs in opens:
        new = []
        for P in pieces:
            # P cap O empty if P lies in a closed complement half-plane {nu.z >= b}
            if any(min(A.dot(nu, v) for v in P) >= b for nu, b in hs):
                new.append(P)
                continue
            # P \ O = U_i  P cap {nu_i.z >= b_i} cap_{l<i} {nu_l.z <= b_l}
            base = P
            for nu, b in hs:
                piece = clip_ge(base, nu, b)
                if piece:
                    new.append(piece)
                base = A.clip(base, nu, b)
                if not base:
                    break
        pieces = new
    return pieces, n


def support(pieces, l):
    return max(A.dot(l, v) for P in pieces for v in P)


def true_margin(k, r, u1, u2):
    P1, n1 = true_region_pieces(k, r, u1)
    P2, n2 = true_region_pieces(k, r, u2)
    if not P1 or not P2:
        return None
    cD, sD = A.dot(n1, n2), A.cross(n2, n1)
    c = (1 + abs(cD) + abs(sD)) / 2
    best = None
    for n in (n1, A.perp(n1), n2, A.perp(n2)):
        for sg in (1, -1):
            l = (sg * n[0], sg * n[1])
            m = c - support(P1, l) - support(P2, (-l[0], -l[1]))
            if best is None or m < best:
                best = m
    return best, P1, P2


def in_hull(H, p):
    if len(H) >= 3:
        L = len(H)
        return all(A.cross((H[(i + 1) % L][0] - H[i][0], H[(i + 1) % L][1] - H[i][1]),
                           (p[0] - H[i][0], p[1] - H[i][1])) >= 0 for i in range(L))
    if len(H) == 2:
        a, b = H
        if A.cross((b[0] - a[0], b[1] - a[1]), (p[0] - a[0], p[1] - a[1])) != 0:
            return False
        return min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    if len(H) == 1:
        return H[0] == p
    return False


def samples(a, b):
    a, b = Fr(a), Fr(b)
    m = (a + b) / 2
    return [a, m, b]


def main():
    k, r = int(sys.argv[1]), int(sys.argv[2])
    n_low = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    stride = int(sys.argv[4]) if len(sys.argv) > 4 else 25
    fn = os.path.join(A.SRC, "cert_k%dr%d.jsonl" % (k, r))
    leaves = [json.loads(l) for l in open(fn) if l.strip()]
    icache, hcache = {}, {}

    def get(a, b):
        if (a, b) not in icache:
            I = A.interval_data(Fr(a), Fr(b))
            icache[(a, b)] = I
            hcache[(a, b)] = A.region_points(k, r, I)
        return icache[(a, b)], hcache[(a, b)]

    bounds = []
    for i, L in enumerate(leaves):
        I1, H1 = get(*L["u1"]); I2, H2 = get(*L["u2"])
        if I1.fmax + I2.fmax <= A.DREG:
            continue
        M = A.leaf_margin(H1, H2, I1, I2)
        bounds.append((M, i))
    bounds.sort()
    test = [i for _, i in bounds[:n_low]] + [i for _, i in bounds[n_low::stride]]
    Mof = {i: M for M, i in bounds}
    v1_fail = v2_fail = v3_fail = 0
    n_pairs = n_vertices = 0
    worst_gap = None     # min over samples of (true - bound)
    min_true = None
    min_true_at = None
    for i in test:
        L = leaves[i]
        I1, H1 = get(*L["u1"]); I2, H2 = get(*L["u2"])
        for u1 in samples(*L["u1"]):
            for u2 in samples(*L["u2"]):
                res = true_margin(k, r, u1, u2)
                n_pairs += 1
                if res is None:
                    continue
                m, P1, P2 = res
                for P, H in ((P1, H1), (P2, H2)):
                    for Pc in P:
                        for v in Pc:
                            n_vertices += 1
                            if not in_hull(H, v):
                                v1_fail += 1
                if m < Mof[i]:
                    v2_fail += 1
                gap = m - Mof[i]
                if worst_gap is None or gap < worst_gap:
                    worst_gap = gap
                # true F > D ?  (only then does the sample belong to the regime)
                w1 = abs(A.npt(u1)[0]) + abs(A.npt(u1)[1]); w2 = abs(A.npt(u2)[0]) + abs(A.npt(u2)[1])
                if A.fw(w1) + A.fw(w2) > A.DREG and (min_true is None or m < min_true):
                    min_true, min_true_at = m, (str(u1), str(u2), i)
        # V3 kernel check at the sampled u
        for (a, b), I in ((L["u1"], I1), (L["u2"], I2)):
            for u in samples(a, b):
                n = A.npt(u); npp = A.perp(n)
                for v in I.K:
                    if abs(A.dot(n, v)) > Fr(1, 2) or abs(A.dot(npp, v)) > Fr(1, 2):
                        v3_fail += 1
    out = {"cell": [k, r], "leaves_tested": len(test), "orientation_pairs": n_pairs,
           "true_vertices_checked": n_vertices,
           "V1_outer_hull_failures": v1_fail, "V2_true_below_bound": v2_fail,
           "V3_kernel_failures": v3_fail,
           "min_true_minus_bound_float_eye": float(worst_gap) if worst_gap is not None else None,
           "min_true_margin_in_regime_floor12": str(A.floor_dec(min_true)) if min_true is not None else None,
           "min_true_margin_at": min_true_at,
           "min_leaf_bound_floor12": str(A.floor_dec(bounds[0][0]))}
    od = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    with open(os.path.join(od, "validate_k%dr%d.json" % (k, r)), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out))
    print("VALIDATE (%d,%d): %s" % (k, r, "PASS" if v1_fail == v2_fail == v3_fail == 0 else "FAIL"))


if __name__ == "__main__":
    main()
