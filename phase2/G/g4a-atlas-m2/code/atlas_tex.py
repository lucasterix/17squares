"""Write tex/sec_atlas_table.tex (longtable) from data/atlas_table.json."""
import json
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
rows = json.load(open(ME + '/data/atlas_table.json'))


def st(r):
    s = r['status']
    if s.startswith('LOCAL-E1'):
        return 'LOCAL-E1 ($r=1/100$) + pocket thm [B3]+S1.5 (exact pattern)'
    if s.startswith('Burns word'):
        return 'Burns thm [B3]; open type certified (S4.2, $w=0.1^\\circ$)'
    if s.startswith('h-word ('):
        return 'h-word: $F>V$ exact; open type certified via S4.2 ($w=0.1^\\circ$)'
    if s.startswith('F_C'):
        return '$F_C$ [B4] + MAX-TILT; double arch $H_C>U$ exact (g4b)'
    if s.startswith('F_L3'):
        return '$F_{L3}$ [B4] + MAX-TILT; pocket $H_{L3}>U$ exact (g4b)'
    if s.startswith('contains an h-word with non-parallel'):
        return 'kinked h-word: exact-pattern $\\ge\\min F>V$; open: none'
    if s.startswith('contains the Cantrell'):
        return 'contains the double arch: $H_C>U$ (g4b); open type: none'
    return 'none'


def fl(x, p=5):
    return '--' if x is None else ('%.*f' % (p, x))


out = [r'\begin{center}\scriptsize',
       r'\begin{longtable}{@{}rlrrllll@{}}',
       r'\# & level (name) & $L-U$ & var & B2 cl./chain slack & tight & min single / full ($\pm10^\circ$) & status\\\hline\endhead']
for i, r in enumerate(rows):
    if i == 18:
        out.append(r'\hline\multicolumn{8}{l}{\emph{second tier} $U+0.01<L\le U+0.02$}\\\hline')
    nm = r['name'] if not r['name'][0].isdigit() else ''
    cls = (','.join(r['b2_class']) or '--') + '/' + (('%.0e' % r['b2_best_chain_slack']) if r['b2_best_chain_slack'] is not None else '--')
    out.append('%d & %.6f %s & %.4f & %d & %s & %s & %s / %s & %s\\\\' % (
        i + 1, r['L'], ('(' + nm.split(' ')[0] + ')') if nm else '', r['margin'], r['variants'], cls,
        ','.join(r['tight_words']) or '--', fl(r['best_single_min10']), fl(r['full_min10']), st(r)))
out += [r'\end{longtable}', r'\end{center}']
open(ME + '/tex/sec_atlas_table.tex', 'w').write('\n'.join(out) + '\n')
print('rows', len(rows))
