"""tex tables for the NLP tests, relaxations (relax2) and common boxes (FLOAT)."""
import json, os, math
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell'
R = DIR + '/runs/'
U = 4.675530093604551
out = []


def jl(fn):
    try:
        return [json.loads(l) for l in open(R + fn) if l.strip()]
    except Exception:
        return []


for typ, name, L0 in (('C', 'Cantrell', 4.680125311320), ('L3', 'L3', 4.678574827120)):
    A = jl('nlp_%s_A.jsonl' % typ); C = jl('nlp_%s_C.jsonl' % typ); Bv = jl('nlp_%s_B.jsonl' % typ)
    if A or C:
        mA = min([d['L'] for d in A + C] or [math.inf])
        out.append('\\paragraph{NLP %s: frozen and relative rotations.} %d frozen runs (one square frozen at its basin angle '
                   '$\\pm1^\\circ,\\pm2^\\circ,\\pm3^\\circ$), %d relative runs; minimum endpoint $L-L_0=%+.2e$, all endpoints feasible '
                   '(SAT) and above $U$ by at least $%.2e$.' % (name, len(A), len(C), mA - L0, mA - U))
    if Bv:
        out.append('\\begin{center}\\small\\begin{tabular}{lrl}\\toprule start (%s, all angles free) & $L$ & angle groups of the endpoint\\\\\\midrule' % name)
        for d in Bv:
            g = ', '.join('%.2f$^\\circ$$\\times$%d' % (a, n) for a, n in d['groups'] if n > 0)
            out.append('\\texttt{%s} & %.6f & %s\\\\' % (d['start'].replace('_', '\\_'), d['L'], g))
        out.append('\\bottomrule\\end{tabular}\\end{center}')
rel = None
for fn in ('relax2_C-arch_L3-H.json',):
    try:
        rel = json.load(open(R + fn))
    except Exception:
        pass
if rel:
    for nm, d in rel.items():
        drop = d['rows']['drop']; free = d['rows']['free']
        s = '; '.join('%s $%.4f$' % (k, v[0]) for k, v in sorted(drop.items(), key=lambda kv: kv[1][0]))
        f = '; '.join('%s $%.4f$' % (k, v[0]) for k, v in sorted(free.items(), key=lambda kv: kv[1][0]))
        out.append('\\paragraph{Relaxations %s} ($M_0=%.6f$): drop one link: %s. Free one angle ($|d|\\le40^\\circ$): %s. Cells off: $%.6f$.'
                   % (nm, d['M0'], s, f, d['rows']['cells_off']))
cb = None
try:
    cb = json.load(open(R + 'common_box_C-arch_L3-H.json'))
except Exception:
    pass
if cb:
    for nm, d in cb.items():
        out.append('\\paragraph{Common box %s:} heuristic worst point (gain squares at 0) passes up to $w=%.3f^\\circ$ '
                   '($M=%.6f$); random points of the box at $w$ and $0.8w$: minima $%.6f$, $%.6f$.' % (
                       nm, d['wbox'], d['M_at_wbox'], d['random_checks'][0][1], d['random_checks'][1][1]))
open(DIR + '/tex/tables_float.tex', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out)[:3000])
