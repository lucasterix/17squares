"""families.py -- the exact (B2) translation families of TEAM-B-R02-RTI, rebuilt here (worker rti-flow).

Python 3.12 stdlib; never -O.  Imports kfield.py (copy with attribution) only.

A family is  C(tau) = BASE + tau*v  (translations of the seven tilted squares T = (0,3,4,5,7,8,13)),
L(tau) = U - tau, tau in (0, TAU0].  Parameter indices as in RTI (e1_local.py): for i in T,
(dx_i, dy_i, dth_i) at 3*T.index(i) + (0, 1, 2); index 21 = dL.
  * rays H1..H4: exact translation-only first-order rays, read from inputs/fo_rays.json (byte copy
    of teams/team-b/runs/20260923-01/rti/logs/fo_rays.json, committed in WIP snapshot dd44866,
    sha256 f8f997d6e47564ed4013e565d789be99336cb59f9ea441c3966326302cf115f5), entries in K or Q;
  * family A (m = 10) at bases E1 and E1p: the explicit sliding direction of RTI Theorem 4
    (re-implemented here from its description in RTI.tex and b2_family.direction()).
TAU0 values are those certified in RTI (logs/b2_family.json): A 1/1024, H1 1/4096, H2 1/4096,
H3 1/8192, H4 1/8192.  Admissibility of the seven squares on (0, TAU0] is re-checked here
(check_cluster) with this worker's own code.
"""
import hashlib
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kfield  # noqa: E402
from kfield import K  # noqa: E402
from flowgeo import Jet, Obstacle, sgn, half, StructureBreak  # noqa: E402

T = (0, 3, 4, 5, 7, 8, 13)
AXIS = (1, 2, 6, 9, 10, 11, 12, 14, 15, 16)
RAYS_SHA = 'f8f997d6e47564ed4013e565d789be99336cb59f9ea441c3966326302cf115f5'
TAU0 = {'H1': Fr(1, 4096), 'H2': Fr(1, 4096), 'H3': Fr(1, 8192), 'H4': Fr(1, 8192),
        'A@E1': Fr(1, 1024), 'A@E1p': Fr(1, 1024)}
RAY_KEY = {'H1': 'H1 single fault y=1', 'H2': 'H2 frame', 'H3': 'H3 frame + R_T^v',
           'H4': 'H4 all tight TI capacities listed'}

_B = {}


def bases():
    """E1 (exact, K) and E1p (square 13 slid by -sigma*u until its lower-left edge line passes
    through the corner (2, 1) of square 9).  Returns dict name -> (L, list of (cx, cy, c, s))."""
    if _B:
        return _B
    E = kfield.e1_exact()
    L, sq = E['L'], list(E['sq'])
    c, s = E['c'], E['s']
    _B['E1'] = (L, list(sq))
    x13, y13 = sq[13][0], sq[13][1]
    sig = c * x13 + s * y13 - Fr(1, 2) - 2 * c - s
    sq1 = list(sq)
    sq1[13] = (x13 - sig * c, y13 - sig * s, c, s)
    _B['E1p'] = (L, sq1)
    return _B


def rays():
    path = os.path.join(HERE, 'inputs', 'fo_rays.json')
    raw_b = open(path, 'rb').read()
    assert hashlib.sha256(raw_b).hexdigest() == RAYS_SHA, 'fo_rays.json hash mismatch'
    raw = json.loads(raw_b.decode('utf-8'))
    out = {}
    for key, lst in raw.items():
        v = {}
        for k, x in enumerate(lst):
            if 'q' in x:
                val = Fr(x['q'])
                if val != 0:
                    v[k] = val
            else:
                val = K([int(a) for a in x['n']], int(x['d']))
                if not val.is_zero():
                    v[k] = val
        out[key] = v
    return out


