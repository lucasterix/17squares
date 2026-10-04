"""Stage-0 control (1) and proposal item (c), version stage0_c1_rigid_v1.

Twenty rigid poses of E1V's six pieces (case 0 = the reference placement; cases 1-19 random with a fixed seed,
Python random.Random(3001)); every group gets a RATIONAL rotation (half-angle tangent t = k/1000, |t| <= 1) so the
exact expansion exists, a D4 element (random; cases 18 and 19 reflect every group) and a translation.
The engine receives X, Y as doubles and phi = 2 atan(t) as a double; the exact reference uses X, Y = the exact binary
values of those doubles and the exact rotation of t.
Checks (all must hold):
  (E) ENERGY BIT-EQUALITY (criterion fixed before Stage P): for every case the engine's rigid energy (the value used
      inside the search, computed with the gradient), the same without gradient, and the energy computed by the
      UNCHANGED core_v1.js alone in a separate node process on the engine's exported expanded poses (17 significant
      digits, which round-trip binary64 exactly) have identical IEEE-754 bit patterns.  Justification: the rigid
      energy is DEFINED as the core call on the expanded poses (same function, same inputs, same operation order);
      no tolerance is used.
  (G) GEOMETRY vs EXACT: engine expanded centres within 1e-12 of the exact expansion (max norm) and frame angles
      within 1e-12 modulo pi/2.  Tolerance justification: fewer than 20 double operations on magnitudes <= 5 per
      coordinate, rounding error < 1e-14; 1e-12 is a 100-fold margin and far below every geometric scale used.
  (I) INTERNAL GEOMETRY, EXACT: in every case and group, every intra-group centre distance^2 and every intra-group
      exact separating gap equals E1V's exactly; every expanded frame is exactly unit; relative frame angles are
      preserved (f = 0) or reversed (f = 1, reflections) exactly (checked on cos and sin of the relative angle).
  (R) at least 5 cases contain a reflected group.
usage: python controls/stage0_c1_rigid_v1.py [--out controls/results/c1_rigid.json] [--work controls/c1]
"""
import argparse, json, math, os, random, sys
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import control_common_v1 as K  # noqa: E402
import sn_exact_expand_v1 as X  # noqa: E402

PIECES = 'pieces_E1V_v1.json'
TOL = 1e-12


def make_cases(groups, L):
    rng = random.Random(3001)
    cases = []
    for k in range(20):
        prm, eng_p, eng_d = [], [], []
        for q, g in enumerate(groups):
            if k == 0:
                t, d = F(0), 0
                Xf, Yf = float(g['gx']), float(g['gy'])
            else:
                t = F(rng.randint(-1000, 1000), 1000)
                d = rng.randrange(8)
                if k >= 18:
                    d |= 4
                Xf, Yf = rng.uniform(0.5, float(L) - 0.5), rng.uniform(0.5, float(L) - 0.5)
            c, s = X.rational_rotation(t)
            prm.append((F(Xf), F(Yf), c, s, d))
            eng_p += [repr(Xf), repr(Yf), repr(2 * math.atan(float(t)))]
            eng_d.append(d)
        cases.append({'exact': prm, 'engine': {'p': eng_p, 'd': eng_d}})
    return cases


