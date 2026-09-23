"""Pair branch-and-bound certificate for R_core^0 / R_core (+ optional vertical positions) over a product domain
box1 x box2 of square parameters (bb_core.py conventions).  Every kill is an exact Fraction test on INNER squares
(Lemma 7, CORE_PLUS.md sec. 4); floats only choose the split.

Kill tests of a node (box1, box2), in order (each implies infeasibility of every (Q1, Q2) in the node):
  S1  single: F-bound f_min(box) >= D - (sqrt2 - gamma)  [SC and f >= sqrt2 - gamma]
  S2  single: inner square leaves [0,V]^2                 [C0]
  S3  single: inner square meets some B_i x C_l, l != r   [C4]
  S4  single: Corollary A1 family (r in {1,2})            [Theorem A]
  S5  single: capacity(Phi(K_in)) < 3                      [C1,C2,C5 via run-01 Lemma 3]
  P1  f_min1 + f_min2 > D                                  [SC]
  P2  inner squares overlap                                [C0]
  P3  capacity(Phi1 u Phi2 u JBcol) < 3, or some column point with chord sum > gamma + 1   [C1,C2,C5,JB]
  P4  JB rows                                               [JB]
Usage (library): certify(box1, box2, r, jb=True, max_nodes=...)
"""
import sys
import time
from fractions import Fraction as Fr

from bb_core import (V, GAMMA, S, DD, C, B, DBIG, F_LOWER, frame, box_inner, f_range, meets_rect, phi_set,
                     capacity, contained, poly_gap, sup_chord_sum)

_single_cache = {}


def single(box, r):
    key = (box, r)
    if key in _single_cache:
        return _single_cache[key]
    t0, t1, x0, x1, y0, y1 = box
    fmin, fmax = f_range(t0, t1)
    res = {"fmin": fmin, "K": None, "phi": None, "kill": None}
    if fmin >= DBIG - F_LOWER:
        res["kill"] = "S1"
    else:
        K, m = box_inner(box)
        res["K"], res["m"] = K, m
        if K is not None:
            if not contained(K):
                res["kill"] = "S2"
            if res["kill"] is None:
                for l in range(4):
                    if l != r and any(meets_rect(K, B[i], C[l]) for i in range(4)):
                        res["kill"] = "S3"
                        break
            if res["kill"] is None and r in (1, 2):
                ya, yb = (y0, y1) if r == 1 else (V - y1, V - y0)
                rho = max(abs(x0 - V / 2), abs(x1 - V / 2), abs(ya - V / 2), abs(yb - V / 2))
                if rho < (1 - DD) / 2:
                    cg = max(abs(frame(t)[0] - frame(t)[1]) for t in (t0, t1))
                    if cg <= DD - 2 * rho:
                        res["kill"] = "S4"
            if res["kill"] is None:
                res["phi"] = phi_set(K, r)
                if capacity(res["phi"]) < 3:
                    res["kill"] = "S5"
    _single_cache[key] = res
    return res


def jb_col_forbidden(K1, K2):
    """x-sets inside column bands where the inner vertical chord sum exceeds gamma (cores may not cover them) and a
    flag if it exceeds gamma + 1 somewhere (then no placement works).  Uses exact piecewise-affine sums."""
    forb = []
    over = False
    for k in range(4):
        lo, hi = C[k]
        knots = sorted(set([lo, hi] + [p[0] for K in (K1, K2) for p in K.P if lo < p[0] < hi]))
        for a, b in zip(knots, knots[1:]):
            # on (a, b) the sum is affine; values at the ends as one-sided limits
            val = sup_chord_sum([K1, K2], 1, a, b)[0]
            if val <= GAMMA:
                continue
            va = end_val([K1, K2], a, (a + b) / 2)
            vb = end_val([K1, K2], b, (a + b) / 2)
            if max(va, vb) > GAMMA + 1:
                over = True
            # the open subinterval where the affine sum exceeds gamma
            if va > GAMMA and vb > GAMMA:
                forb.append((a, b))
            elif va > GAMMA:
                forb.append((a, a + (b - a) * (va - GAMMA) / (va - vb)))
            elif vb > GAMMA:
                forb.append((b - (b - a) * (vb - GAMMA) / (vb - va), b))
    return forb, over


