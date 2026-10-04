"""Randomised EXACT consistency test of Lemmas C (grid covering), D (structure), E (combined point) of H16.tex on actual configurations.

Generates (seeded, deterministic) configurations of sixteen unit squares in [0,V]^2 with
rational half-angle tangents |h| <= h0 (width <= 5479/5000) and rational centres, laid out as
four rows (or four columns) with independent random horizontal offsets per row (so columns
are in general NOT aligned).  Each configuration is verified exactly (containment and pairwise
separating-axis test, h16_exact.py); then, at L = V and w0 = the configuration's own maximal
width, the script checks exactly:
  (C) for random tight x / loose y quadruples (and swapped), every grid point lies in the
      interior of exactly one square and the squares are distinct;
  (D) every closed octagon O_kj lies in exactly one square, the 16 labels are distinct;
  (E) every combined point q of Lemma E (all vertex pairs) lies in its square.
Any failure would refute the corresponding lemma.  Expected last line: RANDOM CONTROL PASS

usage (repository root):
  python teams/team-b/runs/20260923-01/h16/controls/random_control.py [n_configs]
"""
import os
import random
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import h16_exact as HX  # noqa: E402
import r3_certificate as R  # noqa: E402

V = R.V
W0 = F(5479, 5000)
H0 = R.find_h0(W0)


def strictly_inside(z, q):
    rx, ry = z[0] - q.x, z[1] - q.y
    return abs(rx * q.c + ry * q.s) < HX.HALF and abs(-rx * q.s + ry * q.c) < HX.HALF


def make_config(rng):
    """four bands of four squares; squares' axis bounding boxes pairwise disjoint"""
    sq = []
    taus = []
    for _ in range(16):
        # rational tau in [-h0, h0] (width <= w0 guaranteed below by exact check)
        t = F(rng.randint(-10 ** 4, 10 ** 4), 10 ** 4) * H0
        taus.append(t)
    widths = []
    for t in taus:
        q = HX.from_tau(t, 0, 0)
        widths.append(q.w)
    # band heights = max width in the band; random vertical slack distribution
    bands = [widths[4 * r:4 * r + 4] for r in range(4)]
    H = [max(b) for b in bands]
    slack_y = V - sum(H)
    assert slack_y > 0
    cuts = sorted(F(rng.randint(0, 1000), 1000) for _ in range(4))
    parts = [cuts[0]] + [cuts[i + 1] - cuts[i] for i in range(3)]
    y = F(0)
    positions = []
    for r in range(4):
        y += parts[r] * slack_y
        band_lo = y
        y += H[r]
        # horizontal: random slack distribution within the row
        ws = bands[r]
        slack_x = V - sum(ws)
        cx = sorted(F(rng.randint(0, 1000), 1000) for _ in range(4))
        px = [cx[0]] + [cx[i + 1] - cx[i] for i in range(3)]
        x = F(0)
        for c in range(4):
            x += px[c] * slack_x
            wc = ws[c]
            xc = x + wc / 2
            x += wc
            # vertical position inside the band
            yc = band_lo + wc / 2 + F(rng.randint(0, 1000), 1000) * (H[r] - wc)
            positions.append((xc, yc))
    transpose = rng.random() < 0.5
    out = []
    for (xc, yc), t in zip(positions, taus):
        if transpose:
            xc, yc = yc, xc
            t = -t          # reflection in the diagonal maps tilt theta to -theta (same width)
        out.append(HX.from_tau(t, xc, yc))
    return out


def valid(sq):
    r = HX.check_packing(V, sq + [HX.from_tau(0, V / 2, V / 2)])   # dummy 17th only to reuse checker
    bad = [p for p in r['overlapping_pairs'] if 16 not in p]
    return all(HX.contained(q, V) for q in sq) and not bad


def tight_quad(rng, A, l, L):
    # random quadruple with x1 < A, x4 > L - A, gaps < l: x1 in (L-A-3l, A), each gap in (need/3, l)
    x1 = (L - A - 3 * l) + F(rng.randint(1, 999), 1000) * (A - (L - A - 3 * l))
    need = L - A - x1
    gaps = [need / 3 + F(rng.randint(1, 999), 1000) * (l - need / 3) for _ in range(3)]
    xs = [x1, x1 + gaps[0], x1 + gaps[0] + gaps[1], x1 + sum(gaps)]
    assert xs[0] < A and xs[3] > L - A and all(0 < g < l for g in gaps)
    return xs


def run(n_configs=40, seed=20260923):
    rng = random.Random(seed)
    done = 0
    tried = 0
    while done < n_configs:
        tried += 1
        sq = make_config(rng)
        if not valid(sq):
            raise SystemExit('generator produced an invalid configuration (bug)')
        w0 = max(q.w for q in sq)
        assert w0 <= W0
        A, l, T, A0 = R.sets(w0, V)
        assert all(a < b for a, b in T)
        # (C) random grids, both orientations
        for _ in range(5):
            X = tight_quad(rng, A, l, V)
            Y = tight_quad(rng, F(1), F(1), V)
            for sw in (False, True):
                owners = []
                for a in range(4):
                    for b in range(4):
                        pt = (Y[a], X[b]) if sw else (X[a], Y[b])
                        hits = [i for i, q in enumerate(sq) if strictly_inside(pt, q)]
                        assert len(hits) == 1, ('Lemma C violated', pt, hits)
                        owners.append(hits[0])
                assert len(set(owners)) == 16, 'Lemma C: owners not distinct'
        # (D) + (E)
        labels = []
        for k in range(4):
            for j in range(4):
                verts = R.octagon(T, A0, k, j)
                hits = [i for i, q in enumerate(sq) if all(R.point_in_square(v, (q.x, q.y, q.c, q.s)) for v in verts)]
                assert len(hits) == 1, ('Lemma D violated', k, j, hits)
                labels.append(hits[0])
                q = sq[hits[0]]
                c, s = q.c, q.s
                for P in verts:
                    for Pp in verts:
                        pu = P[0] * c + P[1] * s
                        pv = -Pp[0] * s + Pp[1] * c
                        z = (pu * c - pv * s, pu * s + pv * c)
                        assert R.point_in_square(z, (q.x, q.y, c, s)), 'Lemma E violated'
        assert len(set(labels)) == 16, 'Lemma D: labels not distinct'
        done += 1
    print('configurations tested: %d (all exact-valid; widths <= 5479/5000); Lemmas C, D, E hold on all' % done)
    print('RANDOM CONTROL PASS')


if __name__ == '__main__':
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
