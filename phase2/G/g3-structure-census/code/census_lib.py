"""G3 structure census: data loading + structural features of 17-square configurations (FLOAT only).

Pose vector X = [x_0..x_16, y_0..y_16, t_0..t_16]; square i = centre + R(t_i)[-1/2,1/2]^2.
Every configuration is normalised (translated so that its bounding box touches x=0 and y=0) and its
container side is taken as the bounding-box side L = max(width, height).  Feasibility is re-checked with the
exact-formula SAT gap in float (sep_min >= -FEASTOL), otherwise the configuration is dropped.
All numbers produced here are FLOAT evidence, never bounds.
"""
import json, glob, math, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from core_s6 import pair_gaps, sep_min, normalize  # noqa: E402

N = 17
WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
U = 4.675530093604550951634
V = 11689 / 2500
FEASTOL = 1e-9


def tilts(X):
    d = np.degrees(X[2 * N:3 * N]) % 90.0
    sg = np.where(d > 45.0, d - 90.0, d)
    return np.abs(sg), sg


# ----------------------------------------------------------------------------------------------- loading
def _add(out, src, key, X, Lmax):
    X = np.asarray(X, float)
    if X.shape[0] < 3 * N:
        return
    X = X[:3 * N]
    Xn, L = normalize(X, N)
    if L > Lmax:
        return
    if sep_min(Xn, N, L) < -FEASTOL:
        return
    out.append((src, key, Xn, float(L)))


def load_catalogue(out, Lmax):
    for k, l in enumerate(open(WS + '/phase1/C/catalogue.jsonl')):
        r = json.loads(l)
        _add(out, 'cat', 'cat%d' % k, r['X'], Lmax)


def load_basins(out, Lmax):
    for k, r in enumerate(json.load(open(WS + '/work/probe-structure/basins_all.json'))):
        sq = np.array(r['sq'], float)
        _add(out, 'bas', 'bas%d' % k, np.concatenate([sq[:, 0], sq[:, 1], sq[:, 2]]), Lmax)


def load_paths(out, Lmax):
    pat = re.compile(r'"Lsq": ([0-9.eE+-]+)')
    for fn in sorted(glob.glob(WS + '/phase1/C/runs/camp17*_path.jsonl')):
        tag = os.path.basename(fn).replace('_path.jsonl', '')
        for k, l in enumerate(open(fn)):
            m = pat.search(l)
            if m is None or float(m.group(1)) > Lmax + 1e-6:
                continue
            r = json.loads(l)
            _add(out, 'path', '%s:%d:%d' % (tag, r.get('seed', -1), k), r['X'], Lmax)


S6FILES = ['alpha_cont', 'alpha_cont2', 'alpha_witnesses', 'basin_clamp', 'burns_clamp', 'e1_clamp',
           't1_class', 't1_class_extra', 't2_ring']


def load_s6(out, Lmax):
    for f in S6FILES:
        fn = WS + '/phase2/S6/s6-scout/runs/%s.jsonl' % f
        for k, l in enumerate(open(fn)):
            r = json.loads(l)
            if r.get('X') is None or r.get('L') is None:
                continue
            _add(out, 's6', 's6:%s:%d' % (f, k), r['X'], Lmax)


def load_all(Lmax=U + 0.05, which=('cat', 'bas', 'path', 's6')):
    out = []
    if 'cat' in which:
        load_catalogue(out, Lmax)
    if 'bas' in which:
        load_basins(out, Lmax)
    if 's6' in which:
        load_s6(out, Lmax)
    if 'path' in which:
        load_paths(out, Lmax)
    return out


# ----------------------------------------------------------------------------------------------- geometry
EV = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float) * 0.5


def verts(X):
    x, y, t = X[:N], X[N:2 * N], X[2 * N:3 * N]
    c, s = np.cos(t), np.sin(t)
    vx = x[:, None] + EV[None, :, 0] * c[:, None] - EV[None, :, 1] * s[:, None]
    vy = y[:, None] + EV[None, :, 0] * s[:, None] + EV[None, :, 1] * c[:, None]
    return vx, vy


def point_square_dist(px, py, X):
    """Euclidean distance from point (px,py) to each closed unit square (0 if inside)."""
    x, y, t = X[:N], X[N:2 * N], X[2 * N:3 * N]
    dx, dy = px - x, py - y
    c, s = np.cos(t), np.sin(t)
    u = c * dx + s * dy
    w = -s * dx + c * dy
    eu = np.maximum(np.abs(u) - 0.5, 0.0)
    ew = np.maximum(np.abs(w) - 0.5, 0.0)
    return np.hypot(eu, ew)


CORNERS = ('SW', 'SE', 'NW', 'NE')


