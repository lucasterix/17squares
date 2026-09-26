"""p2-s13-semi: shared PRODUCER definitions (FLOAT model of chart B' and the node systems).

Chart B' (a1b-chartBprime, chart 'Bp', read-only copies chart.py / kfield.py / inventory.json in this directory):
  13 core squares R13 = [0,1,3,5,6,7,8,10,11,12,14,15,16]; chart vector z in R^39, z = (x_i - x_i^E1, y_i - y_i^E1,
  phi_i) with theta_i = theta_i^E1 + phi_i (signed, one fixed labelled E1 frame, never folded).
  Rows g_p(z) >= 0; side L = U + DL, the rows x<=L / y<=L carry +DL (coefficient aL = 1).
  128 raw branches (6 multi-line core pairs) -> 32 first-order classes (identical exact E1 gradients).
Node systems (SYSTEMS, 128 of them):
  ('cls', c):      rows of class c (representative = first raw branch of the class, members aligned).
  ('alt', a, c):   s12b T2 relaxation for the alternative line a of pair (3,6)/(3,15)/(7,8): the three tight rows
                   TIGHT3 are dropped and the 4 vertex rows of the alternative line of a are added.
Pose set P13 = (phi0, phi3, phi8, phi7); fibre = the other 35 chart coordinates.
Everything numerical in this module is FLOAT (decisions are only accepted after exact replay, see checkA.py).
"""
import os, sys, json, math
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import numpy as np
from fractions import Fraction
import kfield as KF
from chart import chart_def, selections, spec_str, parse_spec

CH = chart_def("Bp")
SQUARES = list(CH["squares"])
VAR = [tuple(v) for v in CH["var"]]
VNAME = ["%d:%s" % v for v in VAR]
VIDX = {n: k for k, n in enumerate(VNAME)}
NV = len(VAR)
assert NV == 39
POSE = ["0:t", "3:t", "8:t", "7:t"]
PID = [VIDX[n] for n in POSE]
FIB = [k for k in range(NV) if k not in PID]

# ---------------- float E1 ----------------
E1F = {}
for _i in range(17):
    _x, _y, _c, _s = KF.SQ[_i]
    E1F[_i] = (KF.fl(_x), KF.fl(_y), KF.fl(_c), KF.fl(_s))
U_F = KF.fl(KF.L)
EK = [(1, 1), (-1, 1), (-1, -1), (1, -1)]

# ---------------- rows ----------------
BRANCH_ROWS = [[spec_str(r) for r in rows] for sel, rows in selections(CH)]
BRANCH_SEL = [sel for sel, rows in selections(CH)]
assert len(BRANCH_ROWS) == 128 and all(len(r) == 47 for r in BRANCH_ROWS)
NFIX = 35
TIGHT3 = ["pair:3:2:6:0", "pair:3:1:15:3", "pair:8:1:7:3"]
ALT = {"6:0:3": ["pair:6:0:3:%d" % k for k in range(4)],
       "15:0:3": ["pair:15:0:3:%d" % k for k in range(4)],
       "7:3:8": ["pair:7:3:8:%d" % k for k in range(4)]}
ALTNAMES = ["6:0:3", "15:0:3", "7:3:8"]
for _t in TIGHT3:
    assert all(_t in r[:NFIX] for r in BRANCH_ROWS)
ALLROWS = sorted({r for b in BRANCH_ROWS for r in b} | {r for a in ALT.values() for r in a})


def aL_of(rid):
    f = rid.split(":")
    return 1.0 if (f[0] == "wall" and f[3] in ("x<=L", "y<=L")) else 0.0


def _pose(z, i):
    x, y, c, s = E1F[i]
    if i in SQUARES:
        dx, dy, ph = z[VIDX["%d:x" % i]], z[VIDX["%d:y" % i]], z[VIDX["%d:t" % i]]
        cp, sp = math.cos(ph), math.sin(ph)
        return x + dx, y + dy, c * cp - s * sp, s * cp + c * sp
    return x, y, c, s


