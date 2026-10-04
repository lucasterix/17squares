"""q4-sw-audit-check: independent check of the analytic expected answers of the
audit's five extra instances X1-X5 (files read as DATA from ../q4-sw-audit/extra/).

For each instance: (i) the file encodes exactly the geometry the audit describes;
(ii) every exact landmark of the CHECKER's proof (written in CHECK.md) holds;
(iii) the claimed feasible poses are admissible under the checker's own SAT
(Q(sqrt d) exact); (iv) sanity grids (labelled NOT PROOF) agree with the answer.
Imports only ck_exact.py (checker code).

Replay: python extras_check.py   (writes EXTRAS_CHECK.json, prints EXTRAS CHECK PASS)
"""
from fractions import Fraction as F
import json, pathlib
from ck_exact import Q2, Z, req, CheckError, admissible, obstacle, frame, peval, pmul, trim

HERE = pathlib.Path(__file__).resolve().parent
EXTRA = HERE.parent / 'q4-sw-audit' / 'extra'


def load(n):
    return json.loads((EXTRA / (n + '.json')).read_text(encoding='utf-8'))


def pequal(p, q):
    return trim(p) == trim(q)


def grid(inst, qs, centres, expect):
    """sanity (NOT proof): admissible exactly at the poses expect(q, c) says."""
    n = 0
    for q in qs:
        for c in centres:
            got = admissible(inst, q, c)
            req(got == expect(q, c), 'sanity grid disagrees at q=%s c=%s (got %s)' % (q, c, got))
            n += 1
    return n


def strip(name, r_exp, K_exp, a_exp, frame_exp):
    inst = load(name)
    req(F(inst['L']) == 4 and F(inst.get('moving_side', '1')) == a_exp and 'centre_box' not in inst, name + ' header')
    ub = (F(3, 5), F(4, 5))
    obs = [obstacle(o) for o in inst['obstacles']]
    req(len(obs) == 2, 'two obstacles')
    for sgn, (p, u, k) in zip((1, -1), obs):
        req(k == K_exp and u == frame_exp, name + ' side/frame')
        req(p == (2 + sgn * r_exp * ub[0], 2 + sgn * r_exp * ub[1]), name + ' centre')
        axes = [u, (-u[1], u[0]), (-u[0], -u[1]), (u[1], -u[0])]
        req(ub in axes, 'u_beta must be an obstacle axis')
    # container corners are within distance^2 8 of (2,2); 8 < (K/2)^2 so the lateral faces and the
    # far face are never reached: inside [0,4]^2, int B+- = {+-u_b.(z-c) > r - K/2}.
    req(8 < (K_exp / 2) ** 2 and r_exp - K_exp / 2 > 0, 'strip layout')
    return inst, 2 * (r_exp - K_exp / 2)


