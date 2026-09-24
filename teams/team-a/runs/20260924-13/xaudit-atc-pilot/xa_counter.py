"""xa_counter.py -- counterexample hunt against ATCBOX77 with ACTUAL squares (xaudit-atc-pilot).

Imports only xa_geom.py (auditor's own).  Reads the producer certificate as DATA.

Part A (exact).  For every refuted leaf, every leaf corner and the tilts m in {m_lo, m_mid, m_hi} plus one
  pseudo-random rational tilt of I_7 per leaf, the ACTUAL square's chord on the named line (if the chord is
  non-empty) must violate the ATC(a) split condition.  A pass anywhere would be an exact counterexample to the
  enclosure lemmas (OCT + CH + SL).  Also: the actual chord on the named line must be non-empty at every
  corner (Lemma OCT + CH imply it).
Part B (DISCOVERY floats, then exact).  At the tilts m_lo, m_mid, m_hi the actual single-square T-only ATC
  feasible set (typing with the actual f, ATC(a) on all 328 lines with the actual chord) is mapped on a
  GRID x GRID grid of Z(I_7) in floats with a safety tolerance; every float-feasible grid point is re-decided
  exactly.  Every exactly feasible point must lie in a kept leaf (closed).  Then the exactly feasible points of
  all three tilts are paired and tested for disjoint interiors with exact SAT at the pairs extreme along each
  of the 8 normals; a disjoint pair would be a T-only-ATC-feasible point in the refuted box (counterexample).
  The float maximum of the separation margin over feasible pairs is reported (DISCOVERY, not evidence).
Usage: /opt/homebrew/bin/python3 xa_counter.py [GRID]      (default 160)
"""
import gzip
import json
import os
import random
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_geom as G  # noqa: E402

CERT = os.path.join(HERE, '..', 'atc-pilot', 'cert', 'atcbox_cert.json.gz')
H12 = {(0, 1), (1, 2)}
EX, EY = Fr(172481, 64000), Fr(147339, 40000)
MLO, MHI = Fr(492689, 1280000), Fr(497689, 1280000)
MMID = (MLO + MHI) / 2
LINES = G.band_lines(H12)


def decode():
    cert = json.load(gzip.open(CERT, 'rt'))
    Z = tuple(tuple(Fr(v) for v in ax) for ax in cert['trees']['7']['Z'])
    pre = cert['trees']['7']['preorder']
    pos = [0]
    leaves = []

    def rec(dep, i, j):
        code = pre[pos[0]]
        pos[0] += 1
        if code == -1:
            for a in (0, 1):
                for b in (0, 1):
                    rec(dep + 1, 2 * i + a, 2 * j + b)
        else:
            leaves.append((dep, i, j, code))
    rec(0, 0, 0)
    (X0, X1), (Y0, Y1) = Z

    def box(dep, i, j):
        n = 2 ** dep
        return ((X0 + (X1 - X0) * i / n, X0 + (X1 - X0) * (i + 1) / n),
                (Y0 + (Y1 - Y0) * j / n, Y0 + (Y1 - Y0) * (j + 1) / n))
    return Z, leaves, box


def actual_chord(sq, z, ax, t):
    if ax == 'v':
        u, base = t - z[0], z[1]
    else:
        u, base = t - z[1], z[0]
    ch = G.chord_hp(sq['N'], sq['r'], ax, u)
    if ch is None:
        return None
    return (base + ch[0], base + ch[1])


def exact_feasible(sq, z):
    f = G.f_of_w(sq['w'])
    x, y = z
    if not (x - f / 2 >= G.s and x + f / 2 <= EX and y - f / 2 >= 2 * G.s and y + f / 2 <= EY):
        return False
    for (ax, t, slots) in LINES:
        ch = actual_chord(sq, z, ax, t)
        if ch is None:
            continue
        if not G.atc_line_ok(slots, ch[0], ch[1]):
            return False
    return True


def partA(leaves, box):
    rng = random.Random(20260924)
    ntest = 0
    for (dep, i, j, li) in leaves:
        if li < 0:
            continue
        ax, t, slots = LINES[li]
        (x0, x1), (y0, y1) = box(dep, i, j)
        tilts = [MLO, MMID, MHI, MLO + (MHI - MLO) * Fr(rng.randrange(1, 10 ** 6), 10 ** 6)]
        for m in tilts:
            sq = G.actual_square(m, -1)
            for z in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
                ch = actual_chord(sq, z, ax, t)
                if ch is None:
                    return ("FAIL", "actual chord empty at corner %s of leaf %s" % (z, (dep, i, j)))
                if G.atc_line_ok(slots, ch[0], ch[1]):
                    return ("FAIL", "COUNTEREXAMPLE: actual square at m=%s, z=%s passes line %d" % (m, z, li))
                ntest += 1
    return ("PASS", ntest)


# ------------------------------------------------------------------ float discovery of the feasible set
def float_setup():
    Lf = [(ax, float(t), [(float(e), float(s_)) for (e, s_) in sl]) for (ax, t, sl) in LINES]
    return Lf


