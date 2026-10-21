#!/opt/homebrew/bin/python3
"""Item 12: explicit chain  A T T T T  (Q* at chain position 5) at row F1
parameters, run through the RP4 argument in BOTH grids with exact rationals.
This is a pointwise illustration (COMPUTED), not a proof; it shows (i) the
pinned chords on q_1,q_2 (>=H) and q_3 (>R), (ii) Q*'s >R chord lands on q_3
in the original grid, (iii) in the reflected grid Q*'s >R chord lands on q_0
(not q_3), so the reflected count gives 3+3+3+3 = 12 < 13, and equivalently
Q* cannot reach the line V-q_3.  Chords are computed by exact polygon
clipping (own code) and cross-checked against the derived piecewise formula.
Replay: /opt/homebrew/bin/python3 chain_example_F1.py
"""
from fractions import Fraction as F
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
V = F(11689, 2500)
# Row F1 constants (rationals as displayed by the producer; validity checked in own_kernel_check.py)
H = F(1); R = V - 4 * H; S = F('0.934615436'); b = F('0.88215557'); E = F('0.000120161')
ZH = F('0.424283819'); ZR = F('0.470513943')
c_minus = F('0.871873853'); c_plus = F('0.87205656')
c = F('0.8719652')                       # chosen phase inside W (checked below)
assert c_minus < c < c_plus
q = [c + j * S for j in range(4)]

def square(px, cs, sn):
    """vertices of the unit square centred at (px,0) rotated by (cs,sn) (exact)."""
    return [(px + x * cs - y * sn, x * sn + y * cs) for (x, y) in
            [(F(1,2),F(1,2)), (-F(1,2),F(1,2)), (-F(1,2),-F(1,2)), (F(1,2),-F(1,2))]]

def chord(verts, u):
    """length of {y : (u,y) in interior of convex polygon}: exact polygon clip."""
    xs = [v[0] for v in verts]
    if not (min(xs) < u < max(xs)): return F(0)
    ys = []
    n = len(verts)
    for i in range(n):
        (ax, ay), (bx, by) = verts[i], verts[(i + 1) % n]
        if ax == bx: continue
        if min(ax, bx) <= u <= max(ax, bx):
            ys.append(ay + (u - ax) * (by - ay) / (bx - ax))
    return max(ys) - min(ys)

def chord_formula(t_cs, t_sn, u):
    """derived piecewise profile (D3) for offset u from the centre, tilt (cos,sin)."""
    cs, sn = t_cs, t_sn; u = abs(u); w = cs + sn
    if u >= w / 2: return F(0)
    if u <= (cs - sn) / 2: return 1 / cs
    return (w / 2 - u) / (cs * sn)

# tilts: A = (1,0); T = Pythagorean (m,n)=(100,7): cos=(m^2-n^2)/(m^2+n^2), sin=2mn/(m^2+n^2)
m, n = 100, 7
csT, snT = F(m*m - n*n, m*m + n*n), F(2*m*n, m*m + n*n)
assert csT**2 + snT**2 == 1
wT = csT + snT; hT = 1 / wT
# delta < t <= beta check via tangents: tan(1/64 rad) < tan t = sn/cs < tan(8.28 deg)
import math
tan_t = float(snT / csT)
assert math.tan(1/64) < tan_t < math.tan(math.radians(8.28)), tan_t   # float sanity (labelled)
# chain A T T T T packed tightly from the left wall
p1 = F(1, 2)
p2 = p1 + (1 + hT) / 2
p3 = p2 + hT; p4 = p3 + hT; p5 = p4 + hT
assert p5 + wT / 2 <= V, 'chain must fit in [0,V]'
squares = [('A(pos1)', p1, F(1), F(0)), ('T(pos2,pinned)', p2, csT, snT), ('T(pos3,pinned)', p3, csT, snT),
           ('T(pos4,pinned)', p4, csT, snT), ('Q*=T(pos5)', p5, csT, snT)]
out = dict(row='F1', c=str(c), q=[str(x) for x in q], V=str(V), R=str(R), S=str(S),
           T_cos=str(csT), T_sin=str(snT), T_tilt_deg_float=math.degrees(math.atan(tan_t)),
           centres={s[0]: str(s[1]) for s in squares}, checks=[])
def rec(name, ok, detail=''):
    out['checks'].append(dict(name=name, ok=bool(ok), detail=detail)); return ok

# pins (eq:pins) for the three interior squares
Pm = {k: 1 + F(2*k-1, 2) * b for k in (1,2,3)}; Pp = {k: V - 1 - F(7-2*k, 2) * b for k in (1,2,3)}
for k, p in zip((1,2,3), (p2,p3,p4)):
    rec(f'pin k={k}: P_k^- <= p_{k+1} <= P_k^+', Pm[k] <= p <= Pp[k], f'{float(Pm[k]):.6f} <= {float(p):.6f} <= {float(Pp[k]):.6f}')

