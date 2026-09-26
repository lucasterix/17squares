"""build the final structured answer (runs/final_answer.json) and RESULT.md from the run outputs.
Prose is fixed here; numbers are read from runs/*.json|npz at build time."""
import json
import numpy as np
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
U = 4.675530093604550951634
R = json.load(open(DIR + '/runs/final_summary.json'))
N = json.load(open(DIR + '/runs/result_numbers.json'))
CPU = float(open(DIR + '/runs/cpu_total.txt').read().strip())
END = open(DIR + '/runs/end_time.txt').read().strip()


def fr(x, nd=3):
    return 'n/a' if (x is None or x[0] is None) else ('%.' + str(nd) + 'f') % x[0]


P = {k: v for k, v in N.items() if '_0.0' in k}
box = N['box']
adv = N.get('adv_type2') or []
import os
advx = []
for _fn in ('adv_type2_robx_basins.json', 'adv_type2_robx_transit.json'):
    if os.path.exists(DIR + '/runs/' + _fn):
        advx += json.load(open(DIR + '/runs/' + _fn))
gs = N.get('gamma_sweep') or {}
defi = N['deficient']
covw_full = R.get('covw_full', {})
n_full_eval = sum(r['n_eval'] for r in covw_full.get('0.05', {}).get('strata', [])) if covw_full else 0
n_paths_eval = R['n']['paths']
dil = json.load(open(DIR + '/runs/dilate_test.json'))
loose = json.load(open(DIR + '/runs/loose_test.json'))
dil_max = {k: max(x['slack_full'] for x in dil if x['kappa'] == k) for k in (0.002, 0.01, 0.05)}
dil_rob = {k: float(np.median([x['slack_rob'] for x in dil if x['kappa'] == k])) for k in (0.002, 0.01, 0.05)}
loose_med = float(np.median([x['slack_full'] for x in loose]))


_bf = R['bins_full']['paths']
FULL_MAX_LOW = max([r['slack_max'] for r in _bf if r.get('n') and r['bin'].startswith('[0,')] or [float('nan')])
FULL_MAX_ALL = max([r['slack_max'] for r in _bf if r.get('n')] or [float('nan')])


def dline(key):
    d = defi.get(key) or {}
    if not d:
        return 'n/a'
    return 'n=%d (in LOCAL-E1 %d, SEMI shell %d, outside %d)' % (d['n'], d['n_in_LOCAL_E1'], d['n_in_SEMI_E1_shell'], d['n_outside'])


def advs(lst):
    if not lst:
        return 'n/a'
    return ', '.join('%s %.6f: %s' % (a.get('src', 'basin'), a['L'], ('>=%.2f' % a['r_adv']) if a['r_adv'] >= 0.19 else ('<0.003' if a['r_adv'] <= 0 else '%.3f' % a['r_adv'])) for a in lst)


adv_med = float(np.median([a['r_adv'] for a in adv])) if adv else float('nan')
def _rtxt(r):
    return '<0.003' if r <= 0 else ('>=0.19' if r >= 0.19 else '%.3g' % r)


adv_short = ('from %s rad to beyond the 0.19-rad search limit (a decrease below 0.19 rad found at %d of %d basins; median %s rad)' % (
    _rtxt(min(a['r_adv'] for a in adv)), sum(a['r_adv'] < 0.19 for a in adv), len(adv), _rtxt(float(np.median([a['r_adv'] for a in adv]))))) if adv else 'n/a'
advx_med = float(np.median([a['r_adv'] for a in advx])) if advx else float('nan')
gs_txt = '; '.join('gamma=%s: %d (%s)' % (k, v['n'], ', '.join('%.6f' % x for x in v['levels'])) for k, v in gs.items()) if gs else 'n/a'
tr = R.get('transit', {})

