"""generate the LaTeX measurement section from runs/final_summary.json (+ validation jsons) and insert it into
tex/chain_coverage.tex at %MEASUREMENTS% (writes tex/chain_coverage_filled.tex)."""
import json, os
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
R = json.load(open(DIR + '/runs/final_summary.json'))
V = json.load(open(DIR + '/runs/val_b4.json'))
NC = json.load(open(DIR + '/runs/negctl.json'))
VX = json.load(open(DIR + '/runs/validity_robx.json'))


def f(x, p=4):
    if x is None:
        return '--'
    if isinstance(x, str):
        return x
    if abs(x) < 1e-12:
        return '0'
    if abs(x) < 1e-3 and x != 0:
        return '%.1e' % x
    return ('%.' + str(p) + 'f') % x


def cov_row(g, eps):
    c = R.get('cov_%s_%g' % (g, eps))
    if not c:
        return None
    cells = []
    w = R.get('covw_' + g, {}).get('%g' % eps)
    if w and w.get('frac_weighted') is not None:
        cells.append('paths population-weighted %s (%d evaluated)' % (f(w['frac_weighted'], 3), sum(r['n_eval'] for r in w['strata'])))
    for k in ('paths_sample', 'catalogue', 'basins', 'paths_outside_LOCAL_E1', 'paths_outside_SEMI_E1'):
        if k in c and c[k]['n']:
            cells.append('%s %s (%d)' % (k.replace('_', ' '), f(c[k]['frac'], 3), c[k]['n']))
    return '%s & $U+%g$ & %s \\\\' % (g, eps, '; '.join(cells))


lines = []
lines.append('\\subsection{Samples and validation}')
n = R['n']
lines.append('Samples: %d of the %d strand-C path records (MBH acceptance points, float-feasible with penetration $\\le 10^{-10}$), '
             '%d catalogue entries, %d KKT basins.  Validity (every grammar): no configuration with $c>L$ (tolerance $10^{-9}$); '
             'minimal slack %s (paths), %s (basins).' % (n['paths'], n['paths_total'], n['catalogue'], n['basins'],
                                                        f(R['validity']['paths']['full']['min_slack']), f(R['validity']['basins']['full']['min_slack'])))
lines.append('Reproductions: b4 $D^+$ level-0 slacks L3 %s, Cantrell %s (b4: 0.010075, 0.026349); reviewer grids L3 %s/%s/%s at $10/5/2.5^\\circ$ '
             '(0.004755/0.002314/0.001975); with critical directions both are chain-tight (%s, %s).' % (
                 f(V['4']['Dplus'], 6), f(V['6']['Dplus'], 6), f(V['4']['g10'], 6), f(V['4']['g5'], 6), f(V['4']['g2_5'], 6),
                 f(V['4']['crit_g2']), f(V['6']['crit_g2'])))
lines.append('Negative controls (120 configurations): dropping the $\\min(0,\\mathrm{gap})$ correction (tol 0.05) gives $c>L$ in %d, doubling the bend term in %d, '
             'a container $0.01$ too small in %d; valid grammars 0.  Exact-turn grammar: max potential violation %.1e over %d configurations.' % (
                 NC['nocorr_tol0.05']['n_c_gt_L'], NC['bend2']['n_c_gt_L'], NC['fakeL_-0.01']['n_c_gt_L'], VX['max_potential_violation'], VX['n']))
