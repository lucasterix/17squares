"""Exact wall-touch lemma for E1 (task A3a, part 1).

Claim: the core squares of E1 touch the walls of [0,U]^2 exactly as follows
   x = 0 : 1, 6, 15      x = U : 5, 11, 14, 16      y = 0 : 11, 12      y = U : 1, 10, 14
and every other (core square, wall) pair has a strictly positive gap.

PATH A (flint): gap = (x - h, U - x - h, y - h, U - y - h), h = (|cos| + |sin|)/2, as fmpq_poly
  reduced mod P_t; zero test exact, sign of non-zero gaps by arb at the flint-isolated t0.
PATH B (Fraction): the four vertices a + (e1 u + e2 v)/2 are recomputed in exact K arithmetic and
  compared with the JSON vertices; touch x=0 iff some vertex x-coordinate is the zero K-element,
  all others decided > 0 by rational interval Horner (and analogously for x=U: x_k - L == 0).
Negative controls: container U - 1e-9, square 1 shifted by 1e-9, wrong half-extent, corrupted vertex.
Exit code 0 iff both paths agree, the touch sets are as claimed, containment holds and all NCs fire.
"""
import copy
import json
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e1b
from e1b import E1B, kadd, kscale, kconst, kiszero
from flint import fmpq_poly, fmpq
from e1a import E1A

EXPECTED = {'x=0': {1, 6, 15}, 'x=U': {5, 11, 14, 16}, 'y=0': {11, 12}, 'y=U': {1, 10, 14}}
WALLS = ('x=0', 'x=U', 'y=0', 'y=U')


def path_a(A, override=None, h_mode='abs'):
    """returns {i: {wall: 'touch' | 'gap>0' | 'VIOLATION'}} and the arb gap values (strings)."""
    out, vals = {}, {}
    for i in range(17):
        s = dict(A.sq[i])
        if override and i in override:
            s.update(override[i])
        sc, ss = A.sign(s['c']), A.sign(s['s'])
        if h_mode == 'abs':
            h = (fmpq(sc) * s['c'] + fmpq(ss) * s['s']) / 2
        else:                                  # NC: wrong half-extent h = 1/2 for every square
            h = fmpq_poly([fmpq(1, 2)])
        Uk = A.Lk if not (override and 'U' in override) else override['U']
        gaps = {'x=0': s['x'] - h, 'x=U': Uk - s['x'] - h, 'y=0': s['y'] - h, 'y=U': Uk - s['y'] - h}
        out[i], vals[i] = {}, {}
        for w, g in gaps.items():
            g = A.red(g)
            sg = A.sign(g)
            out[i][w] = 'touch' if sg == 0 else ('gap>0' if sg > 0 else 'VIOLATION')
            vals[i][w] = '0' if sg == 0 else str(A.ev(g).mid())[:22]
    return out, vals


def path_b(B, override=None, corrupt_vertex=False):
    out = {}
    vcheck = True
    for i in range(17):
        s = dict(B.sq[i])
        if override and i in override:
            s.update(override[i])
        x, y, c, sn = s['x'], s['y'], s['c'], s['s']
        verts = []
        for (e1, e2) in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            # P = a + (e1 u + e2 v)/2, u = (c, s), v = (-s, c)
            vx = kadd(x, kadd(kscale(c, Fr(e1, 2)), kscale(sn, Fr(-e2, 2))))
            vy = kadd(y, kadd(kscale(sn, Fr(e1, 2)), kscale(c, Fr(e2, 2))))
            verts.append((vx, vy))
        jv = copy.deepcopy(B.sq[i]['vertices'])
        if corrupt_vertex and i == 7:
            jv[2] = (kadd(jv[2][0], kconst(Fr(1, 10 ** 9))), jv[2][1])
        if not (override and i in override):
            for (vx, vy), (jx, jy) in zip(verts, jv):
                if not (kiszero(kadd(vx, jx, Fr(1), Fr(-1))) and kiszero(kadd(vy, jy, Fr(1), Fr(-1)))):
                    vcheck = False
        Uk = B.L if not (override and 'U' in override) else override['U']
        out[i] = {}
        for w in WALLS:
            if w == 'x=0':
                ds = [vx for vx, vy in verts]
            elif w == 'x=U':
                ds = [kadd(Uk, vx, Fr(1), Fr(-1)) for vx, vy in verts]
            elif w == 'y=0':
                ds = [vy for vx, vy in verts]
            else:
                ds = [kadd(Uk, vy, Fr(1), Fr(-1)) for vx, vy in verts]
            sg = [B.sign(dd) for dd in ds]
            if min(sg) < 0:
                out[i][w] = 'VIOLATION'
            elif 0 in sg:
                out[i][w] = 'touch'
            else:
                out[i][w] = 'gap>0'
    return out, vcheck


