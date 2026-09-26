"""assemble the numeric blocks of RESULT.md (gate report + key numbers) from the run outputs; prose is added by hand."""
import json, numpy as np
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
U = 4.675530093604550951634
R = json.load(open(DIR + '/runs/final_summary.json'))


def cw(g, eps):
    x = R.get('covw_' + g, {}).get(eps)
    return None if x is None else (x['frac_weighted'], sum(r['n_eval'] for r in x['strata']), x['pop_covered'])


def cr(g, eps, k):
    x = R.get('cov_%s_%s' % (g, eps), {}).get(k)
    return None if not x else (x['frac'], x['n'])


out = {}
for g in ('full', 'rob', 'robg', 'robx'):
    for eps in ('0.02', '0.05'):
        out['%s_%s' % (g, eps)] = dict(paths_weighted=cw(g, eps), catalogue=cr(g, eps, 'catalogue'), basins=cr(g, eps, 'basins'),
                                       paths_outside_LOCAL=cr(g, eps, 'paths_outside_LOCAL_E1'), paths_outside_SEMI=cr(g, eps, 'paths_outside_SEMI_E1'))
bx = np.load(DIR + '/runs/box.npz'); D = bx['data']; cols = list(bx['cols']); gb = lambda n: D[:, cols.index(n)]
box = {}
for sv, nm in ((0, 'basins'), (2, 'paths')):
    m = gb('src') == sv
    mc = m & ~np.isnan(gb('r_cont'))
    rt = np.where(gb('F0')[m] > U, gb('r_type')[m], 0.0)
    box[nm] = dict(n=int(m.sum()), r_cont_med=float(np.median(gb('r_cont')[mc])), r_triv_med=float(np.median(gb('r_triv')[mc])),
                   ratio_med=float(np.median(gb('r_cont')[mc] / np.maximum(gb('r_triv')[mc], 1e-15))), n_cont=int(mc.sum()),
                   r_type_med=float(np.median(rt)), r_type_q25=float(np.quantile(rt, .25)), frac_cap=float((rt >= 0.19).mean()))
out['box'] = box
try:
    out['adv_type2'] = json.load(open(DIR + '/runs/adv_type2.json'))
except FileNotFoundError:
    out['adv_type2'] = None
try:
    out['gamma_sweep'] = {k: dict(n=v['n_deficient'], levels=v['levels']) for k, v in json.load(open(DIR + '/runs/gamma_sweep.json')).items()}
except FileNotFoundError:
    out['gamma_sweep'] = None
out['deficient'] = {k: {kk: R[k].get(kk) for kk in ('n', 'n_in_LOCAL_E1', 'n_in_SEMI_E1_shell', 'n_outside', 'L_minus_U', 'L_outside_SEMI',
                                                     'profiles_outside_SEMI', 'endpoints_outside_SEMI', 'block_outside_SEMI')}
                    for k in R if k.startswith('deficient_')}
out['n'] = R['n']
out['forcing'] = R.get('forcing_basins')
out['bins_paths_full'] = [(r['bin'], r['n'], r.get('slack_med'), r.get('slack_max')) for r in R['bins_full']['paths'] if r.get('n')]
out['bins_paths_rob'] = [(r['bin'], r['n'], r.get('slack_med'), r.get('frac_c_gt_U')) for r in R['bins_rob']['paths'] if r.get('n')]
if 'bins_robg' in R:
    out['bins_paths_robg'] = [(r['bin'], r['n'], r.get('slack_med'), r.get('frac_c_gt_U')) for r in R['bins_robg']['paths'] if r.get('n')]
json.dump(out, open(DIR + '/runs/result_numbers.json', 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str)[:6000])


def fr(x, nd=3):
    return 'n/a' if x is None or x[0] is None else ('%.' + str(nd) + 'f') % x[0]


gate = ('chain coverage: frac(c>U | U<L<=U+0.02) = %s [c = b4 level 0 with general directions incl. exact critical directions + B1 bend; '
        'path records pop-weighted %s (n_eval %d), catalogue %s (%d), basins %s (%d)], frac(c>U | U<L<=U+0.05) = %s [catalogue %s (%d), basins %s (%d); '
        'path records all have L<U+0.0245] -- but c is also tight on 5%%-dilated basins (max slack 4.8e-4 while SAT slack 0.15), so this says no more than L>U; '
        'SAT-forceable chains (rob): %s / %s (paths, pop-weighted), %s / %s (catalogue), %s / %s (basins); gap-robust (robg, gamma=0.01): %s / %s (paths), %s (catalogue), %s (basins); '
        % (fr(out['full_0.02']['paths_weighted']), fr(out['full_0.02']['paths_weighted']), out['full_0.02']['paths_weighted'][1] if out['full_0.02']['paths_weighted'] else 0,
           fr(out['full_0.02']['catalogue']), out['full_0.02']['catalogue'][1], fr(out['full_0.02']['basins']), out['full_0.02']['basins'][1],
           fr(out['full_0.05']['catalogue']), fr(out['full_0.05']['catalogue']), out['full_0.05']['catalogue'][1], fr(out['full_0.05']['basins']), out['full_0.05']['basins'][1],
           fr(out['rob_0.02']['paths_weighted']), fr(out['rob_0.05']['paths_weighted']), fr(out['rob_0.02']['catalogue']), fr(out['rob_0.05']['catalogue']),
           fr(out['rob_0.02']['basins']), fr(out['rob_0.05']['basins']), fr(out['robg_0.02']['paths_weighted']), fr(out['robg_0.05']['paths_weighted']),
           fr(out['robg_0.05']['catalogue']), fr(out['robg_0.05']['basins'])))
open(DIR + '/runs/gate_numbers.txt', 'w').write(gate)
print('\nGATE PART:', gate)
