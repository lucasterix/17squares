"""DISCOVERY ONLY (floats). Not evidence.
On E1V-type data: shrunken corner triangles (tan tau = 1/64), cleanliness, LB vs actual void,
pairwise overlaps, overlap with frame trapezoids, mixed-wall (MW) frame bound per wall,
and where the remaining void sits (grid classification).
usage: python e1_budget_float.py [rational|e1v]
"""
import json, os, math, sys
HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(os.path.dirname(HERE))
from fractions import Fraction as Fr

which = sys.argv[1] if len(sys.argv) > 1 else 'rational'
SQ = []
if which == 'rational':
    D = json.load(open(os.path.join(RUN, 'lp-branch', 'e1_rational_at_V.json')))
    L = float(Fr(D['L']))
    for q in D['squares']:
        SQ.append(tuple(float(Fr(q[k])) for k in ('x', 'y', 'cos', 'sin')))
else:
    D = json.load(open(os.path.join(RUN, 'struct-extremal', 'e1v_certificate.json')))
    L = float(Fr(D['V']))
    for q in D['squares_E1V']:
        r = Fr(q['half_angle_tangent'])
        c = (1 - r * r) / (1 + r * r); s = 2 * r / (1 + r * r)
        SQ.append((float(Fr(q['cx'])), float(Fr(q['cy'])), float(c), float(s)))

TAU = math.atan(1 / 64)
H = 0.6686


def verts(x, y, c, s):
    e1 = (c / 2, s / 2); e2 = (-s / 2, c / 2)
    return [(x - e1[0] - e2[0], y - e1[1] - e2[1]), (x + e1[0] - e2[0], y + e1[1] - e2[1]),
            (x + e1[0] + e2[0], y + e1[1] + e2[1]), (x - e1[0] + e2[0], y - e1[1] + e2[1])]


P = [verts(*q) for q in SQ]


def area(poly):
    if len(poly) < 3: return 0.0
    s = 0.0
    for k in range(len(poly)):
        x1, y1 = poly[k]; x2, y2 = poly[(k + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def orient(poly):
    s = sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1] for k in range(len(poly)))
    return poly if s > 0 else poly[::-1]


def clip(subj, clipper):
    clipper = orient(clipper); out = subj; m = len(clipper)
    for k in range(m):
        A = clipper[k]; B = clipper[(k + 1) % m]; inp = out; out = []
        if not inp: break
        side = lambda p: (B[0] - A[0]) * (p[1] - A[1]) - (B[1] - A[1]) * (p[0] - A[0])
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]; fp, fq = side(p), side(q)
            if fp >= 0: out.append(p)
            if (fp < 0 < fq) or (fq < 0 < fp):
                t = fp / (fp - fq); out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def tilt(c, s):
    a = math.degrees(math.atan2(s, c)) % 90
    return min(a, 90 - a)


def line_inter(P1, d1, P2, d2):
    # P1 + a d1 = P2 + b d2
    det = d1[0] * (-d2[1]) - d1[1] * (-d2[0])
    rx, ry = P2[0] - P1[0], P2[1] - P1[1]
    a = (rx * (-d2[1]) - ry * (-d2[0])) / det
    return (P1[0] + a * d1[0], P1[1] + a * d1[1])


def rot(d, ang):
    c, s = math.cos(ang), math.sin(ang)
    return (c * d[0] - s * d[1], s * d[0] + c * d[1])


def shrunk(O, A, B, tau):
    """triangle A,B,O (right angle at O); rotate leg at A (towards O) and leg at B inward by tau."""
    dA = (O[0] - A[0], O[1] - A[1]); dB = (O[0] - B[0], O[1] - B[1])
    # rotate each leg direction towards the hypotenuse (reduce angle at A and at B)
    # angle at A between AB and AO; rotate AO towards AB by tau
    AB = (B[0] - A[0], B[1] - A[1])
    cr = dA[0] * AB[1] - dA[1] * AB[0]
    dA2 = rot(dA, tau if cr > 0 else -tau)
    BA = (-AB[0], -AB[1])
    cr = dB[0] * BA[1] - dB[1] * BA[0]
    dB2 = rot(dB, tau if cr > 0 else -tau)
    O2 = line_inter(A, dA2, B, dB2)
    return [A, B, O2]


tilted = [i for i, q in enumerate(SQ) if math.tan(math.radians(tilt(q[2], q[3]))) > 1 / 64]
near = [i for i in range(17) if i not in tilted]
tri = []
for i in tilted:
    V4 = P[i]; xs = [p[0] for p in V4]; ys = [p[1] for p in V4]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    lo = V4[ys.index(y0)]; hi = V4[ys.index(y1)]; le = V4[xs.index(x0)]; ri = V4[xs.index(x1)]
    corners = {'BL': ((x0, y0), lo, le), 'BR': ((x1, y0), ri, lo), 'TR': ((x1, y1), hi, ri), 'TL': ((x0, y1), le, hi)}
    for k, (O, A, B) in corners.items():
        T = shrunk(O, A, B, TAU)
        Ar = area(T)
        cov = []; clean = True
        for j in range(17):
            if j == i: continue
            a = area(clip(P[j], T))
            if a > 1e-12:
                cov.append((j, a))
                if j in tilted: clean = False
        t = math.radians(tilt(SQ[i][2], SQ[i][3]))
        beta = math.sin(min(2 * t + 2 * TAU, math.pi / 2)) / 8
        tri.append(dict(i=i, k=k, T=T, area=Ar, void=Ar - sum(a for _, a in cov), clean=clean, beta=beta, cov=cov,
                        nK=len(cov)))


def trapezoids(L, h):
    return {'bottom': [(0, 0), (L, 0), (L - h, h), (h, h)], 'top': [(0, L), (h, L - h), (L - h, L - h), (L, L)],
            'left': [(0, 0), (h, h), (h, L - h), (0, L)], 'right': [(L, 0), (L, L), (L - h, L - h), (L - h, h)]}


TR = trapezoids(L, H)
print(f'{which}: L={L}, void={L * L - 17:.6f}, tilted={tilted}')
cl = [t for t in tri if t['clean']]
tot_lb = 0; tot_act = 0
for t in tri:
    inT = sum(area(clip(t['T'], Tz)) for Tz in TR.values())
    t['inT'] = inT
    print(f"sq{t['i']:2d} {t['k']}: clean={t['clean']!s:5} area={t['area']:.4f} void={t['void']:.4f} ratio={t['void'] / t['area']:.3f} "
          f"beta={t['beta']:.4f} LB={t['area'] - t['beta']:.4f} inFrame={inT:.4f} nK={t['nK']} cov={[(j, round(a, 4)) for j, a in t['cov']]}")
# overlaps among clean triangles
ov = 0
for a in range(len(cl)):
    for b in range(a + 1, len(cl)):
        o = area(clip(cl[a]['T'], cl[b]['T']))
        if o > 1e-12:
            print('overlap', cl[a]['i'], cl[a]['k'], cl[b]['i'], cl[b]['k'], o); ov += o
LB = sum(t['area'] - t['inT'] - t['beta'] for t in cl)
ACT = sum(t['void'] for t in cl)
print(f'clean triangles: {len(cl)}; sum LB (area outside frame - beta) = {LB:.4f}; actual void in them = {ACT:.4f}; overlaps {ov:.4g}')
LB2 = sum(max(0, t['area'] - t['inT'] - t['beta']) for t in cl)
print('LB with negative terms dropped (subfamily)', LB2)
