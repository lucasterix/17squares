#!/usr/bin/env python3
"""nu_depth_check.py -- EXACT certificate checker for a fractional packing witness
           nu*(L0) >= T / D >= 17
(Team B worker `wpoint`, round 20260922-01; Python 3.12 standard library only.)

Input JSON:
  {"L0": "a/b",                         container side (rational string)
   "D":  "a/b",                         claimed upper bound for the maximal depth
   "reps": [[cx, cy, p, q, mass], ...]} orbit representatives: cx, cy, mass are rational
                                        strings, tau = p/q with integers p, q > 0, and
                                        cos = (q^2-p^2)/(q^2+p^2), sin = 2pq/(q^2+p^2).
Every representative is expanded EXACTLY into its distinct images under the dihedral group
D4 of [0,L0]^2; each distinct image carries the representative's mass (coincident squares
coming from different representatives have their masses added).  The weighted family is
therefore D4-invariant; invariance is not needed for correctness below (the whole plane is
examined), it only saves the user from listing all images.

Checked EXACTLY (Python integers and fractions; no floating point in any decision):
 (1) cos^2 + sin^2 = 1 for every square (Pythagorean parametrisation, re-checked);
 (2) every square lies in [0,L0]^2 (its four vertices do; squares are convex);
 (3) every mass is > 0; T = total mass of the expanded family;
 (4) depth(z) := sum_{j : z in int Q_j} m_j  <=  D  for EVERY point z of the plane.
     Proof of the method: let A be the arrangement of the 4N boundary segments.  depth is
     constant on each face (connected component of the complement of the union of the
     boundaries) and, being a sum of indicator functions of open sets, lower semicontinuous;
     so sup depth = max over bounded faces (the unbounded face has depth 0) -- a point on
     an edge or vertex has depth at most that of an incident face.  Every bounded face has
     a vertex of A on its boundary; the vertices of A are square corners and crossing points
     of two boundary segments.  The faces incident to a vertex v are the open sectors between
     consecutive rays from v along the boundary lines through v; each sector contains the
     direction r_a + r_b of its two bounding rays, and for every direction d the depth of
     v + eps*d for all sufficiently small eps > 0 equals
         sum_{K : v in int K} m_K + sum_{K : v in bd K, v + eps d in int K} m_K,
     where v + eps d is in int K  iff  every defining half-plane g <= 0 of K has g(v) < 0 or
     (g(v) = 0 and grad g . d < 0).  We evaluate this for d = r_a + r_b over ALL pairs of
     non-opposite rays at v (a superset of the sector bisectors; extra directions give depths
     of genuine points, hence are harmless).  Hence the maximum computed is exactly
     sup depth.
 (5) T / D >= 17.
Conclusion printed: nu*(L0) >= T/D >= 17 (Definition def:nu of SOLUTION.tex: masses scaled by
1/D give interior depth <= 1).
Usage: python nu_depth_check.py WITNESS.json [--procs 10]
"""
import sys, json, time, argparse
from fractions import Fraction as F
from math import gcd
from multiprocessing import Pool


def lcm(a, b):
    return a // gcd(a, b) * b