DT = json.load(open(DIR + '/runs/dilate_test.json'))
LT = json.load(open(DIR + '/runs/loose_test.json'))
import numpy as _np
lines.append('')
lines.append('\\subsection{Why the unrestricted grammar is uninformative}')
lines.append('For every pair of disjoint squares the two inner common tangents give directions with gap exactly $0$, so R1 links along '
             'critical directions are always tight.  Dilating the centres of %d basins by $(1+\\kappa)$ about the container centre (angles kept; '
             'all gaps $\\ge\\kappa$) leaves the full grammar tight: max slack ' % len(set(x['basin'] for x in DT)) +
             ', '.join('%s at $\\kappa=%g$' % (f(max(x['slack_full'] for x in DT if x['kappa'] == k)), k) for k in (0.002, 0.01, 0.05)) +
             ', while the SAT-robust slack grows like $3.7\\kappa$ (medians ' +
             ', '.join(f(float(_np.median([x['slack_rob'] for x in DT if x['kappa'] == k])), 4) for k in (0.002, 0.01, 0.05)) + ').  '
             'On %d random loose grid packings ($L\\in[5.6,7.5]$) the full grammar is not tight (median slack %s).  Hence $c>U$ for the '
             'unrestricted grammar says no more than $L>U$; forceable structure is measured by rob/robg/robx only.' % (
                 len(LT), f(float(_np.median([x['slack_full'] for x in LT])), 3)))
import numpy as np
_b = np.load(DIR + '/runs/basins.npz'); _D = _b['data']; _c = list(_b['cols'])
_de = np.load(DIR + '/data/dist_e1.npz')['bas_e1']
_o = np.argsort(_D[:, _c.index('L')])
lines.append('')
lines.append('\\subsection{Lowest basins}')
lines.append('\\resizebox{\\textwidth}{!}{\\begin{tabular}{rrrrrrl}')
lines.append('$L$ & $L-U$ & slack full & slack rob & slack robg & slack robx & $\\delta_{E1}$ / profile \\\\ \\hline')
for i in _o[:16]:
    L_ = _D[i, _c.index('L')]
    row = [L_ - _D[i, _c.index(nm)] for nm in ('c_full', 'c_rob', 'c_robg', 'c_robx')]
    lines.append('%.6f & %s & %s & %s & %s & %s & %.4f %s \\\\' % (L_, f(L_ - 4.675530093604550951634), *(f(x if x > 1e-12 else 0.0) for x in row),
                 _de[int(_D[i, _c.index('idx')])], str(_b['groups'][i]).replace('[', '(').replace(']', ')')))
lines.append('\\end{tabular}}')
lines.append('')
lines.append('\\subsection{Coverage fractions $\\#\\{c>U\\}/\\#\\{U<L\\le U+\\varepsilon\\}$ (E1 itself excluded)}')
lines.append('\\resizebox{\\textwidth}{!}{\\begin{tabular}{llp{14cm}}')
lines.append('grammar & $\\varepsilon$ & sample: fraction (count) \\\\ \\hline')
for g in ('full', 'robg', 'rob', 'robx', 'b1'):
    for eps in (0.02, 0.05):
        r = cov_row(g, eps)
        if r:
            lines.append(r)
lines.append('\\end{tabular}}')
lines.append('')
lines.append('\\subsection{Slack $L-c$ by $L$-bin (path records)}')
lines.append('\\begin{tabular}{lrrrrrr}')
lines.append('grammar, bin of $L-U$ & $n$ & slack q10 & median & q90 & max & frac $c>U$ \\\\ \\hline')
for g in ('full', 'rob', 'robg', 'robx'):
    b = R.get('bins_' + g, {}).get('paths', [])
    for row in b:
        if row.get('n'):
            lines.append('%s %s & %d & %s & %s & %s & %s & %s \\\\' % (g, row['bin'], row['n'], f(row['slack_q10']), f(row['slack_med']),
                                                                       f(row['slack_q90']), f(row['slack_max']), f(row['frac_c_gt_U'], 3)))
lines.append('\\end{tabular}')
lines.append('')
lines.append('\\subsection{Slack and $c-U$ by $L$-bin (catalogue, all $U<L\\le U+0.1$)}')
lines.append('\\begin{tabular}{lrrrrrr}')
lines.append('grammar, bin of $L-U$ & $n$ & slack median & slack q90 & $c-U$ median & $c-U$ min & frac $c>U$ \\\\ \\hline')
for g in ('full', 'rob', 'robg', 'robx'):
    for row in R.get('bins_' + g, {}).get('catalogue', []):
        if row.get('n'):
            lines.append('%s %s & %d & %s & %s & %s & %s & %s \\\\' % (g, row['bin'], row['n'], f(row['slack_med']), f(row['slack_q90']),
                                                                     f(row['cU_med']), f(row['cU_min']), f(row['frac_c_gt_U'], 3)))