adv_all = adv + [a for a in advx if a.get('src') == 'basin']
gate = (
    'chain coverage: frac(c>U | L<=U+0.02)=%s, frac(|L<=U+0.05)=%s [c = the task\'s value (b4 level 0, general directions incl. exact '
    'critical directions, + B1 bend); path records pop-weighted (%d with c evaluated), catalogue %d/%d and %d/%d, basins %d/%d and %d/%d, '
    'E1 itself excluded; UNINFORMATIVE: c is equally tight on 5%%-dilated basins (max slack %.1e vs SAT slack %.2f).  Forceable versions: '
    'SAT links (rob) %s/%s paths, %s/%s catalogue, %s/%s basins; + gap-robust general links (robg, gap>=0.01) %s/%s paths, %s/%s catalogue, '
    '%s/%s basins; + rigid squares (robx) %s/%s paths, %s catalogue, %s basins], '
    'chain-deficient set=[c: none apart from E1 itself; SAT chains: the E1 approach (rob closes only %s / %s / %s of the path records with '
    'delta_E1 <= 0.01 / in (0.01, 0.03] / in (0.03, 0.1]), L3 family 4.678575 '
    '(delta_E1=0.0105, inside the SEMI-E1 box) and 4.682461 (9 axis + 7-block 40.4/43.1 deg + pocket square 36.1 deg), transit '
    'configurations (%s of the L-U>=0.005 stratum: L-U %.4f-%.4f, loose, delta_E1~0.67); robg still fails on %s of these; robx on none], '
    'closable radius median=%.1e (basins) / %.1e (path records) in joint angle+position boxes (interval DP, ~0.12(L-U), below trivial '
    'containment %.1e / %.1e; proved: no disjointness-free bound can beat the extent); in separation-type-fixed angle boxes (positions '
    'eliminated) the adversarial closable radius ranges %s; E1, L3 (delta_E1 = 0.0105) and 4/4 tested transit records: < 0.003 rad even with rigid squares, '
    'verdict=NOT a standalone global node bound; usable as the angle-box component of the LP cell tree inside separation-type nodes '
    '(SAT links + rigid squares close every sampled near-optimal configuration pointwise; E1 and L3 need LOCAL/SEMI-E1 + pocket); the '
    'cost drivers are the separation-type decomposition (median 2, max 8 unforced links per basin certificate) and angle boxes finer than '
    '0.003 rad around loose transit configurations.'
) % (fr(P['full_0.02']['paths_weighted']), fr(P['full_0.05']['paths_weighted']), n_full_eval,
     round(P['full_0.02']['catalogue'][0] * P['full_0.02']['catalogue'][1]), P['full_0.02']['catalogue'][1],
     round(P['full_0.05']['catalogue'][0] * P['full_0.05']['catalogue'][1]), P['full_0.05']['catalogue'][1],
     round(P['full_0.02']['basins'][0] * P['full_0.02']['basins'][1]), P['full_0.02']['basins'][1],
     round(P['full_0.05']['basins'][0] * P['full_0.05']['basins'][1]), P['full_0.05']['basins'][1],
     dil_max[0.05], dil_rob[0.05],
     fr(P['rob_0.02']['paths_weighted']), fr(P['rob_0.05']['paths_weighted']), fr(P['rob_0.02']['catalogue']), fr(P['rob_0.05']['catalogue']),
     fr(P['rob_0.02']['basins']), fr(P['rob_0.05']['basins']),
     fr(P['robg_0.02']['paths_weighted']), fr(P['robg_0.05']['paths_weighted']), fr(P['robg_0.02']['catalogue']), fr(P['robg_0.05']['catalogue']),
     fr(P['robg_0.02']['basins']), fr(P['robg_0.05']['basins']),
     fr(P['robx_0.02']['paths_weighted']), fr(P['robx_0.05']['paths_weighted']), fr(P['robx_0.05']['catalogue']), fr(P['robx_0.05']['basins']),
     *[('%.2f' % CDv['rob'][0]) if CDv['rob'][0] is not None else 'n/a' for CDv in list(R.get('cov_by_deltaE1', {}).values())[:3]],
     tr.get('frac_rob_def_stratum', 'n/a'), tr['L_minus_U'][0], tr['L_minus_U'][1], '%d/%d' % (tr['robg_fails'], tr['n_rob_def_outside_SEMI']),
     box['basins']['r_cont_med'], box['paths']['r_cont_med'], box['basins']['r_triv_med'], box['paths']['r_triv_med'],
     adv_short)

open(DIR + '/runs/gate_report.txt', 'w').write(gate)
print(gate)


