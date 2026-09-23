"""check_items12.py -- non-author exact audit of MOM items 1-2 (Team A run 20260924-02, worker mom-audit).

Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260924-02/mom-audit/check_items12.py
Expected last line: ITEMS 1-2 AUDIT CHECK PASS
Writes teams/team-a/runs/20260924-02/mom-audit/items12_result.json (small).

Inputs are read with `git show 1184c11:<path>` and their sha256 are compared with the package MANIFEST.
Own code only (mom_lib.py); no import of the producer's scripts.  All accepted comparisons are exact
(Fractions).  Floats appear only in printed approximations.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F  # noqa: E402
import mom_lib as L  # noqa: E402

OUT = {}


def fl(x, n=6):
    return float(round(float(x), n))


def lo12(x):
    """Safe lower rational bound with denominator 10^12 (floor), as a string."""
    x = F(x)
    return str(F(x.numerator * 10 ** 12 // x.denominator, 10 ** 12))


def hi12(x):
    x = F(x)
    return str(F(-((-x.numerator * 10 ** 12) // x.denominator), 10 ** 12))


def load_pkg():
    man = json.loads(L.git_bytes(L.PKG, L.PKGDIR + '/MANIFEST.json'))
    pins = {f['path']: f['sha256'] for f in man['files']}
    files = {}
    for rel in ['w20_H2H2_pp_coupled_moment_cert.json', 'inputs/w20_H2H2_pp_coupled.json',
                'inputs/w20_H1H1_pp_coupled.json', 'inputs/e1v.json']:
        b = L.git_bytes(L.PKG, L.PKGDIR + '/' + rel)
        key = L.PKGDIR + '/' + rel
        L.need(key in pins and pins[key] == L.sha256(b), 'manifest pin ' + rel)
        files[rel] = json.loads(b)
    # Team B's exact rational E1 at V (immutable producer commit named in WORKER_RULES)
    tb = L.git_bytes('49d4f23', 'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json')
    OUT['e1v_equals_teamB_e1_rational_at_V'] = L.sha256(tb) == pins[L.PKGDIR + '/inputs/e1v.json']
    L.need(OUT['e1v_equals_teamB_e1_rational_at_V'], 'E1V identical to Team B e1_rational_at_V')
    return files


def witness_pieces(w):
    """Own reading of the relaxation witness: T squares (frame from m=tan(t/2) and sign) + 14 cores."""
    cs = [F(v) for v in w['centres_abs']]
    L.need(len(cs) == 32 and len(w['m']) == 2, 'witness shape')
    T = []
    for i in range(2):
        m, sg = F(w['m'][i]), w['signs'][i]
        c, a = (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)
        T.append((cs[2 * i], cs[2 * i + 1], c, sg * a, F(1)))
    cores = [(cs[4 + 2 * j], cs[5 + 2 * j], F(1), F(0), L.S_CORE) for j in range(14)]
    return T, cores


def core_cells(cores):
    """Cell (k,l) of each core from its centre: p = X - s/2 in [ks, ks+d] (Fix)."""
    s, d = L.S_CORE, L.V - 4 * L.S_CORE
    out = []
    for x, y, *_ in cores:
        p, q = x - s / 2, y - s / 2
        ks = [k for k in range(4) if k * s <= p <= k * s + d]
        ls = [l for l in range(4) if l * s <= q <= l * s + d]
        L.need(len(ks) == 1 and len(ls) == 1, 'core in a unique Fix cell')
        out.append('%d%d' % (ks[0], ls[0]))
    return out


def moment_matrix(pieces, D):
    """Rows: pieces; columns: Legendre basis phi_kl, k+l<=D; entries A^-1/2 int phi."""
    B = L.basis(D)
    gs = [L.from_legendre({kl: F(1)}) for kl in B]
    rows = []
    for pc in pieces:
        I = L.piece_monomial_integrals(pc, L.V, D)
        rows.append([L.normalised_moment(pc, L.V, g, D, cache=I) for g in gs])
    H = [L.V * L.V / ((2 * k + 1) * (2 * l + 1)) for k, l in B]
    return B, rows, H


def psd_test(pieces, D):
    B, M, H = moment_matrix(pieces, D)
    n = len(B)
    K = [[(H[a] if a == b else F(0)) - sum(M[i][a] * M[i][b] for i in range(len(M))) for b in range(n)]
         for a in range(n)]
    return L.ldl_psd(K)


def main():
    files = load_pkg()
    cert = files['w20_H2H2_pp_coupled_moment_cert.json']
    w = files['inputs/w20_H2H2_pp_coupled.json']
    L.legendre_selftest(8)

    # ---------------- item 1a: certificate data
    D = cert['degree']
    B = L.basis(D)
    L.need(D == 8 and [list(x) for x in B] == cert['basis'] and len(B) == 45, 'basis = total degree <= 8')
    coeff = dict(zip(B, map(F, cert['coefficients'])))
    L.need(F(cert['L']) == L.V, 'container side V')
    T, cores = witness_pieces(w)
    pieces = T + cores
    cp = [tuple(map(F, q)) for q in cert['pieces']]
    L.need(cp == pieces, 'certificate pieces = own reading of the frozen witness')
    for pc in pieces:
        L.need(pc[2] ** 2 + pc[3] ** 2 == 1, 'unit frames')
        L.need(L.contained(pc, L.V), 'piece contained in [0,V]^2')
    cells = core_cells(cores)
    OUT['core_cells'] = cells
    L.need(cells == ['00', '01', '02', '03', '10', '12', '13', '20', '21', '23', '30', '31', '32', '33'],
           'core order = cells without holes (1,1),(2,2)')

    g = L.from_legendre(coeff)
    # ---------------- container norm, three ways
    n_orth = sum(c * c * L.V * L.V / ((2 * k + 1) * (2 * l + 1)) for (k, l), c in coeff.items())
    p2 = L.pmul(g, g)
    n_mono = (L.V / 2) ** 2 * L.int_box(p2)
    box = [(F(-1), F(-1)), (F(1), F(-1)), (F(1), F(1)), (F(-1), F(1))]
    Ib = L.green_monomials(box, 16)
    n_green = (L.V / 2) ** 2 * sum(v * Ib[ab] for ab, v in p2.items())
    L.need(n_orth == n_mono == n_green, 'container norm: three computations agree')
    L.need(n_orth == F(cert['norm_squared']), 'container norm equals certificate value')
    norm = n_orth
    OUT['norm_squared'] = str(norm)

    # ---------------- normalised square moments (Green's theorem)
    mom = [L.normalised_moment(pc, L.V, g, D) for pc in pieces]
    Ssum = sum(m * m for m in mom)
    gap = Ssum - norm
    OUT['exact_sum_squares_floor_1e-12'] = lo12(Ssum)
    OUT['exact_point_gap_floor_1e-12'] = lo12(gap)
    L.need(gap > F(89, 1000), 'exact point gap > 89/1000')
    # rounding direction of the producer: floor(|m| 1e8)/1e8 <= |m|
    lows = [F(abs(m).numerator * 10 ** 8 // abs(m).denominator, 10 ** 8) for m in mom]
    L.need(all(lo <= abs(m) for lo, m in zip(lows, mom)), 'floor rounding is a lower bound')
    L.need(sum(t * t for t in lows) == F(cert['sum_squared_integrals_lower']),
           'own floor-rounded sum reproduces the certificate lower sum exactly')
    L.need(F(cert['sum_squared_integrals_lower']) <= Ssum, 'certificate lower sum <= exact sum')
    L.need(F(cert['positive_gap']) == F(cert['sum_squared_integrals_lower']) - norm, 'cert gap arithmetic')
    L.need(F(cert['positive_gap']) <= gap, 'certificate gap is a lower bound of the exact gap')
    OUT['per_piece_moments_approx'] = [fl(m, 5) for m in mom]

    # ---------------- item 1b: derivative bounds and uniform radius
    # own bound: |p_X| <= sum |a g_ab| on [-1,1]^2, p_x = (2/V) p_X
    BXo = 2 / L.V * sum(abs(a * v) for (a, b), v in g.items())
    BYo = 2 / L.V * sum(abs(b * v) for (a, b), v in g.items())
    # producer-type bound, re-derived: |d/dX P_k(X) P_l(Y)| <= D_k A_l termwise
    P = [L.legendre(k) for k in range(D + 1)]
    A_ = [sum(abs(x) for x in p) for p in P]
    D_ = [sum(j * abs(x) for j, x in enumerate(p)) for p in P]
    BXp = 2 / L.V * sum(abs(c) * D_[k] * A_[l] for (k, l), c in coeff.items())
    BYp = 2 / L.V * sum(abs(c) * A_[k] * D_[l] for (k, l), c in coeff.items())
    L.need(BXo <= BXp and BYo <= BYp, 'combined-coefficient bound is at least as sharp')

    def nbhd_lower(bx, by, rho):
        return sum(max(F(0), abs(m) - pc[4] * (1 + pc[4]) * (bx + by) * rho) ** 2 for m, pc in zip(mom, pieces))

    rho = F(1, 65536)
    low_p = nbhd_lower(BXp, BYp, rho) - norm
    low_o = nbhd_lower(BXo, BYo, rho) - norm
    L.need(low_p > F(21, 1000), 'radius 1/65536 with the producer-type bound, gap > 21/1000')
    L.need(low_o > low_p, 'own bound gives a larger remaining gap')
    best = {}
    for name, bx, by in (('producer_type', BXp, BYp), ('own_combined', BXo, BYo)):
        k = 1
        while nbhd_lower(bx, by, F(1, 2 ** k)) <= norm:
            k += 1
        best[name] = '1/2^%d' % k
    OUT['derivative_bounds'] = {'Bx_producer_type': fl(BXp, 3), 'By_producer_type': fl(BYp, 3),
                                'Bx_own': fl(BXo, 3), 'By_own': fl(BYo, 3)}
    OUT['gap_at_rho_1_65536_floor_1e-12'] = {'producer_type_bound': lo12(low_p), 'own_bound': lo12(low_o)}
    # the certificate is, in substance, a two-piece certificate: cores (1,0) and (2,1)
    i10, i21 = 2 + cells.index('10'), 2 + cells.index('21')
    two = mom[i10] ** 2 + mom[i21] ** 2
    L.need(two > norm, 'the two overlapping cores 10, 21 alone violate (1) with this polynomial')
    two_rho = sum(max(F(0), abs(mom[i]) - pieces[i][4] * (1 + pieces[i][4]) * (BXp + BYp) * rho) ** 2
                  for i in (i10, i21)) - norm
    OUT['two_piece_subcertificate'] = {'pieces': ['core 10', 'core 21'],
                                       'point_gap_floor_1e-12': lo12(two - norm),
                                       'gap_at_rho_1_65536_producer_bound': fl(two_rho, 6)}
    OUT['largest_dyadic_radius'] = best

    # ---------------- E1 control (actual admissible packing at L=V)
    e1 = [(F(q['x']), F(q['y']), F(q['cos']), F(q['sin']), F(1)) for q in files['inputs/e1v.json']['squares']]
    L.need(len(e1) == 17 and F(files['inputs/e1v.json']['L']) == L.V, 'E1V shape')
    for q in e1:
        L.need(q[2] ** 2 + q[3] ** 2 == 1 and L.contained(q, L.V), 'E1V unit frame and containment')
    minsat = min(L.sat_slack(e1[i], e1[j]) for i in range(17) for j in range(i + 1, 17))
    L.need(minsat >= 0, 'E1V pairwise interiors disjoint (exact SAT)')
    e1sum = sum(L.normalised_moment(q, L.V, g, D) ** 2 for q in e1)
    L.need(e1sum <= norm, 'E1V passes the certificate polynomial (as the theorem demands)')
    axis = sum(1 for q in e1 if q[3] == 0 or q[2] == 0)
    steep = sum(1 for q in e1 if q[2] != 0 and q[3] != 0 and min(abs(q[2]), abs(q[3])) >= max(abs(q[2]), abs(q[3])) / 10)
    L.need(axis + steep == 17 and axis == 10, 'E1V: 10 axis-parallel squares, 7 with tan(tilt) >= 1/10')
    OUT['E1V'] = {'min_pair_sat_slack_approx': fl(minsat, 8), 'sum_minus_norm_approx': fl(e1sum - norm),
                  'exact_sum_minus_norm_ceil_1e-12': hi12(e1sum - norm),
                  'axis_parallel': axis, 'tilt_tan_ge_1_10': steep,
                  'in_certificate_domain': False,
                  'reason': 'the domain needs 14 squares of tilt <= 1/64; E1V has 10 (tan(1/64) < 1/32 < 1/10)'}

    # ---------------- item 1c: S1 already kills the whole certificate neighbourhood
    rad = 2 * rho * (1 + L.EPS)   # |Delta x|,|Delta y| change by <= 2 rho
    s1 = {}
    for i in range(14):
        for j in range(i + 1, 14):
            v = L.s1_value(cores[i][:2], cores[j][:2]) - 1
            if v < 0:
                s1[cells[i] + ':' + cells[j]] = v
    L.need('12:21' in s1 and s1['12:21'] + rad < 0, 'S1 on 12:21 violated uniformly on the rho-neighbourhood')
    L.need('10:21' in s1 and s1['10:21'] + rad < 0, 'S1 on 10:21 violated uniformly')
    OUT['S1_violations_at_witness'] = {k: fl(v, 5) for k, v in sorted(s1.items(), key=lambda kv: kv[1])}
    OUT['S1_uniform_margin_needed'] = str(rad)

    # ---------------- pairwise structure of the witness (what the moment test actually detects)
    tc = min(L.sat_slack(t, c) for t in T for c in cores)
    tt = L.sat_slack(T[0], T[1])
    L.need(tc >= 0 and tt >= 0, 'witness: exact TC and TT separation hold (coupled rows)')
    ov = {}
    for i in range(14):
        for j in range(i + 1, 14):
            a = L.overlap_area(cores[i], cores[j])
            if a > 0:
                ov[cells[i] + ':' + cells[j]] = a
    G = [[F(0)] * 16 for _ in range(16)]
    for i in range(16):
        for j in range(16):
            if i != j:
                G[i][j] = L.overlap_area(pieces[i], pieces[j]) / (pieces[i][4] * pieces[j][4])
    gersh = max(sum(r) for r in G)
    ratio_excess = Ssum / norm - 1
    L.need(ratio_excess <= gersh, 'certificate excess below the Gershgorin overlap ceiling')
    OUT['witness_pairwise'] = {'min_TC_sat_slack': fl(tc, 6), 'TT_sat_slack': fl(tt, 6),
                               'core_overlap_areas': {k: fl(v, 5) for k, v in ov.items()},
                               'gershgorin_excess_ceiling': fl(gersh, 5),
                               'certificate_excess_sum_over_norm_minus_1': fl(ratio_excess, 5)}

    # degree hierarchy at the witness point: exact PSD of H - M^T M
    hier = {}
    for d in range(2, 8):
        r = psd_test(pieces, d)
        hier[d] = r[0] if r[0] != 'PD' else 'PD (no degree-%d certificate at this point)' % d
    OUT['witness_degree_hierarchy'] = hier

    # the milder H1H1 witness: also S1-dead
    T1, cores1 = witness_pieces(files['inputs/w20_H1H1_pp_coupled.json'])
    cells1 = core_cells(cores1)
    i12, i21 = cells1.index('12'), cells1.index('21')
    v = L.s1_value(cores1[i12][:2], cores1[i21][:2]) - 1
    L.need(v < 0, 'H1H1 witness violates S1 on 12:21')
    OUT['H1H1_S1_12_21'] = fl(v, 5)
    pcs1 = T1 + cores1
    ov1 = {}
    for i in range(16):
        for j in range(i + 1, 16):
            a = L.overlap_area(pcs1[i], pcs1[j])
            if a > 0:
                nm = lambda k: ('T%d' % k) if k < 2 else cells1[k - 2]  # noqa: E731
                ov1[nm(i) + ':' + nm(j)] = a
    G1 = max(sum(L.overlap_area(pcs1[i], pcs1[j]) / (pcs1[i][4] * pcs1[j][4]) for j in range(16) if j != i)
             for i in range(16))
    OUT['H1H1_overlaps'] = {k: fl(a, 6) for k, a in ov1.items()}
    OUT['H1H1_gershgorin_excess_ceiling'] = fl(G1, 6)
    print('H1H1: S1 12:21', fl(v, 5), 'overlaps', OUT['H1H1_overlaps'], 'Gershgorin ceiling', fl(G1, 5))

    # ---------------- item 2: core-only ceiling, arithmetic part
    L.need(L.S_CORE * (1 + L.EPS) < 1, 's(1+eps) < 1')
    OUT['s_times_1_plus_eps'] = str(L.S_CORE * (1 + L.EPS))

    with open(os.path.join(L.HERE, 'items12_result.json'), 'w') as fh:
        json.dump(OUT, fh, indent=1, sort_keys=True)
        fh.write('\n')
    print('norm', fl(norm), 'sum', fl(Ssum), 'point gap', fl(gap), '(> 89/1000)')
    print('rho=1/65536 remaining gap: producer-type bound', fl(low_p), 'own bound', fl(low_o),
          'largest dyadic radius', best)
    print('E1V: admissible, sum-norm', fl(e1sum - norm), '(passes), not in the certificate domain')
    print('S1 violated pairs at witness:', len(s1), 'worst', min(s1.values()) and fl(min(s1.values()), 5),
          '12:21', fl(s1['12:21'], 5), 'uniform margin', fl(rad, 8))
    print('core overlaps', {k: fl(v, 4) for k, v in ov.items()}, 'Gershgorin', fl(gersh, 4), 'cert excess', fl(ratio_excess, 4))
    print('degree hierarchy at witness', hier)
    print('ITEMS 1-2 AUDIT CHECK PASS')


if __name__ == '__main__':
    main()
