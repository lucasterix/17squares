"""g11core.py -- 2-D support-potential bounds for unit-square families (strand G11).

Conventions (as chain_lemma_v2.tex): square i = closed unit square, centre z_i=(x_i,y_i), orientation phi_i
(ccw, radians, one global frame).  omega_i(n) = |n.u_i| + |n.v_i| is its width in the unit direction n.
Relation (i,j,n,h):  n.(z_j - z_i) >= h,  valid in the configuration because
   gap_n(i,j) = n.(z_j-z_i) - (omega_i(n)+omega_j(n))/2  and  h = (omega_i+omega_j)/2 + min(0,gap)
(exact correction: every admitted relation holds at the stored coordinates, disjointness never used).
Container walls:  omega_i(e1)/2 <= x_i <= L - omega_i(e1)/2, same for y.

Bounds (all are lower bounds for L, valid for every family in [0,L]^2):
  AC(R)  : arc consistency with exact convex-polygon domains K_i for the centres (tree certificates,
           conic turns at every square, closure = emptiness of some K_i); bisection in L.
  LP(R)  : fixed-angle LP  min L  s.t. relations R and walls (general stresses).
Relation grammars:
  'sat'  : for each pair the 8 face normals of the two squares (the SAT candidates), admitted if gap>=-tol
  'dplus': every direction of D+ = {axes} U {all face normals of all squares}, admitted if gap>=-tol
  'uv'   : directions {+-e1,+-e2,+-u_psi,+-v_psi} only (two-direction layered DP), max over psi
"""
import math
import numpy as np
from numba import njit

MAXV = 160

# ----------------------------------------------------------------------------------------------
# geometry helpers
# ----------------------------------------------------------------------------------------------
def omega_dir(phi, n):
    c, s = math.cos(phi), math.sin(phi)
    return abs(n[0] * c + n[1] * s) + abs(-n[0] * s + n[1] * c)


def side_of(P):
    """bounding-box side of a configuration P (array n x 3) after translation to the origin."""
    P = np.asarray(P, float)
    h = 0.5 * (np.abs(np.cos(P[:, 2])) + np.abs(np.sin(P[:, 2])))
    return max((P[:, 0] + h).max() - (P[:, 0] - h).min(), (P[:, 1] + h).max() - (P[:, 1] - h).min())


def normalize(P):
    P = np.array(P, float)
    h = 0.5 * (np.abs(np.cos(P[:, 2])) + np.abs(np.sin(P[:, 2])))
    P[:, 0] -= (P[:, 0] - h).min()
    P[:, 1] -= (P[:, 1] - h).min()
    return P, side_of(P)


def min_sep(P, L):
    """float SAT: min over pairs of max-over-8-normals gap, and min wall slack (>=0 means genuine packing)."""
    P = np.asarray(P, float)
    n = len(P)
    worst = 1e9
    for i in range(n):
        w = 0.5 * (abs(math.cos(P[i, 2])) + abs(math.sin(P[i, 2])))
        worst = min(worst, P[i, 0] - w, P[i, 1] - w, L - P[i, 0] - w, L - P[i, 1] - w)
    for i in range(n):
        for j in range(i + 1, n):
            best = -1e9
            for k in (i, j):
                for m in range(4):
                    a = P[k, 2] + m * math.pi / 2
                    nn = (math.cos(a), math.sin(a))
                    g = nn[0] * (P[j, 0] - P[i, 0]) + nn[1] * (P[j, 1] - P[i, 1]) - 0.5 * (
                        omega_dir(P[i, 2], nn) + omega_dir(P[j, 2], nn))
                    best = max(best, g)
            worst = min(worst, best)
    return worst


# ----------------------------------------------------------------------------------------------
# relations
# ----------------------------------------------------------------------------------------------
def face_normals(phi):
    return [(math.cos(phi + m * math.pi / 2), math.sin(phi + m * math.pi / 2)) for m in range(4)]


def relations_sat(P, tol=1e-7):
    """all (i,j,nx,ny,h,gap) with n a face normal of i or j and gap_n(i,j) >= -tol."""
    P = np.asarray(P, float)
    n = len(P)
    out = []
    for i in range(n):
        for j in range(i + 1, n):
            dz = P[j, :2] - P[i, :2]
            seen = []
            for k in (i, j):
                for nn in face_normals(P[k, 2]):
                    if any(abs(nn[0] - a) < 1e-13 and abs(nn[1] - b) < 1e-13 for a, b in seen):
                        continue
                    seen.append(nn)
                    wi = omega_dir(P[i, 2], nn); wj = omega_dir(P[j, 2], nn)
                    g = nn[0] * dz[0] + nn[1] * dz[1] - 0.5 * (wi + wj)
                    if g >= -tol:
                        out.append((i, j, nn[0], nn[1], 0.5 * (wi + wj) + min(0.0, g), g))
    return out


