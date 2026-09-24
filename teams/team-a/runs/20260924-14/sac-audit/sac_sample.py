"""sac-audit SAMPLING CONTROLS (labelled: finite exact samples, NOT a proof).

    /opt/homebrew/bin/python3 sac_sample.py

Deterministic (seeded). Every individual test is exact Fraction arithmetic,
but only finitely many domain points / angles are tested. The uniform claims
rest on the analytic arguments audited in REPORT.txt, not on this file.

Part 1: random and extreme points of the rho = 1e-8 SAC17 domain (genuine
        rational unit frames via half-angle tangents): all 136 pair
        realizations with the pair-specific angles stay disjoint and contained;
        square 15 at many angles in [-eps, eps] overlaps square 3 or 7.
Part 2: randomized soundness test of the independent eight-branch kernel:
        whenever an exactly-feasible moving pose is found, its sine must lie in
        every contracted set.
Part 3: same soundness test where the cosine contraction is active: moving
        centre on the segment from E1V's centre 15 to the SAC17 centre a, all 16
        other reference squares as fixed obstacles.
"""
import json
import random
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

from sac_geom import (EPS, CSTAR, dot, sub, sq, centre, frame, verts, sat_disjoint,
                      overlap_witness, wall_margin, half_angle_frame, contract)

HERE = Path(__file__).resolve().parent
rng = random.Random(20260924)
rho = F(1, 10 ** 8)
L = F(11689, 2500)


def rnd(lo, hi, den=10 ** 12):
    return lo + (hi - lo) * F(rng.randrange(den + 1), den)


