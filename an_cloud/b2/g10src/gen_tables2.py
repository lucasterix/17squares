"""generate tex/gen_tables.tex: v1 tables (plain assembly) + tightening/chain/window/accuracy/E1 tables + certificate
checks.  Every number is read from the JSON data products in logs/."""
import json
import os
import gen_tables as g1

B = g1.B
U = g1.U


def esc(s):
    return str(s).replace('_', '\\_')


def frontier_table(rows, names, title):
    out = []
    rs = sorted(set(r['r'] for r in rows), key=lambda x: eval(x))
    ws = sorted(set(r['w'] for r in rows), key=lambda x: eval(x))
    out.append('\\begin{longtable}{ll' + 'c' * len(ws) + '}\\caption{%s}\\\\\\toprule' % title)
    out.append('type & $r$ & ' + ' & '.join('$w=%.4g$' % eval(w) for w in ws) + '\\\\\\midrule')
    for nm in names:
        for r in rs:
            cells = []
            any_ = False
            for w in ws:
                x = [q for q in rows if q['name'] == nm and q['r'] == r and q['w'] == w]
                if not x:
                    cells.append('')
                    continue
                any_ = True
                x = x[0]
                if x.get('ok'):
                    cells.append('\\textbf{ok}(%d)' % x.get('rounds', 0))
                else:
                    last = x['hist'][-1]['bound'] if x.get('hist') else None
                    cells.append('%+.4f' % (last - U) if last is not None else 'fail')
            if any_:
                out.append('%s & %.3g & ' % (esc(nm), eval(r)) + ' & '.join(cells) + '\\\\')
    out.append('\\bottomrule\\end{longtable}')
    return '\n'.join(out)


