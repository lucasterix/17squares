"""tls_controls.py -- worker tls: mandatory controls for the exact TLS capacity (B-20260924-009 s1).

C1  E1V (inputs/e1v.json = git show 1184c11:research/master/new-routes-20260924/inputs/e1v.json,
    sha256 80517f41...; exact rational admissible packing at L = V): re-verify admissibility exactly,
    F = the ten axis squares, O = the seven tilted squares; EXACT min over all tight quadruples of the
    true capacity, horizontal and vertical, for w0 in {1, 2031/2000, 2539/2500}.  Lemma TLS forces
    >= 10 (any smaller value is a bug); we record whether it equals 10 and which windows are loose.
C2  E1 exact in K (kfield.py copied verbatim from 2781838:teams/team-b/runs/20260923-01/rti/kfield.py,
    worker rti, sha256 00b51ed9...): same computation at L = U, exactly in K.   [--e1]
C3  mutation tests: (a) removing any one E1V obstacle must not lower the minimum; (a') enlarging a
    lone obstacle about its centre by 11/10 (not a unit square; exercises the capacity code) must not
    raise it; (b) an off-window quadruple fails the tightness re-check; (c) one square moved onto a
    window centre lowers the capacity; (d) empty box gives 16; a grid of tight quadruples gives an
    upper bound >= the exact minimum.
Replay:  python tls_controls.py          (C1, C3; seconds)
         python tls_controls.py --e1     (C2 additionally; minutes)
Expected output ends with  'TLS CONTROLS PASS'.
"""
import json
import os
import sys
import time
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tls_exact as X   # noqa: E402


def load_e1v():
    D = json.load(open(os.path.join(HERE, 'inputs', 'e1v.json'), encoding='utf-8'))
    L = Fr(D['L'])
    sq = []
    for i, q in enumerate(D['squares']):
        sq.append({'cx': Fr(q['x']), 'cy': Fr(q['y']), 'c': Fr(q['cos']), 's': Fr(q['sin']),
                   'name': 'S%d' % i})
    return L, sq


def split_axis(sq):
    ax = [q for q in sq if q['s'] == 0]
    ob = [q for q in sq if q['s'] != 0]
    return ax, ob


def report(tag, h, v):
    def f(r):
        w = ', '.join('%.9f' % float(y) for y in r['witness'])
        return 'min %d at (%s) caps %s; window min %s max %s; cells %d' % (
            r['min'], w, r['witness_caps'], r['window_min'], r['window_max'], r['ncells'])
    print('%s\n   H: %s\n   V: %s' % (tag, f(h), f(v)))


def c1():
    L, sq = load_e1v()
    assert L == X.V
    allp = X.polys_from_config(sq)
    X.check_admissible(allp, L)
    ax, ob = split_axis(sq)
    assert len(ax) == 10 and len(ob) == 7
    O = X.polys_from_config(ob)
    out = {}
    for w0 in (Fr(1), X.W0_TEST, X.W0_DESIGN):
        h, v = X.min_capacity_both(O, L, w0)
        report('C1 E1V at L = V, w0 = %s' % w0, h, v)
        assert h['min'] >= 10 and v['min'] >= 10, 'Lemma TLS violated: BUG'
        out[str(w0)] = {'H': h['min'], 'V': v['min'],
                        'H_witness': [str(y) for y in h['witness']], 'H_caps': h['witness_caps'],
                        'V_witness': [str(y) for y in v['witness']], 'V_caps': v['witness_caps'],
                        'H_window_min': h['window_min'], 'V_window_min': v['window_min'],
                        'H_window_max': h['window_max'], 'V_window_max': v['window_max']}
    return out


