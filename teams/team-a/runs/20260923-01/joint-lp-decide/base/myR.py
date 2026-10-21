"""myR.py -- independent exact evaluator for family C's relaxation R(r, kappa).

Written from the definition in
archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-C/REPORT.md section 1
(no code imported from pairgeom.py or from the xaudit myR.py).

Scale (official unless overridden): L = 11689/2500, s = 3937/4000, d = L - 4 s,
gamma = L - 4.  Bands C_k = (k s + d, (k+1) s), closed gaps H_m = [m, m + gamma].

A square is (z, u): centre z = (x, y), unit frame u = (c, sn) with c^2 + sn^2 = 1
(rational), v = (-sn, c); vertices z + (a u + b v)/2, (a, b) in cyclic order
(1,1), (1,-1), (-1,-1), (-1,1).

Atoms (each returns an exact excess; a witness has every excess <= 0):
  R0  container: every vertex in [0, L]^2;
      disjoint interiors: certified by one separating edge normal (SAT over the
      four edge normals of both squares; convex polygons => iff).
  kappa: breakpoints d = a0 <= a1 <= a2 <= a3 <= a4 = s, kappa = k on (a_k, a_{k+1}).
  R1  full rows l != r on C_l: each open horizontal chord lies in one closed
      gap H_m (gap atom, per square) and |chord_1| + |chord_2| <= gamma (sum atom).
  R2  missing row r on C_r: |chord_1| + |chord_2| <= gamma + 1.
  R3  full column pieces {k s + a : a in C_0 - d ... } with kappa(a) != k: gap atom
      per square and sum <= gamma.
  R4  missing column pieces (kappa(a) = k): sum <= gamma + 1.
Generic-phase rule: chords are piecewise affine in the probe coordinate with
knots at the eight vertex coordinates; every band piece is split at all knots
and kappa breakpoints; on every knot-free open sub-interval the chord endpoints
are affine, and every sup is the max of the two one-sided limits at the ends
of the sub-interval.  An axis-parallel projection endpoint is a knot; the chord
limit from outside is empty (0) and it is never an interior chord.

Usage:  /opt/homebrew/bin/python3 myR.py candidate.json
  fields: z1, u1, z2, u2 (rational strings), r (int), breaks [a1, a2, a3];
  optional s, d (rational strings) to change the core side.
Prints every atom with its exact excess; PASS iff every excess <= 0.
"""
import sys
import json
from fractions import Fraction as Fr

L0 = Fr(11689, 2500)
S0 = Fr(3937, 4000)
D0 = L0 - 4 * S0
G0 = L0 - 4
assert D0 == Fr(3693, 5000) and G0 == Fr(1689, 2500)


def fr(t):
    if isinstance(t, (list, tuple)):
        return tuple(Fr(u) for u in t)
    return Fr(t)


def vertices(z, u):
    x, y = z
    c, sn = u
    assert c * c + sn * sn == 1, "frame must be rational on the unit circle"
    out = []
    for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        # a u + b v, v = (-sn, c)
        out.append((x + (a * c - b * sn) / 2, y + (a * sn + b * c) / 2))
    return out


def edge_list(V):
    return [(V[i], V[(i + 1) % 4]) for i in range(4)]


def support(V, n):
    vals = [p[0] * n[0] + p[1] * n[1] for p in V]
    return min(vals), max(vals)


def separation(V1, V2, normals):
    """max over normals of the signed gap between the two projections
    (> 0 strictly separated, = 0 touching, < 0 overlapping on every axis)."""
    best = None
    for n in normals:
        a0, a1 = support(V1, n)
        b0, b1 = support(V2, n)
        g = max(b0 - a1, a0 - b1)
        if best is None or g > best[0]:
            best = (g, n)
    return best


def chord_limits(V, axis, p, q):
    """For the knot-free open probe sub-interval (p, q) of the given axis
    (0: vertical lines x = const, 1: horizontal lines y = const), return the
    one-sided limits of the open chord at p^+ and q^- as ((lo_p, hi_p),
    (lo_q, hi_q)), or None if generic probes in (p, q) miss the square.
    The two edges crossed are identified at the midpoint (no vertex
    coordinate lies in (p, q)); on (p, q) the chord endpoints are affine."""
    other = 1 - axis
    mid = (p + q) / 2
    lo = min(v[axis] for v in V)
    hi = max(v[axis] for v in V)
    if not (lo < mid < hi):
        return None
    ends_p, ends_q = [], []
    for A, B in edge_list(V):
        a0, a1 = A[axis], B[axis]
        if a0 == a1:
            continue
        if min(a0, a1) < mid < max(a0, a1):
            slope = (B[other] - A[other]) / (a1 - a0)
            ends_p.append(A[other] + (p - a0) * slope)
            ends_q.append(A[other] + (q - a0) * slope)
    assert len(ends_p) == 2, "generic probe must cross exactly two edges"
    return (min(ends_p), max(ends_p)), (min(ends_q), max(ends_q))


