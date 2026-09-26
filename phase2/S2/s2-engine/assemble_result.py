"""RESULT.md = RESULT_template.md with generated tables and the hand-written blocks of result_text.json"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(HERE, 'RESULT_template.md')).read()
V = json.load(open(os.path.join(HERE, 'results', 'validation_table.json')))
rows = V['rows']
rep = {}
rep['TREETABLE'] = open(os.path.join(HERE, 'results', 'exact_trees.md')).read()
rep['VALTABLE'] = ('Columns: relvar is exact; E[path] is the expected number of nodes on one dive; Knuth and SS ratios are estimate/exact over R = %d repeats; "sample relvar / exact" is the median over repeats of the relvar estimated from the N dives themselves, divided by the exact relvar (the wave-1 regime diagnostic).\n\n' % V['R']
                   + open(os.path.join(HERE, 'results', 'validation_table.md')).read())
cl = ['| relvar/N bin | estimator | #(tree,N) points | median of the median ratios | range of median ratios | worst q10 | worst q90 |', '|---|---|---|---|---|---|---|']
for c in V['curve']:
    cl.append('| [%g, %g) | %s | %d | %.3f | [%.3f, %.3f] | %.3f | %.3f |' % (c['x_lo'], c['x_hi'] if c['x_hi'] < 1e8 else float('inf'), c['estimator'], c['npts'], c['median_of_medians'], c['min_median'], c['max_median'], c['min_q10'], c['max_q90']))
rep['CURVE'] = 'Only trees with at least 100 nodes are used. Each point is one tree at one N, with its R = %d repeats.\n\n' % V['R'] + '\n'.join(cl)
rep['TREND'] = '; '.join('%s: a = %.2f, b = %.2f (%d trees)' % (k, v['slope'], v['intercept'], v['npts']) for k, v in V['trend'].items())
rep['NTREES'] = str(len(rows))
rep['TMAX'] = '{:,}'.format(max(w['nodes'] for w in rows)).replace(',', ' ')
lp = os.path.join(HERE, 'results', 'livecheck.json')
if os.path.exists(lp):
    LC = json.load(open(lp))
    ll = ['| tree | exact nodes | exact relvar | live ratios (R = 3, N = 1e4) | live sample relvar | ms/dive (CPU) |', '|---|---|---|---|---|---|']
    relv = {w['case']: w['relvar'] for w in rows}
    for c in LC:
        ll.append('| %s | %d | %.3g | %s | %s | %.2f |' % (c['case'], c['exact'], relv.get(c['case'], float('nan')),
                  ', '.join('%.3f' % r['ratio'] for r in c['reps']), ', '.join('%.0f' % r['sample_relvar'] for r in c['reps']),
                  sum(r['ms_per_dive'] for r in c['reps']) / len(c['reps'])))
    rep['LIVE'] = '\n'.join(ll)
else:
    rep['LIVE'] = '(not run)'
tl = []
for fn in ('timing.json', 'timing_failfirst_viol.json'):
    for r in json.load(open(os.path.join(HERE, 'results', fn))):
        if r['box'] != 'fbbt':
            continue
        tl.append('| %s | %d | %.6f | %s | %.3f | %.2f | %.2f | %.1f |' % (r['profile'], r['n'], r['L'], r.get('branch', 'failfirst'),
                  r['ms_per_node_cpu'], r['lp_per_node'], r['ms_per_dive_cpu'], r['dive_len_mean']))
rep['TIMING'] = '\n'.join(tl)
txt = json.load(open(os.path.join(HERE, 'result_text.json')))
rep.update(txt)
for k, v in rep.items():
    t = t.replace('{{%s}}' % k, v)
open(os.path.join(HERE, 'RESULT.md'), 'w').write(t)
left = [s for s in t.split('{{')[1:]]
print('RESULT.md written; unresolved placeholders:', [s.split('}}')[0] for s in left])
