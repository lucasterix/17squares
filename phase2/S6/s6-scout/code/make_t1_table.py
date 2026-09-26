"""summarise runs/t1_class.jsonl into tex/t1_table.tex and runs/t1_summary.json (FLOAT)."""
import json, collections, math
D = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S6/s6-scout'
U = 4.675530093604550951634
CROSS = 4 + 1 / math.sqrt(2)
rows = [json.loads(l) for l in open(D + '/runs/t1_class.jsonl')] + [json.loads(l) for l in open(D + '/runs/t1_class_extra.jsonl')]
by = collections.defaultdict(list)
cpu = collections.defaultdict(float)
for r in rows:
    if r.get('kind') in ('spec_done', 'error'):
        continue
    cpu[r['spec']] += r.get('cpu_s', 0) or 0
    if r.get('L') is None:
        continue
    by[r['spec']].append(r)
summ = []
for spec, v in by.items():
    a, m = spec.split(':')[0], spec.split(':')[1]
    v.sort(key=lambda r: r['L'])
    best = v[0]
    noncross = [r for r in v if r['L'] > CROSS + 1e-7]
    below = [r for r in v if r['L'] < CROSS - 1e-7]
    s = dict(spec=spec, alpha=float(a), m=int(m), chains=len(v), seed_chains=sum(1 for r in v if r['kind'] == 'seed'),
             blind_chains=sum(1 for r in v if r['kind'] == 'blind'), best_L=best['L'], best_kind=best['kind'],
             best_tau=best['tau_sorted'][:8], n_at_cross=sum(1 for r in v if abs(r['L'] - CROSS) < 1e-7),
             n_below_cross=len(below), best_noncross=(noncross[0]['L'] if noncross else None),
             best_noncross_tau=(noncross[0]['tau_sorted'][:8] if noncross else None), cpu_s=round(cpu[spec], 1),
             margin_over_U=best['L'] - U)
    summ.append(s)
summ.sort(key=lambda s: (s['m'] != 6, -s['alpha'], -s['m']))
json.dump(summ, open(D + '/runs/t1_summary.json', 'w'), indent=1)
lines = [r'\begin{tabular}{rrrrlrl}', r'\toprule',
         r'$\alpha$ & $m$ & chains (seed/blind) & class min & attained by & next level & margin over $U$\\', r'\midrule']
for s in summ:
    att = 'cross' if abs(s['best_L'] - CROSS) < 1e-7 else ('E1-derived$^{a}$' if s['alpha'] == 30.0 else 'Burns, 1 clamped$^{c}$')
    nx = ('%.6f' % s['best_noncross']) if s['best_noncross'] else '--'
    if s['alpha'] == 25.0 and s['m'] == 5 and s['best_noncross'] and s['best_noncross'] < 4.708:
        nx += '$^{b}$'
    lines.append(r'%g$^\circ$ & %d & %d (%d/%d) & %.9f & %s & %s & %.5f\\' % (
        s['alpha'], s['m'], s['chains'], s['seed_chains'], s['blind_chains'], s['best_L'], att, nx, s['margin_over_U']))
lines += [r'\bottomrule', r'\end{tabular}']
open(D + '/tex/t1_table.tex', 'w').write('\n'.join(lines) + '\n')
for s in summ:
    print(s)
