"""cmp_pieces.py -- adversary comparison of the producer's exact certified sets (wall_core.wall_pieces,
dumped by dump_producer.py in a separate process) with the adversary's independent exact test
(adv_core.certified: Minkowski-cover test, no dual enumeration, no Fourier-Motzkin).

Usage: python -B cmp_pieces.py [--cases N] [--seed K] [--only-e1]

For every case (rational tilt, L, gap vector) and every rule type separately:
  (a) SOUNDNESS of the producer's pieces: centroid, points near every vertex (lambda = 1/1000, 1/10^7
      towards the centroid) and edge midpoints pushed inward by 1/10^7 of every piece of that type must be
      certified by the adversary's test restricted to that type;
  (b) COMPLETENESS: the region Q minus the (closed) pieces of that type is computed by exact polygon
      subtraction; centroids, near-vertex points and pushed-in edge midpoints of every remaining polygon
      (all strictly outside every closed piece) must NOT be certified;
  (c) random rational points of Q: membership in the open union of the pieces == adversary test.
Also: every piece lies in the closed square (exact), i.e. no certified point outside the square.
All arithmetic exact (Fractions).  Prints one line per case and a final verdict.
"""
import sys, os, json, random, subprocess, time
from fractions import Fraction as F
from adv_core import (Tilt, tilt_t, certified, subtract, area2, centroid, in_poly_open, in_poly_closed,
                      hull)

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = {'AX': 'xy', 'DG': 'sd', 'OXs': 'xs', 'OXd': 'xd', 'OYs': 'ys', 'OYd': 'yd',
        'Px': 'Px', 'Py': 'Py', 'Ps': 'Ps', 'Pd': 'Pd'}
TYPES = ['xy', 'sd', 'xs', 'xd', 'ys', 'yd', 'Px', 'Py', 'Ps', 'Pd']

E1B = F(38167, 81487)
E1C = F(31041, 93794)


def reps(C, S):
    out = []
    for (a, b) in ((C, S), (S, C)):
        for sa in (1, -1):
            for sb in (1, -1):
                out.append((sa * a, sb * b))
    return out


def make_cases(n, seed, only_e1=False):
    rnd = random.Random(seed)
    tl = [E1B, E1C] if only_e1 else [E1B, E1C, F(1, 16), F(5, 32), F(1, 4), F(11, 32), F(3, 8), F(13, 32)]
    cases = []
    for k in range(n):
        t = tl[k % len(tl)]
        C0, S0 = tilt_t(t)
        C, S = reps(C0, S0)[rnd.randrange(8)]
        T = Tilt(C, S)
        c, s, w = T.c, T.s, T.w
        L = rnd.choice([F(2829, 1000), F(3), F(7, 2), F(93417, 20000), F(6)])
        menu = [F(0), F(1, 10 ** 5), (c - s) / 7, (c - s) / 2, (c - s) * F(99, 100), c - s, s, 2 * s * F(99, 100),
                2 * s, w / 2, F(937, 1000), w * F(99, 100), w, 1 / w, F(3, 2), F(9, 10), F(1, 3)]
        tot = L - w
        def pick():
            g = rnd.choice(menu)
            return g if g <= tot else tot * F(rnd.randrange(0, 101), 100)
        gL = pick()
        if rnd.random() < 0.5:
            gL = tot - gL                     # small gap on the right instead
        gB = pick()
        if rnd.random() < 0.5:
            gB = tot - gB
        cases.append({'C': str(C), 'S': str(S), 'L': str(L), 'cx': str(gL + w / 2), 'cy': str(gB + w / 2)})
    return cases


