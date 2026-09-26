"""SVG figure (FLOAT data): force networks of the two smallest translational minimal structures for E1, M2, L3, Cantrell.
Squares of structure 1 orange, of structure 2 teal, in both: purple; other squares grey; force lines between the centres of
touching squares (width ~ force), wall forces as short ticks at the contact point."""
import sys, json, math
sys.dont_write_bytecode = True
import numpy as np
from scipy.optimize import linprog
from run_census import load_items, sq_type
from cclib import *

PANELS = [('E1exact', 'E1 = U 4.675530 (class S): chain + pocket', (0, 1)), ('B005', 'M2 4.678926 (class B): forked chain', (0, 1)),
          ('B004', 'L3 4.678575 (class N): coupled chains', (0, 1)), ('B006', 'Cantrell 4.680125 (class N): arch + mirror', (2, 0))]
COL = {1: '#d95f02', 2: '#1b9e77', 3: '#7570b3'}
W = 330; PAD = 22


def structures(P, L, k=3):
    n = len(P)
    rows = contact_rows(P, L, 1e-7); dvec = dil_weights(P, L, rows); M = L / dvec
    nonvv = np.array([q for q in range(len(rows)) if not rows[q]['vv']], int)
    A = build_A(rows, n, 'trans'); e = e_vec(n, 'trans')
    lam, pos = max_support(A, e, cols=nonvv); cols = np.where(pos)[0]
    sols, st = minimal_supports(A, e, rows, n, M, cols, max_sol=k, extra=6)
    out = []
    for S, _ in sols[:k]:
        colsS = rows_within(rows, S, cols)
        rr = linprog(np.ones(len(colsS)), A_eq=A[:, colsS], b_eq=e, bounds=[(0, None)] * len(colsS), method='highs')
        lv = np.zeros(len(rows)); lv[colsS] = rr.x
        out.append((S, lv))
    return rows, out


def panel(item, title, ox, oy, pick):
    P, L, w, h = normalize(np.array(item['P'], float))
    V = verts(P)
    rows, st = structures(P, L)
    st = [st[j] for j in pick if j < len(st)]
    sc = (W - 2 * PAD) / L
    X = lambda x: ox + PAD + x * sc
    Y = lambda y: oy + PAD + (L - y) * sc
    g = ['<g>', '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#333" stroke-width="1.5"/>' % (X(0), Y(L), L * sc, L * sc),
         '<text x="%.1f" y="%.1f" font-size="11" font-family="Helvetica" fill="#222">%s</text>' % (ox + PAD, oy + 14, title)]
    member = {}
    for si, (S, lv) in enumerate(st):
        for i in S:
            member.setdefault(i, set()).add(si + 1)
    for i in range(len(P)):
        ms = member.get(i, set())
        fill = '#e6e6e6' if not ms else (COL[3] if len(ms) == 2 else COL[min(ms)])
        op = '0.35' if ms else '1'
        pts = ' '.join('%.1f,%.1f' % (X(V[i, k, 0]), Y(V[i, k, 1])) for k in range(4))
        g.append('<polygon points="%s" fill="%s" fill-opacity="%s" stroke="#555" stroke-width="0.8"/>' % (pts, fill, op))
        g.append('<text x="%.1f" y="%.1f" font-size="8" font-family="Helvetica" text-anchor="middle" fill="#333">%d</text>' % (X(P[i, 0]), Y(P[i, 1]) + 3, i))
    for si, (S, lv) in enumerate(st):
        col = COL[si + 1]
        dash = '' if si == 0 else ' stroke-dasharray="4,2"'
        for q in np.where(lv > 1e-6)[0]:
            r = rows[q]; f = lv[q]; wdt = 0.8 + 4.0 * f
            if r['kind'] == 'pair':
                a, b = r['sq']
                g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.2f"%s stroke-linecap="round"/>' % (
                    X(P[a, 0]), Y(P[a, 1]), X(P[b, 0]), Y(P[b, 1]), col, wdt, dash))
            else:
                i = r['sq'][0]; p = r['pt']
                g.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.2f"%s stroke-linecap="round"/>' % (
                    X(P[i, 0]), Y(P[i, 1]), X(p[0]), Y(p[1]), col, wdt, dash))
    g.append('</g>')
    return '\n'.join(g), [(sorted(S), len(S)) for S, _ in st]


def main():
    items = {it['id']: it for it in load_items(4.75)}
    parts = []
    info = {}
    for k, (pid, title, pick) in enumerate(PANELS):
        ox = (k % 2) * W; oy = (k // 2) * (W + 10)
        svg, inf = panel(items[pid], title, ox, oy, pick)
        parts.append(svg); info[pid] = inf
    Ht = 2 * (W + 10) + 40
    legend = ('<text x="22" y="%d" font-size="10" font-family="Helvetica" fill="#222">orange solid: smallest translational '
              'load structure; teal dashed: second one; purple squares: in both. Line width ~ contact force (FLOAT).</text>' % (Ht - 14))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><rect width="100%%" height="100%%" fill="white"/>\n'
           % (2 * W, Ht, 2 * W, Ht)) + '\n'.join(parts) + legend + '</svg>\n'
    open('../out/mechanisms.svg', 'w').write(svg)
    print(json.dumps(info))


if __name__ == '__main__':
    main()
