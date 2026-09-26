"""TikZ figures of the best witness per violation class (from runs/camp*.jsonl) plus E1-derived certificates.
Writes tex/figs.tex (a figure environment with subfigures as minipages)."""
import json, glob, math
from fractions import Fraction as F
from tikz_fig import tikz

U = 4.675530093604551
best = {}
for fn in sorted(glob.glob('../runs/camp*.jsonl')):
    for l in open(fn):
        r = json.loads(l)
        if r.get('L') is None or 'cls' not in r:
            continue
        k = '%s:%s' % (r['cls'], ':'.join('%g' % p for p in r['P']))
        if k not in best or r['L'] < best[k]['L']:
            best[k] = r
want = [k for k in ('corner:10:0.5', 'wall:2:5:0.1', 'band:6:30:3', 'cpoint:20:0', 'frame:10:45.01:0.2',
                    'frame:8:10:0.2', 'band:10:30:2') if k in best]


def cert_X(fn):
    c = json.load(open(fn))
    X = []
    sq = [[float(F(a)), float(F(b)), float(F(u))] for a, b, u in c['squares']]
    X = [s[0] for s in sq] + [s[1] for s in sq] + [2 * math.atan(s[2]) for s in sq]
    return X, float(F(c['L']))


out = ['\\begin{figure}[p]\\centering']
items = [(k, best[k]['X'], best[k]['L']) for k in want]
try:
    X, L = cert_X('../certs/cert_corner_vacated_0105_belowV.json')
    items.insert(0, ('E1 variant, corner vacated (Thm 1)', X, L))
except Exception:
    pass
for n, (k, X, L) in enumerate(items):
    out.append('\\begin{minipage}{0.32\\textwidth}\\centering')
    out.append(tikz(X, L, 0.62))
    out.append('\\\\[-1pt]{\\scriptsize %s\\\\ $L=%.6f$ ($U+%.4f$)}' % (k.replace('_', '\\_'), L, L - U))
    out.append('\\end{minipage}' + ('\\hfill' if n % 3 != 2 else '\\\\[6pt]'))
out.append('\\caption{Best FLOAT witnesses of violation classes (grey: tilt $\\le10^\\circ$, light blue: $10^\\circ$--$30^\\circ$, '
           'blue: $\\ge30^\\circ$; numbers are unsigned tilts in degrees).}\\label{fig:wit}')
out.append('\\end{figure}')
open('../tex/figs.tex', 'w').write('\n'.join(out) + '\n')
print('figures:', [i[0] for i in items])
