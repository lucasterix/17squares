"""adv_extra.py -- adversary re-checks of secondary TLS statements (own code, exact Fractions).

(1) E1V pair + mirror configurations: {Q_i, Q_j, phi(Q_i), phi(Q_j)} for the 21 pairs of E1V's
    tilted squares and phi in {y->L-y, x->L-x, half-turn, transposition}; producer: 18 admissible,
    best 12/12, no evader.
(2) E1V's seven tilted squares scaled about their centroid by 1001/1000 (centres only, unit
    squares): producer reports FLOAT loss (6,6) -> (8,9); here the EXACT loss.
(3) The sharing line of E1V (producer: window 4 bottom, sq0 39.8 deg + sq7 36.6 deg, chord lengths
    0.846 + 0.827 = 1.673 < 1 + delta): chord lengths of the E1V tilted squares on the exact
    H-witness line of window 4.
python adv_extra.py -> 'ADV EXTRA DONE'
"""
import itertools
import json
import os
import sys
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adv_tls as T   # noqa: E402

PROD = os.path.join(HERE, '..', 'tls')
W_TEST = Fr(2031, 2000)


def e1v():
    D = json.load(open(os.path.join(PROD, 'inputs', 'e1v.json'), encoding='utf-8'))
    L = Fr(D['L'])
    til = []
    for idx, q in enumerate(D['squares']):
        c, s = Fr(q['cos']), Fr(q['sin'])
        if s != 0:
            til.append((idx, Fr(q['x']), Fr(q['y']), c, s))
    return L, til


def main():
    out = {}
    L, til = e1v()
    maps = {'y->L-y': lambda P: [(x, L - y) for x, y in P], 'x->L-x': lambda P: [(L - x, y) for x, y in P],
            'rot180': lambda P: [(L - x, L - y) for x, y in P], 'transpose': lambda P: [(y, x) for x, y in P]}
    V = [T.square_verts(cx, cy, c, s) for (_, cx, cy, c, s) in til]
    nadm, best, rows = 0, None, []
    for i, j in itertools.combinations(range(7), 2):
        for nm, f in maps.items():
            cfg = [V[i], V[j], f(V[i]), f(V[j])]
            ok, msg, nc = T.admissible(cfg, L)
            if not ok:
                continue
            nadm += 1
            h, v = T.both_directions(cfg, L, W_TEST)
            rows.append([til[i][0], til[j][0], nm, h['min'], v['min']])
            key = min(h['min'], v['min'])
            if best is None or key > best[0]:
                best = (key, rows[-1])
    ev = [r for r in rows if r[3] >= 13 and r[4] >= 13]
    print('(1) pair+mirror: %d admissible of %d; best min(H,V) = %s (%s); evaders %d' % (
        nadm, 21 * 4, best[0], best[1], len(ev)))
    out['pair_mirror'] = {'admissible': nadm, 'rows': rows, 'evaders': len(ev)}
    # (2) scaling about the centroid
    cxs = sum(t[1] for t in til) / 7
    cys = sum(t[2] for t in til) / 7
    for lam in (Fr(1), Fr(1001, 1000)):
        cfg = [T.square_verts(cxs + lam * (cx - cxs), cys + lam * (cy - cys), c, s) for (_, cx, cy, c, s) in til]
        ok, msg, nc = T.admissible(cfg, L)
        if not ok:
            print('(2) scale %s: not admissible (%s)' % (lam, msg))
            out['scale_%s' % lam] = msg
            continue
        h, v = T.both_directions(cfg, L, W_TEST)
        print('(2) scale %s: exact loss H %d V %d (window min H%s V%s)' % (lam, 16 - h['min'], 16 - v['min'],
                                                                            h['window_min'], v['window_min']))
        out['scale_%s' % lam] = [16 - h['min'], 16 - v['min']]
    # (3) the window-4 line of the H witness: chord lengths
    Vp = [T.Poly(P) for P in V]
    h = T.min_capacity(Vp, L, W_TEST, want_detail=True)
    A, l, Tt, tops = T.params(L, W_TEST)
    y4 = h['witness_y'][3]
    lens = []
    for k, P in enumerate(Vp):
        ch = P.chord(y4)
        if ch is not None:
            lens.append((til[k][0], float(ch[1] - ch[0]), float(ch[0]), float(ch[1])))
    print('(3) H witness y4 = %.6f (window 4 = (%.6f, %.6f)); chords (E1V index, length, left, right): %s; 1+delta = %.6f' % (
        float(y4), float(tops[3] - Tt), float(tops[3]), [(a, round(b, 4), round(c, 4), round(d, 4)) for a, b, c, d in lens],
        float(L - 3)))
    # scan window 4: at which offsets does the sharing (two chords, one unit lost) hold?
    out['w4_chords'] = lens
    with open(os.path.join(HERE, 'out', 'extra.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1, default=str)
    print('ADV EXTRA DONE')


if __name__ == '__main__':
    main()