def main():
    rep = {}
    # ---------------- X1: strip width == a, frames in quadrant 2
    inst, gap = strip('X1_strip_endpoint', F(83, 8), F(20), F(3, 4), (F(-4, 5), F(3, 5)))
    req(gap == F(3, 4), 'X1 gap == a')
    req(F(-4, 5) < 0 < F(3, 5), 'quadrant 2')
    # q_beta = s/(1+c) for u_beta = (3/5,4/5)
    qb = F(4, 5) / (1 + F(3, 5))
    req(qb == F(1, 2) and frame(qb)[0].a == F(3, 5) and frame(qb)[1].a == F(4, 5), 'q_beta')
    hw = F(3, 8) * (F(3, 5) + F(4, 5))          # x/y half-extent of the moving square at theta = beta
    tx, ty = (2 - hw) / F(4, 5), (2 - hw) / F(3, 5)
    req(min(tx, ty) == F(59, 32), 'X1 tau bound')
    d = (F(-4, 5), F(3, 5))
    ok_end = [admissible(inst, qb, (2 + t * d[0], 2 + t * d[1])) for t in (F(59, 32), -F(59, 32), F(0))]
    req(all(ok_end), 'X1 segment poses')
    eps = F(1, 10 ** 6)
    bad = [admissible(inst, qb, (2 + (F(59, 32) + eps) * d[0], 2 + (F(59, 32) + eps) * d[1])),
           admissible(inst, qb + eps, (F(2), F(2))), admissible(inst, qb - eps, (F(2), F(2))),
           admissible(inst, qb, (2 + eps * F(3, 5), 2 + eps * F(4, 5)))]
    req(not any(bad), 'X1 perturbations must fail')
    n1 = grid(inst, [F(i, 40) for i in range(41)], [(2 + F(j, 8) * d[0], 2 + F(j, 8) * d[1]) for j in range(-16, 17)],
              lambda q, c: q == qb and abs((c[0] - 2) / d[0]) <= F(59, 32))
    rep['X1_strip_endpoint'] = {'answer': 'FEASIBLE only at q=1/2, centres (2,2)+tau(-4/5,3/5), |tau|<=59/32',
                                'gap': str(gap), 'sanity_grid_points_not_proof': n1}
    # ---------------- X4: strip width 999/1000 < a = 1, frames in quadrant 3
    inst, gap = strip('X4_strip_negative', F(20999, 2000), F(20), F(1), (F(-3, 5), F(-4, 5)))
    req(gap == F(999, 1000) and gap < 1, 'X4 gap < a <= a*t')
    req(F(-3, 5) < 0 and F(-4, 5) < 0, 'quadrant 3')
    n4 = grid(inst, [F(i, 20) for i in range(21)], [(F(i, 4), F(j, 4)) for i in range(17) for j in range(17)],
              lambda q, c: False)
    rep['X4_strip_negative'] = {'answer': 'INFEASIBLE (width a*t >= 1 > 999/1000 = strip width)', 'gap': str(gap),
                                'sanity_grid_points_not_proof': n4}
    # ---------------- X2: FR tangent, segment box
    inst = load('X2_fr_tangent')
    req(F(inst['L']) == 4 and [F(v) for v in inst['centre_box']] == [2, 2, F(3, 2), F(5, 2)] and
        F(inst.get('moving_side', '1')) == 1, 'X2 header')
    o1, o2 = [obstacle(o) for o in inst['obstacles']]
    req(o1 == ((F(29, 10), F(14, 5)), (1, 0), 1) and o2 == ((F(11, 10), F(6, 5)), (1, 0), 1), 'X2 obstacles')
    # point reflection z -> (4,4)-z swaps O1,O2 and fixes box and container
    req((4 - o1[0][0], 4 - o1[0][1]) == o2[0] and 4 - F(3, 2) == F(5, 2), 'X2 symmetry')
    # unit squares: branch n needs n.(p1 - z) >= (1+t)/2 >= 1 with p1 - z = (9/10, 14/5 - y)
    req(F(9, 10) < 1, 'x faces impossible')
    req(F(14, 5) - F(5, 2) > 0 and F(33, 10) - F(5, 2) > 0 and F(2, 5) < F(1, 2), '-e_y, -u, -Ju impossible')
    req(F(14, 5) - 1 == F(9, 5) and F(23, 10) - F(1, 2) == F(9, 5), '+e_y and +Ju force y <= 9/5')
    # +u branch at y >= 2:  (2/5)c + (23/10 - y)s >= 1/2  implies  (2/5)c + (3/10)s - 1/2 >= 0, and
    # D*((2/5)c + (3/10)s - 1/2) = -(1/10)(3q-1)^2  (identity in q)
    lhs = [F(2, 5) * (1) - F(1, 2), F(3, 10) * 2, F(2, 5) * (-1) - F(1, 2)]   # D*(...) in ascending q
    req(pequal(lhs, [-F(1, 10) * x for x in pmul([-1, 3], [-1, 3])]), 'X2 tangency identity')
    req(frame(F(1, 3))[0].a == F(4, 5) and frame(F(1, 3))[1].a == F(3, 5), 'q=1/3 frame')
    req(admissible(inst, F(1, 3), (F(2), F(2))), 'X2 pose admissible')
    tiny = [F(1, 10 ** 6), -F(1, 10 ** 6)]
    req(not any(admissible(inst, F(1, 3) + e, (F(2), F(2))) for e in tiny) and
        not any(admissible(inst, F(1, 3), (F(2), 2 + e)) for e in tiny), 'X2 isolated')
    n2 = grid(inst, [F(i, 60) for i in range(61)], [(F(2), F(3, 2) + F(j, 60)) for j in range(61)],
              lambda q, c: q == F(1, 3) and c[1] == 2)
    rep['X2_fr_tangent'] = {'answer': 'FEASIBLE, unique pose (2,2), q=1/3 (double root (3q-1)^2)',
                            'sanity_grid_points_not_proof': n2}
    # ---------------- X3: grid hole
    inst = load('X3_grid_hole')
    req(F(inst['L']) == 2 and F(inst['moving_side']) == F(2, 3) and 'centre_box' not in inst, 'X3 header')
    tiles = sorted(obstacle(o)[0] for o in inst['obstacles'])
    req(all(obstacle(o)[1:] == ((1, 0), F(2, 3)) for o in inst['obstacles']), 'X3 tiles axis side 2/3')
    req(tiles == sorted((F(2 * i + 1, 3), F(2 * j + 1, 3)) for i in range(3) for j in range(3) if (i, j) != (1, 1)),
        'X3 tiles = 3x3 grid minus centre')
    req(admissible(inst, F(0), (F(1), F(1))) and admissible(inst, F(1), (F(1), F(1))), 'X3 hole pose')
    n3 = grid(inst, [F(i, 30) for i in range(31)], [(1 + F(i, 90), 1 + F(j, 90)) for i in range(-3, 4) for j in range(-3, 4)],
              lambda q, c: q in (0, 1) and c[0] == 1 and c[1] == 1)
    rep['X3_grid_hole'] = {'answer': 'FEASIBLE, unique pose (1,1), q = 0 (== 1)', 'sanity_grid_points_not_proof': n3}
    # ---------------- X5: isolated root, unequal sides
    inst = load('X5_isolated_unequal')
    req(F(inst['L']) == 4 and F(inst['moving_side']) == F(3, 4) and [F(v) for v in inst['centre_box']] == [2, 2, 2, 2],
        'X5 header')
    o1, o2 = [obstacle(o) for o in inst['obstacles']]
    req(o1 == ((F(3), F(2)), (1, 0), 1) and o2 == ((F(47, 32), F(47, 32)), (1, 0), F(1, 2)), 'X5 obstacles')
    a = F(3, 4)
    # O1, offset (1,0): +e_x face iff 1 >= 1/2 + a t/2 iff t <= 4/3; other faces impossible;
    # moving-owned n needs |n_x| >= a/2 + t/2 > 3/8 + 2/3 > 1 when t > 4/3.
    req(1 - F(1, 2) == a * F(4, 3) / 2 and a / 2 + F(2, 3) > 1, 'X5 O1')
    # O2, offset (-17/32,-17/32), k = 1/2: faces need 17/32 >= 1/4 + a t/2 >= 5/8: impossible;
    # -u: (17/32) t >= a/2 + t/4 iff t >= 4/3;  +-Ju: 9s-25c >= 12 or 9c-25s >= 12: impossible (<= 9).
    req(F(17, 32) < F(1, 4) + a / 2, 'X5 O2 faces')
    req((F(17, 32) - F(1, 4)) * F(4, 3) == a / 2, 'X5 O2 -u threshold t = 4/3')
    req(17 - 8 == 9 and 17 + 8 == 25 and 9 < 12, 'X5 O2 Ju')
    # t = 4/3 iff 7q^2 - 6q + 1 = 0: 3(1 - q^2 + 2q) - 4(1 + q^2) = -(7q^2 - 6q + 1)
    req(pequal([3 - 4, 6, -3 - 4], [-1, 6, -7]), 'X5 quadratic')
    qm, qp = Q2(F(3, 7), F(-1, 7), 2), Q2(F(3, 7), F(1, 7), 2)
    for r in (qm, qp):
        req(peval([1, -6, 7], r).sgn() == 0 and r.sgn() > 0 and (Z(1) - r).sgn() > 0, 'X5 roots in (0,1)')
        c, s = frame(r)
        req((c + s - F(4, 3)).sgn() == 0, 'X5 t = 4/3')
        req(admissible(inst, r, (F(2), F(2))), 'X5 root pose admissible')
    n5 = grid(inst, [F(i, 120) for i in range(121)], [(F(2), F(2))], lambda q, c: False)
    rep['X5_isolated_unequal'] = {'answer': 'FEASIBLE exactly at 7q^2-6q+1=0 (q=(3+-sqrt2)/7)',
                                  'sanity_grid_points_not_proof': n5}
    with open(HERE / 'EXTRAS_CHECK.json', 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(rep, indent=1) + '\n')
    for k, v in rep.items():
        print(k, v['answer'])
    print('EXTRAS CHECK PASS')


if __name__ == '__main__':
    main()
