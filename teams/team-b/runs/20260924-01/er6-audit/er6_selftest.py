"""er6_selftest.py -- kernel self-tests and sanity checks for the ER6 audit (Team B er6-audit).

    python er6_selftest.py
Parts:
 (a) EXACT differential test: own sweep projection == own clip projection on 300
     random, deliberately degenerate configurations (small-denominator centres,
     Pythagorean frames, touching squares, strip boundaries through vertices).
 (b) EXACT soundness probe on those configurations: every rational grid point that
     is a free centre by the direct separating-axis test on the actual squares
     (not the Minkowski hull) has its height inside the computed projection.
 (c) FLOAT sanity grid (discovery only, labelled): for the five ER6 cases, grid
     centres that are free with margin 1e-9 have heights inside the exact Y_k.
 (d) EXACT: dropping zero-area pieces leaves every ER6 Y_k unchanged (not only the counts).
 (e) EXACT: five-obstacle sub-configurations whose bound stays 10 (observation),
     recomputed by BOTH own methods.
Deterministic (random.Random(20260924)).  Raises on any failure.
"""
import json, random, math
from fractions import Fraction as F
from pathlib import Path
import er6_lib as G
from er6_lib import need
import er6_check as C

HERE = Path(__file__).resolve().parent
FRAMES = [(F(1), F(0)), (F(0), F(1)), (F(3, 5), F(4, 5)), (F(4, 5), F(3, 5)), (F(5, 13), F(12, 13)),
          (F(12, 13), F(-5, 13)), (F(-3, 5), F(4, 5)), (F(8, 17), F(15, 17))]

def part_ab(rng):
    ntests = 300; npts = 0
    for it in range(ntests):
        W = F(rng.choice([3, 4, 5]))
        b = rng.choice([F(1), F(1, 2), F(3, 4)])
        side = rng.choice([F(1), F(1, 2), F(3, 4)])
        obst = []
        for _ in range(rng.choice([1, 2, 3, 4])):
            x = F(rng.randint(0, 8*int(W)), 8); y = F(rng.randint(0, 8*int(W)), 8)
            c, t = rng.choice(FRAMES)
            obst.append(G.square_vertices(x, y, c, t, side))
        regs = [G.forbidden_centres(O, b) for O in obst]
        lo, hi = b/2, W - b/2
        alpha = F(rng.randint(0, 7), 8)
        for (a, z, x0, x1) in C.strips_for(alpha, b, lo, hi):
            if x0 > x1:
                continue
            Ys = G.sweep_projection(x0, x1, lo, hi, regs)
            Yc, _ = G.clip_projection(x0, x1, lo, hi, regs)
            need(Ys == Yc, 'selftest: sweep != clip at iteration %d' % it)
            # (b) soundness probe with the direct SAT predicate
            N = 12
            for i in range(N+1):
                x = x0 + (x1 - x0)*i/N
                for j in range(4*N+1):
                    y = lo + (hi - lo)*j/(4*N)
                    core = G.axis_square(x, y, b)
                    if all(G.sat_interiors_disjoint(core, O) for O in obst):
                        npts += 1
                        need(any(l <= y <= h for (l, h) in Ys), 'selftest: free SAT centre height missing from Y')
    return ntests, npts

def part_c(sq):
    """FLOAT discovery-level sanity only."""
    lo, hi = C.B/2, C.V - C.B/2
    checked = 0
    for r, alpha in C.CASES:
        keep = [i for i in C.S if i != r]
        obst = C.obstacle_polys(sq, keep, F(15, 16))
        regs = [G.forbidden_centres(O, C.B) for O in obst]
        fregs = [[(float(nx), float(ny), float(h)) for (nx, ny, h) in R[1]] for R in regs]
        n, res = C.bound_for(regs, alpha, C.B, lo, hi, 'sweep')
        for s in res:
            x0, x1 = float(s['x'][0]), float(s['x'][1])
            Y = [(float(l), float(h)) for (l, h) in s['Y']]
            NX, NY = 120, 1200
            for i in range(NX+1):
                x = x0 + (x1 - x0)*i/NX
                for j in range(NY+1):
                    y = float(lo) + (float(hi) - float(lo))*j/NY
                    free = all(any(nx*x + ny*y >= h + 1e-9*math.hypot(nx, ny) for (nx, ny, h) in R) for R in fregs)
                    if free:
                        checked += 1
                        need(any(l - 1e-9 <= y <= h + 1e-9 for (l, h) in Y), 'float sanity: free grid centre outside Y (case %d)' % r)
    return checked

def part_d(sq):
    lo, hi = C.B/2, C.V - C.B/2
    for r, alpha in C.CASES:
        keep = [i for i in C.S if i != r]
        regs = [G.forbidden_centres(O, C.B) for O in C.obstacle_polys(sq, keep, F(15, 16))]
        for (a, z, x0, x1) in C.strips_for(alpha, C.B, lo, hi):
            Y, npieces = G.clip_projection(x0, x1, lo, hi, regs)
            Ynd, _ = G.clip_projection(x0, x1, lo, hi, regs, keep_degenerate=False)
            need(Y == Ynd, 'degenerate pieces matter in ER6 case %d' % r)
    return True

def part_e(sq):
    lo, hi = C.B/2, C.V - C.B/2
    found = {}
    for r, alpha in C.CASES:
        keep = [i for i in C.S if i != r]
        for d in keep:
            k2 = tuple(i for i in keep if i != d)
            regs = [G.forbidden_centres(O, C.B) for O in C.obstacle_polys(sq, k2, F(15, 16))]
            nS, resS = C.bound_for(regs, alpha, C.B, lo, hi, 'sweep')
            nC, resC = C.bound_for(regs, alpha, C.B, lo, hi, 'clip')
            need(nS == nC and [s['Y'] for s in resS] == [s['Y'] for s in resC], 'five-obstacle sweep/clip mismatch')
            if nS <= 10:
                found.setdefault(str(k2), []).append((str(alpha), nS, [s['cap'] for s in resS]))
    return found

def main():
    rng = random.Random(20260924)
    nt, npts = part_ab(rng)
    print('(a)(b) random degenerate configurations:', nt, 'sweep==clip; SAT-free grid centres checked:', npts, flush=True)
    sq = C.load_e1v()
    nc = part_c(sq)
    print('(c) FLOAT sanity (discovery only): free grid centres inside exact Y_k:', nc, flush=True)
    part_d(sq)
    print('(d) dropping zero-area pieces leaves all ER6 projections unchanged', flush=True)
    five = part_e(sq)
    print('(e) five-obstacle sets with bound 10 (both methods):', json.dumps(five), flush=True)
    out = {'random_tests': nt, 'sat_free_grid_points': npts, 'float_sanity_points': nc,
           'drop_degenerate_unchanged': True, 'five_obstacle_bound_10': five}
    (HERE/'out_selftest.json').open('w', encoding='utf-8', newline='\n').write(json.dumps(out, indent=1) + '\n')
    print('SELFTEST PASS')

if __name__ == '__main__':
    main()