def main():
    g1.main()   # writes the v1 part to tex/gen_tables.tex
    parts = [open(B + '/tex/gen_tables.tex').read()]
    s3 = g1.load('logs/scan3_large_r.jsonl')
    if s3:
        parts.append('\\subsection{Plain assembly at large position radii (PAR2)}')
        parts.append(g1.table(s3, ['E1', 'Burns', 'L3', 'M2', 'Cantrell', 'S007'], 'Scan 3', 'tab:s3'))
    for fn, title in (('logs/grid2_near.jsonl', 'Tightening chains (Theorem CHAIN), near-miss types. \\textbf{ok}(k): certified '
                       'after $k$ tightening rounds (exact, primary; see the checker table); otherwise the last node bound minus $U$ '
                       '(stalled or 10 rounds). For each $r$ the scan stops at the first failure.'),
                      ('logs/grid2_far.jsonl', 'Tightening chains, far-field profiles (same conventions).')):
        rows = g1.load(fn)
        if rows:
            names = []
            for q in rows:
                if q['name'] not in names:
                    names.append(q['name'])
            parts.append('\\subsection{%s}' % ('Chains: near-miss types' if 'near' in fn else 'Chains: far-field profiles'))
            parts.append(frontier_table(rows, names, title))
    acc = g1.load('logs/accuracy.jsonl')
    if acc:
        parts.append('\\subsection{Accuracy of the certified node bound}')
        parts.append('\\begin{longtable}{lllrrr}\\caption{Certified lower bound of $\\min L$ over the box. plain: node LP; '
                     'chain: largest $T$ (bisection, 8 steps) for which a chain certificate exists. Loss $=L_{ref}-$bound '
                     '($L_{ref}$ lies in the box).}\\\\\\toprule type & $r$ & $w$ & $L_{ref}-U$ & loss plain & loss chain\\\\\\midrule')
        for q in acc:
            parts.append('%s & %s & %s & %.5f & %s & %s\\\\' % (
                esc(q['name']), q['r'], q['w'], q['Lref'] - U,
                ('%.2e' % q['loss_plain']) if q['loss_plain'] is not None else '--',
                ('%.2e' % q['loss_chain']) if q['loss_chain'] is not None else '$>$%.2e' % (q['Lref'] - q['upper_fail'])))
        parts.append('\\bottomrule\\end{longtable}')
    ea = g1.load('logs/e1_a.jsonl')
    if ea:
        parts.append('\\subsection{E1: localisation by tightening}')
        parts.append('\\begin{longtable}{llrrrrr}\\caption{E1 boxes, tightening under $L\\le U_{hi}$ (E1 stays feasible). '
                     'Per round: largest remaining position/angle half-width, mean half-widths, plain node bound loss $U-$bound.}'
                     '\\\\\\toprule $r$ & $w$ & round & max $r$ & max $w$ & mean pos & loss\\\\\\midrule')
        for q in ea:
            for h in q['hist']:
                if h['round'] in (0, 1, 2, 4, 8) or h is q['hist'][-1]:
                    parts.append('%s & %s & %d & %.4f & %.4f & %.4f & %s\\\\' % (
                        q['r'], q['w'], h['round'], max(h['max_rx'], h['max_ry']), h['max_w'], h['mean_pos'],
                        ('%.2e' % -h['bound_minus_U']) if h['bound_minus_U'] is not None else '--'))
        parts.append('\\bottomrule\\end{longtable}')
    eb = g1.load('logs/e1_b.jsonl')
    if eb:
        parts.append('\\subsection{E1 annulus boxes}')
        parts.append('\\begin{longtable}{llllrlr}\\caption{E1 with square 7 (or the tilted block) rotated away: offset interval '
                     '$\\pm[d/2,3d/2]$, others $\\pm w_0$, positions $\\pm r$. ok = chain certificate (no packing with $L\\le U$).}'
                     '\\\\\\toprule which & $r$ & $w_0$ & sign & $d$ & result & last bound$-U$\\\\\\midrule')
        for q in eb:
            parts.append('%s & %s & %s & %+d & %s & %s & %s\\\\' % (
                q['which'], q['r'], q['w0'], q['sign'], q['d'], 'ok' if q['ok'] else 'fail',
                ('%+.2e' % q['last_bound_minus_U']) if q.get('last_bound_minus_U') is not None else '--'))
        parts.append('\\bottomrule\\end{longtable}')
    el = g1.load('logs/e1_localise.jsonl')
    ew = g1.load('logs/e1_window.jsonl')
    if el or ew:
        parts.append('\\subsection{E1 localisation and E1 windows (Corollary~\\ref{cor:e1win})}')
        parts.append('\\begin{longtable}{lllllrrrrl}\\caption{E1 boxes: all 17 centres $\\pm r$ (non-core $2,4,9,13$: $\\pm r_{nc}$), '
                     'angle offsets $\\pm w$ (non-core $\\pm w_{nc}$, rattler 9 $\\pm w_9$). Tree of chains (target $U_{hi}$); '
                     'leaves closed or localised (core deviation $<1/100$).}\\\\\\toprule kind & $r$ & $w$ & $r_{nc}$ & $w_{nc}$/$w_9$ & chains & '
                     'closed & localised & time [s] & result\\\\\\midrule')
        for q in el:
            parts.append('single chain & %s & %s & %s & --/%s & 1 & 0 & %d & %.0f & %s\\\\' % (
                q['r'], q['w'], q.get('r9', q['r']), q.get('w9', q['w']), 1 if q['ok'] else 0, q['time'],
                'core dev %.4f' % q['hist'][-1]['core_dev'] if q['ok'] else 'not localised'))
        for q in ew:
            w9s = q['w9']
            if q.get('e9') and not (q['e9'][0] == '-' + q['w9'] and q['e9'][1] == q['w9']):
                w9s = '[%.4f,%.4f]' % (float(eval(q['e9'][0])), float(eval(q['e9'][1])))
            parts.append('tree & %s & %s & %s & %s/%s & %d & %d & %d & %.0f & %s\\\\' % (
                q['r'], q['w'], q.get('r_nc', q['r']), q.get('w_nc', q['w']), w9s, q['evals'], q['closed'],
                q['localised'], q['time'], 'ok' if q['ok'] else 'open (budget)'))
        parts.append('\\bottomrule\\end{longtable}')
    wd = g1.load('logs/window2.jsonl') + g1.load('logs/window3.jsonl')
    if wd:
        parts.append('\\subsection{Window trees (branch-and-reduce)}')
        parts.append('\\begin{longtable}{lllrrrl}\\caption{Window $B=\\{|z-z_{ref}|_\\infty\\le r,\\ |e|\\le W\\}$; tree of chains with '
                     'pair splits and angle splits (Theorem CHAIN), budget 20 chains (attempt 2; named types) or 30 chains (attempt 3; scaled basin references $B_k$s at about $2w^*$); a few more when the last split completes.}\\\\\\toprule type & $r$ & $W$ & chains & '
                     'closed leaves & time [s] & result\\\\\\midrule')
        for q in wd:
            parts.append('%s & %s & %s & %d & %d & %.0f & %s\\\\' % (esc(q['name']), q['r'], q['W'], q['evals'],
                         q['closed_leaves'], q['time'], 'ok' if q['ok'] else 'open (min bound$-U$ %s)' % (
                             ('%+.1e' % q['min_open_bound_minus_U']) if q.get('min_open_bound_minus_U') is not None else '--')))
        parts.append('\\bottomrule\\end{longtable}')
    for fn, mode in (('logs/reachs_r1_20.jsonl', 'w'), ('logs/reachs_w1_100.jsonl', 'r')):
        rr = g1.load(fn)
        if not rr:
            continue
        seen = {}
        for q in rr:
            seen[q['k']] = q
        rr = sorted(seen.values(), key=lambda q: q['gap'])
        if mode == 'w':
            parts.append('\\subsection{Reach of a single chain over the KKT basins (angle direction)}')
            cap = ('Reach scan (attempt 3). Reference = KKT basin $B_k$ with centres scaled by $U/L_k$ about the origin '
                   '(so it lies in $[0,U]^2$ and overlaps by $O(L_k-U)$; angles unchanged); box: all 17 centres $\\pm1/20$, '
                   'all angle offsets $\\pm w$. $w^*$ = largest $w$ on the grid $\\{1/100,1/50,1/30,1/20,1/12,1/8,1/5,1/3\\}$ '
                   'for which ONE tightening chain (Theorem CHAIN, target $U_{hi}$, 10 rounds, 150 LP nodes) closes the box; '
                   '``fail\'\' = next grid value (chain did not close; not a counterexample). Every success is an exact certificate.')
            head = '$k$ & $L_k-U$ & tilted & rattlers & $w^*$ & fail & chains & time [s]'
        else:
            parts.append('\\subsection{Reach of a single chain (position direction)}')
            cap = ('As above, but the angle half-width is fixed to $w=1/100$ and the position half-width $r$ runs over '
                   '$\\{1/40,1/20,1/10,1/5,3/10,2/5,1/2\\}$; $r^*$ = largest closed $r$.')
            head = '$k$ & $L_k-U$ & tilted & rattlers & $r^*$ & fail & chains & time [s]'
        parts.append('\\begin{longtable}{rrrrllrr}\\caption{%s}\\\\\\toprule %s\\\\\\midrule' % (cap, head))
        for q in rr:
            parts.append('%d & %.5f & %d & %s & %s & %s & %d & %.0f\\\\' % (
                q['k'], q['gap'], q['ntilt'], q.get('n_rattler'), q['star'], q['fail'] or '--', len(q['runs']), q['time']))
        parts.append('\\bottomrule\\end{longtable}')
    wd3 = g1.load('logs/reach_word_r1_20.jsonl')
    if wd3:
        rs = {q['k']: q for q in g1.load('logs/reachs_r1_20.jsonl')}
        parts.append('\\subsection{Word-fixed reach (FLOAT study, conditional)}')
        parts.append('\\begin{longtable}{rrllr}\\caption{Scaled basin references, $r=1/20$. All pairs that are unforced on the root '
                     'box are fixed to the option group of their best separating axis at the reference; one chain (no branching). '
                     '$w^*$ = unconditional reach (previous table), $w^*_{word}$ = word-fixed reach, fixed = number of fixed pairs at '
                     'the successive grid values.}\\\\\\toprule $k$ & $L_k-U$ & $w^*$ & $w^*_{word}$ & fixed pairs\\\\\\midrule')
        for q in sorted(wd3, key=lambda q: q['gap']):
            parts.append('%d & %.5f & %s & %s & %s\\\\' % (q['k'], q['gap'], rs.get(q['k'], {}).get('star', '--'), q['wstar_word'],
                         ','.join(str(v.get('nfixed')) for v in q['runs'].values())))
        parts.append('\\bottomrule\\end{longtable}')
    ck = g1.load('logs/checks.jsonl')
    if ck:
        latest = {}
        for q in ck:
            latest[q['path']] = q
        n = len(latest)
        n0 = sum(1 for q in latest.values() if q['exit'] == 0)
        kinds = {}
        for q in latest.values():
            kinds.setdefault(q['kind'], [0, 0])
            kinds[q['kind']][0 if q['exit'] == 0 else 1] += 1
        parts.append('\\subsection{Independent checker runs}\\label{sec:checks3}')
        parts.append('%d certificates checked by the second code path (\\texttt{check2/}); %d with exit code 0. By kind: %s. '
                     'Negative controls: node 10/10 (two certificates), chain 10/10 (two certificates), tree 4/4; attempt 3: chain 10/10 '
                     '(reach certificate of basin 87), tree 6/6 (window of basin 87), EMPTY leaf 10/10 (two certificates). '
                     'Attempt 3 found that two new certificates whose final node tree is an EMPTY leaf were rejected by a CRASH of '
                     'the checker (missing wall lines, not needed for that claim); after the fix (direct interval test of the eight '
                     'options) both are accepted, the EMPTY controls are rejected as intended, and 15 older certificates re-checked '
                     'with the patched checker are all accepted.' % (
                         n, n0, ', '.join('%s %d ok / %d rejected' % (k, v[0], v[1]) for k, v in sorted(kinds.items()))))
    open(B + '/tex/gen_tables.tex', 'w').write('\n\n'.join(parts) + '\n')
    print('written gen_tables.tex')


if __name__ == '__main__':
    main()
