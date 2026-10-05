"""generate tex inputs from run artefacts. usage: gen_tex.py LAYER_IDS (e.g. v3 v6 v5 v7)"""
import json, os, sys, re, hashlib
from fractions import Fraction as F
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..'); TEX = os.path.join(R, 'tex')
DEG = F(314159265358979, 18000000000000000)
NAMES = {'v3': 'A', 'v6': 'C', 'v5': 'B', 'v7': 'D', 'v8': 'E', 'v9': 'F'}
layers = sys.argv[1:]


def fdeg(x):
    v = F(x) / DEG
    return ('%g' % float(v))


def ffr(x):
    v = F(x)
    return str(v) if v.denominator <= 1000 else '%.4g' % float(v)


rows_def = []; rows_res = []; tot_leaves = 0; tot_cpu = 0.0
for L in layers:
    sp = json.load(open(os.path.join(R, 'data', 'spec_%s.json' % L)))
    runs = [json.loads(l) for l in open(os.path.join(R, 'runs', 'prod_%s.jsonl' % L))]
    leaves = sum(r['stats']['leaves'] for r in runs); opn = sum(r['stats']['open'] for r in runs)
    cpu = sum(r['stats']['cpu'] for r in runs); cells = sum(r['stats']['cells'] for r in runs)
    chk = open(os.path.join(R, 'logs', 'check_%s.log' % L)).read()
    m = re.search(r'\{"manifest".*\}', chk); cj = json.loads(m.group(0)) if m else {}
    ex = re.search(r'EXIT=(\d+)', chk); ex = ex.group(1) if ex else '?'
    ut = re.search(r'user ([0-9.]+)', chk); ut = float(ut.group(1)) if ut else 0.0
    tot_leaves += leaves; tot_cpu += cpu + ut
    rows_def.append('%s & %s & $%s\\,\\DEG$ & $[%s,%s]\\,\\DEG$ & $[%s,%s]$ & $[%s,%s]$ & $[%s,%s]$\\\\' % (
        NAMES[L], ffr(sp['rp']), fdeg(sp['ra']), fdeg(sp['beta_range'][0]), fdeg(sp['beta_range'][1]),
        ffr(sp['s14_range'][0]), ffr(sp['s14_range'][1]), ffr(sp['s4_range'][0]), ffr(sp['s4_range'][1]),
        ffr(sp['s16_range'][0]), ffr(sp['s16_range'][1])))
    rows_res.append('%s & %d & %d & %d & %d & %d/%d & %s & %.0f & %.0f\\\\' % (
        NAMES[L], len(runs), cells, leaves, opn, cj.get('chain_checked') or 0, cj.get('leaves_checked') or 0, ex, cpu, ut))
open(os.path.join(TEX, 'layers_def.tex'), 'w').write(r'''
\begin{table}[h]\centering\small
\begin{tabular}{lllllll}\toprule
layer & $r_p$ & $r_a$ & $I_\beta$ & $I_{14}$ & $I_4$ & $I_{16}$\\\midrule
''' + '\n'.join(rows_def) + r'''
\bottomrule\end{tabular}
\caption{Certified chart layers $\mathcal C_X=\mathcal C(r_p,r_a;I_\beta,I_{14},I_4,I_{16})$. Angles are in units of $\DEG$
($\approx$ degrees); the specifications are in \texttt{data/spec\_v*.json} as exact rationals in radians.}\label{tab:layers}
\end{table}
''')
res = r'''\section{Certificates and verification}
\begin{table}[h]\centering\small
\begin{tabular}{lrrrrrrrr}\toprule
layer & roots & cells & leaves & open & check\_chain ok/leaves & check\_cover exit & producer CPU-s & checker CPU-s\\\midrule
''' + '\n'.join(rows_res) + r'''
\bottomrule\end{tabular}
\caption{Production (\texttt{code/prod.py}: adaptive binary parameter trees over the root cells, g10 \texttt{window\_chain}
with per-cell budget) and verification (\texttt{code/check\_cover.py}, which calls \texttt{check2/check\_chain.py} on every
leaf, SHA-256 bound).}
\end{table}
'''
res += open(os.path.join(TEX, 'static_results.tex')).read()
open(os.path.join(TEX, 'results.tex'), 'w').write(res)
open(os.path.join(TEX, 'status.tex'), 'w').write(open(os.path.join(TEX, 'static_status.tex')).read())
open(os.path.join(TEX, 'files.tex'), 'w').write(open(os.path.join(TEX, 'static_files.tex')).read())
print('ok', tot_leaves, round(tot_cpu))
