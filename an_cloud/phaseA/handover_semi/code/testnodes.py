"""Synthetic handover nodes around E1 (no real bnb2_e1p residual node exists yet, 29.09.2026).

All boxes are exact rationals.  Centres are E1 scaled to side T (c_i = T a_i / U), from the rational
enclosures of path B (e1b.py).  The generator's D4 action is a third, point-map implementation.
"""
import copy
import math
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e1b
import bnb2_adapter as ad
import mpmath

mpmath.mp.dps = 60
T = Fr(4675530093604551, 10 ** 15)
CORE = e1b.CORE
_E = {}


def e1():
    if 'B' not in _E:
        B = e1b.E1B()
        info = {}
        ta, tb = B.t
        tauB = ((1 - tb) / (1 + tb), (1 - ta) / (1 + ta))
        w = B.enc(B.K['w'])
        for i in range(17):
            s = B.sq[i]
            ax, ay = B.enc(s['x']), B.enc(s['y'])
            cx = (T * ax[0] / B.U[1], T * ax[1] / B.U[0])
            cy = (T * ay[0] / B.U[1], T * ay[1] / B.U[0])
            if e1b.kiszero(s['s']):
                kind, tau, sg = 'axis', (Fr(0), Fr(0)), 0
            elif s['c'] == B.K['c']:
                kind, tau, sg = 'B', tauB, -1
            else:
                kind, tau, sg = '7', w, 1
            info[i] = dict(cx=cx, cy=cy, ax=ax, ay=ay, kind=kind, tau=tau, sign=sg)
        _E['B'] = B
        _E['info'] = info
    return _E['B'], _E['info']


def mid(iv):
    return (iv[0] + iv[1]) / 2


def rat(v, den=10 ** 15):
    return Fr(v).limit_denominator(den)


def chain_window(i, deg_lo, deg_hi):
    """(k0, k1, signs) whose chain covers E1 angle psi_i + [deg_lo, deg_hi] degrees (outward rounding)."""
    B, info = e1()
    d = info[i]
    if d['kind'] == 'axis':
        m = max(abs(deg_lo), abs(deg_hi))
        k1 = int(mpmath.ceil(6000 * mpmath.tan(mpmath.radians(m) / 2)))
        return 0, max(k1, 1), [-1, 1]
    tau = mpmath.mpf(mid(d['tau']).numerator) / mpmath.mpf(mid(d['tau']).denominator)
    psi = 2 * mpmath.atan(tau)                          # |psi| in radians
    lo = psi + mpmath.radians(deg_lo)
    hi = psi + mpmath.radians(deg_hi)
    k0 = int(mpmath.floor(6000 * mpmath.tan(lo / 2)))
    k1 = int(mpmath.ceil(6000 * mpmath.tan(hi / 2)))
    return k0, k1, [d['sign']]


def e1_chain_exact(i):
    """single chain interval containing the E1 angle of square i."""
    B, info = e1()
    d = info[i]
    if d['kind'] == 'axis':
        return 0, 1, [-1, 1]
    k = math.floor(6000 * d['tau'][0])
    assert k == math.floor(6000 * d['tau'][1])
    return k, k + 1, [d['sign']]


def node_e1(mode='exact', hw=Fr(1, 100), deg=1.0, names=None, include_noncore=True):
    """mode 'exact': boxes = rational enclosure of c_i widened by 1e-30, single chain interval.
       mode 'box'  : boxes c_i +- hw (c_i rounded to 1e-15), angle window psi_i +- deg degrees."""
    B, info = e1()
    cls = []
    for i in range(17):
        if not include_noncore and i not in CORE:
            continue
        d = info[i]
        nm = names[i] if names else 'e1_%d' % i
        if mode == 'exact':
            eps = Fr(1, 10 ** 30)
            box = [d['cx'][0] - eps, d['cx'][1] + eps, d['cy'][0] - eps, d['cy'][1] + eps]
            k0, k1, sg = e1_chain_exact(i)
        else:
            cx, cy = rat(mid(d['cx'])), rat(mid(d['cy']))
            box = [cx - hw, cx + hw, cy - hw, cy + hw]
            k0, k1, sg = chain_window(i, -deg, deg)
        cls.append(dict(name=nm, n=1, box=[str(v) for v in box], k0=k0, k1=k1, signs=sg))
    return dict(format=ad.FORMAT, id='synthetic-%s' % mode, side_T=ad.T_STR, chain=dict(ad.CHAIN), classes=cls)


# ------------------------------------------------------------------ generator-side D4 (point maps)
def _pt(g, x, y):
    return {'id': (x, y), 'r90': (T - y, x), 'r180': (T - x, T - y), 'r270': (y, T - x),
            'mx': (T - x, y), 'my': (x, T - y), 'md': (y, x), 'ma': (T - y, T - x)}[g]


REFL = {'id': 1, 'r90': 1, 'r180': 1, 'r270': 1, 'mx': -1, 'my': -1, 'md': -1, 'ma': -1}
INV = {'id': 'id', 'r90': 'r270', 'r270': 'r90', 'r180': 'r180', 'mx': 'mx', 'my': 'my', 'md': 'md', 'ma': 'ma'}


def transform_node(node, g):
    nd = copy.deepcopy(node)
    for c in nd['classes']:
        b = [Fr(v) for v in c['box']]
        pts = [_pt(g, x, y) for x in (b[0], b[1]) for y in (b[2], b[3])]
        c['box'] = [str(min(p[0] for p in pts)), str(max(p[0] for p in pts)),
                    str(min(p[1] for p in pts)), str(max(p[1] for p in pts))]
        c['signs'] = sorted(set(REFL[g] * s for s in c['signs']))
    nd['id'] = node['id'] + '@' + g
    return nd


def shift_class(node, name, dx=Fr(0), dy=Fr(0)):
    nd = copy.deepcopy(node)
    for c in nd['classes']:
        if c['name'] == name:
            b = [Fr(v) for v in c['box']]
            c['box'] = [str(b[0] + dx), str(b[1] + dx), str(b[2] + dy), str(b[3] + dy)]
    return nd


def set_class(node, name, **kw):
    nd = copy.deepcopy(node)
    for c in nd['classes']:
        if c['name'] == name:
            c.update(kw)
    return nd


def labels_e1(names=None):
    return {i: (names[i] if names else 'e1_%d' % i) for i in CORE}