# ---------------------------------------------------------------- summary
summary = (
    "Question (G1): is the layered-chain lemma a viable GLOBAL node bound near the optimum?  "
    "Tool: c(P) for arbitrary configurations as a numba DP (code/chaincov.py): b4 level-0 rules (wall; propagation with the exact "
    "min(0,gap) correction; corner turns) over general directions (axes, all face normals, a 2-degree grid and the exact 'critical' "
    "directions where a pair's gap vanishes = exact local refinement), plus B1's bend.  The corner-turn closure is computed exactly as a "
    "polygon support function (tex Lemma \"R2-closure\").  Variants: rob (links only along a face normal of "
    "one of the two linked squares, i.e. SAT separations a node can fix), robg (rob + general links with gap >= 0.01), robx (rob + general "
    "exact turns = rigid squares; a DAG-shaped relaxation of the fixed-angle LP with SAT links), b1 (B1's grammar).  Validation (FLOAT, "
    "all passed): E1 = U to 4e-15 (also at the block angle); b4's D+ slacks and the reviewer's grid values reproduced to <= 2e-6; our B1 grammar >= B1's chainlib on all 194 basins "
    "(better by up to 0.00875 in 26); the reviewer's independent DP reproduces our certificates (20 basins, <= 9.1e-9) and SAT-masked values "
    "(30 basins, <= 8.4e-12); no c > L anywhere; negative controls fire 120/120.  "
    "Samples: %d of 113,592 C path records (population-weighted), %d catalogue entries, 194 basins, dilated/loose "
    "packings.  "
    "(1) The task's c is tight on every sampled genuine packing (slack <= %.0e for L-U < 1e-4, <= %.0e overall, always << L-U), so "
    "frac(c>U) = 1.000 for L <= U+0.02 and U+0.05 and its "
    "deficient set is empty; but it is equally tight on basins dilated by 5%% (max slack 4.8e-4, SAT slack 0.15): common-tangent links "
    "are tight for every disjoint pair, so c only restates L > U.  (2) Forceable chains are informative: SAT links cover %s / %s of the path "
    "population and 0.985 / 0.993 of the basins (L <= U+0.02 / U+0.05); they miss much of the E1 approach (only 49-66%% of the path records with delta_E1 <= 0.1 are closed), the L3 family "
    "(4.678575, 4.682461: 9 axis + 7-block + pocket square at 36.1 deg; one gap-robust general link, slack 0.096 gamma, or one exact turn "
    "closes it) and %s of the transit configurations with L-U >= 0.005 (L-U %.4f-%.4f, loose, word-free, delta_E1 ~ 0.67 although their "
    "MBH chains end at E1); SAT links "
    "plus rigid squares (robx) close every sampled configuration pointwise; L3 needs exactly one rigid square (floor square 11, b4's "
    "level-1 word), transit records median 3-4 (LP-like networks, not chains).  L3 lies at delta_E1 = 0.0105, inside the SEMI-E1 box.  "
    "(3) Boxes: in joint angle+position boxes no disjointness-free bound beats the extent (proved); the interval DP closes ~0.12 (L-U) "
    "(median %.1e basins / %.1e paths), less than trivial containment.  In separation-type-fixed angle boxes (positions eliminated) the "
    "adversarial search with single and rigid-group moves gives closable radii %s (plain sampling is optimistic); E1, L3 and the "
    "transit records fail within 0.003 rad even with rigid squares (E1: block-rotation slope 0.70/rad; L3: F-U = -0.0079; transit: slopes "
    "3-5/rad): the pocket is invisible to chains, and loose configurations need very fine angle boxes.  (4) Basin certificates: median 8 links, "
    "2 (max 8) not forced by disjointness.  "
    "Verdict: not a standalone global node bound; a cheap, exact-arithmetic-ready, angle-explicit bound inside separation-type nodes "
    "that (with rigid squares) closes every sampled near-optimal configuration pointwise and, in angle boxes, everything sampled except "
    "E1's neighbourhood; the separation-type decomposition remains the cost driver, and E1 needs LOCAL/SEMI-E1 plus the pocket."
) % (n_paths_eval, R['n']['catalogue'], FULL_MAX_LOW, FULL_MAX_ALL, fr(P['rob_0.02']['paths_weighted']), fr(P['rob_0.05']['paths_weighted']),
     R.get('transit', {}).get('frac_rob_def_stratum', 'n/a'), R['transit']['L_minus_U'][0], R['transit']['L_minus_U'][1],
     box['basins']['r_cont_med'], box['paths']['r_cont_med'], adv_short)

T = 'tex/chain_coverage.tex'
F = lambda *xs: [DIR + '/' + x for x in xs]
milestones = [
    dict(name='(1) c(P) implemented and validated', reached=True,
         detail='code/chaincov.py: level-0 DP over general directions (axes, face normals, 2-deg grid, exact critical directions) + B1 bend; '
                'exact corner-turn closure via polar convex hull; affine-in-L potentials. Validated against E1 (=U to 4e-15), Burns (tight), '
                'b4/rev-b1-b4 numbers for L3 and Cantrell, B1 chainlib (194 basins) and the reviewer\'s independent DP (20 + 30 basins).'),
    dict(name='(2) evaluation on genuine near-optimal packings', reached=True,
         detail='%d path records (all 13,500 with L-U < 4.8e-5 plus a stratified random sample of the rest), %d catalogue entries, 194 basins; '
                'slack and c-U distributions per L bin in runs/final_summary.json and tex tables; population-weighted coverage.' % (n_paths_eval, R['n']['catalogue'])),
    dict(name='(3) chain-deficient set characterised', reached=True,
         detail='c: empty. SAT chains: E1 approach (delta_E1 <= 0.1: only 49-66% closed), L3 family (profile 9 axis + 7-block + pocket 36.1 deg), transit '
                'configurations with 0.005 <= L-U < 0.012 (~8% of that stratum); beyond the window basin 4.747547. robg removes L3 and about two thirds of the transit cases; robx closes all sampled configurations pointwise (E1 fails only in angle boxes).'),
    dict(name='(4) box version: closable radii', reached=True,
         detail='absolute angle+position boxes by interval DP (median r = %.1e basins / %.1e paths, ~0.12 (L-U), below trivial containment; '
                'containment proposition proved); separation-type-fixed angle boxes by sampling and adversarial coordinate descent.' % (box['basins']['r_cont_med'], box['paths']['r_cont_med'])),
    dict(name='(5) verdict', reached=True,
         detail='not a standalone global node bound; forceable chains with rigid squares are an accurate angle-box component inside '
                'separation-type nodes; E1 needs LOCAL/SEMI-E1 + pocket; type decomposition is the cost driver.'),
    dict(name='side results', reached=True,
         detail='L3 at delta_E1 = 0.0105 (inside SEMI-E1 box); the unrestricted level-0 value is uninformative (tight on dilated packings); '
                'B1 chainlib not psi-optimal; B1 grammar brittle at tolerance 1e-9 off exact angle patterns.'),
]