def touch_sets(res, squares):
    return {w: {i for i in squares if res[i][w] == 'touch'} for w in WALLS}


def evaluate(ra, rb, vcheck):
    agree = all(ra[i][w] == rb[i][w] for i in range(17) for w in WALLS)
    viol = [(i, w) for i in range(17) for w in WALLS if ra[i][w] == 'VIOLATION' or rb[i][w] == 'VIOLATION']
    ta = touch_sets(ra, e1b.CORE)
    ok_sets = all(ta[w] == EXPECTED[w] for w in WALLS)
    return dict(agree=agree, violations=viol, core_touch={w: sorted(ta[w]) for w in WALLS},
                sets_as_claimed=ok_sets, vertices_consistent=vcheck,
                ok=agree and not viol and ok_sets and vcheck)


def main():
    A = E1A()
    B = E1B()
    ra, vals = path_a(A)
    rb, vcheck = path_b(B)
    main_res = evaluate(ra, rb, vcheck)
    n_pairs = 13 * 4
    n_touch_core = sum(1 for i in e1b.CORE for w in WALLS if ra[i][w] == 'touch')
    n_gap_core = sum(1 for i in e1b.CORE for w in WALLS if ra[i][w] == 'gap>0')
    all_touch = touch_sets(ra, range(17))
    # ---------------- negative controls (each must make evaluate(...).ok False)
    ncs = {}
    # NC1: container U - 1e-9 (both paths)
    dU = Fr(-1, 10 ** 9)
    ra1, _ = path_a(A, override={'U': A.Lk + fmpq(-1, 10 ** 9)})
    rb1, vc1 = path_b(B, override={'U': kadd(B.L, kconst(dU))})
    ncs['NC1_container_U-1e-9'] = not evaluate(ra1, rb1, vc1)['ok']
    # NC2: square 1 shifted by +1e-9 in x (both paths)
    ra2, _ = path_a(A, override={1: dict(x=A.sq[1]['x'] + fmpq(1, 10 ** 9))})
    rb2, vc2 = path_b(B, override={1: dict(x=kadd(B.sq[1]['x'], kconst(Fr(1, 10 ** 9))))})
    e2 = evaluate(ra2, rb2, True)
    ncs['NC2_square1_shift_1e-9'] = (not e2['ok']) and ra2[1]['x=0'] == 'gap>0' and rb2[1]['x=0'] == 'gap>0'
    # NC3: wrong half-extent h = 1/2 in path A only (paths must disagree / sets change)
    ra3, _ = path_a(A, h_mode='half')
    ncs['NC3_wrong_half_extent'] = not evaluate(ra3, rb, vcheck)['ok']
    # NC4: corrupted JSON vertex of square 7 (path B vertex consistency)
    rb4, vc4 = path_b(B, corrupt_vertex=True)
    ncs['NC4_corrupt_vertex'] = (not vc4) and not evaluate(ra, rb4, vc4)['ok']
    all_nc = all(ncs.values())
    report = dict(main=main_res, n_core_pairs=n_pairs, n_core_touch=n_touch_core, n_core_gap_pos=n_gap_core,
                  all17_touch={w: sorted(v) for w, v in all_touch.items()},
                  negative_controls=ncs, all_nc_detected=all_nc,
                  gaps_pathA={str(i): vals[i] for i in e1b.CORE})
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'logs'), exist_ok=True)
    json.dump(report, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'logs', 'wall_touch.json'), 'w'),
              indent=1)
    print('agree', main_res['agree'], 'sets_as_claimed', main_res['sets_as_claimed'], 'violations', main_res['violations'],
          'vertices_consistent', main_res['vertices_consistent'])
    print('core touch', main_res['core_touch'])
    print('all 17 touch', report['all17_touch'])
    print('core pairs', n_pairs, 'touch', n_touch_core, 'gap>0', n_gap_core)
    print('NCs', ncs)
    ok = main_res['ok'] and all_nc and n_touch_core == 12 and n_gap_core == 40
    print('WALL_TOUCH', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
