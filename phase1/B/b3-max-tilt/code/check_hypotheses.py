"""Non-vacuity: E1 satisfies all hypotheses (F),(B),(C),(S),(P) of Definition 'chain-tight E1 type'
(60-digit evaluation; equalities hold to ~1e-60), and Burns's F2 data satisfy (i)-(v) of the Burns
theorem (rational data dilated by ~1e-11, so equalities hold to ~1e-9). FLOAT (high precision)."""
import mpmath as mp
mp.mp.dps = 60
import e1_ref as E
S = E.SQ; L = E.L; th = E.th
c, s = mp.cos(th), mp.sin(th); H = mp.mpf(1)/2
u = lambda P: c*P[0] + s*P[1]; v = lambda P: -s*P[0] + c*P[1]
C = {i: (S[i][0], S[i][1]) for i in range(17)}
def ang(i): return S[i][2]
res = []
def chk(name, val, kind='>='):
    ok = (val >= -mp.mpf(10)**-50) if kind == '>=' else (abs(val) < mp.mpf(10)**-50)
    res.append(ok); print(f"  {name:55s} {kind} 0 : {mp.nstr(val, 8):>14s}  {'ok' if ok else 'FAIL'}")
print("E1 hypotheses:")
# (F) frame positions
for i, (x, y) in {1: (H, L-H), 6: (H, 3*H), 14: (L-H, L-H), 12: (L-3*H, H), 16: (L-H, 3*H)}.items():
    chk(f"(F) S{i} centre", abs(C[i][0]-x) + abs(C[i][1]-y), '=='); chk(f"(F) S{i} axis-parallel", ang(i), '==')
chk("(F) S15 in column x=1/2", C[15][0]-H, '=='); chk("(F) S10 in top row", C[10][1]-(L-H), '==')
# (B)
for i in (3, 8, 0, 13, 4, 5): chk(f"(B) S{i} angle = th", ang(i)-th, '==')
# (C)
chk("(C) u3 = u(1,2)+1/2", u(C[3]) - u((1, 2)) - H, '=='); chk("(C) u8 = u3+1", u(C[8]) - u(C[3]) - 1, '==')
chk("(C) u0 = u8+1", u(C[0]) - u(C[8]) - 1, '=='); chk("(C) u(L-1,L-1) = u0+1/2", u((L-1, L-1)) - u(C[0]) - H, '==')
# (S)
K12 = (L-2, 1); K16 = (L-1, 2)
chk("(S) p3 - 1 - p13", v(C[3]) - 1 - v(C[13])); chk("(S) p13 - 1/2 - v.K12", v(C[13]) - H - v(K12))
chk("(S) p8 - 1 - p4", v(C[8]) - 1 - v(C[4])); chk("(S) p4 - 1/2 - v.K16", v(C[4]) - H - v(K16))
chk("(S) p0 - 1 - p5", v(C[0]) - 1 - v(C[5]))
V5 = E.verts(*S[5]); chk("(S) L - max_x S5", L - max(p[0] for p in V5)); chk("(S) min_y S5 - 2", min(p[1] for p in V5) - 2)
# (P15),(P10): max over S3 in column / min over S0 in top row via polygon clipping
def clip_extreme(V, axis, bound, side, want):
    pts = []
    n = len(V)
    for k in range(n):
        a, b = V[k], V[(k+1) % n]
        fa = a[axis] - bound; fb = b[axis] - bound
        if (fa <= 0 if side == 'le' else fa >= 0): pts.append(a)
        if fa*fb < 0:
            t = fa/(fa - fb); pts.append((a[0] + t*(b[0]-a[0]), a[1] + t*(b[1]-a[1])))
    return (max if want == 'max' else min)(p[1 - axis] for p in pts)
