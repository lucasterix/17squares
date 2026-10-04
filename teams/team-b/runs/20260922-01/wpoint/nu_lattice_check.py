#!/usr/bin/env python3
"""nu_lattice_check.py -- EXACT checker for a fractional-packing witness  nu*(L0) >= T / D
via lattice domination.  Team B worker `wpoint`, round 20260922-01.  Python 3.12 stdlib only;
every decision is an exact comparison of Python integers / fractions (no floating point).

Input JSON:
  {"L0": "a/b", "nlat": N, "h": "hn/hd",
   "reps": [[cx, cy, p, q, mass], ...]}   cx, cy, mass rational strings; tau = p/q (ints),
                                           cos = (q^2-p^2)/(q^2+p^2), sin = 2pq/(q^2+p^2).
Every representative is expanded exactly into its distinct images under the dihedral group of
[0,L0]^2, each image carrying the representative's mass (coincident squares add masses).
(Invariance is a convenience only: the check below runs over the WHOLE container.)

Checked exactly:
 (1) cos^2+sin^2 = 1, masses > 0, q > 0;  every square Q_j lies in [0,L0]^2 (its 4 vertices do).
 (2) M := L0*N is an integer, h > 1/2 and 2(h-1/2)^2 >= 1/N^2  (i.e. h >= 1/2 + 1/(N sqrt2)).
 (3) D := max over the lattice points p = (X/N, Y/N), 0 <= X,Y <= M, of
          cov_h(p) := sum of m_j over j with |<p-c_j,u_j>| <= h and |<p-c_j,v_j>| <= h
     (closed h-square concentric and coaxial with Q_j), computed exactly for EVERY lattice point
     by row sweeps: on the row y = Y/N the closed h-square is an interval in x whose endpoints
     are exact rationals; X ranges from ceil(N*lo) to floor(N*hi) (exact integer floor/ceil).
 (4) T := sum of all masses; report T/D and whether T/D >= 17.
LEMMA (lattice domination; proof in WP_THEOREM.tex): if (2) holds then for every z in R^2
     sum_{j : z in int Q_j} m_j <= D.
 Proof sketch: z outside [0,L0]^2 lies in no int Q_j.  Otherwise take X = nearest integer to
 N z_x (in [0,M]) and Y likewise; |z-p|_2 <= 1/(N sqrt2) <= h - 1/2; if z in int Q_j then
 |<z-c_j,u_j>| < 1/2, so |<p-c_j,u_j>| < h, same for v_j; hence p is in the h-square of Q_j.
So the masses m_j / D form an admissible family in the sense of Definition def:nu and
nu*(L0) >= T/D.
Usage: python nu_lattice_check.py WITNESS.json [--procs 8]
"""
import sys, json, time, argparse
from fractions import Fraction as F
from math import gcd, floor, ceil
from multiprocessing import Pool


def lcm(a, b):
    return a // gcd(a, b) * b


def build_family(data):
    L0 = F(data["L0"])
    fam = {}
    ok = True
    msgs = []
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


G = {}


def init_worker(payload):
    G.update(payload)


def square_rows(sq, N, M, h):
    """Exact per-square data: row range and, for a row Y, the X-interval of lattice points of the
    closed h-square.  u = (c, s), v = (-s, c) with c > 0, s >= 0.
    Constraints for z = (X/N, Y/N), dY = Y/N - cy:
      -h <= (X/N - cx) c + dY s <= h      ->  X/N in [cx + (-h - dY s)/c , cx + (h - dY s)/c]
      -h <= -(X/N - cx) s + dY c <= h     ->  if s > 0: X/N in [cx + (dY c - h)/s , cx + (dY c + h)/s]
                                              if s = 0: requires |dY| <= h (c = 1).
    Each endpoint, multiplied by N, is an affine function (A + B*Y)/E of Y with integers A, B, E > 0.
    """
    x, y, c, s, m = sq
    ext = h * (c + s)                       # half-extent of the h-square in y (and x)
    ylo, yhi = y - ext, y + ext
    Y0 = max(0, ceil(ylo * N))
    Y1 = min(M, floor(yhi * N))
    bounds = []                             # list of (kind, A, B, E): value(Y) = (A + B*Y)/E
    # N*(cx + (-h - (Y/N - cy) s)/c) = (N cx c - N h + N cy s - Y s)/c  etc.
    def aff(const, coefY, den):
        # value = (const + coefY * Y) / den with Fractions const, coefY and den > 0;
        # returned as integers (A, B, E), E > 0, with value = (A + B*Y) / E exactly.
        k = lcm(lcm(const.denominator, coefY.denominator), den.denominator)
        A, B, E = const * k, coefY * k, den * k
        assert A.denominator == 1 and B.denominator == 1 and E.denominator == 1 and E > 0
        return (int(A), int(B), int(E))
    lo = [aff(N * x * c - N * h + N * y * s, -s, c)]        # >= : lower bounds
    hi = [aff(N * x * c + N * h + N * y * s, -s, c)]        # <= : upper bounds
    rowcond = None
    if s > 0:
        # N*(cx + ((Y/N - cy) c - h)/s) = (N cx s + Y c - N cy c - N h)/s
        lo.append(aff(N * x * s - N * y * c - N * h, c, s))
        hi.append(aff(N * x * s - N * y * c + N * h, c, s))
    else:
        rowcond = (y, h)                    # |Y/N - cy| <= h, already implied by Y0..Y1 (ext = h)
    return Y0, Y1, lo, hi, m


