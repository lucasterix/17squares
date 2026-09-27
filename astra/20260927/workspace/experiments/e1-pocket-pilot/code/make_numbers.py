"""Generate tex/numbers.tex and tex/sec_results.tex from checker inputs + checker logs + summary json."""
import sys, json, re
from fractions import Fraction as F
root = '/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/E/le5a-e1-angular'
S = json.load(open(root + '/data/summary.json'))
def checker_results(logpath):
    res = {}
    for l in open(logpath):
        m = re.match(r"tile (\[.*?\]) (claim|noclaim) (OK|FAIL) (.*)", l.strip())
        if m: res[m.group(1)] = (m.group(2), m.group(3), m.group(4))
    return res
def fmt(x): return '%.4f' % x
tiles = []
for cin, clog in S['tree_files']:
    L = [json.loads(l) for l in open(root + '/' + cin)]
    cr = checker_results(root + '/' + clog)
    for r in L[1:]:
        key = str(r['tile']).replace('"', "'")
        tiles.append((r, cr.get(key)))
ver = [(r, c) for r, c in tiles if c and c[0] == 'claim' and c[1] == 'OK']
nloc = [(r, c) for r, c in ver if c[2].startswith('LOCALISED')]
nemp = [(r, c) for r, c in ver if c[2].startswith('EMPTY')]
wcore = max(float(c[2].split()[-1]) for r, c in nloc)
M = {}
M['WMAIN'] = S['wmain']; M['WRATIO'] = S['wratio']; M['NTILES'] = str(len(ver)); M['NEMPTY'] = str(len(nemp))
M['NLOC'] = str(len(nloc)); M['WCORE'] = '%.4f' % (wcore + 5e-5)
M['EPSABS'] = S['epsabs']; M['EPSABSRAD'] = S['epsabsrad']; M['EXTRAABS'] = S.get('extraabs', '')
with open(root + '/tex/numbers.tex', 'w') as fo:
    for k, v in M.items():
        fo.write('\\newcommand{\\%s}{%s}\n' % (k, v))
# tile map: rows theta offsets, columns phi7 offsets (first pass grid) + sub-tiles listed
out = []
out.append('\\subsection{Certified tiles}\\label{sec:tiles}')
out.append('Tiles are $(\\theta,\\varphi_7)$-rectangles $[c_\\theta\\pm a]\\times[c_7\\pm a]$ (degrees) with $c_\\theta=\\bar\\theta_0+\\Delta\\theta$, '
           '$c_7=\\bar\\varphi_7^0+\\Delta\\varphi_7$, where $\\bar\\theta_0,\\bar\\varphi^0_7$ are the dyadic approximations $\\lfloor 2^{24}x\\rceil/2^{24}$ of E1\'s angles '
           '(error $<3\\cdot10^{-8}$ degrees). Entry: certified bound on $\\max_{\\xi}|\\xi-\\xi^{E1}|$ over the $26$ core centre coordinates '
           '(checker value), E = empty (no packing of the type with $L\\le U_{\\rm loc}$), -- = not certified (claim not made).')
for label, sub in S['maps']:
    rows = [(r, c) for r, c in tiles if str(r['tile'][2]) == sub['a'] and r['w'] == sub['w']]
    ths = sorted({F(r['tile'][0]) for r, c in rows}); p7s = sorted({F(r['tile'][1]) for r, c in rows})
    if not rows: continue
    out.append('\\begin{table}[ht]\\centering\\scriptsize')
    out.append('\\begin{tabular}{l' + 'c'*len(p7s) + '}\\toprule')
    out.append('$\\Delta\\theta\\backslash\\Delta\\varphi_7$ & ' + ' & '.join('$%s$' % str(p) for p in p7s) + '\\\\\\midrule')
    for th in ths:
        cells = []
        for p in p7s:
            rc = [(r, c) for r, c in rows if F(r['tile'][0]) == th and F(r['tile'][1]) == p]
            if not rc: cells.append(''); continue
            r, c = rc[0]
            if c and c[0] == 'claim' and c[1] == 'OK':
                cells.append('E' if c[2].startswith('EMPTY') else c[2].split()[-1][1:6])
            else:
                cells.append('--')
        out.append('$%s$ & ' % str(th) + ' & '.join(cells) + '\\\\')
    out.append('\\bottomrule\\end{tabular}')
    out.append('\\caption{%s (half-size $a=%s^\\circ$, window $w=%s^\\circ$).}\\label{tab:%s}' % (label, sub['a'], sub['w'], sub['tag']))
    out.append('\\end{table}')
out.append(S['results_text'])
open(root + '/tex/sec_results.tex', 'w').write('\n'.join(out) + '\n')
print('numbers:', M)