def dir_set_dplus(P, extra=()):
    """axes plus all face normals of all squares (as unit vectors, deduplicated, all 4 rotations)."""
    angs = [0.0]
    for ph in np.asarray(P, float)[:, 2]:
        a = ph % (math.pi / 2)
        if all(min(abs(a - b), math.pi / 2 - abs(a - b)) > 1e-12 for b in angs):
            angs.append(a)
    for a in extra:
        a = a % (math.pi / 2)
        if all(min(abs(a - b), math.pi / 2 - abs(a - b)) > 1e-12 for b in angs):
            angs.append(a)
    dirs = []
    for a in angs:
        for m in range(4):
            dirs.append((math.cos(a + m * math.pi / 2), math.sin(a + m * math.pi / 2)))
    # exact axes
    out = []
    for d in dirs:
        dx, dy = d
        if abs(dx) < 1e-15: dx = 0.0
        if abs(dy) < 1e-15: dy = 0.0
        out.append((dx, dy))
    return out


def relations_dirs(P, dirs, tol=1e-7, pairs=None):
    """relations along an explicit direction list (both orders are covered because dirs contains -n)."""
    P = np.asarray(P, float)
    n = len(P)
    D = np.array(dirs, float)
    out = []
    cs = np.cos(P[:, 2]); sn = np.sin(P[:, 2])
    # widths W[i,d]
    W = np.abs(D[None, :, 0] * cs[:, None] + D[None, :, 1] * sn[:, None]) + \
        np.abs(-D[None, :, 0] * sn[:, None] + D[None, :, 1] * cs[:, None])
    proj = P[:, 0:1] * D[None, :, 0] + P[:, 1:2] * D[None, :, 1]
    it = pairs if pairs is not None else [(i, j) for i in range(n) for j in range(i + 1, n)]
    for (i, j) in it:
        g = proj[j] - proj[i] - 0.5 * (W[i] + W[j])
        for d in np.nonzero(g >= -tol)[0]:
            out.append((i, j, D[d, 0], D[d, 1], 0.5 * (W[i, d] + W[j, d]) + min(0.0, g[d]), g[d]))
    return out


def rel_arrays(rels):
    if len(rels) == 0:
        z = np.zeros(0)
        return np.zeros(0, np.int64), np.zeros(0, np.int64), z, z, z
    R = np.array([(r[0], r[1], r[2], r[3], r[4]) for r in rels], float)
    return R[:, 0].astype(np.int64), R[:, 1].astype(np.int64), R[:, 2].copy(), R[:, 3].copy(), R[:, 4].copy()


# ----------------------------------------------------------------------------------------------
# arc consistency with exact polygons (numba)
# ----------------------------------------------------------------------------------------------
@njit(cache=True)
def _clip(PX, PY, nv, k, ax, ay, b, TX, TY):
    """clip polygon k by half-plane ax*x+ay*y >= b. returns new vertex count (0 = empty)."""
    m = nv[k]
    if m == 0:
        return 0
    cnt = 0
    eps = 1e-13
    for t in range(m):
        x1 = PX[k, t]; y1 = PY[k, t]
        t2 = t + 1
        if t2 == m:
            t2 = 0
        x2 = PX[k, t2]; y2 = PY[k, t2]
        f1 = ax * x1 + ay * y1 - b
        f2 = ax * x2 + ay * y2 - b
        in1 = f1 >= -eps
        in2 = f2 >= -eps
        if in1:
            if cnt == 0 or abs(TX[cnt - 1] - x1) + abs(TY[cnt - 1] - y1) > 1e-14:
                TX[cnt] = x1; TY[cnt] = y1; cnt += 1
        if (f1 > eps and f2 < -eps) or (f1 < -eps and f2 > eps):
            lam = f1 / (f1 - f2)
            xn = x1 + lam * (x2 - x1); yn = y1 + lam * (y2 - y1)
            if cnt == 0 or abs(TX[cnt - 1] - xn) + abs(TY[cnt - 1] - yn) > 1e-14:
                TX[cnt] = xn; TY[cnt] = yn; cnt += 1
        if cnt >= MAXV - 2:
            # overflow guard: keep polygon as is (sound: we do not shrink it)
            return nv[k]
    for t in range(cnt):
        PX[k, t] = TX[t]; PY[k, t] = TY[t]
    nv[k] = cnt
    return cnt