tr = R.get('transit', {})
claims = [
    dict(claim='Validity: for every finite family of closed unit squares in [0,L]^2 (disjointness NOT used), every potential derived by R0 '
               '(wall), R1 (propagation with the exact min(0,gap) correction, any admission tolerance), R2 (corner turn), R3a (B1 bend) and '
               'R3 (general exact turn) is a lower bound on a_i(d) = min over Q_i of d.p; hence every grammar value here satisfies c <= L.',
         status='BEWIESEN', evidence='tex Lemma "validity" (proof restated from B1 Thm 5.2 and b4 Thm 2.2, both refereed in rev-b1-b4). Numerically: '
         'max potential violation 1.8e-15 (full/rob) and 2.4e-15 (robx, 344 configurations); no c > L on any sample.',
         files=F(T, 'code/chaincov.py', 'runs/validity_robx.json')),
    dict(claim='Closure lemma: on a finite direction set the R2 closure equals the support function of the polygon K = {p: d_k.p >= q_k}; it is '
               'obtained in one step from the convex hull of the polar points e_k = d_k/(q_k - d_k.z) around any z with d_k.z - q_k >= mu > 0 '
               '(the square\'s own centre gives mu = 1/2 whenever the potentials are valid for P in C_{L_P}).',
         status='BEWIESEN', evidence='tex Lemma "R2-closure" (LP duality, two-element bases, polar body = conv{e_k}). Implementation reproduces the '
         'reviewer\'s brute-force corner-rule DP (30 basins, 8.4e-12; 20 basins with our certificate directions, 9.1e-9).',
         files=F(T, 'code/chaincov.py', 'runs/check_rob_rev.json', 'logs/check_level0_rev.log')),
    dict(claim='Containment proposition: any lower bound on a box B of configurations that is derived without disjointness is <= the infimum of '
               'the anchored extents over B; so in joint angle+position boxes around a packing no chain bound (of any grammar) closes a radius '
               'beyond O(L_P - U).', status='BEWIESEN', evidence='tex Proposition \'containment\' (one line) and the following Remark.', files=F(T)),
    dict(claim='Gap-robust link lemma: a link j->i along a fixed d with gap >= gamma at P keeps gap >= gamma - 2 rho |d|_1 - sqrt2 r on the box '
               '{|z-z_P|_inf <= rho, |phi-phi_P| <= r}.', status='BEWIESEN', evidence='tex Lemma \'gap-robust links\' (Lipschitz bounds of d.z and omega).', files=F(T)),
    dict(claim='V-shape of widths: omega(delta) = |cos delta| + |sin delta| >= 1 + |delta| - delta^2/2 - |delta|^3/6 (|delta| <= pi/4); a link '
               'between two squares of equal angle contributes a width that grows at first order under any relative rotation.',
         status='BEWIESEN', evidence='tex Lemma \'V-shape of type-fixed widths\' (Taylor).', files=F(T)),
    dict(claim='The task\'s c(P) (b4 level 0 with general directions incl. exact critical directions + B1 bend) is chain-tight on every sampled '
               'genuine packing: frac(c>U | U<L<=U+0.02) = %s and frac(c>U | U<L<=U+0.05) = %s (path records, population-weighted; %d '
               'evaluated), 1.000 on catalogue (%d / %d) and basins (68 / 147); max slack %.1e for L-U < 1e-4 and %.1e overall.' % (
                   fr(P['full_0.02']['paths_weighted']), fr(P['full_0.05']['paths_weighted']), n_full_eval,
                   P['full_0.02']['catalogue'][1], P['full_0.05']['catalogue'][1], FULL_MAX_LOW, FULL_MAX_ALL),
         status='FLOAT', evidence='runs/paths_part1.npz, runs/paths_part2.npz, runs/catalogue.npz, runs/basins.npz via code/analyze2.py -> runs/final_summary.json.',
         files=F('runs/final_summary.json', 'runs/paths_part1.npz', 'runs/paths_part2.npz', 'runs/catalogue.npz', 'runs/basins.npz')),
    dict(claim='This tightness is uninformative: the same c stays tight on basins whose centres are dilated by 0.2/1/5%% (all gaps >= kappa, L up '
               'to U+0.19; max slack %.1e / %.1e / %.1e) while the SAT-robust slack grows like 3.7 kappa (medians %.4f / %.3f / %.3f); on random '
               'loose grid packings it is not tight (median slack %.2f). Reason: the two inner common tangents of any disjoint pair are critical '
               'directions with gap exactly 0.' % (dil_max[0.002], dil_max[0.01], dil_max[0.05], dil_rob[0.002], dil_rob[0.01], dil_rob[0.05], loose_med),
         status='FLOAT', evidence='code/dilate_test.py (14 basins x 4 kappa), code/loose_test.py (39 packings).',
         files=F('runs/dilate_test.json', 'runs/loose_test.json')),
    dict(claim='SAT-forceable chains (links only along a face normal of one of the two linked squares; rob): coverage %s / %s of the path '
               'population, %s / %s of catalogue, %s / %s of basins (L <= U+0.02 / U+0.05); tight at 153/194 basins.  With gap-robust general '
               'links (robg, gap >= 0.01): %s / %s paths, %s / %s catalogue, %s / %s basins.  With general exact turns (robx): %s / %s paths, '
               '%s catalogue, %s basins; robx loses the gaps under dilation exactly like rob (informative).' % (
                   fr(P['rob_0.02']['paths_weighted']), fr(P['rob_0.05']['paths_weighted']), fr(P['rob_0.02']['catalogue']), fr(P['rob_0.05']['catalogue']),
                   fr(P['rob_0.02']['basins']), fr(P['rob_0.05']['basins']), fr(P['robg_0.02']['paths_weighted']), fr(P['robg_0.05']['paths_weighted']),
                   fr(P['robg_0.02']['catalogue']), fr(P['robg_0.05']['catalogue']), fr(P['robg_0.02']['basins']), fr(P['robg_0.05']['basins']),
                   fr(P['robx_0.02']['paths_weighted']), fr(P['robx_0.05']['paths_weighted']), fr(P['robx_0.05']['catalogue']), fr(P['robx_0.05']['basins'])),
         status='FLOAT', evidence='runs/final_summary.json (covw_*, cov_*), runs/dilate_test.json (slack_robx).', files=F('runs/final_summary.json')),
    dict(claim='Chain-deficient set of the SAT chains (U < L <= U+0.05): (i) much of the E1 approach (rob closes 64 / 66 / 49%% of the path records with delta_E1 <= 0.01 / in (0.01,0.03] / in (0.03,0.1]); '
               '(ii) the L3 family 4.678575 / 4.682461 (9 axis squares, a 7-block at 40.41 / 43.13 deg, one pocket square at 36.14 deg; slack '
               '0.0101 / 0.0093 > margins 0.0030 / 0.0069); (iii) transit configurations: %s of %s stratum records with L-U >= 0.005 lie outside '
               'SEMI-E1 with c_rob <= U (L-U in %s, disordered tilt groups, %s of them on chains ending at E1); beyond the window, basin 4.747547 (L-U = 0.072; 13 axis + '
               '4 at 45 deg).  robg leaves %s of (iii); robx leaves none.' % (
                   tr.get('n_rob_def_outside_SEMI'), tr.get('n_stratum'), '[%.4f, %.4f]' % tuple(tr['L_minus_U']), tr.get('endpoint_E1'), tr.get('robg_fails')),
         status='FLOAT', evidence='runs/final_summary.json (deficient_*, transit); runs/gamma_sweep.json.', files=F('runs/final_summary.json', 'runs/gamma_sweep.json')),
    dict(claim='L3 family: with general links of gap >= gamma the chain slack is 0.096 gamma (L3) and 0.101 gamma (4.682461), so L3 is closed for '
               'gamma < 0.032; the L3 certificate uses the 8 squares {1,4,5,7,8,10,11,15} and exactly one general link, block square 4 -> floor '
               'square 11 along 157.19 deg (b4 resolves the same interaction by an off-corner turn at square 11); with rigid squares (robx) '
               'both are tight.', status='FLOAT', evidence='chain_value(..., robust=True, gen_gap=gamma) for gamma = .02/.01/.005/.002; trace_tree.',
         files=F('code/chaincov.py', 'runs/gamma_sweep.json')),
    dict(claim='L3 lies at LOCAL-E1 distance delta_E1 = 0.0105 (core-13 sup norm over D4 and labellings: block rotated by 0.601 deg, square 7 by '
               '0.485 deg, centres within 0.008), i.e. just outside LOCAL-E1\'s radius 0.01 and inside the SEMI-E1 target box delta* = 0.03; '
               '4.682461 is at 0.058, M2 0.169, Burns 0.69.', status='FLOAT',
         evidence='code/dist_e1.py (nearest-centre labelling, injective, 8 D4 images); anchoring convention can change positional terms by <= L-U = 0.003.',
         files=F('code/dist_e1.py', 'data/dist_e1.npz')),
    dict(claim='Absolute boxes (positions and angles +-r): the interval-DP closable radius of the full grammar has median %.1e (basins) / %.1e '
               '(stratified path records), ratio to the trivial containment radius median %.3f / %.3f, i.e. r ~ 0.12 (L-U).' % (
                   box['basins']['r_cont_med'], box['paths']['r_cont_med'], box['basins']['ratio_med'], box['paths']['ratio_med']),
         status='FLOAT', evidence='code/boxrad.py r_cont/r_triv on every 3rd sample of code/box_driver.py (%d + %d samples).' % (box['basins']['n_cont'], box['paths']['n_cont']),
         files=F('runs/box.npz')),
    dict(claim='Separation-type-fixed angle boxes (positions eliminated, link directions follow the rotated face normals, min over the two '
               'one-normal variants): plain sampling put the closable radius at the 0.197-rad cap for %.0f%% of basins, but it misses the rigid '
               'rotations of tilted groups; the adversarial coordinate search with single AND rigid-group moves gives: %s; '
               'E1 fails immediately (F-U = -7.0e-4 after a rigid block rotation of 1e-3 rad, for rob and robx alike); adversarial radii '
               'with rigid squares (robx): %s.' % (100 * box['basins']['frac_cap'], advs(adv), advs(advx)),
         status='FLOAT', evidence='code/boxrad.py r_type_scan, code/adv_type.py, code/adv_type2.py; sampled radii are optimistic, adversarial ones are still upper estimates.',
         files=F('runs/box.npz', 'runs/adv_type_1-6.json', 'runs/adv_type2.json')),
    dict(claim='SAT certificates at the 146 basins with U < L <= U+0.05 and c_rob > U have median 8 links, of which median 2 (q90 4, max 8) '
               'are not forced by disjointness (octagon margin and gap <= 0.01); E1\'s certificate has forcing margin 0.0557998 (= B1/b4 binding margin).',
         status='FLOAT', evidence='code/forcing.py (b4 Lemma 3.2 margins, max with the gap).', files=F('runs/forcing_basins.json', 'runs/forcing_degenerate_counts.json')),
    dict(claim='Rigid squares needed: the robx certificates of E1, Burns and Cantrell use no general exact turn, L3\'s uses exactly one '
               '(at floor square 11, reproducing b4\'s level-1 L3 word), while the 40 traced transit records need 1-10 distinct rigid squares '
               '(median 3-4) and median 14 squares: in the transit region the certificates are LP-like networks, not chains.',
         status='FLOAT', evidence='trace_tree on chain_value(..., robust=True, exact=True, grid_deg=0).', files=F('runs/transit_exact_turns.json', 'code/chaincov.py')),
    dict(claim='B1\'s chainlib is not optimal in psi: with all critical directions the B1 grammar is >= chainlib on all 194 basins and better by up '
               'to 0.00875 on 26 (chain-tight 58 vs 57).  With admission tolerance 1e-7..1e-9 the B1 grammar is brittle off exact angle patterns '
               '(near-E1 path records: slack ~0.05); any tolerance is valid thanks to the exact correction, and tol >= 1e-4 gives slack <= 1e-5.',
         status='FLOAT', evidence='code/check_b1_chainlib.py (chainlib imported read-only), runs/check_b1_critinf.json; tolerance test in STATE.md.',
         files=F('runs/check_b1_chainlib.json', 'runs/check_b1_critinf.json')),
    dict(claim='Verdict: the layered-chain lemma is not a viable standalone GLOBAL node bound (absolute boxes: dominated by containment; '
               'unrestricted directions: uninformative).  In its forceable form with rigid squares it is an accurate, position-free, '
               'angle-explicit bound inside separation-type-fixed nodes that closes every sampled near-optimal configuration pointwise; in '
               'angle boxes it has radii from < 0.003 rad (E1, L3, loose transit configurations) to > 0.19 rad (some KKT basins).  The cost '
               'drivers of a covering are the separation-type decomposition and the fine angle resolution in the transit region; E1 and L3 '
               'need LOCAL/SEMI-E1 and the pocket.',
         status='VERMUTUNG', evidence='synthesis of the FLOAT measurements above.', files=F('tex/chain_coverage_filled.pdf')),
]

