"""generate tex/gen_tables.tex from the JSON data products (so that every number in the tex is traceable)"""
import json
import os
from fractions import Fraction as F

B = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
U = 4.675530093604551


def load(p):
    p = B + '/' + p
    if not os.path.exists(p):
        return []
    return [json.loads(l) for l in open(p) if l.strip()]


def grid(rows, name):
    rs = sorted(set(r['r_f'] for r in rows if r['name'] == name))
    ws = sorted(set(r['w_f'] for r in rows if r['name'] == name))
    return rs, ws


def cell(rows, name, r, w):
    x = [q for q in rows if q['name'] == name and q['r_f'] == r and q['w_f'] == w]
    if not x:
        return '--'
    x = x[0]
    b = x['bound_minus_U']
    if b is None:
        return str(x['bound'])
    s = '%+.5f' % b
    if x['certified_gt_U']:
        s = '\\textbf{' + s + '}'
    return s


def table(rows, names, caption, label):
    out = []
    for name in names:
        rs, ws = grid(rows, name)
        if not rs:
            continue
        Lref = [q for q in rows if q['name'] == name][0]['Lref']
        out.append('\\begin{table}[H]\\centering\\small')
        out.append('\\caption{%s: %s ($L_{ref}-U=%.6f$). Entries: exact safe dual bound minus $U$; bold = exact bound $>U_{hi}$ '
                   '(no packing with $L\\le U$ in the box, primary check). Rows with $r<L_{ref}-U$ are trivially bold: the box '
                   'alone gives $L\\ge L_{ref}-r$ (a square at a wall).}' % (caption, name, Lref - U))
        out.append('\\begin{tabular}{l' + 'r' * len(ws) + '}\\toprule')
        out.append('$r\\backslash w$ & ' + ' & '.join('%g' % w for w in ws) + '\\\\\\midrule')
        for r in rs:
            out.append('%g & ' % r + ' & '.join(cell(rows, name, r, w) for w in ws) + '\\\\')
        out.append('\\bottomrule\\end{tabular}\\end{table}')
    return '\n'.join(out)


def main():
    s1 = load('logs/scan1.jsonl')
    s1p = load('logs/scan1_par2.jsonl')
    s2 = load('logs/scan2.jsonl')
    sr = load('logs/scan_rpos.jsonl')
    parts = ['\\section{Assembly results}']
    parts.append('All values are exact lower bounds (Neumaier--Shcherbina safe bounds from HiGHS duals, recomputed in rationals); '
                 'the choice of multipliers is floating point, so a value is a valid bound but not necessarily the LP optimum. '
                 'Branch-and-bound over unforced pairs stops as soon as the bound exceeds $U_{hi}$ (hence bold values '
                 'need not be monotone in the box size) or after 400 LPs.')
    parts.append('\\subsection{Near-miss types and E1 (PAR version 1)}')
    parts.append(table(s1, ['E1', 'Burns', 'L3', 'M2', 'Cantrell', 'S007'], 'Scan 1', 'tab:s1'))
    if s1p:
        parts.append('\\subsection{Same grid with Lemma PAR2}')
        parts.append(table(s1p, ['E1', 'Burns', 'L3', 'M2', 'Cantrell', 'S007'], 'Scan 1 (PAR2)', 'tab:s1p'))
    parts.append('\\subsection{Far-field profiles}')
    parts.append(table(s2, ['Cross', 'F45', 'L4701', 'L4700', 'L4683b', 'L4688'], 'Scan 2', 'tab:s2'))
    if sr:
        parts.append('\\subsection{Positional radius at fixed angles ($w=0$)}')
        parts.append('\\begin{table}[H]\\centering\\small\\caption{Fixed angles, growing position box: bound minus $U$, '
                     'number of LPs in the pair branching.}\\begin{tabular}{llrrr}\\toprule name & $r$ & bound$-U$ & LPs & capped\\\\\\midrule')
        for q in sr:
            parts.append('%s & %g & %s & %d & %s\\\\' % (q['name'], q['r_f'],
                         ('%+.6f' % q['bound_minus_U']) if q['bound_minus_U'] is not None else str(q['bound']),
                         q['nodes'] or 0, q['capped']))
        parts.append('\\bottomrule\\end{tabular}\\end{table}')
    # certificates
    certs = []
    for fn in sorted(os.listdir(B + '/certs')):
        if fn.startswith('export_') and fn.endswith('.json') and fn != 'export_test.json':
            certs += json.load(open(B + '/certs/' + fn))
    if certs:
        parts.append('\\subsection{Exact node certificates (two code paths)}')
        parts.append('\\begin{longtable}{lllrrl}\\toprule type & $r$ & $w$ & bound$-U$ & LPs & checker\\\\\\midrule')
        for c in certs:
            chk = 'exit %d' % c['checker_exit']
            parts.append('%s & %s & %s & %s & %s & %s\\\\' % (
                c['name'].replace('_', '\\_'), c['r'], c['w'],
                ('%+.6f' % c['claimed_minus_U']) if c['claimed_minus_U'] is not None else 'inf',
                (c.get('stats') or {}).get('nodes', ''), chk))
        parts.append('\\bottomrule\\end{longtable}')
    open(B + '/tex/gen_tables.tex', 'w').write('\n'.join(parts) + '\n')
    print('written', len(parts))


if __name__ == '__main__':
    main()