def end_val(Ks, at, mid):
    from cpx_exact import closed_chord_len
    tot = Fr(0)
    for K in Ks:
        lo = min(p[0] for p in K.P)
        hi = max(p[0] for p in K.P)
        if lo < mid < hi:
            tot += closed_chord_len(K, 1, at)
    return tot


def node_kill(b1, b2, r, jb):
    s1, s2 = single(b1, r), single(b2, r)
    if s1["kill"]:
        return "1" + s1["kill"]
    if s2["kill"]:
        return "2" + s2["kill"]
    if s1["fmin"] + s2["fmin"] > DBIG:
        return "P1"
    K1, K2 = s1["K"], s2["K"]
    if K1 is None or K2 is None:
        return None
    if poly_gap(K1.P, K2.P, [K1.u, K1.v, K2.u, K2.v]) < 0:
        return "P2"
    forb = list(s1["phi"]) + list(s2["phi"])
    if jb:
        extra, over = jb_col_forbidden(K1, K2)
        if over:
            return "P3o"
        forb += extra
    if capacity(forb) < 3:
        return "P3"
    if jb:
        for l in range(4):
            val = sup_chord_sum([K1, K2], 0, C[l][0], C[l][1])[0]
            if val > GAMMA + (1 if l == r else 0):
                return "P4"
    return None


def split(box):
    t0, t1, x0, x1, y0, y1 = box
    wt, wx, wy = 2 * (t1 - t0), x1 - x0, y1 - y0
    if wt >= wx and wt >= wy:
        tm = (t0 + t1) / 2
        return [(t0, tm, x0, x1, y0, y1), (tm, t1, x0, x1, y0, y1)]
    if wx >= wy:
        xm = (x0 + x1) / 2
        return [(t0, t1, x0, xm, y0, y1), (t0, t1, xm, x1, y0, y1)]
    ym = (y0 + y1) / 2
    return [(t0, t1, x0, x1, y0, ym), (t0, t1, x0, x1, ym, y1)]


def vol(box):
    t0, t1, x0, x1, y0, y1 = box
    return float((t1 - t0) * (x1 - x0) * (y1 - y0))


def size(box):
    t0, t1, x0, x1, y0, y1 = box
    return max(2 * (t1 - t0), x1 - x0, y1 - y0)


def certify(box1, box2, r, jb=True, max_nodes=10 ** 6, min_size=Fr(1, 2 ** 14), log=None):
    stack = [(box1, box2)]
    nodes = 0
    stats = {}
    unresolved = []
    t = time.time()
    while stack:
        b1, b2 = stack.pop()
        nodes += 1
        why = node_kill(b1, b2, r, jb)
        if why:
            stats[why] = stats.get(why, 0) + 1
            stats["vol"] = stats.get("vol", 0.0) + vol(b1) * vol(b2)
            continue
        if nodes > max_nodes:
            unresolved.append((b1, b2))
            continue
        if size(b1) >= size(b2):
            if size(b1) < min_size:
                unresolved.append((b1, b2))
                continue
            for c in split(b1):
                stack.append((c, b2))
        else:
            if size(b2) < min_size:
                unresolved.append((b1, b2))
                continue
            for c in split(b2):
                stack.append((b1, c))
        if log and nodes % 20000 == 0:
            print("  nodes %d stack %d unresolved %d t=%.0fs %s" % (nodes, len(stack), len(unresolved),
                                                                   time.time() - t, stats), file=log, flush=True)
    return {"nodes": nodes, "stats": stats, "unresolved": unresolved, "time": time.time() - t}