def c3():
    L, sq = load_e1v()
    ax, ob = split_axis(sq)
    O = X.polys_from_config(ob)
    base_h, base_v = X.min_capacity_both(O, L, X.W0_DESIGN, want_witness=False)
    # (a) removing an obstacle can only raise every line capacity: the minimum must not decrease
    rem = []
    for i in range(len(O)):
        h, v = X.min_capacity_both(O[:i] + O[i + 1:], L, X.W0_DESIGN, want_witness=False)
        rem.append((h['min'], v['min']))
        assert h['min'] >= base_h['min'] and v['min'] >= base_v['min']
    print('C3a removal of one obstacle (H,V):', rem, 'base', (base_h['min'], base_v['min']))
    # (a') enlarging a lone obstacle about its centre (a larger closed convex obstacle) cannot raise it
    nbig = 0
    for i, P in enumerate(O):
        cx = sum(p[0] for p in P.v) / 4
        cy = sum(p[1] for p in P.v) / 4
        big = X.Poly([(cx + Fr(11, 10) * (x - cx), cy + Fr(11, 10) * (y - cy)) for (x, y) in P.v], 'big')
        if not all(0 <= x <= L and 0 <= y <= L for (x, y) in big.v):
            continue
        h0, v0 = X.min_capacity_both([P], L, X.W0_DESIGN, want_witness=False)
        h1, v1 = X.min_capacity_both([big], L, X.W0_DESIGN, want_witness=False)
        assert h1['min'] <= h0['min'] and v1['min'] <= v0['min']
        nbig += 1
    print("C3a' enlarging a lone obstacle by 11/10 never raises the minimum (%d obstacles stay inside)" % nbig)
    assert nbig >= 3
    # (b) an off-window quadruple is rejected by the tightness re-check
    A, l, T = X.consts(L, X.W0_DESIGN)
    ys = [A - T - Fr(1, 1000), A + l - T / 2, A + 2 * l - T / 2, A + 3 * l - T / 2]
    tight = ys[0] < A and ys[3] > L - A and all(0 < ys[b + 1] - ys[b] < l for b in range(3))
    print('C3b off-window quadruple (y1 below W1) recognised as not tight:', not tight)
    assert not tight
    # (c) one square moved onto the window W2 centre at the centre of the box: loss detected
    one = X.polys_from_config([{'cx': L / 2, 'cy': A + l - T / 2, 't': Fr(1, 5)}])
    h, v = X.min_capacity_both(one, L, X.W0_DESIGN)
    print('C3c one square (t=1/5) centred on window 2 / column centre: H %d, V %d' % (h['min'], v['min']))
    assert h['min'] <= 15
    c3c = [h['min'], v['min']]
    # (d) empty configuration and the brute-force grid upper bound
    h0, v0 = X.min_capacity_both([], L, X.W0_DESIGN)
    assert h0['min'] == 16 and v0['min'] == 16
    g = X.dp_brute_check(O, L, X.W0_DESIGN, grid=10)
    print('C3d grid check (upper bound on the exact minimum): %d >= %d' % (g, base_h['min']))
    assert g >= base_h['min']
    return {'C3a_removal': rem, 'C3c': c3c, 'grid_upper': g}


def c2():
    import kfield
    t0 = time.time()
    Lk, contacts = kfield.check_e1_exact(verbose=True)
    E = kfield.e1_exact()
    SQ = E['sq']
    ob = []
    naxis = 0
    for i, (cx, cy, c, s) in enumerate(SQ):
        if s.is_zero():
            naxis += 1
            continue
        ob.append(X.Poly(X.square_vertices(cx, cy, c, s), 'E%d' % i))
    assert naxis == 10 and len(ob) == 7
    assert (Lk - X.U_BELOW).sign() > 0 and (X.V - Lk).sign() > 0
    out = {}
    for w0 in (Fr(1), X.W0_TEST, X.W0_DESIGN):
        h, v = X.min_capacity_both(ob, Lk, w0)
        report('C2 E1 exact in K at L = U, w0 = %s  (%.1f s)' % (w0, time.time() - t0), h, v)
        assert h['min'] >= 10 and v['min'] >= 10, 'Lemma TLS violated: BUG'
        out[str(w0)] = {'H': h['min'], 'V': v['min'], 'H_caps': h['witness_caps'],
                        'V_caps': v['witness_caps'],
                        'H_witness_float': [float(y) for y in h['witness']],
                        'V_witness_float': [float(y) for y in v['witness']],
                        'H_window_min': h['window_min'], 'V_window_min': v['window_min'],
                        'H_window_max': h['window_max'], 'V_window_max': v['window_max']}
    return out


if __name__ == '__main__':
    res = {'C1_E1V': c1(), 'C3': c3()}
    if '--e1' in sys.argv:
        res['C2_E1_K'] = c2()
    with open(os.path.join(HERE, 'controls', 'controls_result.json' if '--e1' in sys.argv
                           else 'controls_result_e1v.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
        f.write('\n')
    print('TLS CONTROLS PASS')
