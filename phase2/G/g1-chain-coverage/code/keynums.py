"""print the key numbers for RESULT.md / gate report from runs/final_summary.json."""
import json
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
R = json.load(open(DIR + '/runs/final_summary.json'))


def g(*ks):
    x = R
    for k in ks:
        if x is None:
            return None
        x = x.get(k) if isinstance(x, dict) else None
    return x


print('n:', R['n'])
for gram in ('full', 'rob', 'robg', 'robx'):
    for eps in ('0.02', '0.05'):
        w = g('covw_' + gram, eps)
        c = g('cov_%s_%s' % (gram, eps))
        print('%-5s eps %s  paths weighted %s (pop %s) | raw paths %s | cat %s | basins %s | paths outside LOCAL %s | outside SEMI %s' % (
            gram, eps, None if w is None else round(w['frac_weighted'], 4) if w['frac_weighted'] is not None else None,
            None if w is None else w['pop_covered'],
            c and c.get('paths'), c and c.get('catalogue'), c and c.get('basins'), c and c.get('paths_outside_LOCAL_E1'), c and c.get('paths_outside_SEMI_E1')))
for gram in ('full', 'rob', 'robg'):
    for nm in ('paths', 'catalogue', 'basins'):
        d = g('deficient_%s_%s' % (gram, nm))
        if d:
            print('deficient %s %s: n %d local %d semi %d out %d; L %s; profiles_out %s; endpoints_out %s' % (
                gram, nm, d['n'], d['n_in_LOCAL_E1'], d['n_in_SEMI_E1_shell'], d['n_outside'], d.get('L_minus_U'),
                d.get('profiles_outside_SEMI'), d.get('endpoints_outside_SEMI')))
print('box_absolute', R.get('box_absolute'))
print('box_type_basins', R.get('box_type_basins'))
print('box_type_paths', R.get('box_type_paths'))
print('box_type_paths_bins', R.get('box_type_paths_bins'))
print('box_type_all', R.get('box_type_all'))
print('forcing', R.get('forcing_basins'))
print('per_chain', R.get('per_chain_outside_LOCAL_full'), R.get('per_chain_outside_LOCAL_rob'))
for gram in ('full', 'rob', 'robg'):
    b = g('bins_' + gram, 'paths')
    if b:
        print('bins paths', gram, [(r['bin'], r['n'], r.get('slack_med') and round(r['slack_med'], 7), r.get('frac_c_gt_U') and round(r['frac_c_gt_U'], 3)) for r in b if r.get('n')])
