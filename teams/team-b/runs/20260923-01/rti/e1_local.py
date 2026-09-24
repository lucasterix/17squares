"""e1_local.py -- exact local machinery at E1 (L = U) for worker rti.

Python 3.12 standard library only; never with -O.  Imports kfield.py and cap_kernel.py (this
directory) only.

Bases (all exact in K, all admissible at L = U; re-verified by check_bases()):
  'E1'   the archived E1 (archive/legacy_workspace/root_exact2.py positions of 13 and 4);
  'E1p'  E1 with square 13 slid by -sigma*u (u = (c, s) its edge direction) until its lower-left
         edge passes through the corner (2, 1) of square 9  (TI-tightness of the vertical capacity);
  'E1pp' E1p with square 4 slid by -gap*u until it touches 13 (flush).
Tilted squares T = (0, 3, 4, 5, 7, 8, 13); axis family A = (1, 2, 6, 9, 10, 11, 12, 14, 15, 16).
Motion parameters: for i in T, (dx_i, dy_i, dth_i) -> index 3*T.index(i) + (0, 1, 2); index 21 = dL;
index 22 = dh (fault-line height; the unshifted height is h = 1).
A motion vector v (dict index -> rational) defines the family
    centres  c_i + tau*(dx_i, dy_i),   L = U + tau*dL,   h = 1 + tau*dh
exactly (mode 'lin', translations only) or to first order (mode 'dual', rotations allowed:
(c, s) -> (c - tau*dth*s, s + tau*dth*c), exact to first order).
Capacity suite for a configuration (the ten axis squares are the family, NOT placed):
  vert  = cap_(0,1)(L; T)            (vertical lines, no cut)            requirement >= 10
  horiz = cap_(1,0)(L; T)            (horizontal lines, no cut)          requirement >= 10
  band  = cap_(1,0)(L; T; y in (0,h))(horizontal lines in the band)      requirement >= 4
  above = cap_(0,1)(L; T; cut y<=h)  (vertical lines above the line)     requirement >= 6
  (the split requirement is the integer form of the fault-line inequality with the E1 counts 4 + 6:
   k <= band and 10 - k <= above for the number k of axis squares below the line.)
"""
from fractions import Fraction as Fr
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kfield  # noqa: E402
from kfield import K  # noqa: E402
from cap_kernel import Jet, verts, capacity, sgn, lt, le, is_zero, dot, StructureBreak  # noqa: E402

T = (0, 3, 4, 5, 7, 8, 13)
A = (1, 2, 6, 9, 10, 11, 12, 14, 15, 16)
NPAR = 23
PNAMES = [f'{a}{i}' for i in T for a in ('x', 'y', 'th')] + ['L', 'h']

_BASES = {}


def bases():
    if _BASES:
        return _BASES
    E = kfield.e1_exact()
    L, sq = E['L'], list(E['sq'])
    c, s = E['c'], E['s']
    _BASES['E1'] = (L, list(sq))
    x13, y13 = sq[13][0], sq[13][1]
    sig = c * x13 + s * y13 - Fr(1, 2) - 2 * c - s
    sq1 = list(sq)
    sq1[13] = (x13 - sig * c, y13 - sig * s, c, s)
    _BASES['E1p'] = (L, sq1)
    x4, y4 = sq1[4][0], sq1[4][1]
    gap = (x4 - sq1[13][0]) * c + (y4 - sq1[13][1]) * s - 1
    sq2 = list(sq1)
    sq2[4] = (x4 - gap * c, y4 - gap * s, c, s)
    _BASES['E1pp'] = (L, sq2)
    _BASES['_sig'] = sig
    _BASES['_gap4'] = gap
    return _BASES


def moved(base, v, mode='lin', tau0=None):
    """configuration (L, squares) along the family defined by motion vector v (dict)."""
    L0, sq0 = bases()[base]
    def J(p, q):
        return Jet(p, q, mode, tau0)
    out = []
    for i, q in enumerate(sq0):
        cx, cy, c, s = q
        if i in T:
            k = 3 * T.index(i)
            dx, dy, dth = v.get(k, 0), v.get(k + 1, 0), v.get(k + 2, 0)
            if mode == 'lin':
                assert dth == 0, 'lin mode: translations only'
                out.append((J(cx, dx), J(cy, dy), J(c, 0), J(s, 0)))
            else:
                out.append((J(cx, dx), J(cy, dy), J(c, -dth * s), J(s, dth * c)))
        else:
            out.append((J(cx, 0), J(cy, 0), J(c, 0), J(s, 0)))
    return J(L0, v.get(21, 0)), out, J(Fr(1), v.get(22, 0))


def static(base):
    L0, sq0 = bases()[base]
    return L0, sq0, Fr(1)


def suite(L, sq, h, which=('vert', 'horiz', 'band', 'above')):
    obs = [verts(sq[i]) for i in T]
    out = {}
    V01, H10 = ((0, 1), (1, 0)), ((1, 0), (0, -1))
    for w in which:
        if w == 'vert':
            out[w] = capacity(L, obs, V01[0], V01[1])
        elif w == 'horiz':
            out[w] = capacity(L, obs, H10[0], H10[1])
        elif w == 'band':
            # horizontal lines, n = (0,-1): w = -y; band y in (0, h) <-> w in (-h, 0)
            out[w] = capacity(L, obs, H10[0], H10[1], w_range=(-h, 0))
        elif w == 'above':
            out[w] = capacity(L, obs, V01[0], V01[1], cut_lo=h)
    return out


REQ = {'vert': 10, 'horiz': 10, 'band': 4, 'above': 6}


# ----------------------------------------------------------------------------- contacts among T
def pair_margins(L, sq):
    """for each pair of tilted squares and each square/wall, the list of exact separation margins
    under the SAT axis chosen at the base (the axis with all margins >= 0 at the base).
    Returns list of (label, margin) with margin >= 0 required."""
    out = []
    P = {i: verts(sq[i]) for i in T}
    for ia in range(len(T)):
        for ib in range(ia + 1, len(T)):
            i, j = T[ia], T[ib]
            out.append((f'pair {i}-{j}', i, j))
    for i in T:
        out.append((f'wall {i}', i, None))
    return out


def axis_margins(sq, a, b):
    """the 4 vertex margins of square b w.r.t. each of the 4 edge lines of square a:
    n_k . (vertex - centre_a) - 1/2."""
    cx, cy, c, s = sq[a]
    res = []
    for nx, ny in ((c, s), (-s, c), (-c, -s), (s, -c)):
        res.append([nx * (px - cx) + ny * (py - cy) - Fr(1, 2) for (px, py) in verts(sq[b])])
    return res


def choose_axes(base):
    """for each pair of tilted squares: the list of (owner, axis index) whose four margins are all
    >= 0 at the base (exact).  Walls: vertex coordinates."""
    L0, sq0 = bases()[base]
    res = {}
    for ia in range(len(T)):
        for ib in range(ia + 1, len(T)):
            i, j = T[ia], T[ib]
            good = []
            for a, b in ((i, j), (j, i)):
                for k, ms in enumerate(axis_margins(sq0, a, b)):
                    if all(sgn(m) >= 0 for m in ms):
                        good.append((a, b, k, tuple(sgn(m) for m in ms)))
            assert good, f'pair {i},{j} not separated at base'
            res[(i, j)] = good
    return res


def check_bases():
    from cap_kernel import admissible
    for nm in ('E1', 'E1p', 'E1pp'):
        L0, sq0 = bases()[nm]
        assert admissible(sq0, L0), nm
    return True
