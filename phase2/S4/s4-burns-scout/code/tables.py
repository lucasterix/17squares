"""Collects the FLOAT numbers from runs/*.json into LaTeX tables (tex/tables_auto.tex) and a text summary."""
import json, os
R = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/'
cells = json.load(open(R + 'scan_dirs_cells.json'))['dirs']
noc = json.load(open(R + 'scan_dirs_nocells.json'))['dirs']
dev = json.load(open(R + 'devbound_dirs.json'))['dirs']
rel = json.load(open(R + 'relax_tests.json'))
order = [14, 1, 4, 11, 10, 3, 6, 8, 9, 13, 16]
def w(d):
    x = d['window_deg']
    return r'$\ge11.46$' if x >= 11.45 else '%.3f' % x
lines = [r'\begin{center}\begin{tabular}{r|rrrr|rr|rr}\toprule',
         r'& \multicolumn{4}{c|}{LP with cells} & \multicolumn{2}{c|}{LP, no cells} & \multicolumn{2}{c}{explicit (Prop.~\ref{prop:dev})}\\',
         r'sq & rate$^+$ & rate$^-$ & $W^+$ & $W^-$ & $W^+$ & $W^-$ & $W^+$ & $W^-$\\\midrule']
txt = []
for q in order:
    cp, cm = cells['%d+' % q], cells['%d-' % q]
    np_, nm = noc['%d+' % q], noc['%d-' % q]
    dp, dm = dev['%d+' % q], dev['%d-' % q]
    lines.append('%d & %+.3f & %+.3f & %s & %s & %s & %s & %s & %s\\\\' % (
        q, cp['rate_0.0001'], cm['rate_0.0001'], w(cp), w(cm), w(np_), w(nm), w(dp), w(dm)))
    txt.append('sq %2d: LP+cells rate %+.3f/%+.3f W %s/%s | nocells W %s/%s | explicit W %s/%s' % (
        q, cp['rate_0.0001'], cm['rate_0.0001'], w(cp), w(cm), w(np_), w(nm), w(dp), w(dm)))
lines.append(r'\bottomrule\end{tabular}\end{center}')
rl = [r'\begin{center}\begin{tabular}{lll}\toprule hypothesis dropped & $\min_b$ LP (relaxation) & verdict\\\midrule']
for k, v in rel['links'].items():
    rl.append(r'%s & %.9f (at $b=%.3f^\circ$) & %s\\' % (k, v['min_L'], v['at_b_deg'], 'load-bearing' if v['below_U'] else 'not needed for $L>U$'))
for k, v in rel['angles'].items():
    rl.append(r'angle of $S_{%s}$ free in $[-45^\circ,45^\circ]$ & %.9f (at $\delta=%+.1f^\circ$) & %s\\' % (
        k, v['min_L'], v['at_delta_deg'], 'load-bearing' if v['below_U'] else 'not needed for $L>U$'))
rl.append(r'\bottomrule\end{tabular}\end{center}')
T = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/tex/'
open(T + 'tables_auto.tex', 'w').write('\n'.join(lines) + '\n')
open(T + 'tables_relax.tex', 'w').write('\n'.join(rl) + '\n')
print('\n'.join(txt))

# common box table
bx = [r'\begin{center}\begin{tabular}{llll}\toprule bound & $w$ (deg) & worst $\min_bG$ found & vs $U$\\\midrule']
if os.path.exists(R + 'common_box_uniform.json'):
    for st in json.load(open(R + 'common_box_uniform.json'))['steps']:
        bx.append(r'LP (bisection) & %.4f & %.10f & %s\\' % (st['x'], st['worst'], r'$\ge$' if st['ok'] else '$<$'))
if os.path.exists(R + 'common_box_check.json'):
    for st in json.load(open(R + 'common_box_check.json'))['results']:
        bx.append(r'LP (re-check, full enum.) & %.4f & %.10f & %s\\' % (st['w_deg'], min(st['worst_greedy'], st['worst_full']), r'$\ge$' if st['ok'] else '$<$'))
if os.path.exists(R + 'common_box_dev.json'):
    d = json.load(open(R + 'common_box_dev.json'))
    for st in d['steps']:
        bx.append(r'explicit (Prop.~\ref{prop:dev}) & %.4f & %.10f & %s\\' % (st['w_deg'], st['worst'], r'$\ge$' if st['ok'] else '$<$'))
bx.append(r'\bottomrule\end{tabular}\end{center}')
open(T + 'tables_box.tex', 'w').write('\n'.join(bx) + '\n')
