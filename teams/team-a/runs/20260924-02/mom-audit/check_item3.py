"""check_item3.py -- item-2 demonstration and item-3 go/no-go test (Team A run 20260924-02, worker mom-audit).

Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260924-02/mom-audit/check_item3.py
Expected last line: ITEM 3 TARGET CHECK PASS
Writes teams/team-a/runs/20260924-02/mom-audit/item3_result.json (small).

Exact parts (Fractions):
  (i)  identities (6) of NEW_ROUTES.tex and orientation-blindness of degree <= 3, by Green's theorem;
  (ii) at the five exact R14X+ survivor points of the si-20 cross pair (0101,0202)
       [four frozen at 00eafc0 in c14-rev5-lemmas/obstruction/, one uncommitted orbit20-2 file,
       sha256-pinned below]: S1 on all 91 core pairs, exact T-core / T-T separation, containment
       -> the 16 core-model pieces are disjoint and the degree-8 certificate polynomial passes;
       exact PSD of H - M^T M at degree 8 (no degree-8 core-only certificate at the point);
  (iii) the 14 FULL near-axis squares taken axis-parallel (tilt 0 <= 1/64) at the core centres,
       together with the two exact T squares, are pairwise interior-disjoint and contained.
Discovery part (floats, HEURISTIC, labelled): largest empty disk among the 16 full squares on a grid.
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F  # noqa: E402
import mom_lib as L  # noqa: E402

OUT = {}
OBS = 'teams/team-a/runs/20260924-01/c14-rev5-lemmas/obstruction/'
FROZEN = ['exact_pp_rplus.json', 'exact_pp_rplus_m64.json', 'exact_pm_rplus_m64.json', 'exact_pp_8_8.json']
O202 = 'teams/team-a/runs/20260923-04/c14-orbit20-2/out/exact_0101-0202_pp_m1-128.json'
O202_SHA = '5f3b4d248a5ee902240af044c6ccf4ec78f001391b052e1d6e29fd8d5408ea81'


def fl(x, n=6):
    return float(round(float(x), n))


def check_identities():
    frames = [(F(1), F(0)), (F(3, 5), F(4, 5)), (F(5, 13), F(12, 13)), (F(20, 29), F(-21, 29)), (F(-8, 17), F(15, 17))]
    for c, t in frames:
        I = L.green_monomials(L.square_vertices(F(0), F(0), c, t, F(1)), 4)
        cos4 = 1 - 8 * c * c * t * t
        sin4 = 4 * c * t * (c * c - t * t)
        L.need(I[(0, 0)] == 1 and I[(1, 0)] == 0 and I[(0, 1)] == 0, 'area/centroid')
        L.need(I[(2, 0)] == F(1, 12) and I[(0, 2)] == F(1, 12) and I[(1, 1)] == 0, 'degree 2')
        L.need(all(I[(a, 3 - a)] == 0 for a in range(4)), 'degree 3 vanishes (central symmetry)')
        L.need(I[(4, 0)] == (7 - cos4) / 480 and I[(0, 4)] == (7 - cos4) / 480, 'x^4, y^4')
        L.need(I[(3, 1)] == -sin4 / 480 and I[(1, 3)] == sin4 / 480, 'x^3 y, x y^3')
        L.need(I[(2, 2)] == (7 + 3 * cos4) / 1440, 'x^2 y^2')
    # orientation-blindness of degree <= 3 for an off-centre square (rational frames)
    ref = L.green_monomials(L.square_vertices(F(7, 3), F(5, 4), F(1), F(0), F(1)), 3)
    for c, t in frames[1:]:
        I = L.green_monomials(L.square_vertices(F(7, 3), F(5, 4), c, t, F(1)), 3)
        L.need(I == ref, 'degree <= 3 moments orientation-blind')
    OUT['identities_6'] = 'exact PASS on 5 rational frames; y^4 and x y^3 companions also checked'


def load_points():
    pts = []
    for f in FROZEN:
        b = L.git_bytes('00eafc0', OBS + f)
        pts.append(('00eafc0:' + OBS + f, L.sha256(b), json.loads(b)))
    path = os.path.join(L.ROOT, O202)
    if os.path.exists(path):
        b = open(path, 'rb').read()
        L.need(L.sha256(b) == O202_SHA, 'orbit20-2 point pinned sha256')
        pts.append(('worktree(uncommitted):' + O202, L.sha256(b), json.loads(b)))
    return pts


def pieces_of(pt):
    T = []
    for i in range(2):
        m, sg = F(pt['m'][i]), pt['signs'][i]
        c, a = (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)
        T.append((F(pt['T'][i][0]), F(pt['T'][i][1]), c, sg * a, F(1)))
    cells = sorted(pt['cores'])
    L.need(len(cells) == 14 and '11' not in cells and '22' not in cells, 'orbit-20 cells')
    cores = [(F(pt['cores'][k][0]), F(pt['cores'][k][1]), F(1), F(0), L.S_CORE) for k in cells]
    full = [(x, y, F(1), F(0), F(1)) for x, y, *_ in cores]
    return cells, T, cores, full


def psd_deg(pieces, D):
    B = L.basis(D)
    gs = [L.from_legendre({kl: F(1)}) for kl in B]
    M = []
    for pc in pieces:
        I = L.piece_monomial_integrals(pc, L.V, D)
        M.append([L.normalised_moment(pc, L.V, g, D, cache=I) for g in gs])
    H = [L.V * L.V / ((2 * k + 1) * (2 * l + 1)) for k, l in B]
    n = len(B)
    K = [[(H[a] if a == b else F(0)) - sum(r[a] * r[b] for r in M) for b in range(n)] for a in range(n)]
    return L.ldl_psd(K)


def dist_to_square(px, py, sq):
    x, y, c, t, b = sq
    dx, dy = px - x, py - y
    u, v = dx * c + dy * t, -dx * t + dy * c
    h = b / 2
    ex, ey = max(abs(u) - h, 0.0), max(abs(v) - h, 0.0)
    return math.hypot(ex, ey)


def max_empty_disk(sqs):
    """Float discovery (HEURISTIC): max over grid centres in [1/2,V-1/2]^2 of the distance to the
    nearest of the given squares.  A 17th unit square needs a value >= 1/2."""
    fs = [tuple(float(v) for v in q) for q in sqs]
    Vf = float(L.V)
    best = (-1.0, None)
    n = 300
    for i in range(n + 1):
        px = 0.5 + (Vf - 1) * i / n
        for j in range(n + 1):
            py = 0.5 + (Vf - 1) * j / n
            d = min(dist_to_square(px, py, q) for q in fs)
            if d > best[0]:
                best = (d, (px, py))
    # local refinement around the best grid point
    d0, (bx, by) = best
    step = (Vf - 1) / n
    for _ in range(4):
        step /= 5
        for i in range(-10, 11):
            for j in range(-10, 11):
                px = min(max(bx + i * step, 0.5), Vf - 0.5)
                py = min(max(by + j * step, 0.5), Vf - 0.5)
                d = min(dist_to_square(px, py, q) for q in fs)
                if d > d0:
                    d0, bx, by = d, px, py
    return d0, (bx, by)


def main():
    check_identities()
    cert = json.loads(L.git_bytes(L.PKG, L.PKGDIR + '/w20_H2H2_pp_coupled_moment_cert.json'))
    B8 = L.basis(8)
    g = L.from_legendre(dict(zip(B8, map(F, cert['coefficients']))))
    norm = F(cert['norm_squared'])
    res = []
    for src, h, pt in load_points():
        cells, T, cores, full = pieces_of(pt)
        r = {'source': src, 'sha256': h, 'cells': pt['cells'], 'signs': pt['signs'], 'm': pt['m']}
        # item 2: core-only model
        s1min = min(L.s1_value(cores[i][:2], cores[j][:2]) for i in range(14) for j in range(i + 1, 14)) - 1
        L.need(s1min >= 0, 'S1 on all 91 core pairs')
        L.need(all(L.overlap_area(cores[i], cores[j]) == 0 for i in range(14) for j in range(i + 1, 14)),
               'cores pairwise disjoint (as s(1+eps)<1 predicts)')
        tc = min(L.sat_slack(t, c) for t in T for c in cores)
        tt = L.sat_slack(T[0], T[1])
        L.need(tc >= 0 and tt >= 0, 'exact TC and TT separation')
        core_model = T + cores
        L.need(all(L.contained(q, L.V) for q in core_model), 'containment (core model)')
        csum = sum(L.normalised_moment(q, L.V, g, 8) ** 2 for q in core_model)
        L.need(csum <= norm, 'certificate polynomial passes at the survivor (core model)')
        r['core_model'] = {'min_S1_minus_1': fl(s1min, 5), 'min_TC_sat': fl(tc, 5), 'TT_sat': fl(tt, 5),
                           'cert_poly_sum_minus_norm': fl(csum - norm, 5)}
        # item 3: full-square model with all near-axis tilts 0
        full_model = T + full
        L.need(all(L.contained(q, L.V) for q in full_model), 'containment (full model)')
        sat = min(L.sat_slack(full_model[i], full_model[j]) for i in range(16) for j in range(i + 1, 16))
        r['full_model_min_pair_sat'] = fl(sat, 6)
        r['full_model_pairwise_disjoint'] = sat >= 0
        if sat >= 0:
            fsum = sum(L.normalised_moment(q, L.V, g, 8) ** 2 for q in full_model)
            L.need(fsum <= norm, 'certificate polynomial passes (full model)')
            r['full_cert_poly_sum_minus_norm'] = fl(fsum - norm, 5)
        # robustness in the 14 unknown near-axis tilts: rotating an A square by |tau|<=1/64 about its
        # centre changes its support half-width in any fixed direction by <= (sqrt2/2)|tau| < 1415/128000,
        # and its axis half-extent by <= 1/128.  Pair i<j: nA(i,j) = number of A squares in the pair.
        lip = F(1415, 128000)
        robust = min(L.sat_slack(full_model[i], full_model[j]) - lip * ((i >= 2) + (j >= 2))
                     for i in range(16) for j in range(i + 1, 16))
        cont = min(min(q[0], q[1], L.V - q[0], L.V - q[1]) - F(1, 2) for q in full)
        r['all_A_tilts_robust_margin'] = fl(robust, 6)
        r['A_containment_margin'] = fl(cont, 6)
        r['disjoint_for_every_A_tilt_vector'] = bool(robust > 0 and cont >= F(1, 128))
        d, where = max_empty_disk(full_model)
        r['HEURISTIC_max_empty_disk_radius'] = round(d, 4)
        r['HEURISTIC_at'] = [round(where[0], 3), round(where[1], 3)]
        res.append(r)
        print(src.split('/')[-1], 'S1min-1', fl(s1min, 4), 'TC', fl(tc, 4), 'TT', fl(tt, 4),
              '| full-model min SAT', fl(sat, 5), '| all-A-tilt robust', r['disjoint_for_every_A_tilt_vector'],
              fl(robust, 4), 'cont', fl(cont, 4), '| empty disk (float)', round(d, 4), flush=True)
    # exact degree-8 PSD for the core model at the first frozen survivor (theorem consistency)
    cells, T, cores, full = pieces_of(load_points()[0][2])
    r8 = psd_deg(T + cores, 8)
    L.need(r8[0] == 'PD', 'no degree-8 core-only certificate at survivor 1 (exact PSD)')
    OUT['survivor1_degree8_core_model_PSD'] = 'PD, min pivot ~ %.3e' % float(r8[1])
    OUT['survivors'] = res
    L.need(len(res) >= 4 and all(r['full_model_pairwise_disjoint'] for r in res), 'all survivors realizable as 16 disjoint squares')
    with open(os.path.join(L.HERE, 'item3_result.json'), 'w') as fh:
        json.dump(OUT, fh, indent=1, sort_keys=True)
        fh.write('\n')
    print('degree-8 core model at survivor 1:', OUT['survivor1_degree8_core_model_PSD'])
    print('ITEM 3 TARGET CHECK PASS')


if __name__ == '__main__':
    main()