def direction_A(m=Fr(10)):
    E = kfield.e1_exact()
    c, s = E['c'], E['s']
    v = {}

    def put(i, dx, dy):
        k = 3 * T.index(i)
        v[k], v[k + 1] = dx, dy
    put(13, -s * s, s * c)
    put(3, -s * s, s * c)
    put(7, K.const(0), K.const(-m))
    put(8, m * c * s, -m * c * c)
    put(4, m * c * s, -m * c * c)
    put(0, -s * s, s * c)
    put(5, K.const(-1), K.const(0))
    v[21] = Fr(-1)
    return v


def family(name):
    """returns (base name, v, TAU0)."""
    if name.startswith('A@'):
        return name[2:], direction_A(), TAU0[name]
    R = rays()
    pref = RAY_KEY[name]
    keys = [k for k in R if k.startswith(pref)]
    assert len(keys) == 1, (name, keys)
    v = R[keys[0]]
    assert v.get(21) == -1, 'dL must be -1'
    for i in range(len(T)):
        assert 3 * i + 2 not in v, 'translation-only ray expected'
    return 'E1', v, TAU0[name]


def config(name, mode, tau=None, piece=None, ropen=False):
    """seven obstacles and L along the family.
    mode 'jet'  : exact Jets on a piece (ta, tb] (or (ta, tb) if ropen) of (0, TAU0] (default the
                  whole interval); ta, tb rational or in K:
                  tau = ta + sigma, each coordinate  (x0 + dx*ta) + dx*sigma,  sigma in (0, tb - ta];
    mode 'at'   : exact K values at the given tau (rational or K);
    mode 'float': floats at tau (DISCOVERY ONLY).
    Returns (L, obstacles, TAU0)."""
    base, v, tau0 = family(name)
    L0, sq0 = bases()[base]
    ta, tb = (Fr(0), tau0) if piece is None else piece
    if mode == 'jet':
        assert 0 <= ta < tb <= tau0
    obs = []
    for idx, i in enumerate(T):
        cx, cy, c, s = sq0[i]
        dx, dy = v.get(3 * idx, 0), v.get(3 * idx + 1, 0)
        if mode == 'jet':
            obs.append(Obstacle(Jet(cx + dx * ta, dx, tb - ta, ropen), Jet(cy + dy * ta, dy, tb - ta, ropen),
                                c, s, i))
        elif mode == 'at':
            obs.append(Obstacle(cx + dx * tau, cy + dy * tau, c, s, i))
        else:
            obs.append(Obstacle(float(cx) + float(dx) * tau, float(cy) + float(dy) * tau,
                                float(c), float(s), i))
    dL = v.get(21)
    if mode == 'jet':
        L = Jet(L0 + dL * ta, dL, tb - ta, ropen)
    elif mode == 'at':
        L = L0 + dL * tau
    else:
        L = float(L0) + float(dL) * tau
    return L, obs, tau0


def e1_axis_squares(base='E1'):
    L0, sq0 = bases()[base]
    return [(i, sq0[i][0], sq0[i][1]) for i in AXIS]


def check_cluster(L, obs):
    """exact admissibility of the obstacle squares in [0, L]^2: for every pair an edge line of one
    square with all four vertex margins of the other >= 0; every vertex coordinate in [0, L]."""
    for a in range(len(obs)):
        for b2 in range(a + 1, len(obs)):
            found = False
            for (P, Q) in ((obs[a], obs[b2]), (obs[b2], obs[a])):
                c, s = P.c, P.s
                for (nx, ny) in ((c, s), (-s, c), (-c, -s), (s, -c)):
                    try:
                        good = all(sgn(nx * (x - P.zx) + ny * (y - P.zy) - half(1)) >= 0
                                   for (x, y) in Q.verts())
                    except StructureBreak:
                        good = False      # this axis does not separate on the whole interval
                    if good:
                        found = True
                        break
                if found:
                    break
            assert found, f'pair {obs[a].label}-{obs[b2].label} not separated'
    for o in obs:
        for (x, y) in o.verts():
            for g in (x, y, L - x, L - y):
                assert sgn(g) >= 0, f'square {o.label} leaves the container'
    return True