def float_feasible(Lf, c, a, f, x, y, tol=1e-7):
    s = 0.98425
    if not (x - f / 2 >= s - tol and x + f / 2 <= 172481 / 64000 + tol and y - f / 2 >= 2 * s - tol
            and y + f / 2 <= 147339 / 40000 + tol):
        return False
    N = [(c, -a), (a, c), (-c, a), (-a, -c)]
    for (ax, t, sl) in Lf:
        if ax == 'v':
            u, base = t - x, y
            lows = [(0.5 - nx * u) / ny for (nx, ny) in N if ny < 0]
            highs = [(0.5 - nx * u) / ny for (nx, ny) in N if ny > 0]
        else:
            u, base = t - y, x
            lows = [(0.5 - ny * u) / nx for (nx, ny) in N if nx < 0]
            highs = [(0.5 - ny * u) / nx for (nx, ny) in N if nx > 0]
        lo, hi = max(lows), min(highs)
        if lo >= hi:
            continue
        A, B = base + lo, base + hi
        if not any(E <= A + tol and S_ >= B - tol for (E, S_) in sl):
            return False
    return True


def in_kept(z, kept_boxes):
    return any(x0 <= z[0] <= x1 and y0 <= z[1] <= y1 for ((x0, x1), (y0, y1)) in kept_boxes)


def in_refuted(z, ref_boxes):
    return [b for b in ref_boxes if b[0][0] <= z[0] <= b[0][1] and b[1][0] <= z[1] <= b[1][1]]


def partB(Z, leaves, box, grid):
    Lf = float_setup()
    kept_boxes = [box(dep, i, j) for (dep, i, j, li) in leaves if li == -2]
    ref_boxes = [box(dep, i, j) for (dep, i, j, li) in leaves if li >= 0]
    (X0, X1), (Y0, Y1) = Z
    feas = {}
    stats = []
    for m in (MLO, MMID, MHI):
        sq = G.actual_square(m, -1)
        c, a, f = float(sq['c']), float(sq['a']), float(G.f_of_w(sq['w']))
        pts = []
        nflt = 0
        for ix in range(grid + 1):
            x = X0 + (X1 - X0) * Fr(ix, grid)
            xf = float(x)
            for iy in range(grid + 1):
                y = Y0 + (Y1 - Y0) * Fr(iy, grid)
                if float_feasible(Lf, c, a, f, xf, float(y)):
                    nflt += 1
                    z = (x, y)
                    if exact_feasible(sq, z):
                        pts.append(z)
        bad = [z for z in pts if in_refuted(z, ref_boxes)]
        notkept = [z for z in pts if not in_kept(z, kept_boxes)]
        stats.append((m, nflt, len(pts), len(bad), len(notkept)))
        if bad or notkept:
            return ("FAIL", "exactly feasible point in a refuted leaf / outside kept: m=%s z=%s" % (m, (bad + notkept)[0]),
                    stats)
        feas[m] = pts
    # pairs: extreme points along each normal of each tilt, exact SAT
    npair = 0
    best = None
    norms = []
    for m in (MLO, MHI):
        c, a = G.cs(m)
        norms += G.square_normals(c, a, -1)
    for n in norms:
        for m0 in feas:
            for m1 in feas:
                P0, P1 = feas[m0], feas[m1]
                if not P0 or not P1:
                    continue
                z0 = min(P0, key=lambda z: n[0] * z[0] + n[1] * z[1])
                z1 = max(P1, key=lambda z: n[0] * z[0] + n[1] * z[1])
                sq0, sq1 = G.actual_square(m0, -1), G.actual_square(m1, -1)
                npair += 1
                if G.sat_disjoint(z0, sq0, z1, sq1):
                    return ("FAIL", "COUNTEREXAMPLE pair m0=%s z0=%s m1=%s z1=%s" % (m0, z0, m1, z1), stats)
                # separation margin along the actual SAT normals (float, discovery)
                D = (z1[0] - z0[0], z1[1] - z0[1])
                for sqo in (sq0, sq1):
                    for nn in sqo['N'][:2]:
                        mg = float(abs(nn[0] * D[0] + nn[1] * D[1]) - G.sq_halfwidth(sq0, nn) - G.sq_halfwidth(sq1, nn))
                        best = mg if best is None or mg > best else best
    return ("PASS", npair, stats, best)


def main():
    grid = int(sys.argv[1]) if len(sys.argv) > 1 else 160
    t0 = time.process_time()
    Z, leaves, box = decode()
    rA = partA(leaves, box)
    print("Part A (exact, actual squares at refuted-leaf corners, 4 tilts):", rA)
    if rA[0] != "PASS":
        print("XA COUNTER FAIL")
        sys.exit(1)
    rB = partB(Z, leaves, box, grid)
    for (m, nflt, nex, nbad, nnk) in rB[2]:
        print("Part B m=%s: float-feasible grid points %d, exactly feasible %d, in refuted leaves %d, outside kept %d"
              % (m, nflt, nex, nbad, nnk))
    if rB[0] != "PASS":
        print(rB[1])
        print("XA COUNTER FAIL")
        sys.exit(1)
    print("Part B: %d extreme pairs tested with exact SAT: all overlap; best (largest) separation margin found "
          "%.6f (DISCOVERY; negative = overlap)" % (rB[1], rB[3]))
    print("no T-only-ATC-feasible point found in the box I_7 x I_7")
    print("cpu %.1f s" % (time.process_time() - t0))
    print("XA COUNTER PASS")


if __name__ == '__main__':
    main()
