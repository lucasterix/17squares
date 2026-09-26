"""LaTeX table of the Route-C float simulations (sampled subtrees, runs/bb_sample_*.json) -> tex/tables_bb.tex."""
import json, glob, os
R = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/'
T = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/tex/'
U = 4.675530093604550951634
rows = [r'\begin{table}[h]\caption{Float simulation of the Route-C branch and bound in tree coordinates '
        r'(\lab{FLOAT}; complete subtrees of sampled initial nodes '
        r'$b$-slab $\times$ orthant, \texttt{code/bb\_tree\_sample.py}, \texttt{runs/bb\_sample\_*.json}). '
        r'Per slab of width $0.25^\circ$: mean and maximum number of nodes per orthant, mean branch tests per '
        r'orthant, smallest accepted node bound minus $U$. Slabs where every sampled orthant closed at its root node '
        r'(pocket on $[45^\circ,49^\circ]$, chain on $[51^\circ,58^\circ]$) are omitted.}\label{tab:bb}',
        r'\begin{center}\small\begin{tabular}{lllrrrrr}\toprule',
        r'sub-word (orthants) & $w_{\rm rel}=w_{\rm fr}$ & $b$-slab (deg) & samples & mean nodes & max & mean tests & min pass$-U$\\\midrule']
seen = []
for fn in sorted(glob.glob(R + 'bb_sample_*.json')):
    d = json.load(open(fn))
    if d['w_rel_deg'] >= 0.5:
        continue          # negative-control runs are reported in the text
    for s in d['slabs']:
        if s['max_nodes'] == 1:
            continue          # one node per orthant in every sample: omitted (see caption)
        rows.append(r'%s (%d) & $%.2f^\circ$ & $[%.2f,%.2f]$ & %d & %.1f & %d & %.1f & %.1e\\' % (
            d['mode'], d['n_orthants'], d['w_rel_deg'], s['b_deg'][0], s['b_deg'][1], len(s['subtrees']), s['mean_nodes'],
            s['max_nodes'], s['mean_tests'], s['min_pass_minus_U']))
    rows.append(r'\midrule')
    print(os.path.basename(fn), 'est nodes %.0f tests %.0f ms/test %.2f est float cpu %.0f s complete %s below %s cpu %.0f' % (
        d['est_total_nodes'], d['est_total_tests'], d['ms_per_test'], d['est_total_float_cpu_s'], d['all_complete'],
        d['any_below_U'], d['cpu_s']))
if rows[-1] == r'\midrule':
    rows.pop()
rows += [r'\bottomrule\end{tabular}\end{center}', r'\end{table}']
open(T + 'tables_bb.tex', 'w').write('\n'.join(rows) + '\n')