def main():
    poses = json.loads((HERE / 'inputs' / 'SAC17_POSES.json').read_text())
    ref = []
    for q in poses['squares']:
        ref.append((F(q['x']), F(q['y']), F(q['cos']), F(q['sin'])))
    near = poses['near_indices']
    mref = {}
    for i, q in enumerate(ref):
        if i not in near:
            mref[i] = q[3] / (1 + q[2])          # half-angle tangent, exact
            assert half_angle_frame(mref[i]) == (q[2], q[3])
    phi_m = F(1, 50000)
    stats = {'points': 0, 'pair_checks': 0, 'angle_checks': 0, 'min_wall': None,
             'overlap_pattern': {}}
    alphas_m = sorted({F(0), phi_m, -phi_m, F(1, 128), -F(1, 128), F(1, 10 ** 7), -F(1, 10 ** 7)} |
                      {F(k, 128 * 64) for k in range(-64, 65, 8)})
    for pt in range(60):
        extreme = pt % 2 == 0
        cur = []
        for i, q in enumerate(ref):
            if extreme:
                dx, dy = rng.choice((-rho, rho)), rng.choice((-rho, rho))
            else:
                dx, dy = rnd(-rho, rho), rnd(-rho, rho)
            if i in near:
                cur.append((q[0] + dx, q[1] + dy, None))
            else:
                dm = rng.choice((-rho / 3, rho / 3)) if extreme else rnd(-rho / 3, rho / 3)
                c, s = half_angle_frame(mref[i] + dm)
                assert abs(c - q[2]) <= rho and abs(s - q[3]) <= rho, 'frame outside rho box'
                cur.append((q[0] + dx, q[1] + dy, (c, s)))

        def pose(i, m=F(0)):
            x, y, fr = cur[i]
            if fr is None:
                c, s = half_angle_frame(m)
                return sq(x, y, c, s)
            return sq(x, y, *fr)

        for i, j in combinations(range(17), 2):
            mi = F(0)
            mj = -phi_m if (i, j) == (3, 15) else (phi_m if (i, j) == (7, 15) else F(0))
            qi, qj = pose(i, mi), pose(j, mj)
            assert sat_disjoint(qi, qj), ('pair fails', pt, i, j)
            wm = min(wall_margin(qi, L), wall_margin(qj, L))
            assert wm > 0
            stats['min_wall'] = wm if stats['min_wall'] is None or wm < stats['min_wall'] else stats['min_wall']
            stats['pair_checks'] += 1
        for m in alphas_m:
            q15 = pose(15, m)
            ov3 = overlap_witness(pose(3), q15) is not None
            ov7 = overlap_witness(pose(7), q15) is not None
            assert ov3 or ov7, ('common angle found', pt, m)
            key = ('neg' if m < 0 else 'zero' if m == 0 else 'pos') + ':' + ('3' if ov3 else '') + ('7' if ov7 else '')
            stats['overlap_pattern'][key] = stats['overlap_pattern'].get(key, 0) + 1
            stats['angle_checks'] += 1
        stats['points'] += 1

    # Part 2: kernel soundness on random clusters
    ks = {'trials': 0, 'feasible_poses': 0, 'checked_rounds': 0, 'empty_certificates': 0}
    for trial in range(150):
        a = (F(0), F(0))
        obst = []
        for _ in range(rng.choice((1, 2, 3))):
            ang = rnd(F(0), F(1))          # half-angle tangent in [0,1]
            c, s = half_angle_frame(ang)
            r = rnd(F(1), F(3, 2), 10 ** 6)
            th = rnd(F(-1), F(1), 10 ** 6)
            dc, ds = half_angle_frame(th)  # random direction (rational unit vector)
            obst.append(sq(r * dc, r * ds, c, s))
        hist = contract(a, obst, max_rounds=4)
        ks['trials'] += 1
        if not hist[-1][1]:
            ks['empty_certificates'] += 1
        for k in range(-40, 41):
            m = F(k, 40 * 128)
            c, s = half_angle_frame(m)
            mov = sq(0, 0, c, s)
            if all(sat_disjoint(mov, o) for o in obst):
                ks['feasible_poses'] += 1
                assert c >= CSTAR
                for clow, S_ in hist:
                    assert clow <= c, 'cosine floor above a feasible cosine'
                    assert any(lo <= s <= hi for lo, hi in S_), ('kernel lost a feasible sine', trial, m)
                    ks['checked_rounds'] += 1
    # Part 3: kernel soundness where the cosine contraction is active: moving
    # centre on the segment from the E1V centre of square 15 to the SAC17 centre a,
    # obstacles = all 16 other reference squares.
    e1v = json.loads((HERE / 'inputs' / 'e1v.json').read_text())
    c15 = (F(e1v['squares'][15]['x']), F(e1v['squares'][15]['y']))
    a = (ref[15][0], ref[15][1])
    obst16 = [sq(q[0], q[1], q[2], q[3]) for i, q in enumerate(ref) if i != 15]
    k3 = {'centres': 0, 'multi_round_centres': 0, 'feasible_poses': 0, 'checked_rounds': 0,
          'empty_certificates': 0, 'first_empty_lambda': None}
    for kk in range(0, 41):
        lam = F(kk, 40)
        cen = (c15[0] + lam * (a[0] - c15[0]), c15[1] + lam * (a[1] - c15[1]))
        hist = contract(cen, obst16, max_rounds=6)
        k3['centres'] += 1
        if len(hist) > 1:
            k3['multi_round_centres'] += 1
        if not hist[-1][1]:
            k3['empty_certificates'] += 1
            if k3['first_empty_lambda'] is None:
                k3['first_empty_lambda'] = str(lam)
        for k in range(-200, 201):
            m = F(k, 200 * 128)
            c, s = half_angle_frame(m)
            mov = sq(cen[0], cen[1], c, s)
            if all(sat_disjoint(mov, o) for o in obst16):
                k3['feasible_poses'] += 1
                for clow, S_ in hist:
                    assert clow <= c and any(lo <= s <= hi for lo, hi in S_), ('lost feasible', kk, k)
                    k3['checked_rounds'] += 1
    ks['segment_test'] = k3
    out = {'label': 'COMPUTED (finite exact samples; not a proof)',
           'domain_points': stats['points'], 'pair_checks': stats['pair_checks'],
           'angle_checks': stats['angle_checks'], 'min_wall_margin_seen': float(stats['min_wall']),
           'overlap_pattern': stats['overlap_pattern'], 'kernel_soundness': ks}
    (HERE / 'sample_results.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
