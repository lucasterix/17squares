import sys, os, json
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S8/s8-kleddamag/src')
from fractions import Fraction as Fr
from cert_a import load, expand_sites, parse_rules, interval_rows
from engine_a import Engine, envelope_poly, gen_rects, merge_rects
import numpy as np
cert, sha = load('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S8/s8-kleddamag/data/certificate.json')
S = expand_sites(cert); images = parse_rules(cert, S); rows = interval_rows(cert)
eng = Engine(S, images)
k = 4; row = rows[k]; L = Fr(cert['L'])
poly = envelope_poly(row['r'], L)
G = eng.geometry(row['t'], row['B'], [poly])
# path-B style fine grid over used sites (values in path-A scaled integers)
half = G['half']
X = sorted(set([u - half for u in G['U']] + [u + half for u in G['U']]))
Y = sorted(set([v - half for v in G['V']] + [v + half for v in G['V']]))
uc2 = X[5761] + X[5762]; vc2 = Y[7199] + Y[7200]   # 2*centre
# direct charge at centre
cap = set()
for i, (u, v) in enumerate(zip(G['U'], G['V'])):
    if abs(2*u - uc2) <= 2*half and abs(2*v - vc2) <= 2*half:
        cap.add(eng.used[i])
tot = 0; act = []
for rec in images:
    oi, sites, kind, coeff, kk, winsets, w = rec
    if w == 0: continue
    X_ = sum(1 << j for j, s in enumerate(sites) if s in cap)
    if kind == 'win':
        f = any(all(X_ >> j & 1 for j in W) for W in winsets)
    else:
        f = sum(coeff[j] for j in range(len(sites)) if X_ >> j & 1) >= kk
    if f: tot += w; act.append((oi, sites, w))
print('direct charge at B-argmin:', tot, 'captured', len(cap), 'active images', len(act))
# path A rect sum at the same point
T = eng.terms
rx0, rx1, ry0, ry1, rw = gen_rects(eng.img_sites_local, T['t_img'], T['t_mask'], T['t_w'], G['XL'], G['XR'], G['YL'], G['YR'])
xv, yv = G['xv'], G['yv']
s_raw = 0
for a0, a1, b0, b1, w in zip(rx0, rx1, ry0, ry1, rw):
    if 2*xv[a0] < uc2 < 2*xv[a1] and 2*yv[b0] < vc2 < 2*yv[b1]:
        s_raw += int(w)
print('raw rect sum:', s_raw, 'n raw rects', len(rw))
mx0, mx1, my0, my1, mw = merge_rects(rx0, rx1, ry0, ry1, rw, len(xv), len(yv))
s_m = 0
for a0, a1, b0, b1, w in zip(mx0, mx1, my0, my1, mw):
    if 2*xv[a0] < uc2 < 2*xv[a1] and 2*yv[b0] < vc2 < 2*yv[b1]:
        s_m += int(w)
print('merged rect sum:', s_m, 'n merged', len(mw))
# is the point inside envelope polygon?
print('poly', [(float(a), float(b)) for a, b in G['polys'][0]][:4])
print('pt', float(uc2/2), float(vc2/2))
from engine_a import compress, sweep
from bisect import bisect_left
x0, x1, y0, y1, w = mx0, mx1, my0, my1, mw
NX = len(xv); NY = len(yv)
extra_x = np.array([G['xr'][a] for pv in G['polys'] for (a, b) in pv], np.int64)
extra_y = np.array([G['yr'][b] for pv in G['polys'] for (a, b) in pv], np.int64)
nxi, nxc = compress(extra_x, x0, x1, NX)
nyi, nyc = compress(extra_y, y0, y1, NY)
xg = [None]*nxc; yg = [None]*nyc
for i in range(NX):
    if nxi[i] >= 0: xg[nxi[i]] = xv[i]
for i in range(NY):
    if nyi[i] >= 0: yg[nyi[i]] = yv[i]
Qs = eng.queries(G, xg, yg, [0])
si = bisect_left([2*v for v in xg], uc2) - 1
cj = bisect_left([2*v for v in yg], vc2) - 1
print('compressed slab', si, 'cell', cj, 'nxc', nxc, 'nyc', nyc)
qq = [q for q in Qs if q[0] == si]
print('query for slab', qq)
# brute force charge on that compressed cell via merged rects in compressed coords
cx0, cx1, cy0, cy1 = nxi[x0], nxi[x1], nyi[y0], nyi[y1]
val = sum(int(ww) for a, b, c, d, ww in zip(cx0, cx1, cy0, cy1, w) if a <= si < b and c <= cj < d)
print('brute compressed-cell charge', val)
# brute force min over the query range for this slab
cells = {}
act = [(c, d, int(ww)) for a, b, c, d, ww in zip(cx0, cx1, cy0, cy1, w) if a <= si < b]
arr = np.zeros(nyc, np.int64)
for c, d, ww in act: arr[c:d] += ww
f, l = qq[0][1], qq[0][2]
print('brute slab min', arr[f:l].min(), 'at', f + int(np.argmin(arr[f:l])))
Qs.sort()
res, aslab, acell = sweep(nxc, nyc, cx0, cx1, cy0, cy1, w, np.array([q[0] for q in Qs]), np.array([q[1] for q in Qs]), np.array([q[2] for q in Qs]), np.array([q[3] for q in Qs]), 1)
print('sweep', res, aslab, acell)
# sweep restricted to this single slab query
res2 = sweep(nxc, nyc, cx0, cx1, cy0, cy1, w, np.array([si]), np.array([f]), np.array([l]), np.array([0]), 1)
print('sweep single', res2)
nq = len(Qs)
res3, as3, ac3 = sweep(nxc, nyc, cx0, cx1, cy0, cy1, w, np.array([q[0] for q in Qs]), np.array([q[1] for q in Qs]), np.array([q[2] for q in Qs]), np.arange(nq), nq)
pos = [q[0] for q in Qs].index(si)
print('per-query run: value at slab', si, '=', res3[pos], 'min over all', res3.min(), 'argmin q', int(np.argmin(res3)), Qs[int(np.argmin(res3))])
# first few slabs where per-query result differs from brute force
import random
random.seed(1)
bad = 0
for qi in sorted(random.sample(range(nq), 60)):
    s, f, l, _ = Qs[qi]
    arr = np.zeros(nyc, np.int64)
    for a, b, c, d, ww in zip(cx0, cx1, cy0, cy1, w):
        if a <= s < b: arr[c:d] += ww
    bm = arr[f:l].min()
    if bm != res3[qi]:
        bad += 1
        if bad < 5: print('DIFF slab', s, 'brute', bm, 'sweep', res3[qi])
print('diffs in sample', bad)