@njit(cache=True)
def _ac_feasible(L, n, wax, ri, rj, rx, ry, rh, maxsweep, tol_change):
    """True if AC propagation at side L finds no empty domain. wax[i] = omega_i(e1) (= omega_i(e2))."""
    PX = np.zeros((n, MAXV)); PY = np.zeros((n, MAXV)); nv = np.zeros(n, np.int64)
    TX = np.zeros(MAXV); TY = np.zeros(MAXV)
    for i in range(n):
        lo = 0.5 * wax[i]; hi = L - 0.5 * wax[i]
        if hi < lo - 1e-13:
            return False
        PX[i, 0] = lo; PY[i, 0] = lo
        PX[i, 1] = hi; PY[i, 1] = lo
        PX[i, 2] = hi; PY[i, 2] = hi
        PX[i, 3] = lo; PY[i, 3] = hi
        nv[i] = 4
    nr = ri.shape[0]
    # current bounds lower[r] on n.z_j, upper[r] on n.z_i (for change detection)
    lowb = np.full(nr, -1e18); upb = np.full(nr, 1e18)
    for sweep in range(maxsweep):
        change = 0.0
        for r in range(nr):
            i = ri[r]; j = rj[r]; ax = rx[r]; ay = ry[r]; h = rh[r]
            # min over K_i of n.z
            mi = 1e18
            for t in range(nv[i]):
                v = ax * PX[i, t] + ay * PY[i, t]
                if v < mi:
                    mi = v
            b = mi + h
            if b > lowb[r] + tol_change:
                if b - lowb[r] > change and lowb[r] > -1e17:
                    change = b - lowb[r]
                elif lowb[r] <= -1e17:
                    change = max(change, 1.0)
                lowb[r] = b
                if _clip(PX, PY, nv, j, ax, ay, b, TX, TY) == 0:
                    return False
            # max over K_j of n.z
            mj = -1e18
            for t in range(nv[j]):
                v = ax * PX[j, t] + ay * PY[j, t]
                if v > mj:
                    mj = v
            b2 = mj - h
            if b2 < upb[r] - tol_change:
                if upb[r] - b2 > change and upb[r] < 1e17:
                    change = upb[r] - b2
                elif upb[r] >= 1e17:
                    change = max(change, 1.0)
                upb[r] = b2
                if _clip(PX, PY, nv, i, -ax, -ay, -b2, TX, TY) == 0:
                    return False
        if change < tol_change:
            break
    return True


def ac_bound(P_angles_wax, rels, Lhi, Llo=3.0, iters=48, maxsweep=400, tol_change=1e-12):
    """smallest L (bisection, returns the lower end) at which AC with relations rels finds no contradiction.
    P_angles_wax: array of omega_i(e1).  Returns value in [Llo, Lhi]."""
    wax = np.asarray(P_angles_wax, float)
    n = len(wax)
    ri, rj, rx, ry, rh = rel_arrays(rels)
    if not _ac_feasible(Lhi, n, wax, ri, rj, rx, ry, rh, maxsweep, tol_change):
        # should not happen for a genuine configuration (soundness); report
        return float('nan')
    lo, hi = Llo, Lhi
    if _ac_feasible(lo, n, wax, ri, rj, rx, ry, rh, maxsweep, tol_change):
        return lo
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        if _ac_feasible(mid, n, wax, ri, rj, rx, ry, rh, maxsweep, tol_change):
            hi = mid
        else:
            lo = mid
        if hi - lo < 1e-11:
            break
    return lo


def wax_of(P):
    P = np.asarray(P, float)
    return np.abs(np.cos(P[:, 2])) + np.abs(np.sin(P[:, 2]))


# ----------------------------------------------------------------------------------------------
# fixed-angle LP bound
# ----------------------------------------------------------------------------------------------
def lp_bound(wax, rels, return_z=False):
    """min L s.t. n.(z_j - z_i) >= h (relations) and walls. Variables z (2n) and L."""
    from scipy.optimize import linprog
    from scipy.sparse import coo_matrix
    wax = np.asarray(wax, float)
    n = len(wax)
    nvar = 2 * n + 1
    rows, cols, vals, rhs = [], [], [], []
    r = 0
    for (i, j, nx, ny, h, *_) in rels:
        # -(n.z_j - n.z_i) <= -h
        rows += [r, r, r, r]; cols += [j, n + j, i, n + i]; vals += [-nx, -ny, nx, ny]; rhs.append(-h); r += 1
    for i in range(n):
        hw = 0.5 * wax[i]
        for c in (i, n + i):
            rows += [r]; cols += [c]; vals += [-1.0]; rhs.append(-hw); r += 1           # z >= hw
            rows += [r, r]; cols += [c, 2 * n]; vals += [1.0, -1.0]; rhs.append(-hw); r += 1  # z - L <= -hw
    A = coo_matrix((vals, (rows, cols)), shape=(r, nvar)).tocsr()
    cvec = np.zeros(nvar); cvec[2 * n] = 1.0
    res = linprog(cvec, A_ub=A, b_ub=np.array(rhs), bounds=[(None, None)] * nvar, method='highs')
    if res.status != 0:
        return (float('nan'), None) if return_z else float('nan')
    if return_z:
        return res.fun, res.x
    return res.fun