lines.append('\\end{tabular}')
lines.append('')
lines.append('\\subsection{Chain-deficient sets ($U<L\\le U+0.1$, $c\\le U$)}')
for key in sorted(k for k in R if k.startswith('deficient_')):
    d = R[key]
    s = '%s: $n=%d$ (in LOCAL-E1 %d, SEMI shell %d, outside %d)' % (key.replace('_', ' '), d['n'], d['n_in_LOCAL_E1'], d['n_in_SEMI_E1_shell'], d['n_outside'])
    if d.get('L_all'):
        s += '; levels ' + ', '.join('%.6f' % x for x in d['L_all'][:8])
    if d.get('profiles_outside_SEMI'):
        s += '; profiles outside SEMI: ' + '; '.join('%s$\\times$%d' % (p.replace('[', '(').replace(']', ')'), c) for p, c in d['profiles_outside_SEMI'][:3])
    lines.append(s + '.\\\\')
CD = R.get('cov_by_deltaE1')
if CD:
    lines.append('')
    lines.append('\\subsection{Pointwise coverage by distance to E1 (path records, raw sampled fractions)}')
    lines.append('\\begin{tabular}{lrrrr}')
    lines.append('$\\delta_{E1}$ region & full & rob & robg & robx \\\\ \\hline')
    for k, row in CD.items():
        cells = ['%s (%d)' % (f(row[g][0], 3), row[g][1]) if row[g][0] is not None else '--' for g in ('full', 'rob', 'robg', 'robx')]
        lines.append('%s & %s \\\\' % (k.replace('<=', '$\\le$').replace('<', '$<$').replace('delta', '$\\delta$'), ' & '.join(cells)))
    lines.append('\\end{tabular}')
TR = R.get('transit')
if TR:
    lines.append('')
    lines.append('\\subsection{Transit configurations}')
    strat_txt = 'all records of this stratum' if TR['n_stratum'] >= 7788 else 'a uniform random sample of the 7788 records of this stratum'
    lines.append(('Among the %d evaluated path records with $L-U\\ge0.005$ (' + strat_txt + '), %d lie outside the SEMI-E1 box '
                 '($\\delta_{E1}>0.03$) and are not closed by SAT chains (rob): $L-U\\in[%.4f,%.4f]$, loose (median 11 contacts versus 19 in the '
                 'stratum), 6--9 axis squares and disordered tilt groups, %d of them on MBH chains that end at E1 although $\\delta_{E1}\\approx0.67$.  '
                 'robg fails on %d of them, robx on %d.  Stratum fractions with $c>U$: rob %.3f, robg %.3f, robx %.3f.') % (
                     TR['n_stratum'], TR['n_rob_def_outside_SEMI'], TR['L_minus_U'][0], TR['L_minus_U'][1], TR['endpoint_E1'],
                     TR['robg_fails'], TR['robx_fails'], TR['stratum_frac']['rob'], TR['stratum_frac']['robg'], TR['stratum_frac']['robx']))
    if os.path.exists(DIR + '/runs/transit_exact_turns.json'):
        TE = json.load(open(DIR + '/runs/transit_exact_turns.json'))
        ne = np.array(TE['n_exact_squares'])
        lines.append('The robx certificates of %d of them use between %d and %d distinct rigid squares (median %.1f) and a median of %d squares: '
                     'in the transit region the certificates are LP-like networks, not chains.' % (len(ne), ne.min(), ne.max(), float(np.median(ne)), int(np.median(TE['n_squares']))))
