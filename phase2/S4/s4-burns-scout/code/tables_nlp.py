"""LaTeX tables of the full-NLP tests (runs/nlp_A.jsonl, nlp_B.jsonl, nlp_C.jsonl) -> tex/tables_nlp.tex."""
import json, os
R = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/runs/'
LB = 4.67764829496513302
out = []
def load(n):
    p = R + 'nlp_%s.jsonl' % n
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []
A, B, C = load('A'), load('B'), load('C')
if A:
    out.append(r'\begin{center}\small\begin{tabular}{rrrl}\toprule square & $\delta$ (deg, absolute) & $L-L_B$ & feasible\\\midrule')
    for d in A:
        out.append(r'%d & %+.2f & %+.3e & %s\\' % (d['square'], d['delta_deg'], d['L_minus_LB'], 'yes' if d['feasible'] else 'no'))
    out.append(r'\bottomrule\end{tabular}\end{center}')
if C:
    out.append(r'\begin{center}\small\begin{tabular}{rrrrl}\toprule square & ref & $\delta$ (deg, relative) & $L-L_B$ & feasible\\\midrule')
    for d in C:
        out.append(r'%d & %d & %+.2f & %+.3e & %s\\' % (d['square'], d['ref'], d['delta_deg'], d['L_minus_LB'], 'yes' if d['feasible'] else 'no'))
    out.append(r'\bottomrule\end{tabular}\end{center}')
if B:
    out.append(r'\begin{center}\small\begin{tabular}{lrrl}\toprule start (type violated) & $L$ & $L-L_B$ & feasible\\\midrule')
    for d in B:
        out.append(r'\texttt{%s} & %.10f & %+.3e & %s\\' % (d['start'].replace('_', r'\_'), d['L'], d['L_minus_LB'], 'yes' if d['feasible'] else 'no'))
    out.append(r'\bottomrule\end{tabular}\end{center}')
open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s4-burns-scout/tex/tables_nlp.tex', 'w').write('\n'.join(out) + '\n')
mins = [(d['L_minus_LB'], d.get('square', d.get('start')), d.get('delta_deg')) for d in A + B + C if d['feasible']]
print('n A/B/C =', len(A), len(B), len(C), ' min L-LB over feasible endpoints:', min(mins) if mins else None)
print('any L < U:', any(d['L_minus_U'] < -1e-9 and d['feasible'] for d in A + B + C))