def features(X, L, ctol=1e-6):
    """structural features of one normalised configuration (dict of numpy arrays / ints)."""
    x, y, t = X[:N], X[N:2 * N], X[2 * N:3 * N]
    tau, sg = tilts(X)
    h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
    g = {'W': x - h, 'E': L - x - h, 'S': y - h, 'N': L - y - h}
    G = pair_gaps(X, N)
    f = dict(L=L, tau=tau, sg=sg, wall_gap=g, G=G, x=x, y=y)
    # corners: chebyshev corner distance of each square = max of its two wall gaps
    cd = {'SW': np.maximum(g['S'], g['W']), 'SE': np.maximum(g['S'], g['E']),
          'NW': np.maximum(g['N'], g['W']), 'NE': np.maximum(g['N'], g['E'])}
    cp = {'SW': (0.0, 0.0), 'SE': (L, 0.0), 'NW': (0.0, L), 'NE': (L, L)}
    f['corner_cheb'] = cd
    f['corner_eucl'] = {c: point_square_dist(cp[c][0], cp[c][1], X) for c in CORNERS}
    # contacts
    A = np.abs(G) < ctol
    np.fill_diagonal(A, False)
    f['A'] = A
    Wt = np.stack([g['W'] < ctol, g['E'] < ctol, g['S'] < ctol, g['N'] < ctol], 1)
    f['Wt'] = Wt
    f['deg'] = A.sum(1) + Wt.sum(1)
    return f


def components(mask_nodes, adj):
    """connected components (lists) of the subgraph induced by mask_nodes in boolean adjacency adj."""
    nodes = [i for i in range(N) if mask_nodes[i]]
    seen = set()
    comps = []
    for s in nodes:
        if s in seen:
            continue
        st = [s]
        seen.add(s)
        comp = []
        while st:
            u = st.pop()
            comp.append(u)
            for v in np.where(adj[u])[0]:
                if mask_nodes[v] and v not in seen:
                    seen.add(v)
                    st.append(v)
        comps.append(sorted(comp))
    return comps


from numba import njit


@njit(cache=True)
def _gap_pair(xi, yi, ti, xj, yj, tj):
    ci = math.cos(ti); si = math.sin(ti); cj = math.cos(tj); sj = math.sin(tj)
    dx = xj - xi; dy = yj - yi
    D = tj - ti
    h = 0.5 * (abs(math.cos(D)) + abs(math.sin(D)))
    pm = max(abs(ci * dx + si * dy), abs(-si * dx + ci * dy), abs(cj * dx + sj * dy), abs(-sj * dx + cj * dy))
    return pm - 0.5 - h


@njit(cache=True)
def _loose_scan(X, n, L, alive, dirs, eps, tol):
    """loose[i]=1 if some direction d (x,y,t) moves square i alone by eps*d keeping every gap to alive squares
    and walls >= min(old,0)-tol."""
    out = np.zeros(n, np.int64)
    for i in range(n):
        if alive[i] == 0:
            continue
        xi = X[i]; yi = X[n + i]; ti = X[2 * n + i]
        nb = []
        for j in range(n):
            if j != i and alive[j] == 1:
                if (X[j] - xi) ** 2 + (X[n + j] - yi) ** 2 < 2.3:
                    nb.append(j)
        old = np.empty(len(nb))
        for k in range(len(nb)):
            j = nb[k]
            old[k] = min(_gap_pair(xi, yi, ti, X[j], X[n + j], X[2 * n + j]), 0.0)
        h0 = 0.5 * (abs(math.cos(ti)) + abs(math.sin(ti)))
        w0 = np.array([min(xi - h0, 0.0), min(L - xi - h0, 0.0), min(yi - h0, 0.0), min(L - yi - h0, 0.0)])
        for d in range(dirs.shape[0]):
            ok = True
            xn = xi + eps * dirs[d, 0]; yn = yi + eps * dirs[d, 1]; tn = ti + eps * dirs[d, 2]
            hn = 0.5 * (abs(math.cos(tn)) + abs(math.sin(tn)))
            if xn - hn < w0[0] - tol or L - xn - hn < w0[1] - tol or yn - hn < w0[2] - tol or L - yn - hn < w0[3] - tol:
                continue
            for k in range(len(nb)):
                j = nb[k]
                if _gap_pair(xn, yn, tn, X[j], X[n + j], X[2 * n + j]) < old[k] - tol:
                    ok = False
                    break
            if ok:
                out[i] = 1
                break
    return out


_rng = np.random.default_rng(12345)
_D = _rng.normal(size=(1500, 3))
_D /= np.linalg.norm(_D, axis=1)[:, None]
DIRS = np.vstack([_D, np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)])


def loose_squares(X, L, eps=1e-4, tol=1e-10, rounds=3):
    """iterated single-square mobility test (FLOAT, direction sampling).  Returns boolean array."""
    alive = np.ones(N, np.int64)
    loose = np.zeros(N, bool)
    for _ in range(rounds):
        lo = _loose_scan(X, N, L, alive, DIRS, eps, tol).astype(bool)
        new = lo & ~loose
        if not new.any():
            break
        loose |= lo
        alive = (~loose).astype(np.int64)
    return loose
