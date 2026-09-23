"""ap2.py -- rti-adv: independent exact re-check of the producer's Proposition (P2) and the capacity
values used by the level inequalities, at E1, E1p, E1pp (L = U), in K, with the rti-adv kernel.

Also: exact one-sided h-derivatives of band/above at h = 1 via jets h = 1 +- tau (tau in (0, 2^-12]).

Replay: python teams/team-b/runs/20260923-01/rti-adv/ap2.py      (last line AP2: PASS)
"""
import json
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ak import KE, J, need, sign, iszero, bfloat  # noqa: E402
from ae1 import e1, flexes, verts  # noqa: E402
from acap import cap_axis  # noqa: E402

T = (0, 3, 4, 5, 7, 8, 13)


def level_caps(L, sq, Y15B, names=None):
    """the capacities of fo_hier.caps (producer's definitions, re-implemented):
    orient V = vertical lines x = w (cuts in y), H = horizontal lines y = w (cuts in x)."""
    obs = [verts(sq[i]) for i in T]
    D = {
        'vert': ('V', None, None, None, 10),
        'horiz': ('H', None, None, None, 10),
        'band1': ('H', (0, 1), None, None, 4),
        'above1': ('V', None, 1, None, 6),
        'RL_v': ('V', (0, 1), 1, None, 3),
        'RR_v': ('V', (L - 1, L), 1, L - 1, 1),
        'RT_h': ('H', (L - 1, L), 1, None, 2),
        'RT_v': ('V', (1, L), L - 1, None, 2),
        'above_y15b': ('V', None, Y15B, None, 4),
        'aboveL1': ('V', None, L - 1, None, 3),
        'x1_left': ('V', (0, 1), None, None, 4),
        'xL1_right': ('V', (L - 1, L), None, None, 3),
        'RL_h': ('H', (1, L), None, 1, 3),
        'band_y15t': ('H', (0, Y15B + 1), None, None, 7),
        'band2': ('H', (0, 2), None, None, 6),
        'c12': ('H', (0, 1), L - 2, L - 1, 1),
        'c6': ('V', (0, 1), 1, 2, 1),
        'c15': ('V', (0, 1), 2, L - 1, 1),
        'c1': ('V', (0, 1), L - 1, None, 1),
        'c10': ('V', (1, L - 1), L - 1, None, 1),
        'c14': ('V', (L - 1, L), L - 1, None, 1),
        'c16': ('V', (L - 1, L), 1, 2, 1),
    }
    out = {}
    for k, (o, wr, clo, chi, req) in D.items():
        if names is not None and k not in names:
            continue
        out[k] = (cap_axis(o, L, obs, wr, clo, chi), req)
    return out


def fmt(x):
    if isinstance(x, J):
        return f'{float(x.p):.12f} {float(x.q):+.4f}*tau'
    return f'{float(x):.12f}'


def main():
    t0 = time.time()
    F = flexes()
    E = e1()
    Y15B = E['sq'][15][1] - Fr(1, 2)
    print(f'Y15B = {float(Y15B):.12f} (E1, fixed);  U - 2 - Y15B = {float(E["L"] - 2 - Y15B):.6f}')
    need(sign(Y15B - 2) > 0 and sign(E['L'] - 2 - Y15B) > 0, 'Y15B strictly inside (2, U-2)')
    rec = {}
    for nm in ('E1', 'E1p', 'E1pp'):
        L, sq = F[nm]
        caps = level_caps(L, sq, Y15B)
        rec[nm] = {}
        line = []
        for k, (v, req) in caps.items():
            d = v - req
            s = sign(d)
            ex = iszero(d)
            rec[nm][k] = {'value': float(v), 'req': req, 'minus_req_sign': s, 'exact_equal': ex}
            line.append(f'{k}={fmt(v)}{" (=req)" if ex else ""}{" FAILS" if s < 0 else ""}')
        print(f'{nm}:')
        for x in line:
            print('   ', x)
    # P2 assertions
    need(iszero(level_caps(*F['E1'], Y15B, ('band1',))['band1'][0] - 4), 'band(1) = 4 at E1')
    for nm in ('E1', 'E1p', 'E1pp'):
        c = level_caps(*F[nm], Y15B, ('band1', 'above1', 'vert'))
        need(iszero(c['band1'][0] - 4), f'band(1)=4 {nm}')
        need(iszero(c['above1'][0] - 6), f'above(1)=6 {nm}')
        if nm != 'E1':
            need(iszero(c['vert'][0] - 10), f'vert=10 {nm}')
    # one-sided h derivatives (jets): h = 1 + tau and h = 1 - tau, tau in (0, 2^-12]
    T0 = Fr(1, 2 ** 12)
    for nm in ('E1', 'E1p', 'E1pp'):
        L, sq = F[nm]
        obs = [verts(sq[i]) for i in T]
        hp = J(Fr(1), Fr(1), T0)
        hm = J(Fr(1), Fr(-1), T0)
        bp = cap_axis('H', L, obs, (0, hp))
        bm = cap_axis('H', L, obs, (0, hm))
        ap = cap_axis('V', L, obs, None, hp)
        am = cap_axis('V', L, obs, None, hm)
        print(f'{nm}: band(1+tau) = {fmt(bp)};  band(1-tau) = {fmt(bm)};  above(1+tau) = {fmt(ap)};  '
              f'above(1-tau) = {fmt(am)}   [tau in (0, 2^-12]]')
        rec[nm]['h_jets'] = {'band_plus': [float(bp.p), float(bp.q)], 'band_minus': [float(bm.p), float(bm.q)],
                             'above_plus': [float(ap.p), float(ap.q)], 'above_minus': [float(am.p), float(am.q)]}
        # fault inequality with split 4|6 fails on both sides near 1
        need(sign(bm - 4) < 0, f'{nm}: band(h) < 4 for h in [1-2^-12, 1)')
        need(sign(ap - 6) < 0, f'{nm}: above(h) < 6 for h in (1, 1+2^-12]')
    with open(os.path.join(HERE, 'logs', 'ap2.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1)
    print(f'time {time.time() - t0:.1f} s')
    print('AP2: PASS')


if __name__ == '__main__':
    main()
