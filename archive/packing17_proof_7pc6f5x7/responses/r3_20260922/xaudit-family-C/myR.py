"""Independent exact evaluator of family-C's relaxation R(r, kappa) (xaudit-family-C).
Written from the definitions in TOKEN_STRUCTURE.tex (cor:packing, lem:gaps, cor:pin) and
family-C's section 1; NO code imported from family-C.

Conventions (stated, R6): bands C_k=(ks+d,(k+1)s) OPEN; gaps H_m=[m,m+gamma] CLOSED (lem:gaps);
kappa=k on the OPEN phase interval (a_k,a_{k+1}); constraints are imposed on every knot-free
open probe sub-interval via one-sided affine limits (chord endpoints are affine there).
Chords are OPEN chords (line ∩ int Q); at a probe strictly inside the open projection of a
convex polygon they are computed from edge-line intersections; probes at knots are never used.
"""
from fractions import Fraction as F

L0 = F(11689, 2500); S0 = F(3937, 4000); G0 = L0 - 4

def verts(z, u):
    c, sn = u; v = (-sn, c); x, y = z
    return [(x + (a * u[0] + b * v[0]) / 2, y + (a * u[1] + b * v[1]) / 2)
            for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]

def proj(V, axis):
    zs = [p[axis] for p in V]; return min(zs), max(zs)

def chord_at(V, axis, t):
    """Open chord (lo,hi) of the convex polygon V on the line coord[axis]=t, t strictly
    inside the open projection and NOT a vertex coordinate; None otherwise."""
    other = 1 - axis
    lo, hi = proj(V, axis)
    if not (lo < t < hi): return None
    assert all(p[axis] != t for p in V), "probe at a knot"
    vals = []
    n = len(V)
    for i in range(n):
        A, B = V[i], V[(i + 1) % n]
        a0, a1 = A[axis], B[axis]
        if a0 == a1: continue
        if min(a0, a1) < t < max(a0, a1):
            lam = (t - a0) / (a1 - a0)
            vals.append(A[other] + lam * (B[other] - A[other]))
    assert len(vals) == 2, vals
    return (min(vals), max(vals))

def limits(V, axis, p, q):
    """One-sided limits (lo,hi) at p+ and q- of the open chord on the knot-free open
    sub-interval (p,q); None if the sub-interval carries no chord.  Affinity is verified."""
    t1 = p + (q - p) / 3; t2 = p + 2 * (q - p) / 3; t3 = (p + q) / 2
    c1, c2, c3 = chord_at(V, axis, t1), chord_at(V, axis, t2), chord_at(V, axis, t3)
    if c1 is None:
        assert c2 is None and c3 is None; return None
    assert c2 is not None and c3 is not None
    out = []
    for t in (p, q):
        lam = (t - t1) / (t2 - t1)
        lo = c1[0] + lam * (c2[0] - c1[0]); hi = c1[1] + lam * (c2[1] - c1[1])
        out.append((lo, hi))
    # affinity check at t3
    lam = (t3 - t1) / (t2 - t1)
    assert c3[0] == c1[0] + lam * (c2[0] - c1[0]) and c3[1] == c1[1] + lam * (c2[1] - c1[1]), "not affine: knot inside"
    return out[0], out[1]

def sat(V1, V2, axes):
    best = None
    for n in axes:
        p = [t[0] * n[0] + t[1] * n[1] for t in V1]; q = [t[0] * n[0] + t[1] * n[1] for t in V2]
        g = max(min(q) - max(p), min(p) - max(q))
        if best is None or g > best[0]: best = (g, n)
    return best

def gap_excess(lo_p, hi_p, lo_q, hi_q, gamma, ms=range(5)):
    """min over m of the signed excess for chord ⊆ [m, m+gamma] at both one-sided limits."""
    return min(max(m - lo_p, m - lo_q, hi_p - m - gamma, hi_q - m - gamma) for m in ms)

def evaluate(sq1, sq2, r, breaks, s=S0, L=L0):
    """All atoms of R(r,kappa) with SIGNED excess (<=0 satisfied). breaks=(a1,a2,a3)."""
    d = L - 4 * s; gamma = L - 4
    V1, V2 = verts(*sq1), verts(*sq2)
    atoms = []
    for j, V in ((1, V1), (2, V2)):
        for p in V:
            atoms.append((f"container Q{j}", max(-p[0], -p[1], p[0] - L, p[1] - L)))
    u1, u2 = sq1[1], sq2[1]
    g, ax = sat(V1, V2, [u1, (-u1[1], u1[0]), u2, (-u2[1], u2[0])])
    atoms.append((f"disjoint SAT axis={ax}", -g))
    a = [d] + list(breaks) + [s]
    for i in range(4):
        atoms.append((f"kappa a{i}<=a{i+1}", a[i] - a[i + 1]))
    knots = {ax_: sorted(set(p[ax_] for p in V1 + V2)) for ax_ in (0, 1)}
    pieces = []
    for k in range(4):
        lo, hi = k * s + d, (k + 1) * s
        mlo, mhi = k * s + a[k], k * s + a[k + 1]
        if lo < mlo: pieces.append((0, k, lo, mlo, "full"))
        if mlo < mhi: pieces.append((0, k, mlo, mhi, "missing"))
        if mhi < hi: pieces.append((0, k, mhi, hi, "full"))
    for l in range(4):
        pieces.append((1, l, l * s + d, (l + 1) * s, "missing" if l == r else "full"))
    for axis, k, lo, hi, typ in pieces:
        pts = sorted(set([lo, hi] + [t for t in knots[axis] if lo < t < hi]))
        for p, q in zip(pts, pts[1:]):
            ch = [limits(V, axis, p, q) for V in (V1, V2)]
            if all(c is None for c in ch): continue
            budget = gamma + (1 if typ == "missing" else 0)
            sp = sum(c[0][1] - c[0][0] for c in ch if c is not None)
            sq = sum(c[1][1] - c[1][0] for c in ch if c is not None)
            tag = "col" if axis == 0 else "row"
            atoms.append((f"{tag} C{k} {typ} sum ({p},{q})", max(sp, sq) - budget))
            if typ == "full":
                for j, c in enumerate(ch, 1):
                    if c is None: continue
                    (lp, hp), (lq, hq) = c
                    atoms.append((f"{tag} C{k} gap Q{j} ({p},{q})", gap_excess(lp, hp, lq, hq, gamma)))
    return atoms

def report(atoms, label, tol_print=8):
    bad = [(n, v) for n, v in atoms if v > 0]
    print(f"[{label}] atoms={len(atoms)} violated={len(bad)}  max signed excess={max(v for _, v in atoms)} ({float(max(v for _, v in atoms)):.3e})")
    for n, v in sorted(atoms, key=lambda t: -t[1])[:tol_print]:
        print(f"    {float(v):+.4e}  {v}  {n}")
    return bad