key_numbers = [
    'U = 4.675530093604550951634; E1: c = U to 4e-15 in grammars full/rob/robx/b1, also at psi = 50.1950410202 deg',
    'b4 D+ level-0 slacks reproduced: L3 0.010075, Cantrell 0.026349; reviewer grids L3 0.004755/0.002314/0.001975 (10/5/2.5 deg); with critical directions 0',
    'full grammar: frac(c>U) = %s (U+0.02) / %s (U+0.05) on paths (pop-weighted), 1.000 catalogue, 1.000 basins; slack max %.1e (L-U<1e-4) / %.1e (all)' % (fr(P['full_0.02']['paths_weighted']), fr(P['full_0.05']['paths_weighted']), FULL_MAX_LOW, FULL_MAX_ALL),
    'dilation 0.2/1/5 %%: full slack max %.1e/%.1e/%.1e vs SAT slack median %.4f/%.3f/%.3f' % (dil_max[0.002], dil_max[0.01], dil_max[0.05], dil_rob[0.002], dil_rob[0.01], dil_rob[0.05]),
    'rob coverage paths %s/%s, catalogue %s/%s, basins %s/%s (U+0.02/U+0.05)' % (fr(P['rob_0.02']['paths_weighted']), fr(P['rob_0.05']['paths_weighted']), fr(P['rob_0.02']['catalogue']), fr(P['rob_0.05']['catalogue']), fr(P['rob_0.02']['basins']), fr(P['rob_0.05']['basins'])),
    'robg(0.01) coverage paths %s/%s; robx paths %s/%s; catalogue and basins 1.000 for both' % (fr(P['robg_0.02']['paths_weighted']), fr(P['robg_0.05']['paths_weighted']), fr(P['robx_0.02']['paths_weighted']), fr(P['robx_0.05']['paths_weighted'])),
    'tight basins (slack < 1e-6, of 194): full 194, rob 153, robg 156, robx 194, B1 grammar 52-58',
    'L3: rob slack 0.010075 (margin 0.003045), robg slack 0.096 gamma, robx 2e-7; delta_E1(L3) = 0.0105; 4.682461: rob 0.0093, delta_E1 0.058',
    'transit (L-U >= 0.005, outside SEMI-E1): %s/%s rob-deficient, L-U %.4f-%.4f, robg fails %s, robx fails %s' % (tr.get('n_rob_def_outside_SEMI'), tr.get('n_stratum'), tr['L_minus_U'][0], tr['L_minus_U'][1], tr.get('robg_fails'), tr.get('robx_fails')),
    'absolute boxes: r_cont median %.1e (basins) / %.1e (paths); r_triv %.1e / %.1e; ratio %.3f / %.3f' % (box['basins']['r_cont_med'], box['paths']['r_cont_med'], box['basins']['r_triv_med'], box['paths']['r_triv_med'], box['basins']['ratio_med'], box['paths']['ratio_med']),
    'type-fixed angle boxes: plain sampling (optimistic) at the 0.197-rad cap for %.2f of basins; adversarial with rigid group moves (rob): %s; (robx): %s' % (box['basins']['frac_cap'], advs(adv), advs(advx)),
    'E1 block rotation slope of the type-fixed chain bound: 0.69-0.70 per rad (B1: 0.698), for rob and robx',
    'pointwise coverage by delta_E1 (paths; rob / robg / robx): ' + '; '.join('%s: %s / %s / %s' % (k, *[('%.2f' % v[g][0]) if v[g][0] is not None else 'n/a' for g in ('rob', 'robg', 'robx')]) for k, v in R.get('cov_by_deltaE1', {}).items()),
    'SAT certificates at basins: median 8 links, median 2 (max 8) unforced links; E1 margin 0.0557998',
    'gap-robust grammar robg(gamma) on basins + catalogue with U<L<=U+0.05, deficient items by gamma: ' + (gs_txt if gs else 'n/a'),
    'rigid squares needed (robx certificates): E1, Burns, Cantrell 0; L3 exactly 1 (floor square 11, = b4 level-1 word); transit records 1-10 (median 3-4) with median 14 squares',
    'cost: full ~70-100 ms, rob ~13 ms, robx ~19 ms, robg ~30 ms per configuration (numba, K ~ 250-600 directions); robx with axes + face normals only (K median 24) is still tight at 194/194 basins; a fixed certificate re-evaluates in O(size)',
]
corrections = [
    'rev-b1-b4 (refutation of b4\'s level-0 abort): with exact critical directions the level-0 slacks of Cantrell and L3 are 0 (not 0.000677 / 0.001975), '
    'but the unrestricted level-0 value is tight on every arranged packing (5%-dilated basins too), so it can neither refute nor support b4. '
    'b4\'s abort conclusion is correct for SAT-forceable level-0 chains (L3 slack 0.0101 > margin 0.0030); the reviewer\'s refutation is correct '
    'for gap-robust general links (L3 slack 0.096 gamma, e.g. its 132.5-deg link with gap 0.0144).',
    'GLOBALPROGRAMM section 1 ("B4 zeigt (FLOAT): an allen KKT-Becken unter U+0.005 schlaegt die Level-0-Kette U"): true for unrestricted '
    'directions but uninformative; for forceable chains it fails at L3 (c_rob = U - 0.0070).',
    'B1 chainlib: psi is refined only near the best grid point; with critical directions the B1 grammar is better by up to 0.00875 (26/194 basins).',
    'B1 grammar with admission tolerance 1e-9 is brittle off exact angle patterns; the exact min(0,gap) correction makes any tolerance valid.',
    'p2-s1-scout (SEMI-E1): the L3 basin lies at delta_E1 = 0.0105, inside the delta* = 0.03 box (not mentioned there); no contradiction '
    '(L3-U = 0.003 >> g(0.0105) ~ 1.6e-4), but the SEMI-E1 covering must contain L3\'s basin and type.',
]
open_issues = [
    'All measurements are FLOAT (float64 DP, no directed rounding); no certificate was re-evaluated exactly or in interval arithmetic.',
    'Path records: %d of 113,592 evaluated: complete for L-U < 4.8e-5 (13,500) and for L-U >= 0.005 (7,788), a uniform random sample of '
    'the 92,309 records in between; coverage fractions are population-weighted over strata; the unrestricted grammar was evaluated on '
    'every 4th record of part 2 only, robx/robg on 2,000 random records of the lowest stratum.' % n_paths_eval,
    'Type-fixed angle radii are sampling/adversarial estimates (upper estimates of the true closable radius); the adversarial search uses '
    'coarse moves (+-r, +-r/2, 2 restarts x 2 sweeps) and is not monotone in r (e.g. min F-U 0.0037 at r = 0.01 but 0.0075 at r = 0.1 '
    'for nested boxes), so radii >= 0.03 are optimistic; the type T includes all '
    'separations at P (over-assumes non-contact pairs); the shared-normal ambiguity is handled only by the min over two global variants; '
    'no rigorous interval version with rotating normals was implemented.',
    'The negative control for the exact-turn closure (inflated centre potentials) did not fire because the hull step is skipped when the '
    'interior point fails; validity of robx rests on the potential-level check (max violation 2.4e-15) and on b4 Thm 2.2.',
    'Critical directions use pairs with centre distance < 2.3 (full) and 3.0 (robg, B1 v2); longer links (e.g. 2.63 in basin 95) are only '
    'reached by the grid.',
    'The separation-type enumeration cost (number of type cells needed to cover a neighbourhood) was not measured beyond counting unforced links.',
    'Process hygiene: a few light validation jobs (<= 3 CPU-min) overlapped with a heavy job; one monitor self-matched pgrep and delayed the queue by 3 min; the harness auto-backgrounded one command and kept its stdout capture in its own task directory (my outputs went to logs/).',
]
next_steps = [
    'For gx/M1: do not plan a chain-only global covering (absolute boxes: provably no better than containment; unrestricted directions: '
    'uninformative).  Plan chains as the angle-box component of the S2 cell tree (separation types from S2, angle boxes from the chain, '
    'certificate reuse); the open cost is the number of type cells in the transit region, which G6/S2 must measure.',
    'G6/S2: implement the separation-type-fixed chain bound with rotating face normals and interval widths (SAT links + rigid squares) as the '
    'angle-box bound of the LP cell tree; reuse certificates (O(size) per node) and branch first on the unforced links of the incumbent certificate.',
    'Measure the type-decomposition cost around basins and in the transit region (L-U 0.005-0.01, delta_E1 > 0.03) - the real bottleneck.',
    'S1.3 (SEMI-E1): include the L3 basin (delta_E1 = 0.0105) explicitly in the delta* = 0.03 covering; for chains L3 behaves like E1 '
    '(its type-fixed bound, even with rigid squares, drops below U within 0.003 rad), so L3 must be closed by the SEMI-E1/pocket machinery; '
    'the L3-family word (g4b) is then needed only outside that box (4.682461 at 0.058).',
    'g4b: formulate the L3-family word with the certificate {1,4,5,7,8,10,11,15} and the general link 4 -> 11 (or b4\'s exact turn at 11).',
    'Transit region (L-U 0.005-0.011, delta_E1 ~ 0.67, loose, word-free; ~8% not closed by SAT chains): these configurations are the '
    'realistic test set for any intermediate-zone node bound; they need rigid-square certificates (robx) and must be covered by type cells, '
    'not by word theorems.',
    'Upgrade selected certificates (Burns, M2, Cantrell, L3 with robx) to VERIFIZIERT-EXAKT by exact re-evaluation of the traced trees.',
    'Stop citing the unrestricted level-0 value (critical directions) as evidence; report only SAT / gap-robust / rigid-square grammars.',
]