lines.append('')
lines.append('\\subsection{Box radii}')
ba = R.get('box_absolute')
if ba:
    lines.append('Absolute boxes (positions and angles $\\pm r$, interval DP of the full grammar, %d samples): $r_{\\rm cont}$ quantiles 10/50/90\\%% = %s/%s/%s; '
                 'trivial containment $r_{\\rm triv}$ = %s/%s/%s; ratio $r_{\\rm cont}/r_{\\rm triv}$ median %s (min %s, max %s); '
                 '$r_{\\rm cont}/(L-U)$ median %s.' % (ba['n'], f(ba['r_cont_q'][0]), f(ba['r_cont_q'][1]), f(ba['r_cont_q'][2]),
                                                       f(ba['r_triv_q'][0]), f(ba['r_triv_q'][1]), f(ba['r_triv_q'][2]),
                                                       f(ba['ratio_q'][2], 3), f(ba['ratio_q'][0], 3), f(ba['ratio_q'][4], 3), f(ba['r_cont_over_LminusU_med'], 3)))
for nm in ('basins', 'paths'):
    bt = R.get('box_type_' + nm)
    if bt and bt.get('r_type_q'):
        lines.append('Type-fixed angle boxes by plain sampling (optimistic: misses rigid group rotations, see the adversarial check below), %s: %d samples, %d with $F_0>U$; $r_{\\rm type}$ quantiles 10/25/50/75/90\\%% = %s (rad; cap 0.197); '
                     'fraction at cap %s; median including zeros %s.' % (nm, bt['n'], bt['n_F0_gt_U'], '/'.join(f(x, 3) for x in bt['r_type_q']),
                                                                        f(bt['frac_at_cap'], 3), f(bt['median_including_zero'], 4)))
fb = R.get('forcing_basins')
if fb:
    lines.append('Forcing margins of the SAT certificates at basins ($c_{\\rm rob}>U$, $L\\le U+0.05$, %d): quantiles 10/50/90\\%% = %s/%s/%s; '
                 'fraction with margin $\\le 0.01$: %s; E1: %s (B1/b4: 0.0557998).' % (fb['n'], f(fb['m_cert_q'][0]), f(fb['m_cert_q'][1]), f(fb['m_cert_q'][2]),
                                                                                       f(fb['frac_m_le_0p01'], 3), f(fb['e1'][0], 7) if fb['e1'] else '--'))
import os
if os.path.exists(DIR + '/runs/adv_type2.json'):
    AD = json.load(open(DIR + '/runs/adv_type2.json'))
    lines.append('Adversarial check (coordinate descent with restarts over the angle box, single-angle and rigid-group moves, %d basins with $U<L\\le U+0.01$): '
                 'closable radius (largest tested $r\\in\\{0.003,0.01,0.03,0.1,0.19\\}$ with $\\min F>U$): ' % len(AD) +
                 ', '.join('%.6f: %s' % (a['L'], f(a['r_adv'], 3)) for a in AD) + '.  Sampled radii are therefore optimistic; the adversarial '
                 'radii are still upper estimates of the true closable radius.')
AX = []
for _fn in ('adv_type2_robx_basins.json', 'adv_type2_robx_transit.json'):
    if os.path.exists(DIR + '/runs/' + _fn):
        AX += json.load(open(DIR + '/runs/' + _fn))
if AX:
    lines.append('With rigid squares (robx, same adversarial search): ' + ', '.join('%s %.6f: %s' % (a.get('src', 'basin'), a['L'], f(a['r_adv'], 3)) for a in AX) + '.')
if os.path.exists(DIR + '/runs/gamma_sweep.json'):
    GS = json.load(open(DIR + '/runs/gamma_sweep.json'))
    lines.append('')
    lines.append('\\subsection{Deficient set of robg($\\gamma$) on basins and catalogue ($U<L\\le U+0.05$)}')
    lines.append('; '.join('$\\gamma=%s$: %d items (levels %s)' % (k, v['n_deficient'], ', '.join('%.6f' % x for x in v['levels'])) for k, v in GS.items()) + '.')
body = '\n'.join(lines)
tex = open(DIR + '/tex/chain_coverage.tex').read().replace('%MEASUREMENTS%', body)
open(DIR + '/tex/chain_coverage_filled.tex', 'w').write(tex)
print('written', len(body))
