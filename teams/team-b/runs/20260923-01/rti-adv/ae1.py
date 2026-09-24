"""ae1.py -- rti-adv: E1 rebuilt in K from the archive formulas (own parser), exact flexes E1p/E1pp,
exact admissibility, and an exact closed-intersection contact inventory.

Replay: python teams/team-b/runs/20260923-01/rti-adv/ae1.py
"""
import json
import os
import re
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ak import KE, ARCH, need, CertFail, root_unique, bsign  # noqa: E402


def _balanced(src, start):
    """src[start] == '(' ; return index just after the matching ')'."""
    depth = 0
    for i in range(start, len(src)):
        ch = src[i]
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                return i + 1
    raise CertFail('unbalanced')


def _parse_archive():
    src = open(os.path.join(ARCH, 'root_exact2.py'), encoding='utf-8').read()
    out = {}
    m = re.search(r'^W = ', src, re.M)
    need(m is not None, 'W not found')
    st = m.end()
    # W = sp.Rational(1, 4958176) * ( ... )
    i1 = src.index('(', st)
    e1 = _balanced(src, i1)
    i2 = src.index('(', e1)
    e2 = _balanced(src, i2)
    out['W'] = src[st:e2]
    for name in ('L', 'c', 's', 'c7', 's7', 'x3', 'y3', 'x8', 'y8', 'x0', 'y0', 'x5', 'y5',
                 'x13', 'y13', 'x4', 'y4', 'x7', 'y7', 'y15', 'x10'):
        m = re.search(r'^' + name + r' = K\(', src, re.M)
        need(m is not None, f'{name} not found')
        i = m.end() - 1
        e = _balanced(src, i)
        out[name] = src[i:e]
    sq_block = src[src.index('SQ = ['):src.index(']', src.index('SQ = ['))]
    return out, sq_block


SQ_LAYOUT = ['(x0, y0, c, s)', '(H, L - H, ONE, ZERO)', '(H, H, ONE, ZERO)', '(x3, y3, c, s)',
             '(x4, y4, c, s)', '(x5, y5, c, s)', '(H, 3 * H, ONE, ZERO)', '(x7, y7, c7, s7)',
             '(x8, y8, c, s)', '(3 * H, H, ONE, ZERO)', '(x10, L - H, ONE, ZERO)',
             '(L - H, H, ONE, ZERO)', '(L - 3 * H, H, ONE, ZERO)', '(x13, y13, c, s)',
             '(L - H, L - H, ONE, ZERO)', '(H, y15, ONE, ZERO)', '(L - H, 3 * H, ONE, ZERO)']


class _SP:
    @staticmethod
    def Rational(a, b):
        return Fr(a, b)


_E1 = {}


def e1():
    if _E1:
        return _E1
    exprs, sq_block = _parse_archive()
    for k, lay in enumerate(SQ_LAYOUT):
        need(lay in sq_block, f'SQ layout entry {k} not in archive')
    t = KE.t()
    env = {'t': t, 'sp': _SP, 'K': lambda x: x}
    W = eval(exprs['W'], {'__builtins__': {}}, env)
    env['W'] = W
    env['T2'] = 1 + t ** 2
    env['D'] = t ** 2 - 2 * t - 1
    v = {}
    for name in ('L', 'c', 's', 'c7', 's7'):
        v[name] = eval(exprs[name], {'__builtins__': {}}, env)
    for name in ('x3', 'y3', 'x8', 'y8', 'x0', 'y0', 'x5', 'y5', 'x13', 'y13', 'x4', 'y4', 'x7',
                 'y7', 'y15', 'x10'):
        v[name] = eval(exprs[name], {'__builtins__': {}}, env)
    H = KE.c(Fr(1, 2))
    ONE, ZERO = KE.c(1), KE.c(0)
    L, c, s, c7, s7 = v['L'], v['c'], v['s'], v['c7'], v['s7']
    env2 = dict(v, H=H, ONE=ONE, ZERO=ZERO)
    SQ = [eval(lay, {'__builtins__': {}}, env2) for lay in SQ_LAYOUT]
    _E1.update(L=L, sq=SQ, c=c, s=s, c7=c7, s7=s7, W=W)
    return _E1


def verts(q):
    """closed unit square (cx, cy, c, s); vertices centre + (+-u +- v)/2, u = (c, s), v = (-s, c)."""
    cx, cy, c, s = q
    ux, uy = c / 2, s / 2
    vx, vy = -s / 2, c / 2
    return [(cx - ux - vx, cy - uy - vy), (cx + ux - vx, cy + uy - vy),
            (cx + ux + vx, cy + uy + vy), (cx - ux + vx, cy - uy + vy)]


def flexes():
    E = e1()
    L, sq, c, s = E['L'], list(E['sq']), E['c'], E['s']
    # E1p: slide 13 by -sigma*u until its edge {u.(z - c13) = -1/2} passes through (2, 1)
    x13, y13 = sq[13][0], sq[13][1]
    sigma = c * x13 + s * y13 - 2 * c - s - Fr(1, 2)
    p1 = list(sq)
    p1[13] = (x13 - sigma * c, y13 - sigma * s, c, s)
    # E1pp: slide 4 by -gap*u until flush with 13 (u-distance of centres = 1)
    x4, y4 = p1[4][0], p1[4][1]
    gap = (x4 - p1[13][0]) * c + (y4 - p1[13][1]) * s - 1
    p2 = list(p1)
    p2[4] = (x4 - gap * c, y4 - gap * s, c, s)
    return {'E1': (L, sq), 'E1p': (L, p1), 'E1pp': (L, p2), 'sigma': sigma, 'gap': gap}


