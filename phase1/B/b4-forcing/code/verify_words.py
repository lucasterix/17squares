"""Independent float check (vertex projections, no DP) that Cantrell (B006) and L3 (B004) realise the words of
Propositions 3.9/3.10 of tex/forcing.tex: every separation gap >= -1e-9 (and ~0 for the tight ones), and the closed-form
word bounds F_C, F_L3 at the data angles equal the sides. FLOAT."""
import json, math, sys
import numpy as np
B = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/data/basins_all_copy.json'))
B.sort(key=lambda r: r['L'])


def norm(P):
    P = np.array(P, float)
    V = verts(P)
    mn = V.reshape(-1, 2).min(0); mx = V.reshape(-1, 2).max(0)
    P[:, 0] -= mn[0]; P[:, 1] -= mn[1]
    return P, float(max(mx - mn))


def verts(P):
    out = []
    for x, y, t in P:
        c, s = math.cos(t), math.sin(t)
        out.append([(x + (e1 * c - e2 * s) / 2, y + (e1 * s + e2 * c) / 2) for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
    return np.array(out)


def gap(V, j, i, d):
    d = np.array(d, float)
    return float((V[i] @ d).min() - (V[j] @ d).max())


u = lambda deg: (math.cos(math.radians(deg)), math.sin(math.radians(deg)))
ok = True
# Cantrell B006
P, L = norm(B[6]['sq']); V = verts(P)
phi = math.degrees(P[13, 2]) % 90.0
seps = [(9, 4, 90), (4, 8, 45), (8, 2, 45), (9, 3, 90), (3, 13, 90), (13, 15, phi + 90), (11, 15, phi + 180), (15, 2, 225)]
print('Cantrell L=%.10f phi=%.8f' % (L, phi))
for j, i, dg in seps:
    g = gap(V, j, i, u(dg)); ok &= g >= -1e-9
    print('  %2d <_{%.3f} %2d gap %.2e' % (j, dg % 360, i, g))
c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi)); ph = math.radians(phi)
FC = 2 * (math.sqrt(2) * s * s * math.sin(ph + math.pi / 4) + 2 * s * s + 2 * s + 2 * math.sin(2 * ph) - c + 2 * math.sqrt(2) + 2) / (3 - math.sqrt(2) * math.cos(2 * ph + math.pi / 4))
print('  F_C = %.12f  L - F_C = %.2e' % (FC, L - FC)); ok &= abs(L - FC) < 1e-8
# L3 B004
P, L = norm(B[4]['sq']); V = verts(P)
th = math.degrees(P[1, 2]) % 90.0; ga = math.degrees(P[5, 2]) % 90.0
seps = [(8, 15, 180), (8, 14, 270), (15, 1, th + 180), (1, 7, th + 180), (7, 5, th + 180), (14, 6, th + 180), (6, 0, th + 180),
        (0, 11, th + 180), (10, 5, ga), (11, 5, ga + 90)]
print('L3 L=%.10f theta=%.8f gamma=%.8f' % (L, th, ga))
for j, i, dg in seps:
    g = gap(V, j, i, u(dg)); ok &= g >= -1e-9
    print('  %2d <_{%.3f} %2d gap %.2e' % (j, dg % 360, i, g))
t, g_ = math.radians(th), math.radians(ga)
c, s, cg, sg = math.cos(t), math.sin(t), math.cos(g_), math.sin(g_); d = t - g_
num = math.sin(d) * ((cg + sg) ** 2 / cg + sg * (1 + 3 * math.tan(t) + 2 / c)) + c * (cg + sg) / cg + math.cos(d) + math.sin(d) + 2 * c + s + 2
F = num / (c + s + sg * math.sin(d) * (1 + math.tan(t)))
print('  F_L3 = %.12f  L - F_L3 = %.2e' % (F, L - F)); ok &= abs(L - F) < 1e-8
print('WORDS_OK' if ok else 'WORDS_FAIL')
sys.exit(0 if ok else 1)