def norm3(t):
    a, b, c = t
    g = gcd(gcd(abs(a), abs(b)), abs(c))
    return (a // g, b // g, c // g) if g > 1 else (a, b, c)


def int_line(a, b, k):
    """closed half-plane a x + b y + k <= 0 (rational a,b,k) -> primitive integer triple"""
    den = 1
    for v in (a, b, k):
        den = lcm(den, v.denominator)
    return norm3((int(a * den), int(b * den), int(k * den)))


def meet(l1, l2):
    a1, b1, k1 = l1
    a2, b2, k2 = l2
    X = b1 * k2 - k1 * b2
    Y = k1 * a2 - a1 * k2
    W = a1 * b2 - b1 * a2
    if W == 0:
        return None
    if W < 0:
        X, Y, W = -X, -Y, -W
    return norm3((X, Y, W))


def ev(l, P):
    """sign-carrying value of l at homogeneous P (W > 0)"""
    return l[0] * P[0] + l[1] * P[1] + l[2] * P[2]


# ------------------------------------------------------------------ globals for workers
G = {}


def build_family(data):
    L0 = F(data["L0"])
    fam = {}          # key -> [cx, cy, c, s, mass]
    msgs = []
    ok = True
    for (cxs, cys, p, q, ms) in data["reps"]:
        cx, cy, m = F(cxs), F(cys), F(ms)
        p, q = int(p), int(q)
        if q <= 0 or m <= 0:
            ok = False; msgs.append("bad q or mass")
        den = q * q + p * p
        c, s = F(q * q - p * p, den), F(2 * p * q, den)
        if c * c + s * s != 1:
            ok = False; msgs.append("c^2+s^2 != 1")
        imgs = [(cx, cy, c, s), (L0 - cx, cy, c, -s), (cx, L0 - cy, c, -s), (L0 - cx, L0 - cy, c, s),
                (cy, cx, c, -s), (L0 - cy, cx, c, s), (cy, L0 - cx, c, s), (L0 - cy, L0 - cx, c, -s)]
        seen = set()
        for (x, y, cc, ss) in imgs:
            dirs = [(cc, ss), (-ss, cc), (-cc, -ss), (ss, -cc)]
            cd = [d for d in dirs if d[0] > 0 and d[1] >= 0]
            assert len(cd) == 1
            key = (x, y, cd[0][0], cd[0][1])
            if key in seen:
                continue
            seen.add(key)
            if key in fam:
                fam[key][4] += m
            else:
                fam[key] = [x, y, cd[0][0], cd[0][1], m]
    return L0, list(fam.values()), ok, msgs


def square_data(x, y, c, s):
    h = F(1, 2)
    pu = c * x + s * y
    pv = -s * x + c * y
    lines = (int_line(c, s, -pu - h), int_line(-s, c, -pv - h),
             int_line(-c, -s, pu - h), int_line(s, -c, pv - h))   # cyclic order
    corners = tuple(meet(lines[i - 1], lines[i]) for i in range(4))
    return lines, corners


def init_worker(payload):
    G.update(payload)


def point_depth_max(v, near):
    """exact max over the faces incident to point v (homogeneous) of the depth.
    near: indices of squares that may contain v."""
    SQ = G['SQ']
    base = 0
    bnd = []          # (index, list of lines with g(v) == 0, list of the other lines)
    for k in near:
        lines = SQ[k][0]
        vals = [ev(g, v) for g in lines]
        if any(t > 0 for t in vals):
            continue
        if all(t < 0 for t in vals):
            base += SQ[k][2]
        else:
            bnd.append(k)
    if not bnd:
        return base, 0
    # rays: directions along every boundary line through v
    rays = []
    for k in bnd:
        for g in SQ[k][0]:
            if ev(g, v) == 0:
                t = (-g[1], g[0])
                rays.append(t)
                rays.append((-t[0], -t[1]))
    best = base
    nr = len(rays)
    for i in range(nr):
        for j in range(i + 1, nr):
            d = (rays[i][0] + rays[j][0], rays[i][1] + rays[j][1])
            if d == (0, 0):
                continue
            tot = base
            for k in bnd:
                inside = True
                for g in SQ[k][0]:
                    val = ev(g, v)
                    if val < 0:
                        continue
                    if val == 0 and g[0] * d[0] + g[1] * d[1] < 0:
                        continue
                    inside = False
                    break
                if inside:
                    tot += SQ[k][2]
            if tot > best:
                best = tot
    return best, len(bnd)


def work(chunk):
    """chunk: list of square indices i; examine corners of i and crossings of i with j > i."""
    SQ = G['SQ']
    NB = G['NB']
    best = F(0)
    nverts = 0
    for i in chunk:
        lines_i, corners_i, mi, cxi, cyi, bb_i = SQ[i]
        cand = NB[i]
        # (a) corners of square i
        pts = list(corners_i)
        # (b) crossings of edges of i with edges of j > i
        for j in cand:
            if j <= i:
                continue
            lines_j, corners_j = SQ[j][0], SQ[j][1]
            for a in range(4):
                la = lines_i[a]
                for b in range(4):
                    lb = lines_j[b]
                    v = meet(la, lb)
                    if v is None:
                        continue
                    # v must lie on segment a of i and segment b of j (closed): the other
                    # lines of each square must be <= 0 at v
                    okv = True
                    for g in lines_i:
                        if g is not la and ev(g, v) > 0:
                            okv = False; break
                    if okv:
                        for g in lines_j:
                            if g is not lb and ev(g, v) > 0:
                                okv = False; break
                    if okv:
                        pts.append(v)
        for v in pts:
            nverts += 1
            # squares possibly containing v: i and its neighbours
            dmax, _ = point_depth_max(v, [i] + cand)
            if dmax > best:
                best = dmax
    return best, nverts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('witness')
    ap.add_argument('--procs', type=int, default=10)
    a = ap.parse_args()
    t0 = time.time()
    data = json.load(open(a.witness))
    AUTO = (str(data.get("D", "auto")) == "auto")
    D = None if AUTO else F(data["D"])
    L0, fam, ok, msgs = build_family(data)
    for mm in msgs[:5]:
        print("FAIL:", mm)
    N = len(fam)
    T = sum(f[4] for f in fam)
    print(f"L0 = {L0} = {float(L0):.10f}; representatives {len(data['reps'])}; expanded squares {N}")
    print(f"total mass T = {T} = {float(T):.10f}; claimed depth bound D = " + ("auto (= exact maximum)" if AUTO else f"{D} = {float(D):.10f}"))
    print(f"(1) cos^2+sin^2 = 1 and masses > 0: {'PASS' if ok else 'FAIL'}")
    # containment
    bad = 0
    for (x, y, c, s, m) in fam:
        for e1 in (F(1, 2), F(-1, 2)):
            for e2 in (F(1, 2), F(-1, 2)):
                vx = x + e1 * c - e2 * s
                vy = y + e1 * s + e2 * c
                if not (0 <= vx <= L0 and 0 <= vy <= L0):
                    bad += 1
    print(f"(2) containment of all squares in [0,L0]^2: {'PASS' if bad == 0 else 'FAIL (%d vertices)' % bad}")
    ok = ok and bad == 0
    # squares: (lines, corners, mass, cx, cy, bbox)
    SQ = []
    for (x, y, c, s, m) in fam:
        lines, corners = square_data(x, y, c, s)
        SQ.append((lines, corners, m, x, y, None))
    # neighbours: centre distance^2 < 2 (necessary for closed squares to meet, with margin:
    # closed squares meet only if |c_i - c_j| <= sqrt2; use <= 2 on the square distance)
    grid = {}
    for idx, (x, y, c, s, m) in enumerate(fam):
        grid.setdefault((int(x), int(y)), []).append(idx)
    NB = []
    for idx, (x, y, c, s, m) in enumerate(fam):
        gx, gy = int(x), int(y)
        lst = []
        for ddx in (-2, -1, 0, 1, 2):
            for ddy in (-2, -1, 0, 1, 2):
                for j in grid.get((gx + ddx, gy + ddy), []):
                    if j == idx:
                        continue
                    dx = fam[j][0] - x
                    dy = fam[j][1] - y
                    if dx * dx + dy * dy <= 2:
                        lst.append(j)
        NB.append(lst)
    print(f"    neighbour pairs (centre distance <= sqrt2): {sum(len(l) for l in NB) // 2}")
    payload = {'SQ': SQ, 'NB': NB}
    order = list(range(N))
    chunks = [order[k::a.procs * 8] for k in range(a.procs * 8)]
    best = F(0)
    nverts = 0
    with Pool(a.procs, initializer=init_worker, initargs=(payload,)) as pool:
        for b, nv in pool.imap_unordered(work, chunks):
            nverts += nv
            if b > best:
                best = b
    print(f"(4) vertices examined {nverts}; exact maximal depth = {best} = {float(best):.12f}")
    if AUTO:
        D = best
    if best > D:
        print("FAIL: maximal depth exceeds D"); ok = False
    ratio = T / D
    print(f"(5) T/D = {float(ratio):.10f} (need >= 17): {'PASS' if ratio >= 17 else 'FAIL'}")
    ok = ok and ratio >= 17
    print(f"time {time.time() - t0:.1f}s")
    if ok:
        print(f"CERTIFIED: nu*({data['L0']}) >= T/D >= 17  (T/D = {ratio} = {float(ratio):.10f})")
        return 0
    print("NOT CERTIFIED")
    return 1


if __name__ == "__main__":
    sys.exit(main())