def angdiff(a, b):
    h = math.pi / 2
    d = abs(a - b) % h
    return min(d, h - d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=K.p('controls/results/c1_rigid.json'))
    ap.add_argument('--work', default=K.p('controls/c1'))
    a = ap.parse_args()
    t0 = K.Timer()
    os.makedirs(a.work, exist_ok=True)
    n, groups = X.load_pieces_exact(K.p(PIECES))
    L = K.SEARCH_L
    e1v = K.load_pinned('inputs/e1_rational_at_V.json')
    base = [tuple(F(r[k]) for k in ('x', 'y', 'cos', 'sin')) for r in e1v['squares']]
    cases = make_cases(groups, F(L))
    spec = {'pieces': PIECES, 'pieces_sha256': K.sha_file(K.p(PIECES)), 'L': L, 'cases': [c['engine'] for c in cases]}
    spath = os.path.join(a.work, 'expand_in.json')
    opath = os.path.join(a.work, 'expand_out.json')
    K.dump(spath, spec)
    K.node([K.p('sn_redock_v1.js'), 'expand', spath, opath])
    eng = json.load(open(opath))
    core = K.core_energy(L, [r['expanded'] for r in eng['results']], a.work, 'c1')
    rows, okE, okG, okI, nrefl = [], True, True, True, 0
    for k, (cs, er, cr) in enumerate(zip(cases, eng['results'], core)):
        bitE = er['E_engine_grad_hex'] == er['E_engine_nograd_hex'] == cr['E_hex']
        ex = X.expand(n, groups, cs['exact'])
        maxpos, maxang = 0.0, 0.0
        for i, (xs, ys, ts) in enumerate(er['expanded']):
            x, y, c, s = ex[i]
            maxpos = max(maxpos, abs(float(xs) - float(x)), abs(float(ys) - float(y)))
            maxang = max(maxang, angdiff(float(ts), math.atan2(float(s), float(c))))
        geo = maxpos <= TOL and maxang <= TOL
        internal = True
        for g, (_, _, _, _, d) in zip(groups, cs['exact']):
            sg = -1 if d >> 2 else 1
            mem = g['members']
            for i in mem:
                if ex[i][2] ** 2 + ex[i][3] ** 2 != 1:
                    internal = False
                for j in mem:
                    if j <= i:
                        continue
                    d_new = (ex[i][0] - ex[j][0]) ** 2 + (ex[i][1] - ex[j][1]) ** 2
                    d_old = (base[i][0] - base[j][0]) ** 2 + (base[i][1] - base[j][1]) ** 2
                    if d_new != d_old or X.sat_gap(ex[i], ex[j]) != X.sat_gap(base[i], base[j]):
                        internal = False
                    # relative frame angle: cos/sin of (theta_i - theta_j) preserved (sg = +1) or negated in sin (sg = -1)
                    cn = ex[i][2] * ex[j][2] + ex[i][3] * ex[j][3]
                    sn = ex[i][3] * ex[j][2] - ex[i][2] * ex[j][3]
                    co = base[i][2] * base[j][2] + base[i][3] * base[j][3]
                    so = base[i][3] * base[j][2] - base[i][2] * base[j][3]
                    if cn != co or sn != sg * so:
                        internal = False
        refl = any(d >> 2 for (_, _, _, _, d) in cs['exact'])
        nrefl += refl
        okE, okG, okI = okE and bitE, okG and geo, okI and internal
        rows.append({'case': k, 'd': [d for (*_, d) in cs['exact']], 'reflected_groups': sum(1 for (*_, d) in cs['exact'] if d >> 2),
                     'E_engine': er['E_engine'], 'E_hex_engine_grad': er['E_engine_grad_hex'], 'E_hex_engine_nograd': er['E_engine_nograd_hex'],
                     'E_hex_core_only': cr['E_hex'], 'bit_equal': bitE, 'max_pos_err': maxpos, 'max_ang_err': maxang, 'geometry_ok': geo,
                     'internal_exact_ok': internal})
    checks = {'E_bit_equality_all_20': okE, 'G_float_vs_exact_within_1e-12': okG, 'I_internal_geometry_exact': okI,
              'R_at_least_5_cases_with_reflection': nrefl >= 5,
              'engine_and_core_hashes': eng['core_sha256'] == K.PINNED['inputs/core_v1.js'] and eng['pieces_sha256'] == spec['pieces_sha256'],
              'some_positive_energy_cases': sum(1 for r in rows if r['E_engine'] != '0.0000000000000000') >= 10,
              'reference_case_zero_energy': rows[0]['E_engine'] == '0.0000000000000000'}
    res = {'control': '(1)/(c) rigid expansion, reflections, energy bit-equality with unchanged core_v1', 'tool': 'controls/stage0_c1_rigid_v1.py',
           'engine_sha256': eng['engine_sha256'], 'core_sha256': eng['core_sha256'], 'pieces_sha256': eng['pieces_sha256'],
           'bit_equality_criterion': 'identical IEEE-754 bits of engine(grad), engine(no grad) and core-only energies; no tolerance',
           'geometry_tolerance': TOL, 'cases': rows, 'checks': checks, 'PASS': all(checks.values()), 'cost': t0.done()}
    K.write_result(a.out, res)
    print({'PASS': res['PASS'], 'checks': checks})
    return 0 if res['PASS'] else 1


if __name__ == '__main__':
    sys.exit(main())