def main():
    n = int(sys.argv[sys.argv.index('--cases') + 1]) if '--cases' in sys.argv else 40
    seed = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 1
    only_e1 = '--only-e1' in sys.argv
    cases = make_cases(n, seed, only_e1)
    tmp_in = os.path.join(HERE, '_cases_%d.json' % seed)
    tmp_out = os.path.join(HERE, '_pieces_%d.json' % seed)
    with open(tmp_in, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(cases, f)
    subprocess.run([sys.executable, '-B', os.path.join(HERE, 'dump_producer.py'), tmp_in, tmp_out], check=True)
    dumped = json.load(open(tmp_out, encoding='utf-8'))
    os.remove(tmp_in)
    os.remove(tmp_out)
    rnd = random.Random(1000 + seed)
    fails = []
    stats = dict(sound=0, complete=0, rand=0, pieces=0)
    t0 = time.time()
    for i, (cs, rec) in enumerate(zip(cases, dumped)):
        C, S, L, cx, cy = (F(cs[k]) for k in ('C', 'S', 'L', 'cx', 'cy'))
        T = Tilt(C, S)
        gaps = (cx - T.w / 2, L - T.w / 2 - cx, cy - T.w / 2, L - T.w / 2 - cy)
        Qv = T.verts()
        bytype = {t: [] for t in TYPES}
        for p in rec['pieces']:
            P = [(F(a), F(b)) for (a, b) in p['poly']]
            P = hull(P)
            bytype[NAME[p['type']]].append(P)
            stats['pieces'] += 1
            for v in P:                                       # pieces inside the closed square
                if not T.inQc(v):
                    fails.append(('piece outside square', i, p['type'], v))
        for ty in TYPES:
            pcs = bytype[ty]
            # (a) soundness
            for P in pcs:
                cen = centroid(P)
                pts = [cen]
                k = len(P)
                for j in range(k):
                    v, v2 = P[j], P[(j + 1) % k]
                    for lam in (F(1, 1000), F(1, 10 ** 7)):
                        pts.append((v[0] + (cen[0] - v[0]) * lam, v[1] + (cen[1] - v[1]) * lam))
                    e = ((v[0] + v2[0]) / 2, (v[1] + v2[1]) / 2)
                    pts.append((e[0] + (cen[0] - e[0]) / 10 ** 7, e[1] + (cen[1] - e[1]) / 10 ** 7))
                for q in pts:
                    stats['sound'] += 1
                    if ty not in certified(T, gaps, q, types=[ty]):
                        fails.append(('producer piece point NOT certified', i, ty, q))
            # (b) completeness
            rest = [Qv]
            for P in pcs:
                rest = subtract(rest, P)
            for R in rest:
                cen = centroid(R)
                pts = [cen]
                k = len(R)
                for j in range(k):
                    v, v2 = R[j], R[(j + 1) % k]
                    for lam in (F(1, 1000), F(1, 10 ** 7)):
                        pts.append((v[0] + (cen[0] - v[0]) * lam, v[1] + (cen[1] - v[1]) * lam))
                    e = ((v[0] + v2[0]) / 2, (v[1] + v2[1]) / 2)
                    pts.append((e[0] + (cen[0] - e[0]) / 10 ** 7, e[1] + (cen[1] - e[1]) / 10 ** 7))
                for q in pts:
                    stats['complete'] += 1
                    if ty in certified(T, gaps, q, types=[ty]):
                        fails.append(('certified point outside producer pieces', i, ty, q))
            # (c) random points
            for _ in range(6):
                a, b = F(rnd.randrange(-499, 500), 1000), F(rnd.randrange(-499, 500), 1000)
                q = (C * a - S * b, S * a + C * b)
                inopen = any(in_poly_open(q, P) for P in pcs)
                inclosed = any(in_poly_closed(q, P) for P in pcs)
                if inclosed and not inopen:
                    continue
                stats['rand'] += 1
                mine = ty in certified(T, gaps, q, types=[ty])
                if mine != inopen:
                    fails.append(('random point disagreement', i, ty, q, mine, inopen))
        print('case %3d fold~%.2fdeg L=%s gaps~(%.4f,%.4f,%.4f,%.4f) pieces %d  fails so far %d  [%.0fs]' % (
            i, float(__import__('math').degrees(__import__('math').atan2(float(T.s), float(T.c)))), L,
            *[float(g) for g in gaps], sum(len(v) for v in bytype.values()), len(fails), time.time() - t0),
            flush=True)
    print('points tested: soundness %d, completeness %d, random %d; pieces %d' % (
        stats['sound'], stats['complete'], stats['rand'], stats['pieces']))
    for f in fails[:20]:
        print('FAIL', f)
    print('CMP VERDICT:', 'AGREE (no discrepancy)' if not fails else 'DISCREPANCIES: %d' % len(fails))


if __name__ == '__main__':
    main()
