"""e1_contacts_exact.py -- reconciled exact contact inventory of E1 (worker e1-contacts, queue B-20260922-002 r3).

Replay (repository root; Python 3.12 standard library; NEVER with -O):
    python teams/team-b/runs/20260923-02/e1-contacts/e1_contacts_exact.py
        -> recomputes everything and compares with E1_CONTACTS.json; last line 'E1 CONTACTS: PASS'
    python teams/team-b/runs/20260923-02/e1-contacts/e1_contacts_exact.py --write
        -> (re)writes E1_CONTACTS.json (stress-certificate parameters are then proposed by a
           floating-point LP; they are only PROPOSALS, every conclusion is checked exactly)

Canonical indexing: squares 0..16 = order of archive/legacy_workspace/candidate_data.json 'squares'
(0-based).  cons-e1local and rti use the same indexing (identity map; checked below).
Definitions and certificate logic: see kexact.py, geom.py, inventory.py, stress.py, stress_cert.py.
"""
from fractions import Fraction as Fr
import hashlib
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kexact  # noqa: E402
from kexact import dec  # noqa: E402
import geom  # noqa: E402
from geom import sgn  # noqa: E402
import inventory  # noqa: E402
import datasets  # noqa: E402
import stress  # noqa: E402
import stress_cert  # noqa: E402

ROOT = kexact.ROOT
OUT = os.path.join(HERE, 'E1_CONTACTS.json')
CONS = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260923-01', 'cons-e1local', 'analysis', 'e1_contacts.json')
ARCH_CERT = os.path.join(ROOT, 'archive', 'legacy_workspace', 'exact_certificate.txt')
FAIL = []


def ok(cond, msg):
    if not cond:
        FAIL.append(msg)
        print('  FAILED:', msg)
    return cond


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def rel(path):
    return os.path.relpath(path, ROOT).replace('\\', '/')


def ival(lo, hi, digits=22):
    """outward-rounded decimal enclosure [lo, hi]."""
    return [dec(lo, digits, 'down'), dec(hi, digits, 'up')]


def fstr(q):
    q = Fr(q)
    return f'{q.numerator}/{q.denominator}' if q.denominator != 1 else str(q.numerator)


def kind_of(rec, nopt):
    na = len(rec['active'])
    if rec['contact_set'] == 'segment':
        return 'flush (edge-edge segment)'
    if na >= 4:
        return 'corner-corner (point)'
    return 'vertex-on-edge (point)'


# ----------------------------------------------------------------------------- inventories of other data
def summary_rational(name, L, sq, e1_c1):
    inv = inventory.inventory(L, sq)
    c1 = [p['pair'] for p in inv['pairs'] if p['gamma_sign'] == 0]
    pos = [p for p in inv['pairs'] if p['gamma_sign'] > 0]
    mn = min(pos, key=lambda p: p['gamma_enc'][0])
    walls = [(w['square'], w['vertex'], w['wall']) for w in inv['walls']]
    e1pairs = {}
    for p in inv['pairs']:
        if p['pair'] in e1_c1:
            e1pairs['%d-%d' % p['pair']] = ('0 (exact)' if p['gamma_sign'] == 0 else
                                            ival(*p['gamma_enc'], digits=14))
    out = {'admissible': inv['admissible'], 'L': fstr(L) if isinstance(L, Fr) else 'U (K)',
           'closed_contact_pairs': [list(x) for x in c1],
           'wall_contacts': [list(w) for w in walls],
           'min_nonzero_pair_gap': {'pair': list(mn['pair']), 'enclosure': ival(*mn['gamma_enc'], digits=16)},
           'min_nonzero_wall_margin': (None if inv['wall_min_pos'] is None else
                                       {'where': list(inv['wall_min_pos'][0]),
                                        'enclosure': ival(*inv['wall_min_pos'][1], digits=16)}),
           'gaps_of_the_22_E1_contact_pairs': e1pairs,
           'first_zero_margin_pairs': [list(p['pair']) for p in inv['pairs'] if p['first_zm']]}
    print(f' {name}: admissible {inv["admissible"]}; closed contacts {len(c1)} {c1}; wall contacts {len(walls)}; '
          f'min nonzero gap {float(mn["gamma_enc"][0]):.6e} at {mn["pair"]}')
    return out, inv


