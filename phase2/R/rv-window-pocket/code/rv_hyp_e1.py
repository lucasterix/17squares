"""rv_hyp_e1.py -- reviewer's own FLOAT check of the sign conventions: every hypothesis (F), (B), (C'), (S), (P) of
window_lemma.tex Section 1 (= v2 Definition 2 with (C) -> (C')) evaluated at E1's exact-data floats
(phase1/shared/e1_exact.json, 'float' = [cx, cy, cos, sin]).  Prints each inequality as 'lhs - rhs' with the
required sign; a hypothesis is satisfied iff its slack is >= -1e-12.  Exit 0 iff all hold."""
import json, math, sys
E1 = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'))
sq = {s['i']: s['float'] for s in E1['squares']}
from fractions import Fraction as Fr
L = float(sum(Fr(x) for x in E1['U_isolating_interval'])/2)
c, s = sq[3][2], sq[3][3]; th = math.atan2(s, c)
u = (c, s); v = (-s, c)
def dot(p, q): return p[0]*q[0] + p[1]*q[1]
def C(i): return (sq[i][0], sq[i][1])
def uk(i): return dot(u, C(i))
def pk(i): return dot(v, C(i))
def square_pts(i, n=200):
    """boundary points of square i (angle from its cos/sin)"""
    cx, cy, ci, si = sq[i]; e1 = (ci, si); e2 = (-si, ci); pts = []
    for t in [k/n - 0.5 for k in range(n + 1)]:
        for (a, b) in ((t, 0.5), (t, -0.5), (0.5, t), (-0.5, t)):
            pts.append((cx + a*e1[0] + b*e2[0], cy + a*e1[1] + b*e2[1]))
    return pts
slacks = {}
# (F) frame squares exactly axis-parallel at the stated places
for i, (x, y) in {1: (0.5, L - 0.5), 6: (0.5, 1.5), 14: (L - 0.5, L - 0.5), 12: (L - 1.5, 0.5), 16: (L - 0.5, 1.5)}.items():
    slacks[f'(F) S{i} centre'] = -max(abs(sq[i][0] - x), abs(sq[i][1] - y), abs(sq[i][2] - 1), abs(sq[i][3]))
slacks['(F) S15 axis, x=1/2'] = -max(abs(sq[15][0] - 0.5), abs(sq[15][2] - 1)); slacks['(F) y15 >= 5/2'] = sq[15][1] - 2.5
slacks['(F) S10 axis, y=L-1/2'] = -max(abs(sq[10][1] - (L - 0.5)), abs(sq[10][2] - 1))
# (B) block squares at the common angle
for i in (3, 8, 0, 13, 4, 5):
    slacks[f'(B) S{i} angle'] = -max(abs(sq[i][2] - c), abs(sq[i][3] - s))
# (C') chain order
u3t = dot(u, (1, 2)) + 0.5
slacks["(C') u3 >= u3t"] = uk(3) - u3t; slacks["(C') u8 >= u3+1"] = uk(8) - uk(3) - 1; slacks["(C') u0 >= u8+1"] = uk(0) - uk(8) - 1
slacks["(C') u.(L-1,L-1) >= u0+1/2"] = dot(u, (L - 1, L - 1)) - uk(0) - 0.5
# (S) struts
K12 = (L - 2, 1); K16 = (L - 1, 2)
slacks['(S) p13 <= p3-1'] = pk(3) - 1 - pk(13); slacks['(S) p13-1/2 >= v.K12'] = pk(13) - 0.5 - dot(v, K12)
slacks['(S) p4 <= p8-1'] = pk(8) - 1 - pk(4); slacks['(S) p4-1/2 >= v.K16'] = pk(4) - 0.5 - dot(v, K16)
slacks['(S) p5 <= p0-1'] = pk(0) - 1 - pk(5)
P5 = square_pts(5); slacks['(S) max_x S5 <= L'] = L - max(p[0] for p in P5); slacks['(S) min_y S5 >= 2'] = min(p[1] for p in P5) - 2
# (P15), (P10)
P3 = square_pts(3); P0 = square_pts(0)
slacks['(P15) y15-1/2 >= max y of S3 in column'] = (sq[15][1] - 0.5) - max(p[1] for p in P3 if 0 <= p[0] <= 1)
slacks['(P10) x10+1/2 <= min x of S0 in top row'] = min(p[0] for p in P0 if L - 1 <= p[1] <= L) - (sq[10][0] + 0.5)
# (P7a,b,c)
P7 = square_pts(7)
slacks['(P7a) S7 in band, low'] = min(dot(u, p) for p in P7) - (uk(3) - 0.5)
slacks['(P7a) S7 in band, high'] = (uk(0) + 0.5) - max(dot(u, p) for p in P7)
for k in (3, 8, 0):
    pts = [p for p in P7 if abs(dot(u, p) - uk(k)) <= 0.5]
    slacks[f'(P7b) S7 above S{k}'] = min(dot(v, p) for p in pts) - (pk(k) + 0.5) if pts else float('inf')
pts = [p for p in P7 if 0 <= p[0] <= 1]
slacks['(P7c) S7 above S15 in column'] = min(p[1] for p in pts) - (sq[15][1] + 0.5) if pts else float('inf')
pts = [p for p in P7 if L - 1 <= p[1] <= L]
slacks['(P7c) S7 left of S10 in top row'] = (sq[10][0] - 0.5) - max(p[0] for p in pts) if pts else float('inf')
ok = True
for k, val in slacks.items():
    good = val >= -1e-12; ok &= good
    print(f"  {k:42s} slack {val:+.3e}  {'ok' if good else 'VIOLATED'}")
print(f"E1 theta = {math.degrees(th):.10f} deg, L = U = {L:.12f}; all hypotheses hold: {ok}")
sys.exit(0 if ok else 1)