# chord formula vs polygon clip at all lines for all squares (item 2 spot check)
allok = True
for name, px, cs, sn in squares:
    vs = square(px, cs, sn)
    for j, qq in enumerate(q):
        allok &= (chord(vs, qq) == chord_formula(cs, sn, qq - px))
        allok &= (chord(vs, V - qq) == chord_formula(cs, sn, V - qq - px))
rec('polygon-clip chord == derived piecewise formula at all 40 (square,line) pairs', allok)

# genericity of c for this example: no K endpoint on either lattice
def K(px, cs, sn, thr):
    w = cs + sn; l = w - thr * (w*w - 1); return (px - l/2, px + l/2)
endpoints = []
for name, px, cs, sn in squares:
    thr = H if name.startswith('A') else R
    endpoints += list(K(px, cs, sn, thr))
gen = all(((ep - c) / S).denominator != 1 and ((V - ep - c) / S).denominator != 1 for ep in endpoints)
rec('c generic for this example (no K endpoint on c+SZ or V-c+SZ)', gen)

# ORIGINAL grid: pinned chords and Q* visibility
for k, (name, px, cs, sn) in zip((1,2,3), squares[1:4]):
    ch = chord(square(px, cs, sn), q[k])
    need = (ch >= H) if k < 3 else (ch > R)
    rec(f'original grid: pinned {name} chord on q_{k} = {float(ch):.6f} ' + ('>= H' if k < 3 else '> R'), need,
        f'|q_k - p| = {float(abs(q[k]-px)):.6f} < Z_k = {float(ZH if k<3 else ZR):.6f}: {abs(q[k]-px) < (ZH if k<3 else ZR)}')
name, px, cs, sn = squares[4]
KR = K(px, cs, sn, R)
hits = [j for j in range(4) if KR[0] < q[j] < KR[1]]
rec('original grid: Q* K_R contains exactly q_3', hits == [3], f'K_R=({float(KR[0]):.6f},{float(KR[1]):.6f}) hits={hits}')
rec('original grid: Q* chord on q_3 > R', chord(square(px, cs, sn), q[3]) > R, f'chord={float(chord(square(px,cs,sn),q[3])):.6f}')
# capacities: on q_3 we have pinned p4 chord > R and Q* chord > R -> A capacity still 3 (3H+2R<=V)
rec('q_3 could still host 3 A chords: 3H+2R <= V', 3*H + 2*R <= V, f'{float(3*H+2*R):.4f} <= {float(V)}')

# REFLECTED grid: reflect x -> V-x; same chain reversed; Q* now at position 1
refl = [(nm, V - px, cs, -sn) for (nm, px, cs, sn) in squares][::-1]
pr = [s[1] for s in refl]
rec('reflected chain order p\'_1<...<p\'_5 with p\'_j = V - p_{6-j}', all(pr[i] < pr[i+1] for i in range(4)))
for k, (nm, px, cs, sn) in zip((1,2,3), refl[1:4]):
    rec(f'reflected pin k={k}: P_k^- <= p\'_{k+1} ({nm}) <= P_k^+', Pm[k] <= px <= Pp[k])
    ch = chord(square(px, cs, sn), q[k])
    rec(f'reflected grid: pinned {nm} chord on q_{k} = {float(ch):.6f} ' + ('>= H' if k < 3 else '> R'), (ch >= H) if k < 3 else (ch > R))
nm, px, cs, sn = refl[0]                      # Q* reflected, at position 1
KRr = K(px, cs, sn, R)
hits_r = [j for j in range(4) if KRr[0] < q[j] < KRr[1]]
rec('reflected grid: Q* K_R contains exactly q_0 (NOT q_3)', hits_r == [0], f"K_R'=({float(KRr[0]):.6f},{float(KRr[1]):.6f}) hits={hits_r}")
rec('reflected grid: Q* chord > R on q_0 forces n_0 <= 3, total <= 12 < 13 A squares',
    chord(square(px, cs, sn), q[0]) > R and 4*H + R == V)
# the two incompatible requirements on Q* in original coordinates
xQ = (squares[4][1] - wT/2, squares[4][1] + wT/2)
rec('original coords: Q* x-projection contains q_3 but not V-q_3; 2q_3-V > sqrt2',
    xQ[0] < q[3] < xQ[1] and not (xQ[0] < V - q[3] < xQ[1]) and (2*q[3] - V)**2 > 2,
    f'x-proj=({float(xQ[0]):.6f},{float(xQ[1]):.6f}) q_3={float(q[3]):.6f} V-q_3={float(V-q[3]):.6f}')
npass = sum(1 for ch in out['checks'] if ch['ok']); nf = len(out['checks']) - npass
out['summary'] = f'{npass} pass, {nf} fail'
json.dump(out, open(os.path.join(HERE, 'chain_example_F1.json'), 'w'), indent=1)
for ch in out['checks']: print(('PASS ' if ch['ok'] else 'FAIL '), ch['name'], '|', ch['detail'])
print(out['summary'], '| T tilt %.4f deg' % out['T_tilt_deg_float'], '| centres', {k: '%.5f' % float(F(v)) for k, v in out['centres'].items()})
