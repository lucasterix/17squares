"""word-type families: fix a relation spec (one separating face per pair, rotating with its owner square),
set the angles, solve the fixed-angle LP -> a genuine packing of that type (all pairs separated)."""
import math
import numpy as np
from g11core import lp_bound, omega_dir


def type_spec(P, tol=1e-9):
    P = np.asarray(P, float)
    n = len(P)
    spec = []
    for i in range(n):
        for j in range(i + 1, n):
            best = None
            for k in (i, j):
                for m in range(4):
                    a = P[k, 2] + m * math.pi / 2
                    nn = (math.cos(a), math.sin(a))
                    g = nn[0] * (P[j, 0] - P[i, 0]) + nn[1] * (P[j, 1] - P[i, 1]) - 0.5 * (
                        omega_dir(P[i, 2], nn) + omega_dir(P[j, 2], nn))
                    if best is None or g > best[4] + 1e-12:
                        best = (i, j, k, m, g)
            spec.append(best)
    return spec


def rels_from_spec(angles, spec):
    rels = []
    for (i, j, k, m, _) in spec:
        a = angles[k] + m * math.pi / 2
        nn = (math.cos(a), math.sin(a))
        h = 0.5 * (omega_dir(angles[i], nn) + omega_dir(angles[j], nn))
        rels.append((i, j, nn[0], nn[1], h, 0.0))
    return rels


def lp_type(angles, spec):
    angles = np.asarray(angles, float)
    n = len(angles)
    rels = rels_from_spec(angles, spec)
    wax = np.abs(np.cos(angles)) + np.abs(np.sin(angles))
    Lval, x = lp_bound(wax, rels, return_z=True)
    if x is None:
        return float('nan'), None
    P = np.stack([x[:n], x[n:2 * n], angles], axis=1)
    return Lval, P


def golden_min(fun, a, b, iters=40):
    g = (math.sqrt(5) - 1) / 2
    c = b - g * (b - a); d = a + g * (b - a)
    fc, fd = fun(c), fun(d)
    for _ in range(iters):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - g * (b - a); fc = fun(c)
        else:
            a, c, fc = c, d, fd
            d = a + g * (b - a); fd = fun(d)
    x = (a + b) / 2
    return x, fun(x)