def main(write):
    t0 = time.time()
    rep = {'schema': 'e1-contacts v1', 'worker': 'e1-contacts (Team B run 20260923-02)',
           'task': 'B-20260922-002 revision 3: reconciled exact contact list and definitions'}
    # ------------------------------------------------------------------ inputs
    rep['inputs_sha256'] = {rel(p): sha(p) for p in (datasets.P60, os.path.join(kexact.ARCH, 'root_exact2.py'),
                                                     ARCH_CERT, datasets.PE1R, datasets.PE1V, CONS)}
    kexact.check_root()
    print('[root] P_t has exactly one root t0 in [3/8, 1/2] (P_t\' > 0 there, exact)')
    L60, sq60, t60 = datasets.load_60()
    L, sq = datasets.load_e1()
    kexact.BR.refine(400)
    a, b = kexact.BR.interval()
    ok(abs(t60 - a) < Fr(1, 10 ** 58), 't0 of candidate_data.json within 1e-58 of the bracketed root')
    dev = Fr(0)
    for q60, qk in zip(sq60, sq):
        for x60, xk in zip(q60, qk):
            lo, hi = xk.enclose()
            dev = max(dev, abs(x60 - lo), abs(hi - x60))
    lo, hi = L.enclose()
    dev = max(dev, abs(L60 - lo), abs(hi - L60))
    ok(dev < Fr(1, 10 ** 58), 'E1(K) = 60-digit data to < 1e-58 in every coordinate (same indexing)')
    print(f'[data] max |E1(K) - candidate_data.json| over x, y, cos, sin, L <= {float(dev):.3e} '
          '(identity map of indices)')
    Llo, Lhi = L.enclose()
    ok(Fr(46755, 10000) < Llo and Lhi < Fr(46756, 10000), 'L = U in (4.6755, 4.6756)')
    rep['indexing'] = {
        'canonical': '0-based order of archive/legacy_workspace/candidate_data.json "squares" (record i == position)',
        'cons-e1local': 'identity (e1_contacts.py loads candidate_data.json squares in list order)',
        'rti': 'identity (kfield.py SQ list = archive root_exact2.py SQ order; compared with candidate_data.json in this order)',
        'archive root_exact2.py / exact_certificate.txt / SOLUTION.tex': 'identity (0-based)',
        'E1R, E1V': 'identity (E1V records carry i == position; E1R list order, checked by centre proximity < 0.01)',
        'max_coordinate_deviation_E1K_vs_60digit_upper_bound': sci(dev),
        'vertex_order': 'k = 0..3 <-> (e, d) = (-1,-1), (1,-1), (1,1), (-1,1): centre + (e u + d v)/2, u = (c, s), v = (-s, c)',
        'face_order': 'F0 normal +u, F1 +v, F2 -u, F3 -v (same as cons-e1local e1_contacts.py and rti/archive u+, v+, u-, v-)',
    }
    # ------------------------------------------------------------------ E1 exact inventory
    inv = inventory.inventory(L, sq)
    ok(inv['admissible'], 'E1 exactly admissible at L = U')
    C1 = [p for p in inv['pairs'] if p['gamma_sign'] == 0]
    C1set = {p['pair'] for p in C1}
    pos = sorted([p for p in inv['pairs'] if p['gamma_sign'] > 0], key=lambda p: p['gamma_enc'][0])
    gmin = pos[0]['gamma_enc'][0]
    C2 = [p for p in pos if p['gamma_enc'][0] < Fr(1, 1000)]
    ok(len(C1) == 22, '22 closed-contact pairs')
    ok(len(inv['walls']) == 29, '29 wall incidences')
    ok(not C2 and gmin > Fr(23, 1000), 'no near-contact: every nonzero gap >= 0.023 > 1e-3')
    maxw = max(p['gamma_enc'][1] - p['gamma_enc'][0] for p in pos)
    print(f'[E1] exact: 22 closed contacts, 29 wall incidences, C2 empty; smallest nonzero gap '
          f'{dec(gmin, 18)} at {pos[0]["pair"]}; max enclosure width of nonzero gaps {float(maxw):.2e}')
    walls_by = {}
    for w in inv['walls']:
        walls_by.setdefault(str(w['square']), []).append(f"v{w['vertex']}:{w['wall']}")
    # first-order options
    walls_rows, options = stress.build(sq, inv)
    optmap = {pair: opts for pair, opts in options}
    # cons-e1local and rti/archive inventories
    cons = json.load(open(CONS, encoding='utf-8'))
    cons_pairs = {tuple(p['pair']) for p in cons['tight_pairs']}
    cons_walls = {(w['square'], w['vertex'], w['wall']) for w in cons['tight_wall_vertices']}
    wall_name = {'x=0': 'x>=0', 'y=0': 'y>=0', 'x=L': 'x<=L', 'y=L': 'y<=L'}
    my_walls = {(w['square'], w['vertex'], wall_name[w['wall']]) for w in inv['walls']}
    ok(cons_pairs == C1set, 'cons-e1local 22 tight pairs == exact C1 list')
    ok(cons_walls == my_walls, 'cons-e1local 29 tight wall vertices == exact wall list')
    ZM = [p['pair'] for p in inv['pairs'] if p['first_zm']]
    ZA = [p['pair'] for p in inv['pairs'] if p['any_zm']]
    arch = open(ARCH_CERT, encoding='utf-8').read()
    arch_zm = set()
    for m in re.finditer(r'pair\(\s*(\d+),\s*(\d+)\) separated by edge-line \((\S+)\) of sq(\d+); vertex signs \[([^\]]*)\]', arch):
        if '0' in [x.strip() for x in m.group(5).split(',')]:
            arch_zm.add((int(m.group(1)), int(m.group(2))))
    ok(len(ZM) == 24 and set(ZM) == arch_zm, 'first-found zero-margin convention reproduces the archive/rti 24')
    extra24 = sorted(set(ZM) - C1set)
    extraZA = sorted(set(ZA) - C1set)
    ok(extra24 == [(1, 9), (12, 14)], 'the two extra pairs are (1,9) and (12,14)')
    print(f'[22 vs 24] first-found zero-margin pairs: {len(ZM)} = 22 + {extra24}; any-line zero-margin: {len(ZA)}'
          f' = 22 + {extraZA}')
    pairs_out = []
    for p in C1:
        opts = optmap[p['pair']]
        lines = inventory.distinct_lines(sq, p)
        pairs_out.append({
            'pair': list(p['pair']), 'class': 'C1', 'gap': '0 (exact: zero representative in K)',
            'type': kind_of(p, len(opts)), 'closed_intersection': p['contact_set'],
            'active_faces': [{'owner': a['owner'], 'face': geom.FACES[a['face']], 'other': a['other'],
                              'tight_vertices_of_other': a['tight_vertices'],
                              'smallest_nonzero_margin_on_this_line': (None if a['next_margin_enc'] is None
                                                                       else dec(a['next_margin_enc'][0], 12))}
                             for a in p['active']],
            'distinct_separating_lines': len(lines),
            'first_order_distinct_options': [[f'F{F}(sq{o})' for o, F in op['faces']] for op in opts],
            'in_cons_e1local_22': p['pair'] in cons_pairs,
            'in_rti_kfield_24_and_archive_exact_certificate_24': p['pair'] in set(ZM)})
    zm_out = []
    for p in inv['pairs']:
        if p['gamma_sign'] > 0 and p['any_zm']:
            zm_out.append({'pair': list(p['pair']), 'class': 'NOT a contact (vertex on an edge-line extension)',
                           'gap_enclosure': ival(*p['gamma_enc'], digits=16),
                           'zero_margin_separating_lines': [{'owner': o, 'face': geom.FACES[F], 'zero_vertices_of_other': z}
                                                            for o, F, z in p['zm_lines']],
                           'in_rti_kfield_24_and_archive_exact_certificate_24': p['pair'] in set(ZM),
                           'in_cons_e1local_22': p['pair'] in cons_pairs})
    rep['E1'] = {
        'data': 'algebraic E1 at L = U in K = Q[t]/(P_t) (formulas executed from archive root_exact2.py)',
        'L_enclosure': ival(Llo, Lhi, 30),
        'C1_closed_contact_pairs': pairs_out,
        'C1_count': len(C1),
        'C2_near_contacts_gap_in_(0,1e-3)': [],
        'smallest_nonzero_pair_gaps': [{'pair': list(p['pair']), 'enclosure': ival(*p['gamma_enc'], digits=20)}
                                       for p in pos[:8]],
        'max_enclosure_width_nonzero_gaps': sci(maxw),
        'C3_wall_contacts': [{'square': w['square'], 'vertex': w['vertex'], 'wall': w['wall']} for w in inv['walls']],
        'C3_wall_contacts_by_square': walls_by,
        'C3_count': len(inv['walls']),
        'min_nonzero_wall_margin': {'where': list(inv['wall_min_pos'][0]),
                                    'enclosure': ival(*inv['wall_min_pos'][1], digits=16)},
        'zero_margin_but_not_contact': zm_out,
    }
    # ------------------------------------------------------------------ 60-digit data (exact on the decimals)
    V60 = [geom.verts(q) for q in sq60]
    VK = inv['V']
    gam60 = {}
    devm = Fr(0)
    for i in range(17):
        for j in range(i + 1, 17):
            best = None
            for o, q in ((i, j), (j, i)):
                for F in range(4):
                    m60 = geom.margins(sq60, V60, o, F, q)
                    mk = geom.margins(sq, VK, o, F, q)
                    for x60, xk in zip(m60, mk):
                        lo, hi = xk.enclose()
                        devm = max(devm, abs(x60 - lo), abs(hi - x60))
                    v = min(m60)
                    best = v if best is None or v > best else best
            gam60[(i, j)] = best
    mx_c1 = max(abs(gam60[p]) for p in C1set)
    mn_other = min(v for k, v in gam60.items() if k not in C1set)
    ok(mx_c1 < Fr(1, 10 ** 58) and mn_other > Fr(23, 1000) and devm < Fr(1, 10 ** 57),
       '60-digit gaps separate C1 from the rest')
    print(f'[E1_60] exact gaps of the decimal data: max |gap| over the 22 C1 pairs {float(mx_c1):.2e}; '
          f'min gap of the other 114 pairs {float(mn_other):.6f}; |margin(data) - margin(E1)| <= {float(devm):.2e}')
    rep['E1_60digit'] = {'note': 'decimal data are NOT exactly admissible (c^2+s^2 != 1); gaps exact for the decimals',
                         'max_abs_gap_over_C1': sci(mx_c1), 'min_gap_other_114': dec(mn_other, 16),
                         'max_abs_margin_difference_to_E1K_upper_bound': sci(devm),
                         'transfer': 'gap(E1) in gap(data) +- that bound (max-min is 1-Lipschitz in sup norm)'}
    # ------------------------------------------------------------------ rational versions at V, flexes
    print('[other exact versions]')
    others = {}
    L1, s1 = datasets.load_e1r()
    others['E1R'], _ = summary_rational('E1R (lp-branch, L = V)', L1, s1, C1set)
    for (a1, b1), (a2, b2) in zip([(q[0], q[1]) for q in s1], [(q[0], q[1]) for q in sq60]):
        ok(abs(a1 - a2 * datasets.V_SIDE / L60) < Fr(1, 100) and abs(b1 - b2 * datasets.V_SIDE / L60) < Fr(1, 100),
           'E1R index order')
    L2, s2, _ = datasets.load_e1v()
    others['E1V'], _ = summary_rational('E1V (struct-extremal, L = V)', L2, s2, C1set)
    var = datasets.e1v_variants()
    for nm in ('E1V-5', 'E1V-78'):
        others[nm], _ = summary_rational(nm + ' (variant stored in e1v_certificate.json)', *var[nm], C1set)
    ti = datasets.ti_flexes()
    for nm in ('TI-S1', 'TI-S2'):
        others[nm], _ = summary_rational(nm + ' (flex of E1V as in void-couple C3)', *ti[nm], C1set)
    others['TI_slide_ranges'] = {'square13_along_u_in_E1V': [dec(ti['_range13'][0], 9), dec(ti['_range13'][1], 9)],
                                 'square4_along_u_in_E1V': [dec(ti['_range4'][0], 9), dec(ti['_range4'][1], 9)],
                                 'square4_along_u_after_S1': [dec(ti['_range4_after'][0], 9), dec(ti['_range4_after'][1], 9)]}
    fx = datasets.e1_flexes()
    for nm in ('E1p', 'E1pp'):
        o, _ = summary_rational(nm + ' (flex of E1 at U, in K)', *fx[nm], C1set)
        o['L'] = 'U'
        others[nm] = o
    others['E1p_E1pp_amounts'] = {'sigma13': dec(fx['_sigma'].approx(), 15), 'g4': dec(fx['_g4'].approx(), 15)}
    ok(others['E1R']['closed_contact_pairs'] == [] and others['E1R']['wall_contacts'] == [], 'E1R fully inflated')
    ok(others['E1V']['closed_contact_pairs'] == [] and others['E1V']['wall_contacts'] == [], 'E1V fully inflated')
    rep['other_exact_versions'] = others
    # ------------------------------------------------------------------ stress (canonical selection sigma0)
    rep['stress'] = stress_section(sq, inv, walls_rows, options, write)
    st0 = rep['stress']['row_status_sigma0']
    allsum = None
    SUMF = os.path.join(HERE, 'STRESS_ALL_SUMMARY.json')
    if os.path.exists(SUMF):
        allsum = json.load(open(SUMF, encoding='utf-8'))
        ok(allsum['selections'] == 512 and allsum['all_certified'], 'all-512 summary present')
    pat = re.compile(r'F(\d)\(sq(\d+)\)<-sq(\d+) v(\d)')
    for ent in rep['E1']['C1_closed_contact_pairs']:
        i, j = ent['pair']
        mine = {}
        for nm, s in st0.items():
            m = pat.fullmatch(nm)
            if m and {int(m.group(2)), int(m.group(3))} == {i, j}:
                mine[nm] = s
        ent['multiplier_sigma0'] = {'rows': mine,
                                    'status': ('stressed (positive in some stress)' if 'P' in mine.values()
                                               else 'zero in every stress')}
        if allsum is not None:
            ps = allsum['pair_status']['%d-%d' % (i, j)]
            ent['multiplier_all_512_selections'] = {
                'stressed_in': ps['stressed_in'], 'zero_in_every_stress_in': ps['zero_in'],
                'rows': {nm: allsum['row_status'][nm] for nm in sorted(allsum['row_status'])
                         if pat.fullmatch(nm) and {int(pat.fullmatch(nm).group(2)), int(pat.fullmatch(nm).group(3))} == {i, j}}}
    for w in rep['E1']['C3_wall_contacts']:
        nm = f"wall {w['wall']} sq{w['square']} v{w['vertex']}"
        w['multiplier_sigma0'] = 'stressed' if st0[nm] == 'P' else 'zero in every stress'
        if allsum is not None:
            e = allsum['row_status'][nm]
            w['multiplier_all_512_selections'] = {'stressed_in': e['P'], 'zero_in': e['Z']}
    if allsum is not None:
        rep['stress']['all_512_selections'] = {
            'certified_by': 'stress_all.py --verify (exact motion + Krawczyk stress per selection; stored in stress_all.jsonl)',
            'n_P_range': allsum['n_P_range'], 'rank_G_P_range': allsum['rank_G_P_range'],
            'stress_unique_in_some_selection': allsum['stress_unique_in_some_selection'],
            'min_certified_lower_bound_of_basis_multipliers': allsum['min_certified_lower_bound'],
            'distinct_Z_sets': allsum['distinct_Z_sets']}
    # ------------------------------------------------------------------ reconciliation summary
    rep['reconciliation'] = {
        'cons-e1local_22': 'closed-contact pairs (gap = 0), decided on the 60-digit decimals with threshold 1e-40; '
                           'equal to the exact C1 list of the algebraic E1 (this file)',
        'rti_24': 'kfield.check_e1_exact() (copy of archive root_exact2.py logic): for each pair the FIRST weakly '
                  'separating edge line in the order (owner i: u+, v+, u-, v-; then owner j) is taken and the pair is '
                  'counted when one of the other square\'s vertices has exact margin 0 on it.  That counts 22 C1 pairs '
                  'plus (1,9) and (12,14), which are NOT in contact: a vertex lies on the extension of an edge line '
                  '(x = 1, resp. x = L - 1) while the pair is separated by 2.6755 along y.',
        'same_data_and_indexing': 'both use the same E1 (60-digit data = algebraic E1 to 1e-58) and the same 0-based indexing; '
                                  'no flex, no wall incidence counted as a pair, no threshold effect',
        'any_line_zero_margin': f'{len(ZA)} pairs = 22 + 8 non-contacts {extraZA} (SOLUTION.tex remark rem:branchtrap)',
    }
    rep['definitions'] = {
        'C1': 'closed contact: gamma_ij = max over the 8 edge lines of the two squares of min over the 4 vertices of the '
              'other square of the margin n.(P - a_owner) - 1/2 equals 0 (interiors disjoint and closed squares meet); '
              'decided exactly: some edge line has all margins >= 0 and one margin with zero representative, and every '
              'edge line has a margin <= 0',
        'C2': 'near contact: 0 < gamma < 1e-3 (rigorous enclosure); none at E1',
        'C3': 'wall contact: a vertex coordinate equals 0 or L exactly (vertex, wall) incidence; 29 incidences',
        'C4': 'active separating faces of a C1 pair: edge lines (owner, face) with all margins >= 0 and a zero margin; '
              'first-order options: the vertex-row sets of the active faces, merged when exactly equal',
        'C5': 'stressed row: positive multiplier in SOME equilibrium stress lambda >= 0, sum lambda_k grad g_k = e_L, of '
              'a selection (one active face per C1 pair); zero row: lambda_k = 0 in EVERY such stress (certified by an '
              'exact L-preserving first-order motion opening it)',
        'ZM (rti/archive "24")': 'first weakly separating edge line (fixed enumeration order) has an exact zero margin',
        'ZA': 'some weakly separating edge line has an exact zero margin',
    }
    rep['elapsed_note'] = 'runtime not recorded (deterministic content only)'
    return rep


