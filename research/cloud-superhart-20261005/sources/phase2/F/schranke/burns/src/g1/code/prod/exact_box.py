"""Exact geometry for Kleddamag's integer sweep with a general rectangular centre region.

geometry_box(...) is Kleddamag's exact_general.geometry (commit 57519bb) with ONE change:
the legal centre polygon is the rotated image of the rectangle
    [max(-H, X0-L/2), min(H, X1-L/2)] x [max(-H, Y0-L/2), min(H, Y1-L/2)]
(centred native coordinates) instead of the centred square [-H, H]^2.  With box=None it
reproduces geometry() exactly.  Returns None if the region is empty.
All arithmetic is exact (Python integers / Fractions); accumulate() is Kleddamag's.
"""
import os, sys
from fractions import Fraction as F
from math import lcm
from bisect import bisect_left, bisect_right
import numpy as np
KSRC = os.environ.get('KLEDDAMAG_SRC')
if not KSRC:
    raise SystemExit('set KLEDDAMAG_SRC to .../bounds/4.66001/global_src of Kleddamag commit 57519bb')
sys.path.insert(0, KSRC)
from boolean_rule import expansion
from integer_sweep import accumulate, trig, need

LNAT = F(4613, 1000)
L2 = LNAT / 2


def geometry_box(points, pw, triples, tw, D, t, B, H, box=None, meta=False):
    p, q = t.numerator, t.denominator
    C = q * q - p * p; S = 2 * p * q; R = q * q + p * p
    a, b, c_, d = -H, H, -H, H
    if box is not None:
        X0, X1, Y0, Y1 = (F(v) for v in box)
        a = max(a, X0 - L2); b = min(b, X1 - L2); c_ = max(c_, Y0 - L2); d = min(d, Y1 - L2)
    if a >= b or c_ >= d:
        return None
    LD = int(LNAT * D)
    scale = lcm(2 * D, (B / 2).denominator, H.denominator, a.denominator, b.denominator, c_.denominator, d.denominator)
    factor = scale // (2 * D)
    half = int(B * scale / 2) * R
    uv = [(C * (2 * x - LD) * factor + S * (2 * y - LD) * factor, -S * (2 * x - LD) * factor + C * (2 * y - LD) * factor) for x, y in points]
    rect = {}
    def insert(indices, w):
        if not w:
            return
        xx = [uv[i][0] for i in indices]; yy = [uv[i][1] for i in indices]
        z = (max(xx) - half, min(xx) + half, max(yy) - half, min(yy) + half)
        if z[0] < z[1] and z[2] < z[3]:
            rect[z] = rect.get(z, 0) + w
    for i, w in enumerate(pw):
        insert([i], w)
    for (tri, k, coeff, rules), w in zip(triples, tw):
        if not w:
            continue
        for positions, aa in expansion(coeff, k, rules):
            insert([tri[i] for i in positions], aa * w)
    rect = {r: w for r, w in rect.items() if w}
    rr = list(rect); ww = np.array(list(rect.values()), np.int64)
    xs0, xs1, ys0, ys1 = a * scale, b * scale, c_ * scale, d * scale
    assert all(v.denominator == 1 for v in (xs0, xs1, ys0, ys1))
    xs0, xs1, ys0, ys1 = int(xs0), int(xs1), int(ys0), int(ys1)
    poly = [(C * x + S * y, -S * x + C * y) for x, y in [(xs0, ys0), (xs1, ys0), (xs1, ys1), (xs0, ys1)]]
    xe = sorted({pp[0] for pp in poly} | {v for r in rr for v in r[:2]})
    ye = sorted({pp[1] for pp in poly} | {v for r in rr for v in r[2:]})
    xi = {v: i for i, v in enumerate(xe)}; yi = {v: i for i, v in enumerate(ye)}
    ev = np.array(sorted([(xi[r[0]], i, 1) for i, r in enumerate(rr)] + [(xi[r[1]], i, -1) for i, r in enumerate(rr)]), np.int64)
    if len(ev) == 0:
        ev = np.zeros((0, 3), np.int64)
    yl = np.array([yi[r[2]] for r in rr], np.int64); yh = np.array([yi[r[3]] for r in rr], np.int64)
    first = np.full(len(xe) - 1, -1, np.int64); last = first.copy(); edges = []
    for k, (u, v) in enumerate(poly):
        z, w = poly[(k + 1) % 4]
        if z == u:
            continue
        if z < u:
            u, v, z, w = z, w, u, v
        edges.append((u, z, w - v, v * (z - u) - u * (w - v), z - u))
    left = min(pp[0] for pp in poly); right = max(pp[0] for pp in poly)
    for k, (aa, bb) in enumerate(zip(xe, xe[1:])):
        if aa < left or bb > right:
            continue
        crossings = []
        for u, z, m, n, dd in edges:
            if u <= aa and bb <= z:
                crossings.extend([(m * aa + n, dd), (m * bb + n, dd)])
        need(len(crossings) == 4, 'polygon edge count')
        bn, bd = crossings[0]; tn, td = bn, bd
        for n, dd in crossings[1:]:
            if n * bd < bn * dd:
                bn, bd = n, dd
            if n * td > tn * dd:
                tn, td = n, dd
        first[k] = bisect_right(ye, bn // bd) - 1; last[k] = bisect_left(ye, -((-tn) // td))
        need(0 <= first[k] < last[k] <= len(ye) - 1, 'query range')
    arrays = (len(ye) - 1, ev[:, 0], ev[:, 1], ev[:, 2], yl, yh, ww, first, last)
    if meta:
        return arrays, dict(poly=poly, xe=xe, ye=ye, rect=rr, scale=scale)
    return arrays


def geometry_box_fast(points, pw, triples, tw, D, t, B, H, box=None, meta=False):
    """geometry_box with two exact reductions: coordinates only for points that carry weight
    (directly or inside a weighted rule), and rectangles that miss the closed bounding box of the
    legal polygon dropped (they cover no queried cell and add only redundant breakpoints)."""
    p, q = t.numerator, t.denominator
    C = q * q - p * p; S = 2 * p * q; R = q * q + p * p
    a, b, c_, d = -H, H, -H, H
    if box is not None:
        X0, X1, Y0, Y1 = (F(v) for v in box)
        a = max(a, X0 - L2); b = min(b, X1 - L2); c_ = max(c_, Y0 - L2); d = min(d, Y1 - L2)
    if a >= b or c_ >= d:
        return None
    LD = int(LNAT * D)
    scale = lcm(2 * D, (B / 2).denominator, H.denominator, a.denominator, b.denominator, c_.denominator, d.denominator)
    factor = scale // (2 * D)
    half = int(B * scale / 2) * R
    need_pts = set(i for i, w in enumerate(pw) if w)
    for (tri, k, coeff, rules), w in zip(triples, tw):
        if w:
            need_pts.update(tri)
    uv = {}
    for i in need_pts:
        x, y = points[i]
        uv[i] = (C * (2 * x - LD) * factor + S * (2 * y - LD) * factor, -S * (2 * x - LD) * factor + C * (2 * y - LD) * factor)
    xs0_, xs1_, ys0_, ys1_ = a * scale, b * scale, c_ * scale, d * scale
    assert all(v.denominator == 1 for v in (xs0_, xs1_, ys0_, ys1_))
    poly0 = [(C * x + S * y, -S * x + C * y) for x, y in [(int(xs0_), int(ys0_)), (int(xs1_), int(ys0_)), (int(xs1_), int(ys1_)), (int(xs0_), int(ys1_))]]
    PX0 = min(pp[0] for pp in poly0); PX1 = max(pp[0] for pp in poly0); PY0 = min(pp[1] for pp in poly0); PY1 = max(pp[1] for pp in poly0)
    rect = {}
    def insert(indices, w):
        if not w:
            return
        xx = [uv[i][0] for i in indices]; yy = [uv[i][1] for i in indices]
        z = (max(xx) - half, min(xx) + half, max(yy) - half, min(yy) + half)
        if z[0] < z[1] and z[2] < z[3] and not (z[1] < PX0 or z[0] > PX1 or z[3] < PY0 or z[2] > PY1):
            rect[z] = rect.get(z, 0) + w
    for i, w in enumerate(pw):
        insert([i], w)
    for (tri, k, coeff, rules), w in zip(triples, tw):
        if not w:
            continue
        for positions, aa in expansion(coeff, k, rules):
            insert([tri[i] for i in positions], aa * w)
    rect = {r: w for r, w in rect.items() if w}
    rr = list(rect); ww = np.array(list(rect.values()), np.int64)
    xs0, xs1, ys0, ys1 = a * scale, b * scale, c_ * scale, d * scale
    assert all(v.denominator == 1 for v in (xs0, xs1, ys0, ys1))
    xs0, xs1, ys0, ys1 = int(xs0), int(xs1), int(ys0), int(ys1)
    poly = [(C * x + S * y, -S * x + C * y) for x, y in [(xs0, ys0), (xs1, ys0), (xs1, ys1), (xs0, ys1)]]
    xe = sorted({pp[0] for pp in poly} | {v for r in rr for v in r[:2]})
    ye = sorted({pp[1] for pp in poly} | {v for r in rr for v in r[2:]})
    xi = {v: i for i, v in enumerate(xe)}; yi = {v: i for i, v in enumerate(ye)}
    ev = np.array(sorted([(xi[r[0]], i, 1) for i, r in enumerate(rr)] + [(xi[r[1]], i, -1) for i, r in enumerate(rr)]), np.int64)
    if len(ev) == 0:
        ev = np.zeros((0, 3), np.int64)
    yl = np.array([yi[r[2]] for r in rr], np.int64); yh = np.array([yi[r[3]] for r in rr], np.int64)
    first = np.full(len(xe) - 1, -1, np.int64); last = first.copy(); edges = []
    for k, (u, v) in enumerate(poly):
        z, w = poly[(k + 1) % 4]
        if z == u:
            continue
        if z < u:
            u, v, z, w = z, w, u, v
        edges.append((u, z, w - v, v * (z - u) - u * (w - v), z - u))
    left = min(pp[0] for pp in poly); right = max(pp[0] for pp in poly)
    for k, (aa, bb) in enumerate(zip(xe, xe[1:])):
        if aa < left or bb > right:
            continue
        crossings = []
        for u, z, m, n, dd in edges:
            if u <= aa and bb <= z:
                crossings.extend([(m * aa + n, dd), (m * bb + n, dd)])
        need(len(crossings) == 4, 'polygon edge count')
        bn, bd = crossings[0]; tn, td = bn, bd
        for n, dd in crossings[1:]:
            if n * bd < bn * dd:
                bn, bd = n, dd
            if n * td > tn * dd:
                tn, td = n, dd
        first[k] = bisect_right(ye, bn // bd) - 1; last[k] = bisect_left(ye, -((-tn) // td))
        need(0 <= first[k] < last[k] <= len(ye) - 1, 'query range')
    arrays = (len(ye) - 1, ev[:, 0], ev[:, 1], ev[:, 2], yl, yh, ww, first, last)
    if meta:
        return arrays, dict(poly=poly, xe=xe, ye=ye, rect=rr, scale=scale)
    return arrays


def min_units(data, t, B, H, box=None):
    """exact minimum of the integer charge over centres in (box ∩ envelope) for the core at
    half-angle t (side B); None if the region is empty."""
    arrays = geometry_box(*data, t, B, H, box)
    if arrays is None:
        return None
    m, cells, win = accumulate(*arrays)
    return int(m)


def min_units_fast(data, t, B, H, box=None):
    """min_units via geometry_box_fast (identical value; validated against min_units)."""
    arrays = geometry_box_fast(*data, t, B, H, box)
    if arrays is None:
        return None
    m, cells, win = accumulate(*arrays)
    return int(m)


# Default: the fast (identical) variant; EXACT_FAST=0 selects Kleddamag's original geometry.
min_units_original = min_units
if os.environ.get('EXACT_FAST', '1') == '1':
    min_units = min_units_fast
