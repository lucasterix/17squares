"""xa_probe_tip.py -- DISCOVERY ONLY (not evidence): why the tip of the kept union along +u is kept (xaudit-atc-pilot).
Samples the 40 kept leaves of the (7,7) certificate with the largest u.z (u = edge normal of the m_hi square) and
reports, per leaf, exactly decided single-square feasibility of random (point, tilt) samples and the refuting lines.
Usage: /opt/homebrew/bin/python3 xa_probe_tip.py"""
import sys, random
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
import xa_geom as G, xa_counter as XC
Z, leaves, box = XC.decode()
O = G.octagon(XC.MLO, XC.MHI, -1)
kept = [box(d, i, j) for (d, i, j, li) in leaves if li == -2]
n = (G.cs(XC.MHI)[0], -G.cs(XC.MHI)[1])  # u of the m_hi square, direction of the binding normal (+0.737,-0.676)
val = lambda b: max(n[0]*b[0][0], n[0]*b[0][1]) + max(n[1]*b[1][0], n[1]*b[1][1])
kept.sort(key=val, reverse=True)
top = kept[:40]
print('top kept leaves along +u: values', float(val(top[0])), float(val(top[-1])))
rng = random.Random(1)
nf = 0; tot = 0
from collections import Counter
why = Counter()
for b in top:
    for _ in range(40):
        m = XC.MLO + (XC.MHI - XC.MLO) * Fr(rng.randrange(0, 1001), 1000)
        sq = G.actual_square(m, -1)
        z = (b[0][0] + (b[0][1]-b[0][0]) * Fr(rng.randrange(0, 1001), 1000), b[1][0] + (b[1][1]-b[1][0]) * Fr(rng.randrange(0, 1001), 1000))
        tot += 1
        f = G.f_of_w(sq['w'])
        if not (z[0] - f/2 >= G.s and z[0] + f/2 <= XC.EX and z[1] - f/2 >= 2*G.s and z[1] + f/2 <= XC.EY):
            why['typing'] += 1; continue
        bad = []
        for li, (ax, t, sl) in enumerate(XC.LINES):
            ch = XC.actual_chord(sq, z, ax, t)
            if ch is not None and not G.atc_line_ok(sl, ch[0], ch[1]):
                bad.append(li)
        if not bad: nf += 1
        else: why[(bad[0], len(bad))] += 1
print('samples', tot, 'feasible', nf)
print(why.most_common(8))
b = top[0]
print('top leaf', [[float(v) for v in ax] for ax in b], 'Z', [[float(v) for v in ax] for ax in Z])
print('--- per-leaf')
for k, b in enumerate(top[:40]):
    cnt = 0; lines = Counter()
    for _ in range(30):
        m = XC.MLO + (XC.MHI - XC.MLO) * Fr(rng.randrange(0, 1001), 1000)
        sq = G.actual_square(m, -1)
        z = (b[0][0] + (b[0][1]-b[0][0]) * Fr(rng.randrange(0, 1001), 1000), b[1][0] + (b[1][1]-b[1][0]) * Fr(rng.randrange(0, 1001), 1000))
        if XC.exact_feasible(sq, z): cnt += 1
        else:
            for li, (ax, t, sl) in enumerate(XC.LINES):
                ch = XC.actual_chord(sq, z, ax, t)
                if ch is not None and not G.atc_line_ok(sl, ch[0], ch[1]):
                    lines[li] += 1
    print(k, '%.4f' % float(val(b)), 'size %.2e' % float(b[0][1]-b[0][0]), 'centre (%.4f,%.4f)' % (float(sum(b[0])/2), float(sum(b[1])/2)), 'feasible %d/30' % cnt, lines.most_common(3))
