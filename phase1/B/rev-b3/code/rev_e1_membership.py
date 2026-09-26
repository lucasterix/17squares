"""rev-b3: does E1 (80-digit reconstruction, work/probe-local-e1/e1.py) satisfy EVERY hypothesis of
Definition 'chain-tight E1 type' of pocket_theorem.tex?  Own polygon clipping, mpmath 60 digits."""
import sys
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1')
import mpmath as mp
import e1
mp.mp.dps = 60
L = e1.L; SQ = e1.SQ
c, s = mp.cos(SQ[3][2]), mp.sin(SQ[3][2])
th = mp.atan2(s, c)
u = (c, s); v = (-s, c)
dot = lambda a, b: a[0]*b[0] + a[1]*b[1]
def V(i): return e1.verts(*SQ[i])
def clip(poly, a, b, lo, hi):
    """clip convex polygon by lo <= a*x+b*y <= hi (Sutherland-Hodgman, two half-planes)."""
    for sign, bound in ((1, lo), (-1, hi)):
        out = []
        n = len(poly)
        for k in range(n):
            P, Q = poly[k], poly[(k+1) % n]
            fP = sign*(a*P[0] + b*P[1]) - sign*bound
            fQ = sign*(a*Q[0] + b*Q[1]) - sign*bound
            if fP >= 0: out.append(P)
            if (fP >= 0) != (fQ >= 0):
                tt = fP/(fP - fQ); out.append((P[0] + tt*(Q[0]-P[0]), P[1] + tt*(Q[1]-P[1])))
        poly = out
        if not poly: return []
    return poly
res = {}
def rec(name, val):  # val >= 0 required
    res[name] = val
# (B) common angle
angs = [SQ[k][2] for k in (3, 8, 0, 13, 4, 5)]
rec('B: max |angle_k - th| (must be 0)', -max(abs(a - th) for a in angs))
# (F) frame
fr = {1: (mp.mpf(1)/2, L - mp.mpf(1)/2), 6: (mp.mpf(1)/2, mp.mpf(3)/2), 14: (L - mp.mpf(1)/2, L - mp.mpf(1)/2),
      12: (L - mp.mpf(3)/2, mp.mpf(1)/2), 16: (L - mp.mpf(1)/2, mp.mpf(3)/2)}
rec('F: frame positions (must be 0)', -max(max(abs(SQ[k][0]-x), abs(SQ[k][1]-y), abs(SQ[k][2])) for k, (x, y) in fr.items()))
rec('F: 15 at x=1/2 axis', -max(abs(SQ[15][0] - mp.mpf(1)/2), abs(SQ[15][2])))
rec('F: y15 >= 5/2', SQ[15][1] - mp.mpf(5)/2)
rec('F: 10 top row axis', -max(abs(SQ[10][1] - (L - mp.mpf(1)/2)), abs(SQ[10][2])))
uk = {k: dot(u, SQ[k][:2]) for k in (3, 8, 0, 13, 4, 5)}
pk = {k: dot(v, SQ[k][:2]) for k in (3, 8, 0, 13, 4, 5)}
# (C) chain tight
rec('C1: u3 - (u.(1,2)+1/2) (=0)', -abs(uk[3] - dot(u, (1, 2)) - mp.mpf(1)/2))
rec('C2: u8 - u3 - 1 (=0)', -abs(uk[8] - uk[3] - 1))
rec('C3: u0 - u3 - 2 (=0)', -abs(uk[0] - uk[3] - 2))
rec('C4: u.(L-1,L-1) - u0 - 1/2 (=0)', -abs(dot(u, (L-1, L-1)) - uk[0] - mp.mpf(1)/2))
# (S)
K12 = (L - 2, 1); K16 = (L - 1, 2)
rec('S: p3 - 1 - p13 >= 0', pk[3] - 1 - pk[13])
rec('S: p13 - 1/2 - v.K12 >= 0', pk[13] - mp.mpf(1)/2 - dot(v, K12))
rec('S: p8 - 1 - p4 >= 0', pk[8] - 1 - pk[4])
rec('S: p4 - 1/2 - v.K16 >= 0', pk[4] - mp.mpf(1)/2 - dot(v, K16))
rec('S: p0 - 1 - p5 >= 0', pk[0] - 1 - pk[5])
V5 = V(5)
rec('S: L - max_x S5 >= 0', L - max(p[0] for p in V5))
rec('S: min_y S5 - 2 >= 0', min(p[1] for p in V5) - 2)
# (P15),(P10)
S3c = clip(V(3), 1, 0, 0, 1)
rec('P15: y15-1/2 - max y(S3 in column) >= 0', (SQ[15][1] - mp.mpf(1)/2 - max(p[1] for p in S3c)) if S3c else mp.inf)
S0r = clip(V(0), 0, 1, L - 1, L)
rec('P10: min x(S0 in top row) - x10 - 1/2 >= 0', (min(p[0] for p in S0r) - SQ[10][0] - mp.mpf(1)/2) if S0r else mp.inf)
V7 = V(7)
u7 = [dot(u, p) for p in V7]
rec('P7a: min u(S7) - (u3 - 1/2) >= 0', min(u7) - (uk[3] - mp.mpf(1)/2))
rec('P7a: (u0 + 1/2) - max u(S7) >= 0', uk[0] + mp.mpf(1)/2 - max(u7))
for k in (3, 8, 0):
    P = clip(V7, u[0], u[1], uk[k] - mp.mpf(1)/2, uk[k] + mp.mpf(1)/2)
    rec(f'P7b[{k}]: min v(S7 in strip) - (p{k}+1/2) >= 0', (min(dot(v, p) for p in P) - pk[k] - mp.mpf(1)/2) if P else mp.inf)
P = clip(V7, 1, 0, 0, 1)
rec('P7c: min y(S7 in column) - (y15+1/2) >= 0', (min(p[1] for p in P) - SQ[15][1] - mp.mpf(1)/2) if P else mp.inf)
P = clip(V7, 0, 1, L - 1, L)
rec('P7c: (x10-1/2) - max x(S7 in top row) >= 0', (SQ[10][0] - mp.mpf(1)/2 - max(p[0] for p in P)) if P else mp.inf)
# containment of S3, S0 (used in Lemma sliders)
for k in (3, 0, 7):
    rec(f'S{k} in Q_L', min(min(p[0], p[1], L - p[0], L - p[1]) for p in V(k)))
bad = False
for k, val in res.items():
    ok = val >= -mp.mpf(10)**-50
    bad |= not ok
    print(f"{'OK ' if ok else 'BAD'} {k}: {mp.nstr(val, 8)}")
print("theta deg", mp.nstr(th*180/mp.pi, 15), " E1 satisfies all hypotheses:", not bad)
sys.exit(1 if bad else 0)