V3 = E.verts(*S[3]); V0 = E.verts(*S[0]); V7 = E.verts(*S[7])
chk("(P15) y15-1/2 - max{y: S3, x<=1}", C[15][1] - H - clip_extreme(V3, 0, 1, 'le', 'max'))
chk("(P10) min{x: S0, y>=L-1} - (x10+1/2)", clip_extreme(V0, 1, L-1, 'ge', 'min') - (C[10][0] + H))
uu = [u(p) for p in V7]
chk("(P7a) min u(S7) - (u3-1/2)", min(uu) - (u(C[3]) - H)); chk("(P7a) (u0+1/2) - max u(S7)", u(C[0]) + H - max(uu))
# (P7b): S7 cap strip_k lies above p_k + 1/2 : check min v over S7 cap strip
def min_v_in_strip(V, uk):
    # clip polygon to |u - uk| <= 1/2 and return min v (or +inf if empty)
    def clip(P, f):
        out = []
        for k in range(len(P)):
            a, b = P[k], P[(k+1) % len(P)]
            fa, fb = f(a), f(b)
            if fa >= 0: out.append(a)
            if fa*fb < 0:
                t = fa/(fa - fb); out.append((a[0] + t*(b[0]-a[0]), a[1] + t*(b[1]-a[1])))
        return out
    P = clip(V, lambda p: u(p) - (uk - H)); P = clip(P, lambda p: (uk + H) - u(p)) if P else P
    return min(v(p) for p in P) if P else mp.inf
for k in (3, 8, 0):
    mv = min_v_in_strip(V7, u(C[k]))
    chk(f"(P7b) min v(S7 cap strip{k}) - (p{k}+1/2)", (mv - v(C[k]) - H) if mv != mp.inf else mp.mpf(1))
chk("(P7c) min{y: S7, x<=1} - (y15+1/2)", clip_extreme(V7, 0, 1, 'le', 'min') - (C[15][1] + H))
chk("(P7c) (x10-1/2) - max{x: S7, y>=L-1}", (C[10][0] - H) - clip_extreme(V7, 1, L-1, 'ge', 'max'))
print("E1 satisfies all hypotheses:", all(res))

# Burns
import json
from fractions import Fraction as F
d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1/burns_F2_exact.json'))
LB = mp.mpf(F(d['L']).numerator)/F(d['L']).denominator
B = []
for q in d['squares']:
    x, y, co, si = (mp.mpf(F(q[k]).numerator)/F(q[k]).denominator for k in ('x', 'y', 'cos', 'sin'))
    B.append((x, y, mp.atan2(si, co)))
beta = B[1][2] + mp.pi/2        # block angle -39.63 deg + 90 = 50.37 deg (chain direction)
cb, sb = mp.cos(beta), mp.sin(beta)
ub = lambda P: cb*P[0] + sb*P[1]; vb = lambda P: -sb*P[0] + cb*P[1]
res2 = []
def chk2(name, val):
    ok = val >= -mp.mpf(10)**-8; res2.append(ok); print(f"  {name:45s} >= 0 : {mp.nstr(val, 8):>14s}  {'ok' if ok else 'FAIL'}")
print("Burns (own frame) hypotheses (data dilated by ~1e-11):")
Cb = {i: (B[i][0], B[i][1]) for i in range(17)}
chk2("(i) u14 - u(1,1) - 1/2", ub(Cb[14]) - ub((1, 1)) - H); chk2("(i) u1 - u14 - 1", ub(Cb[1]) - ub(Cb[14]) - 1)
chk2("(i) u4 - u1 - 1", ub(Cb[4]) - ub(Cb[1]) - 1); chk2("(i) u(L-1,L-2) - u4 - 1/2", ub((LB-1, LB-2)) - ub(Cb[4]) - H)
chk2("(ii) u11 - u14 - 1", ub(Cb[11]) - ub(Cb[14]) - 1); chk2("(ii) u10 - u11 - 1", ub(Cb[10]) - ub(Cb[11]) - 1)
chk2("(iii) p10 - p4 - 1", vb(Cb[10]) - vb(Cb[4]) - 1); chk2("(iv) p4 - 1/2 - v(L-1,2)", vb(Cb[4]) - H - vb((LB-1, 2)))
V10 = E.verts(*B[10]); chk2("(v) L-1 - max_y S10", LB - 1 - max(p[1] for p in V10))
for i, (x, y) in {3: (H, H), 9: (LB-H, 3*H), 6: (LB-H, LB-3*H), 8: (LB-H, LB-H)}.items():
    print(f"  frame S{i} centre offset: {mp.nstr(abs(Cb[i][0]-x) + abs(Cb[i][1]-y), 3)}")
print("Burns satisfies (i)-(v):", all(res2), " block angle beta =", mp.nstr(mp.degrees(beta), 12))