def sci(q):
    q = Fr(q)
    if q == 0:
        return '0'
    return f'{float(q):.4e}'


def stress_section(sq, inv, walls_rows, options, write):
    sel0 = tuple(0 for _ in options)
    rows = stress.selection_rows(walls_rows, options, sel0)
    names = [r[0] for r in rows]
    stored = None
    if not write and os.path.exists(OUT):
        stored = json.load(open(OUT, encoding='utf-8'))['stress']['certificate_sigma0']
    Gf = stress.to_float(rows)
    if stored is None:
        Z, dnum, _ = stress.lp_zero_set(Gf)
        P = [j for j in range(len(rows)) if j not in Z]
        st, lam, tau = stress.lp_max_min_stress(Gf, P)
        assert st == 'optimal' and tau > 1e-4, (st, tau)
        lam_guess = {j: lam[k] for k, j in enumerate(P)}
        dmot, signs = stress_cert.exact_motion(sq, rows, P, set(Z), dnum)
        lam_fixed = None
    else:
        Z = [names.index(n) for n in stored['Z_rows']]
        P = [j for j in range(len(rows)) if j not in Z]
        lam_fixed = {names.index(n): Fr(v) for n, v in stored['lambda_fixed_nonbasic'].items()}
        lam_guess = None
        dmot = {int(c): Fr(v) for c, v in stored['motion_d'].items()}
    signs = stress_cert.check_motion(rows, set(Z), dmot)
    for c, v in dmot.items():
        assert isinstance(v, Fr) or isinstance(v, int), 'motion must be rational to be stored'
    cert = stress_cert.certify_stress(sq, rows, P, lam_guess, Gf, lam_fixed)
    if stored is not None:
        ok([names[j] for j in cert['basis']] == stored['basis_rows'], 'stored basis reproduced')
    ok(cert['ok'], 'rigorous stress positive on P (sigma0)')
    ok(all(signs[j] > 0 for j in Z), 'exact motion opens every Z row')
    print(f'[stress sigma0] rows {len(rows)}: P = {len(P)} rows positive in an exact stress (lower bound on basis '
          f'multipliers {float(cert["min_lower_basis"]):.4e}, err {float(cert["err"]):.2e}, beta {float(cert["beta"]):.2e}); '
          f'Z = {len(Z)} rows zero in every stress; rank(G_P) = {cert["rank_GP"]} < |P| = {len(P)}: stress NOT unique '
          f'(polytope dimension {len(P) - cert["rank_GP"]})')
    per_pair = {}
    for j, n in enumerate(names):
        per_pair.setdefault(n, 'P' if j in P else 'Z')
    lam_lo = {}
    for jb, x in cert['x'].items():
        lam_lo[names[jb]] = [dec(x - cert['err'], 12, 'down'), dec(x + cert['err'], 12, 'up')]
    for j, v in cert['fixed'].items():
        lam_lo[names[j]] = [fstr(v), fstr(v)]
    return {
        'selection_sigma0': 'first active face in enumeration order for every C1 pair (= cons-e1local combination 0 '
                            '= archive exact_certificate.txt separating lines); rows: 29 walls + 33 pair rows = 62',
        'certificate_sigma0': {
            'Z_rows': [names[j] for j in Z],
            'motion_d': {str(c): fstr(v) for c, v in sorted(dmot.items())},
            'basis_rows': [names[j] for j in cert['basis']],
            'lambda_fixed_nonbasic': {names[j]: fstr(v) for j, v in cert['fixed'].items()},
            'dropped_equation_columns': cert['dropped_cols'],
            'rank_G_P': cert['rank_GP'], 'n_P': len(P),
            'stress_enclosures': lam_lo,
        },
        'row_status_sigma0': per_pair,
        'unique': False,
        'polytope_dimension_sigma0': len(P) - cert['rank_GP'],
    }


def canon(o):
    return json.loads(json.dumps(o, sort_keys=True))


if __name__ == '__main__':
    write = '--write' in sys.argv
    t0 = time.time()
    rep = main(write)
    rep = canon(rep)
    if write:
        with open(OUT, 'w', encoding='utf-8', newline='\n') as fh:
            json.dump(rep, fh, indent=1, sort_keys=True)
            fh.write('\n')
        print('wrote', rel(OUT))
    else:
        stored = canon(json.load(open(OUT, encoding='utf-8')))
        diffs = [k for k in set(rep) | set(stored) if rep.get(k) != stored.get(k)]
        ok(not diffs, f'recomputed content equals E1_CONTACTS.json (differing keys: {diffs})')
    print(f'time {time.time() - t0:.1f} s')
    if FAIL:
        print('E1 CONTACTS: FAIL', FAIL)
        sys.exit(1)
    print('E1 CONTACTS: PASS')
