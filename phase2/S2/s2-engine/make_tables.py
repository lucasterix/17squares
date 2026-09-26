"""exact-tree table (all validation cases, incl. incomplete / invalid ones, flagged) -> results/exact_trees.md"""
import os, json, glob
HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
for f in sorted(glob.glob(os.path.join(HERE, 'results', 'n*.json'))):
    r = json.load(open(f))
    if 'nodes' not in r:
        continue
    c = r['counts']
    ctrl = r.get('negative_control') or {}
    if r.get('packing_found'):
        status = 'INVALID (packing found below s: s was only an upper bound)'
    elif not r['complete']:
        status = 'incomplete (node/time cap)'
    else:
        status = 'complete'
    ang = r['angles']
    ms = {}
    for a in ang:
        ms[a] = ms.get(a, 0) + 1
    prof = ' + '.join('%dx%g' % (v, k) for k, v in ms.items())
    rows.append((r['case'], prof, r['L'], r.get('s_prof'), r['nodes'], status, c.get('branch', 0), c.get('closed_fbbt', 0),
                 c.get('closed_prop', 0), c.get('closed_lp', 0), c.get('no_feasible_child', 0), c.get('packing', 0),
                 r.get('maxdepth'), r.get('cpu_s'), r.get('replay_mismatch'),
                 ('found %s nodes=%s L=%.6f overlap=%.1e' % (ctrl.get('found'), ctrl.get('nodes'), ctrl.get('L', 0), ctrl.get('overlap', float('nan')))) if ctrl else '-',
                 r.get('note', '')))
L = ['| case | profile (deg) | L | s_prof | nodes | status | branch | closed_fbbt | closed_prop | closed_lp | no_child | packing | maxdepth | CPU s | replay mism. | negative control (s+1e-3, fallback s+1e-2) |',
     '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
for w in rows:
    L.append('| %s | %s | %.9f | %s | %d | %s | %d | %d | %d | %d | %d | %d | %s | %.1f | %s | %s |' % (
        w[0], w[1], w[2], ('%.12f' % w[3]) if w[3] else '-', w[4], w[5], w[6], w[7], w[8], w[9], w[10], w[11], w[12], w[13] or 0, w[14], w[15]))
open(os.path.join(HERE, 'results', 'exact_trees.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