def gap_excess(ch, gamma, m_range=range(0, 5)):
    """Smallest (left overshoot + right overshoot) over m for both limit chords
    to lie in one closed gap H_m = [m, m + gamma]; 0 iff they fit."""
    (lp, hp), (lq, hq) = ch
    best = None
    for m in m_range:
        v = max(Fr(0), m - lp, m - lq) + max(Fr(0), hp - m - gamma, hq - m - gamma)
        if best is None or v < best:
            best = v
    return best


def gap_signed(ch, gamma, m_range=range(0, 5)):
    (lp, hp), (lq, hq) = ch
    best = None
    for m in m_range:
        v = max(m - lp, m - lq, hp - m - gamma, hq - m - gamma)
        if best is None or v < best:
            best = v
    return best


def pieces_for(r, a, s, d):
    """Band pieces: (axis, index, lo, hi, kind)."""
    out = []
    for k in range(4):
        lo, hi = k * s + d, (k + 1) * s
        mlo, mhi = k * s + a[k], k * s + a[k + 1]
        # a[k] >= d and a[k+1] <= s are enforced by the kappa atoms; clip anyway
        mlo, mhi = max(mlo, lo), min(mhi, hi)
        if lo < mlo:
            out.append((0, k, lo, mlo, "full"))
        if mlo < mhi:
            out.append((0, k, mlo, mhi, "missing"))
        if mhi < hi:
            out.append((0, k, mhi, hi, "full"))
    for l in range(4):
        lo, hi = l * s + d, (l + 1) * s
        out.append((1, l, lo, hi, "missing" if l == r else "full"))
    return out


def evaluate(sq1, sq2, r, breaks, s=S0, d=D0, L=L0):
    """All atoms of R(r, kappa).  Returns list of dicts
    {name, excess (>= 0), signed (margin, negative = strict slack)}.
    Witness iff every excess <= 0 (equivalently every signed value <= 0)."""
    gamma = L - 4
    assert L == 4 * s + d
    (z1, u1), (z2, u2) = sq1, sq2
    V1, V2 = vertices(z1, u1), vertices(z2, u2)
    out = []

    def add(name, signed):
        out.append({"name": name, "excess": max(Fr(0), signed), "signed": signed})

    # R0 container
    for j, V in ((1, V1), (2, V2)):
        for i, p in enumerate(V):
            add(f"container Q{j} vertex {i}", max(-p[0], -p[1], p[0] - L, p[1] - L))
    # R0 disjoint interiors
    normals = [u1, (-u1[1], u1[0]), u2, (-u2[1], u2[0])]
    g, n = separation(V1, V2, normals)
    add(f"disjoint (best axis {n}, gap {g})", -g)
    # kappa monotone
    a = [d] + [Fr(t) for t in breaks] + [s]
    assert len(a) == 5
    for i in range(4):
        add(f"kappa order a{i} <= a{i + 1}", a[i] - a[i + 1])
    # band pieces
    knots = (sorted({p[0] for p in V1 + V2}), sorted({p[1] for p in V1 + V2}))
    for axis, k, lo, hi, kind in pieces_for(r, a, s, d):
        if not lo < hi:
            continue
        cuts = sorted({lo, hi} | {t for t in knots[axis] if lo < t < hi})
        for p, q in zip(cuts, cuts[1:]):
            ch = [chord_limits(V, axis, p, q) for V in (V1, V2)]
            if all(c is None for c in ch):
                continue
            lens_p = sum(c[0][1] - c[0][0] for c in ch if c is not None)
            lens_q = sum(c[1][1] - c[1][0] for c in ch if c is not None)
            budget = gamma + (1 if kind == "missing" else 0)
            tag = ("col" if axis == 0 else "row") + f" C{k} {kind}"
            add(f"{tag} sum on ({p},{q})", max(lens_p, lens_q) - budget)
            if kind == "full":
                for j, c in enumerate(ch, 1):
                    if c is None:
                        continue
                    add(f"{tag} gap Q{j} on ({p},{q})", gap_signed(c, gamma))
    return out


def violated(out):
    return [t for t in out if t["excess"] > 0]


def total_excess(out):
    return sum(t["excess"] for t in out)


def load_candidate(path):
    c = json.load(open(path))
    sq1 = (fr(c["z1"]), fr(c["u1"]))
    sq2 = (fr(c["z2"]), fr(c["u2"]))
    r = int(c["r"])
    breaks = fr(c["breaks"])
    s = Fr(c["s"]) if "s" in c else S0
    d = Fr(c["d"]) if "d" in c else D0
    return sq1, sq2, r, breaks, s, d


if __name__ == "__main__":
    sq1, sq2, r, breaks, s, d = load_candidate(sys.argv[1])
    out = evaluate(sq1, sq2, r, breaks, s=s, d=d, L=4 * s + d)
    for t in out:
        print(("VIOL " if t["excess"] > 0 else "ok   ") + t["name"] + "  signed=" + str(t["signed"]))
    bad = violated(out)
    print("atoms:", len(out), "violated:", len(bad), "total excess:", total_excess(out))
    print("RESULT:", "PASS" if not bad else "FAIL")
