"""cov.tex from runs/famcov_union.json, handover.tex from runs/handover/results.jsonl"""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); TEX = os.path.join(R, 'tex')
c = json.load(open(os.path.join(R, 'runs', 'famcov_union.json')))
t = c['union_inside/total by L-T']
rows = '; '.join('%s: %d/%d' % (k.replace('<', '$<$').replace('>=', '$\\ge$'), v[0], v[1]) for k, v in t.items())
open(os.path.join(TEX, 'cov.tex'), 'w').write(
    '\\paragraph{Family coverage (FLOAT).} sb1\'s 304 family configurations (\\texttt{sb1-chart/data/family.json}) were tested '
    'with sb1\'s gauge (\\texttt{code/famcov2.py}), where inside means inside at least one certified layer. By $L-T$ bins: ' + rows +
    '. Per layer: ' + ', '.join('%s %d' % (k.replace('spec_', '').replace('.json', '').replace('_', '\\_'), v) for k, v in c['per_layer_inside'].items()) + '.\n')
hs = [json.loads(l) for l in open(os.path.join(R, 'runs', 'handover', 'results.jsonl')) if l.startswith('{"case"')]
lines = ['\\paragraph{Handover tests} (\\texttt{code/handover\\_tests.py}; nodes are FLOAT configurations boxed by $\\pm0.02$ and $\\pm0.3^\\circ$).']
lines.append('\\begin{center}\\small\\begin{tabular}{llll}\\toprule case & expected & verdict & as expected\\\\\\midrule')
for h in hs:
    exp = {0: 'PASS', 1: 'FAIL', None: 'info'}[h['expect']]
    ver = 'PASS' if h['exit'] == 0 else 'FAIL'
    lines.append('%s & %s & %s & %s\\\\' % (h['case'].replace('_', '\\_'), exp, ver, {True: 'yes', False: 'NO', None: '--'}[h['ok']]))
lines.append('\\bottomrule\\end{tabular}\\end{center}')
open(os.path.join(TEX, 'handover.tex'), 'w').write('\n'.join(lines) + '\n')
print('ok')
# NC summary over all layers
import glob
rows = []
tot = [0, 0]
for d in sorted(glob.glob(os.path.join(R, 'runs', 'nc_v*'))):
    f = os.path.join(d, 'nc_results.json')
    if not os.path.exists(f):
        continue
    r = json.load(open(f)); ok = sum(1 for x in r if x['ok'])
    tot[0] += ok; tot[1] += len(r)
    rows.append('%s: %d/%d' % (os.path.basename(d).replace('nc_', '').replace('_', '\\_'), ok, len(r)))
open(os.path.join(TEX, 'nc_all.tex'), 'w').write('\\paragraph{Controls on all layers.}\\label{sec:ncall} Per layer (15 controls each): ' +
    '; '.join(rows) + '. Total %d/%d as expected.\n' % (tot[0], tot[1]))
# interface study table
fn = os.path.join(R, 'runs', 'famnodes_all.jsonl')
if os.path.exists(fn):
    L = ['\\begin{center}\\small\\begin{tabular}{llll}\\toprule cell width $W$ & angle grid offset & passed/nodes & by layer\\\\\\midrule']
    for l in open(fn):
        r = json.loads(l)
        L.append('%s & %s$^\\circ$ & %d/%d & %s\\\\' % (r['W'], r.get('angle_grid_offset_deg', 0), r['pass'], r['n'],
                 ', '.join('%s %d' % (k.replace('spec_', '').replace('.json', ''), v) for k, v in r['by_layer'].items())))
    L.append('\\bottomrule\\end{tabular}\\end{center}')
    open(os.path.join(TEX, 'famnodes.tex'), 'w').write('\n'.join(L) + '\n')
print('ok2')