answer = dict(label='g1-chain-coverage', dir=DIR, milestones=milestones, claims=claims, open_issues=open_issues,
              cpu_hours_used=round(CPU, 2), gate_report=gate, summary=summary, key_numbers=key_numbers,
              corrections_to_prior_work=corrections, next_steps=next_steps)
json.dump(answer, open(DIR + '/runs/final_answer.json', 'w'), indent=1)

md = ['# RESULT g1-chain-coverage', '', '- label: g1-chain-coverage', '- dir: ' + DIR,
      '- CPU used: %.2f CPU-h (cap 4); wall 18:39 - %s; no ALERT (min L over all 113,592 path records = U + 5.6e-7).' % (CPU, END), '',
      '## gate_report', gate, '', '## summary', summary, '', '## milestones']
md += ['- **%s** (%s): %s' % (m['name'], 'reached' if m['reached'] else 'not reached', m['detail']) for m in milestones]
md += ['', '## claims']
md += ['- [%s] %s  \n  evidence: %s  \n  files: %s' % (c['status'], c['claim'], c['evidence'], ', '.join(c['files'])) for c in claims]
md += ['', '## key numbers'] + ['- ' + k for k in key_numbers]
md += ['', '## corrections to prior work'] + ['- ' + k for k in corrections]
md += ['', '## open issues'] + ['- ' + k for k in open_issues]
md += ['', '## next steps'] + ['- ' + k for k in next_steps]
md += ['', '## files', open(DIR + '/RESULT_template.md').read().split('## files')[1].strip()]
open(DIR + '/RESULT.md', 'w').write('\n'.join(md) + '\n')
print('summary words:', len(summary.split()))