def axes_of(q):
    cx, cy, c, s = q
    return [(c, s), (-s, c)]


def proj(P, a):
    return [a[0] * x + a[1] * y for (x, y) in P]


def pair_relation(qa, qb):
    """exact: 'overlap' (interiors meet), 'point' / 'segment' (closed squares touch), 'apart'.
    SAT over the 4 edge directions (2 per square); both squares are convex."""
    Pa, Pb = verts(qa), verts(qb)
    touch_axes = []
    for ax in axes_of(qa) + axes_of(qb):
        A, B = proj(Pa, ax), proj(Pb, ax)
        amin, amax = min_(A), max_(A)
        bmin, bmax = min_(B), max_(B)
        s1 = bsign(bmin - amax)
        s2 = bsign(amin - bmax)
        if s1 > 0 or s2 > 0:
            return 'apart', None
        if s1 == 0 or s2 == 0:
            touch_axes.append((ax, s1 == 0))
    if not touch_axes:
        return 'overlap', None
    # touching along a separating line with zero gap: contact set = both squares on that line
    ax, a_below = touch_axes[0]
    perp = (-ax[1], ax[0])
    Pa_on = [p for p in Pa if bsign(ax[0] * p[0] + ax[1] * p[1] - (max_(proj(Pa, ax)) if a_below else min_(proj(Pa, ax)))) == 0]
    Pb_on = [p for p in Pb if bsign(ax[0] * p[0] + ax[1] * p[1] - (min_(proj(Pb, ax)) if a_below else max_(proj(Pb, ax)))) == 0]
    ta = proj(Pa_on, perp)
    tb = proj(Pb_on, perp)
    lo = max_([min_(ta), min_(tb)])
    hi = min_([max_(ta), max_(tb)])
    sg = bsign(hi - lo)
    if sg < 0:
        raise CertFail('touching axis without common point (impossible for convex SAT)')
    return ('segment' if sg > 0 else 'point'), touch_axes


def min_(v):
    m = v[0]
    for x in v[1:]:
        if bsign(x - m) < 0:
            m = x
    return m


def max_(v):
    m = v[0]
    for x in v[1:]:
        if bsign(x - m) > 0:
            m = x
    return m


def admissible_exact(L, sq, idx=None):
    """closed unit squares in [0,L]^2, pairwise disjoint interiors (exact). Returns (ok, walls, contacts)."""
    idx = list(range(len(sq))) if idx is None else idx
    walls = []
    for i in idx:
        cx, cy, c, s = sq[i]
        if bsign(c * c + s * s - 1) != 0:
            return False, None, None
        for k, (x, y) in enumerate(verts(sq[i])):
            for nm, g in (('x=0', x), ('y=0', y), ('x=L', L - x), ('y=L', L - y)):
                sg = bsign(g)
                if sg < 0:
                    return False, None, None
                if sg == 0:
                    walls.append((i, k, nm))
    contacts = []
    for a in range(len(idx)):
        for b in range(a + 1, len(idx)):
            i, j = idx[a], idx[b]
            rel, _ = pair_relation(sq[i], sq[j])
            if rel == 'overlap':
                return False, None, None
            if rel in ('point', 'segment'):
                contacts.append((i, j, rel))
    return True, walls, contacts


def main():
    t0 = time.time()
    need(root_unique(), 'P_t has a critical point in [3/8,1/2] (uniqueness not proved)')
    print('P_t: unique root t0 in [3/8, 1/2] (P_t\' sign-definite there, exact)')
    E = e1()
    for i, q in enumerate(E['sq']):
        need((q[2] * q[2] + q[3] * q[3] - 1).is_zero(), f'square {i} orientation not unit')
    need(bsign(E['L'] - Fr(46755, 10000)) > 0 and bsign(Fr(46756, 10000) - E['L']) > 0, 'L range')
    # comparison with the 60-digit data
    D = json.load(open(os.path.join(ARCH, 'candidate_data.json'), encoding='utf-8'))
    dev = abs(Fr(D['L']) - E['L'].approx())
    for q, (cx, cy, c, s) in zip(D['squares'], E['sq']):
        for key, val in (('x', cx), ('y', cy), ('cos', c), ('sin', s)):
            dev = max(dev, abs(Fr(q[key]) - val.approx()))
    print(f'E1 in K: L = {float(E["L"]):.15f}; max |K - 60-digit data| = {float(dev):.3e}')
    need(dev < Fr(1, 10 ** 55), '60-digit agreement')
    F = flexes()
    print(f'flex amounts: sigma(13) = {float(F["sigma"]):.13f}, gap(4) = {float(F["gap"]):.13f}')
    res = {}
    for nm in ('E1', 'E1p', 'E1pp'):
        L, sq = F[nm]
        ok, walls, contacts = admissible_exact(L, sq)
        need(ok, f'{nm} not admissible')
        seg = [(i, j) for (i, j, r) in contacts if r == 'segment']
        print(f'{nm}: admissible at L = U (exact); wall zeros {len(walls)}; closed-intersection pairs '
              f'{len(contacts)} ({len(seg)} with a common segment)')
        print('   ', ' '.join(f'({i},{j}){"s" if r == "segment" else ""}' for (i, j, r) in contacts))
        res[nm] = {'walls': len(walls), 'CI': [(i, j, r) for (i, j, r) in contacts]}
    with open(os.path.join(HERE, 'logs', 'ae1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(f'time {time.time() - t0:.1f} s')
    print('AE1: DONE')


if __name__ == '__main__':
    main()
