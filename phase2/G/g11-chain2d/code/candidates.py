"""universal candidate bounds evaluated on a configuration P (n x 3: x, y, phi) of side L.
K1 b1      : B1 layered chain (chainlib of b1, grid 0.25 deg + refinement)
K2 uv      : two-direction layered DP: directions {+-e1,+-e2,+-u_psi,+-v_psi}, AC closure (conic turns anywhere),
             max over psi in face-normal classes of P (and a 1-degree grid)
K3 ac_sat  : tree DP (AC) with SAT-face relations of each pair
K4 ac_dplus: tree DP (AC) with D+ relations (axes + all face normals, for every pair)
K5 lp_sat  : fixed-angle LP with SAT-face relations
K6 lp_dplus: fixed-angle LP with D+ relations
All relations admitted with gap >= -tol and exact correction min(0,gap)."""
import math
import numpy as np
from g11core import (relations_sat, relations_dirs, dir_set_dplus, ac_bound, lp_bound, wax_of, side_of)
import chainlib_b1 as cl


def k1_b1(P, L, grid_deg=0.25):
    B, cls, psi, info = cl.chain_value([tuple(p) for p in P], L, tol=1e-7, grid_deg=grid_deg)
    return B, math.degrees(psi), cls


def uv_dirs(psi):
    c, s = math.cos(psi), math.sin(psi)
    d = [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)]
    if min(abs(psi % (math.pi / 2)), math.pi / 2 - abs(psi % (math.pi / 2))) > 1e-12:
        d += [(c, s), (-s, c), (-c, -s), (s, -c)]
    return d


def k2_uv(P, L, tol=1e-7, grid_deg=1.0, extra=()):
    P = np.asarray(P, float)
    wax = wax_of(P)
    psis = set()
    for ph in P[:, 2]:
        psis.add(round(ph % (math.pi / 2), 13))
    for a in extra:
        psis.add(round(a % (math.pi / 2), 13))
    k = int(round(90 / grid_deg))
    for t in range(1, k):
        psis.add(round(math.pi / 2 * t / k, 13))
    best = (-1.0, None)
    for psi in sorted(psis):
        R = relations_dirs(P, uv_dirs(psi), tol)
        v = ac_bound(wax, R, L + 1e-9, Llo=max(3.0, best[0]))
        if v > best[0]:
            best = (v, math.degrees(psi))
    return best


def k3_ac_sat(P, L, tol=1e-7):
    return ac_bound(wax_of(P), relations_sat(P, tol), L + 1e-9)


def k4_ac_dplus(P, L, tol=1e-7):
    return ac_bound(wax_of(P), relations_dirs(P, dir_set_dplus(P), tol), L + 1e-9)


def k5_lp_sat(P, L, tol=1e-7):
    return lp_bound(wax_of(P), relations_sat(P, tol))


def k6_lp_dplus(P, L, tol=1e-7):
    return lp_bound(wax_of(P), relations_dirs(P, dir_set_dplus(P), tol))


ALL = {'b1': k1_b1, 'uv': k2_uv, 'ac_sat': k3_ac_sat, 'ac_dplus': k4_ac_dplus, 'lp_sat': k5_lp_sat,
       'lp_dplus': k6_lp_dplus}


def evaluate(P, L, which=('b1', 'uv', 'ac_sat', 'ac_dplus', 'lp_sat', 'lp_dplus')):
    out = {}
    for k in which:
        v = ALL[k](P, L)
        if isinstance(v, tuple):
            out[k] = v[0]; out[k + '_psi'] = v[1]
        else:
            out[k] = v
    return out
