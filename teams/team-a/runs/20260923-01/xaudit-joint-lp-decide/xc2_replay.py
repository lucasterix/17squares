"""xc2_replay.py -- adversary's own exact evaluation of the joint-lp-decide 'C2 near-miss' configuration.

Independent code (standard library only; nothing imported from the producer or from family C).
Configuration (as stated in joint-lp-decide/c2_counterexample.py's docstring, re-entered by hand):
  r = 1, kappa == 1 (breaks a1 = d, a2 = s, a3 = s); Q1 axis-parallel, centre (s + 1/2, s + 1/2);
  Q2: m2 = 414211459/10^9, sigma = -1 (frame (c, -a), c = (1-m^2)/(1+m^2), a = 2m/(1+m^2)),
      centre (2337800113/10^9, 2337799887/10^9).
Atoms of R (family C, sec. 1): container, disjoint interiors, gap atoms on full column/row pieces,
sum <= gamma on full pieces, sum <= gamma + 1 on missing pieces.  Chords are the closed chords of the
closed squares at the ends of knot-free open sub-intervals (= one-sided limits of the open chords, the
chord end points being continuous on the closed projection); sub-intervals outside the open projection
contribute nothing.  For each atom the excess is the sup over probes of the violation; on a knot-free
sub-interval every violation function is a max of affine functions (gap atom, fixed window m) or affine
(sum atom), so its sup is attained at the end limits.  Reported: the largest single violation, the number
of violated (atom, sub-interval) pairs, and two totals: per maximal piece (sup over the piece) and per
knot-free sub-interval (every sub-interval counted separately, the most generous count).
Also checked: fat intervals meet the missing band C_1 in both axes; F - (s + d) > 0; comparison with
2 eta, eta = s + sqrt2/2 - 1 - gamma (lower bound via sqrt2 > 141421356/10^8).
Usage: /opt/homebrew/bin/python3 xc2_replay.py   (expected last line: C2 REPLAY OK)
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
G = V - 4
HALF = Fr(1, 2)


def cm(m):
    return (1 - m * m) / (1 + m * m)


def am(m):
    return 2 * m / (1 + m * m)


def verts(z, u):
    c, sn = u
    return [(z[0] + (e1 * c - e2 * sn) / 2, z[1] + (e1 * sn + e2 * c) / 2)
            for e1, e2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))]


def chord(z, u, axis, t):
    """closed chord of the closed square on the line {coord_axis = t}: (lo, hi) or None"""
    c, sn = u
    lo, hi = None, None
    for n in ((c, sn), (-sn, c)):
        na, nb = (n[0], n[1]) if axis == 0 else (n[1], n[0])     # along-axis and free components
        za, zb = (z[0], z[1]) if axis == 0 else (z[1], z[0])
        base = na * (t - za)
        if nb == 0:
            if abs(base) > HALF:
                return None
            continue
        a1, a2 = (-HALF - base) / nb + zb, (HALF - base) / nb + zb
        l, h = min(a1, a2), max(a1, a2)
        lo = l if lo is None else max(lo, l)
        hi = h if hi is None else min(hi, h)
    if lo is None or lo > hi:
        return None
    return lo, hi


def pieces(r, br):
    a = [D] + list(br) + [S]
    out = []
    for k in range(4):
        lo, hi = k * S + D, (k + 1) * S
        mlo, mhi = k * S + a[k], k * S + a[k + 1]
        if lo < mlo:
            out.append((0, k, lo, mlo, "full"))
        if mlo < mhi:
            out.append((0, k, mlo, mhi, "missing"))
        if mhi < hi:
            out.append((0, k, mhi, hi, "full"))
    for l in range(4):
        out.append((1, l, l * S + D, (l + 1) * S, "missing" if l == r else "full"))
    return out


def evaluate(sqs, r, br):
    Vs = [verts(z, u) for z, u in sqs]
    atoms = []          # (name, excess_per_piece, [excess per sub-interval])
    for j, P in enumerate(Vs, 1):
        e = max(max(-p[0], -p[1], p[0] - V, p[1] - V) for p in P)
        atoms.append((f"container Q{j}", max(Fr(0), e), [max(Fr(0), e)]))
    best = None
    for (c, sn) in (sqs[0][1], sqs[1][1]):
        for n in ((c, sn), (-sn, c)):
            pr = [[q[0] * n[0] + q[1] * n[1] for q in P] for P in Vs]
            g = max(min(pr[1]) - max(pr[0]), min(pr[0]) - max(pr[1]))
            best = g if best is None else max(best, g)
    atoms.append(("disjoint", max(Fr(0), -best), [max(Fr(0), -best)]))
    for axis, k, lo, hi, kind in pieces(r, br):
        knots = sorted({p[axis] for P in Vs for p in P if lo < p[axis] < hi} | {lo, hi})
        subs = list(zip(knots, knots[1:]))
        budget = G + (1 if kind == "missing" else 0)
        sum_ex = []
        gap_ex = {1: [], 2: []}
        for p, q in subs:
            mid = (p + q) / 2
            ch = []
            for (z, u), P in zip(sqs, Vs):
                inside = min(v[axis] for v in P) < mid < max(v[axis] for v in P)
                ch.append((chord(z, u, axis, p), chord(z, u, axis, q)) if inside else None)
            lp = sum((c[0][1] - c[0][0]) for c in ch if c)
            lq = sum((c[1][1] - c[1][0]) for c in ch if c)
            sum_ex.append(max(Fr(0), lp - budget, lq - budget))
            if kind == "full":
                for j, c in enumerate(ch, 1):
                    if not c:
                        continue
                    (l1, h1), (l2, h2) = c
                    gap_ex[j].append(min(max(Fr(0), m - l1, m - l2, h1 - m - G, h2 - m - G) for m in range(5)))
        tag = ("col" if axis == 0 else "row") + f" C{k} {kind} ({float(lo):.5f},{float(hi):.5f})"
        atoms.append((tag + " sum", max(sum_ex) if sum_ex else Fr(0), sum_ex))
        for j in (1, 2):
            if gap_ex[j]:
                atoms.append((tag + f" gap Q{j}", max(gap_ex[j]), gap_ex[j]))
    return atoms


if __name__ == "__main__":
    m2 = Fr(414211459, 10 ** 9)
    q1 = ((S + HALF, S + HALF), (Fr(1), Fr(0)))
    q2 = ((Fr(2337800113, 10 ** 9), Fr(2337799887, 10 ** 9)), (cm(m2), -am(m2)))
    r, br = 1, (D, S, S)
    w2 = cm(m2) + am(m2)
    f1, f2 = Fr(1), w2 - G * (w2 * w2 - 1)
    band = (S + D, 2 * S)
    meets = []
    for (x, y), f in ((q1[0], f1), (q2[0], f2)):
        for cc in (x, y):
            meets.append(cc - f / 2 < band[1] and cc + f / 2 > band[0])
            print(f"fat interval ({float(cc - f / 2):.9f}, {float(cc + f / 2):.9f}), meets C_1: {meets[-1]}, "
                  f"overlap with C_1: {float(min(cc + f / 2, band[1]) - max(cc - f / 2, band[0])):.3e}, "
                  f"overshoot beyond [s, 2s+d]: {float(max(Fr(0), S - (cc - f / 2), cc + f / 2 - 2 * S - D)):.3e}")
    FD = f1 + f2 - (S + D)
    atoms = evaluate((q1, q2), r, br)
    viol = [(n, e) for n, e, _ in atoms if e > 0]
    tot_piece = sum(e for _, e, _ in atoms)
    tot_sub = sum(sum(x) for _, _, x in atoms)
    nsub = sum(1 for _, _, x in atoms for t in x if t > 0)
    mx = max(e for _, e, _ in atoms)
    eta_lo = S + Fr(141421356, 10 ** 8) / 2 - 1 - G
    print("atoms:", len(atoms), " violated atoms:", len(viol), " violated sub-intervals:", nsub)
    for n, e in viol:
        print("   ", n, f"{float(e):.4e}")
    print(f"max single violation {float(mx):.4e}; total per piece {float(tot_piece):.4e}; "
          f"total per sub-interval {float(tot_sub):.4e}; 2 eta_lo {float(2 * eta_lo):.6f}; F - D {float(FD):.5f}")
    ok = all(meets) and FD > 0 and 0 < tot_sub < 2 * eta_lo and tot_piece <= tot_sub
    print("C2 REPLAY OK" if ok else "C2 REPLAY FAILED")