def row_val_grad(rid, z, DL=0.0):
    """float value (side U + DL) and gradient dict {var index: value} of row rid at chart point z (analytic)."""
    f = rid.split(":")
    t = f[0]
    if t == "wall":
        i, k, w = int(f[1]), int(f[2]), f[3]
        x, y, C, S = _pose(z, i)
        e1, e2 = EK[k]
        rx, ry = 0.5 * (C * e1 - S * e2), 0.5 * (S * e1 + C * e2)
        jx, jy = -ry, rx
        ix, iy, it = VIDX["%d:x" % i], VIDX["%d:y" % i], VIDX["%d:t" % i]
        if w == "x>=0":
            return x + rx, {ix: 1.0, it: jx}
        if w == "y>=0":
            return y + ry, {iy: 1.0, it: jy}
        if w == "x<=L":
            return U_F + DL - x - rx, {ix: -1.0, it: -jx}
        return U_F + DL - y - ry, {iy: -1.0, it: -jy}
    if t in ("pair", "strut"):
        o, m, q, k = int(f[1]), int(f[2]), int(f[3]), int(f[4])
        off = 0.5 if t == "pair" else 1.5
        xo, yo, Co, So = _pose(z, o)
        xq, yq, Cq, Sq = _pose(z, q)
        n = [(Co, So), (-So, Co), (-Co, -So), (So, -Co)][m]
        e1, e2 = EK[k]
        rx, ry = 0.5 * (Cq * e1 - Sq * e2), 0.5 * (Sq * e1 + Cq * e2)
        Px, Py = xq + rx, yq + ry
        dx, dy = Px - xo, Py - yo
        val = n[0] * dx + n[1] * dy - off
        g = {}

        def acc(key, v):
            if key in VIDX:
                g[VIDX[key]] = g.get(VIDX[key], 0.0) + v
        acc("%d:x" % q, n[0]); acc("%d:y" % q, n[1])
        acc("%d:x" % o, -n[0]); acc("%d:y" % o, -n[1])
        acc("%d:t" % q, n[0] * (-ry) + n[1] * rx)          # n . J rho_q
        acc("%d:t" % o, (-n[1]) * dx + n[0] * dy)           # (J n) . (P - a_o)
        return val, g
    if t == "shelfmid":
        x, y, C, S = _pose(z, 6)
        return y - 0.5 * C - 1.0, {VIDX["6:y"]: 1.0, VIDX["6:t"]: 0.5 * S}
    raise ValueError(rid)


def rows_grads(rids, z, DL=0.0):
    m = len(rids)
    g = np.zeros(m)
    G = np.zeros((m, NV))
    for p, rid in enumerate(rids):
        v, gd = row_val_grad(rid, z, DL)
        g[p] = v
        for k, val in gd.items():
            G[p, k] = val
    return g, G


# ---------------- classes (grouping by rounded float E1 gradients; rigour does not depend on it) -------------
_Z0 = np.zeros(NV)
_GE1 = {rid: rows_grads([rid], _Z0)[1][0] for rid in ALLROWS}


def _gsig(rid):
    return tuple(np.round(np.append(_GE1[rid], aL_of(rid)), 10))


CLASSES = {}
for _bi, _rows in enumerate(BRANCH_ROWS):
    _key = tuple(sorted(_gsig(r) for r in _rows))
    CLASSES.setdefault(_key, []).append(_bi)
CLASS_LIST = list(CLASSES.values())
assert len(CLASS_LIST) == 32 and sorted(b for c in CLASS_LIST for b in c) == list(range(128))


def align(rep, mem):
    """member rows matched position-wise to the representative rows by (rounded) E1 gradient signature"""
    pool = {}
    for rid in mem:
        pool.setdefault(_gsig(rid), []).append(rid)
    out = []
    for rid in rep:
        out.append(pool[_gsig(rid)].pop())
    assert all(len(v) == 0 for v in pool.values())
    return out


def system_rows(sysdef):
    """(rep rows, list of aligned member row lists) of a node system"""
    if sysdef[0] == "cls":
        c = sysdef[1]
        a = None
    else:
        a, c = sysdef[1], sysdef[2]
    mem = CLASS_LIST[c]
    rep = BRANCH_ROWS[mem[0]]
    al = [align(rep, BRANCH_ROWS[b]) for b in mem]
    if a is None:
        return rep, al
    keep = [p for p, r in enumerate(rep) if r not in TIGHT3]
    rep2 = [rep[p] for p in keep] + ALT[a]
    al2 = [[row[p] for p in keep] + ALT[a] for row in al]
    return rep2, al2


SYSTEMS = [("cls", c) for c in range(32)] + [("alt", a, c) for a in ALTNAMES for c in range(32)]
SYSROWS = [system_rows(s) for s in SYSTEMS]


def sysname(s):
    return "cls%d" % s[1] if s[0] == "cls" else "alt%s/cls%d" % (s[1], s[2])


# ---------------- Hessian bounds ----------------
def load_hess(fn):
    """json of hess_arb.py -> dict row -> NV x NV float matrix (diag: bound of positive part; offdiag: |.| bound)"""
    d = json.load(open(fn))
    out = {}
    for rid, r in d["rows"].items():
        M = np.zeros((NV, NV))
        for a, b, val in r["entries"]:
            v = float(Fraction(val))
            ia, ib = VIDX[a], VIDX[b]
            M[ia, ib] = v
            M[ib, ia] = v
        out[rid] = M
    return out, d


def system_hess(si, HB, hinf):
    """per position: matrix = max over the rows the members place at that position (plus, for multi-line slot
    positions of 'cls' systems, over both rows of the slot) times hinf"""
    rep, al = SYSROWS[si]
    Ms = []
    for p in range(len(rep)):
        rows = {mrow[p] for mrow in al}
        M = np.zeros((NV, NV))
        for r in rows:
            M = np.maximum(M, HB[r])
        Ms.append(hinf * M)
    return Ms