def floordiv(a, b):
    return a // b


def ceildiv(a, b):
    return -((-a) // b)


def work(rng):
    """rows Y in [ya, yb]: exact maximum of the lattice h-coverage (integer masses)."""
    ya, yb = rng
    SQ = G['SQ']; M = G['M']
    best = -1
    bestpt = None
    npairs = 0
    for Y in range(ya, yb + 1):
        diff = [0] * (M + 2)
        for (Y0, Y1, lo, hi, mi) in SQ:
            if Y < Y0 or Y > Y1:
                continue
            npairs += 1
            X0 = 0
            for (A, B, E) in lo:
                v = ceildiv(A + B * Y, E)
                if v > X0:
                    X0 = v
            X1 = M
            for (A, B, E) in hi:
                v = floordiv(A + B * Y, E)
                if v < X1:
                    X1 = v
            if X0 > X1:
                continue
            diff[X0] += mi
            diff[X1 + 1] -= mi
        run = 0
        for X in range(M + 1):
            run += diff[X]
            if run > best:
                best = run
                bestpt = (X, Y)
    return best, bestpt, npairs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('witness')
    ap.add_argument('--procs', type=int, default=8)
    a = ap.parse_args()
    t0 = time.time()
    data = json.load(open(a.witness))
    L0, fam, ok, msgs = build_family(data)
    N = int(data["nlat"])
    h = F(data["h"])
    for mm in msgs[:5]:
        print("FAIL:", mm)
    T = sum(f[4] for f in fam)
    print(f"L0 = {L0} = {float(L0):.10f}; N = {N}; h = {h} = {float(h):.10f}; "
          f"representatives {len(data['reps'])}; expanded squares {len(fam)}")
    print(f"total mass T = {T} = {float(T):.10f}")
    print(f"(1a) cos^2+sin^2 = 1, masses > 0: {'PASS' if ok else 'FAIL'}")
    bad = 0
    for (x, y, c, s, m) in fam:
        for e1 in (F(1, 2), F(-1, 2)):
            for e2 in (F(1, 2), F(-1, 2)):
                vx = x + e1 * c - e2 * s
                vy = y + e1 * s + e2 * c
                if not (0 <= vx <= L0 and 0 <= vy <= L0):
                    bad += 1
    print(f"(1b) all squares inside [0,L0]^2: {'PASS' if bad == 0 else 'FAIL (%d vertices)' % bad}")
    ok = ok and bad == 0
    Mf = L0 * N
    c2 = Mf.denominator == 1 and h > F(1, 2) and 2 * (h - F(1, 2)) ** 2 * N * N >= 1
    print(f"(2) L0*N integer, h > 1/2, 2(h-1/2)^2 >= 1/N^2: {'PASS' if c2 else 'FAIL'}")
    ok = ok and c2
    if not ok:
        print("NOT CERTIFIED"); return 1
    M = int(Mf)
    # integer masses over a common denominator
    Dm = 1
    for f in fam:
        Dm = lcm(Dm, f[4].denominator)
    SQ = []
    for f in fam:
        Y0, Y1, lo, hi, m = square_rows(f, N, M, h)
        mi = int(m * Dm)
        assert F(mi, Dm) == m and mi > 0
        if Y0 <= Y1:
            SQ.append((Y0, Y1, tuple(lo), tuple(hi), mi))
    # row ranges for workers (interleaved blocks for load balance)
    blk = 16
    ranges = [(y, min(M, y + blk - 1)) for y in range(0, M + 1, blk)]
    best, bestpt, npairs = -1, None, 0
    with Pool(a.procs, initializer=init_worker, initargs=({'SQ': SQ, 'M': M},)) as pool:
        for b, bp, npr in pool.imap_unordered(work, ranges, chunksize=4):
            npairs += npr
            if b > best:
                best, bestpt = b, bp
    D = F(best, Dm)
    print(f"(3) lattice points {(M + 1) ** 2}, square-row pairs {npairs}; exact max h-coverage "
          f"D = {D} = {float(D):.12f} at lattice point {bestpt}")
    ratio = T / D
    print(f"(4) T/D = {float(ratio):.10f} (need >= 17): {'PASS' if ratio >= 17 else 'FAIL'}")
    print(f"time {time.time() - t0:.1f}s")
    if ratio >= 17:
        print(f"CERTIFIED: nu*({data['L0']}) >= T/D = {float(ratio):.10f} >= 17")
        return 0
    print("NOT CERTIFIED (T/D < 17)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
