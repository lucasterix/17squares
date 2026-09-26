"""markdown tables for RESULT.md from results/real_*.json, results/instr_summary.json, results/est17_*.json"""
import json, glob, os, sys
import numpy as np
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(G, 'code'))
from cases33 import CASES33
VARS = ['fplus_B', 'p_B', 'fplus_p_B', 'fplus_pcs3_B', 'fplus_pcs_B', 'gplus_B', 'h', 'fplus_gplus_pcs3_B', 'fplus_pcs3_B_h']
real = {}
for f in glob.glob(os.path.join(G, 'results', 'real_*_n*.json')):
    r = json.load(open(f))
    real[(r['var'], r['case'])] = r
instr = {}
for c in CASES33:
    f = os.path.join(G, 'results', 'instr_%s_f0-f-fg-g.json' % c)
    if os.path.exists(f):
        instr[c] = json.load(open(f))
big = [c for c in CASES33 if c in instr and instr[c]['nodes'] >= 1000]
vs = [v for v in VARS if any((v, c) in real for c in CASES33)]
hdr = '| tree | base nodes | f (closure) | g (closure) | ' + ' | '.join(vs) + ' |'
L = [hdr, '|' + '---|' * (4 + len(vs))]
for c in big:
    row = '| %s | %d | %.2f | %.3f |' % (c, instr[c]['nodes'], instr[c]['combos']['f']['factor'], instr[c]['combos']['g']['factor'])
    for v in vs:
        r = real.get((v, c))
        row += (' %.2f |' % r['factor']) if r else ' - |'
    L.append(row)
# geomeans
row = '| geomean (%d trees >= 1e3) | | %.2f | %.3f |' % (len(big), np.exp(np.mean([np.log(instr[c]['combos']['f']['factor']) for c in big])),
                                                     np.exp(np.mean([np.log(instr[c]['combos']['g']['factor']) for c in big])))
for v in vs:
    fs = [real[(v, c)]['factor'] for c in big if (v, c) in real]
    row += (' %.2f (%d) |' % (np.exp(np.mean(np.log(fs))), len(fs))) if fs else ' - |'
L.append(row)
row = '| median ms/node (trees >= 1e3) | %.3f | +%.3f | +%.3f |' % (np.median([instr[c]['base_ms_per_node'] for c in big]),
                                                               np.median([instr[c]['test_ms_per_eval']['f'] for c in big]),
                                                               np.median([instr[c]['test_ms_per_eval']['g'] for c in big]))
for v in vs:
    ms = [real[(v, c)]['ms_per_node'] for c in big if (v, c) in real]
    row += (' %.3f |' % np.median(ms)) if ms else ' - |'
L.append(row)
row = '| CPU speedup geomean | | | |'
for v in vs:
    sp = [real[(v, c)]['base_cpu_s'] / max(real[(v, c)]['cpu_s'], 1e-3) for c in big if (v, c) in real]
    row += (' %.2f |' % np.exp(np.mean(np.log(sp)))) if sp else ' - |'
L.append(row)
row = '| controls ok (all 33) | | | |'
for v in vs:
    ok = sum(1 for c in CASES33 if (v, c) in real and real[(v, c)].get('negative_control', {}).get('ok'))
    nn = sum(1 for c in CASES33 if (v, c) in real and 'negative_control' in real[(v, c)])
    row += ' %d/%d |' % (ok, nn)
L.append(row)
open(os.path.join(G, 'results', 'table_validation.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
# n=17
E = []
for f in sorted(glob.glob(os.path.join(G, 'results', 'est17_*.json'))):
    r = json.load(open(f))
    reps = r['repeats']
    E.append('| %s | %s | %d x %d | %s | %s | %s | %.2e | %.3f | %.1f | %s |' % (
        r['profile'], r['var'], r['N'], r['R'], ', '.join('%.2e' % x['mean'] for x in reps),
        ', '.join('%.2f' % x['relvar_over_N'] for x in reps), ', '.join('%.2f' % x['max_share'] for x in reps),
        r['markov_nogo_lower'], np.median([x['ms_per_node'] for x in reps]), np.mean([x['mean_depth'] for x in reps]),
        'yes' if r['all_validated'] else 'NO'))
if E:
    H = ['| profile | variant | N x R | repeat means | sample relvar/N | max share | Markov lower (min/2) | ms/node | mean depth | validated (all relvar/N<0.1) |', '|' + '---|' * 10]
    open(os.path.join(G, 'results', 'table_n17.md'), 'w').write('\n'.join(H + E) + '\n')
    print('\n'.join(H + E))
