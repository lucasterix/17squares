# stats.py -- g9: statistics of exact cell tables: per-cell distributions, kill rates, E1 control, basins.
# Integer tests (exact): a pattern is killed by a table iff sum of its 17 cell values > M.
# Sampling statistics (kill rates on random patterns) are FLOAT (Monte Carlo).
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction as Fr
from common import T_U, T_U2, CLASSES

ROOT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
E1_JSON = ROOT + '/phase1/shared/e1_exact.json'
BASINS = ROOT + '/work/probe-structure/basins_all.json'
G8 = ROOT + '/phase2/G/g8-occupancy-tiling/out'


def class_of_deg(d):
    """signed orientation phi mod 90 in [0,45] -> class index (first class containing it)."""
    for c, (name, lo, hi) in enumerate(CLASSES):
        if lo <= d <= hi:
            return c
    raise ValueError(d)


def pose_cells(sq, Tside, Ttab, n):
    """sq: list of (x, y, phi_rad) of a packing in [0,Tside]^2.  Centres are mapped affinely from
    [1/2, Tside-1/2] to [1/2, Ttab-1/2] (identity when Tside == Ttab).  Returns list of (k, class) for the
    SIGNED tables: phi mod 90 in [0,45] -> cell (i,j); in (45,90) -> cell (j,i) with tilt 90-phi."""
    out = []
    s = (float(Ttab) - 1) / (float(Tside) - 1)
    h = (float(Ttab) - 1) / n
    for (x, y, ph) in sq:
        X = 0.5 + (x - 0.5) * s; Y = 0.5 + (y - 0.5) * s
        i = min(n - 1, max(0, int((X - 0.5) // h))); j = min(n - 1, max(0, int((Y - 0.5) // h)))
        d = math.degrees(ph) % 90.0
        if d <= 45.0:
            out.append((j * n + i, class_of_deg(d)))
        else:
            out.append((i * n + j, class_of_deg(90.0 - d)))
    return out


def e1_poses():
    d = json.load(open(E1_JSON))
    out = []
    for s in d['squares']:
        x, y, c, sn = s['float']
        out.append((x, y, math.atan2(sn, c)))
    return out, float(str(d['U_float']).strip('[').split()[0])


def basins():
    d = json.load(open(BASINS))
    return [(e['L'], [tuple(v) for v in e['sq']]) for e in d]


def tuple_sum(tab, cells_cls, mode):
    """mode 'signed': cls tables with (k, class); 'all': orientation unknown."""
    if mode == 'all':
        return sum(tab['all'][k] for k, c in cells_cls)
    return sum(tab['cls'][c][k] for k, c in cells_cls)


def g8_forbidden_masks(tag='TU'):
    """forbidden placements (all D4 images x translations in the 6x6 grid) of g8's verified minimal
    infeasible tile sets (read-only use of g8 output).  Returns (masks uint8 [m,36] with index j*6+i, sizes)."""
    n = 6
    shapes = []
    for f in ['minsets_4x4_%s.json' % tag, 'minsets_1x6_%s.json' % tag]:
        p = os.path.join(G8, f)
        if os.path.exists(p):
            shapes += [[tuple(c) for c in r['cells']] for r in json.load(open(p))['minimal']]
    rows = set()
    for sh in shapes:
        for sx in (1, -1):
            for sy in (1, -1):
                for sw in (False, True):
                    Tt = [((b if sw else a) * sx, (a if sw else b) * sy) for a, b in sh]
                    ma = min(x for x, y in Tt); mb = min(y for x, y in Tt)
                    Tt = [(x - ma, y - mb) for x, y in Tt]
                    wa = max(x for x, y in Tt) + 1; hb = max(y for x, y in Tt) + 1
                    for oa in range(n - wa + 1):
                        for ob in range(n - hb + 1):
                            rows.add(tuple(sorted((y + ob) * n + (x + oa) for x, y in Tt)))
    M = np.zeros((len(rows), n * n), np.float32)
    for r, cells in enumerate(sorted(rows)):
        M[r, list(cells)] = 1
    return M, M.sum(1), len(shapes)


def random_patterns(nc, N, S, rng):
    return np.argsort(rng.random((S, nc)), axis=1)[:, :N]


def survivors_6x6(S, rng, tag='TU', batch=20000):
    Mm, sz, nsh = g8_forbidden_masks(tag)
    acc = []
    tried = 0
    while sum(len(a) for a in acc) < S:
        P = random_patterns(36, 17, batch, rng)
        V = np.zeros((batch, 36), np.float32)
        np.put_along_axis(V, P, 1, axis=1)
        hit = (V @ Mm.T) >= (sz[None, :] - 0.5)
        ok = ~hit.any(1)
        acc.append(P[ok])
        tried += batch
    A = np.concatenate(acc)[:S]
    return A, tried, nsh


CATALOGUE = ROOT + '/phase1/C/catalogue.jsonl'


def catalogue():
    """phase-1 blind-search catalogue: X = (x[0:17], y[17:34], theta[34:51]) centres in [0,L]^2 (core.py layout)."""
    out = []
    seen = set()
    for line in open(CATALOGUE):
        e = json.loads(line)
        key = e.get('dedup')
        if key in seen:
            continue
        seen.add(key)
        X = e['X']
        sq = [(X[i], X[17 + i], X[34 + i]) for i in range(17)]
        out.append((e['L'], sq))
    return out
