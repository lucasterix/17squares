"""rotarc-audit, part A: independent exact recomputation of the six-probe theorem
(ROTATION_ARCS.tex, Section 5, master 5b7ff746) from the constants printed in
the TeX, plus the planar-graph arithmetic of Theorem 4 and Corollary 5.

Standard library only; every decision uses Fraction/int; explicit raises (no
assert), so python -O cannot disable a check. Floats are never used.
Replay: python audit_probes.py   (from this directory)
Expected last line: PART A PASS
"""
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


def dot(x, y):
    return x[0]*y[0] + x[1]*y[1]


def J(x):
    return (-x[1], x[0])


def frame(q):
    return ((1 - q*q)/(1 + q*q), 2*q/(1 + q*q))


out = {}

# ---- constants exactly as printed in the TeX (not read from the JSON) ----
C = F(320868544865, 501219115393); S = F(385050618168, 501219115393)
P = F(376373021103, 468959811665); Q = F(279761780704, 468959811665)
p3 = (F(20605337, 12500000), F(105527819, 50000000))
p7 = (F(143047777, 100000000), F(337254429, 100000000))
eta = F(1, 10**6); rho = F(1, 10**8)
need(C*C + S*S == 1 and P*P + Q*Q == 1, 'unit frames')
u = (S, -C); v = (P, Q)
r3 = dot(u, p3) - (1 + C + S)/2 + eta
r7 = dot(v, p7) - (1 + P + Q)/2 + eta
den = S*Q + C*P
need(den > 0, 'SQ+CP>0')
a = ((Q*r3 + C*r7)/den, (S*r7 - P*r3)/den)
out['a'] = [str(a[0]), str(a[1])]

# The TeX's `a` must be the SAC17 square-15 centre used by the master replay.
sac = json.loads((HERE/'inputs'/'SAC17_POSES.json').read_text())
sq = sac['squares']
need((F(sq[15]['x']), F(sq[15]['y'])) == a, 'TeX a equals SAC17 square 15 centre')
need((F(sq[3]['x']), F(sq[3]['y'])) == p3 and (F(sq[3]['cos']), F(sq[3]['sin'])) == (C, S), 'square 3')
need((F(sq[7]['x']), F(sq[7]['y'])) == p7 and (F(sq[7]['cos']), F(sq[7]['sin'])) == (P, Q), 'square 7')
need(F(sac['uniform_coordinate_and_frame_radius']) == rho, 'SAC17 box radius equals rho')

ell = 1 - 9*rho


def M(pj, uj, q):
    """Four-axis separation margin, own implementation: projection-interval gap.
    Moving unit square centre a, frame e(q); obstacle centre pj, frame uj, side ell.
    Computed from vertex projections, not from the support formula of the TeX."""
    e = frame(q)
    mv = [(a[0] + (sx*e[0] + sy*J(e)[0])/2, a[1] + (sx*e[1] + sy*J(e)[1])/2)
          for sx in (-1, 1) for sy in (-1, 1)]
    ov = [(pj[0] + ell*(sx*uj[0] + sy*J(uj)[0])/2, pj[1] + ell*(sx*uj[1] + sy*J(uj)[1])/2)
          for sx in (-1, 1) for sy in (-1, 1)]
    best = None
    for n in (e, J(e), uj, J(uj)):
        pa = [dot(n, z) for z in mv]; pb = [dot(n, z) for z in ov]
        g = max(min(pb) - max(pa), min(pa) - max(pb))
        best = g if best is None else max(best, g)
    return best


tex_table = [(3, F(0), '==', F(-191, 200000000)), (3, F(9, 100), '<', F(-1, 10000)),
             (3, F(1, 2), '>', F(19, 100)), (7, F(0), '==', F(-191, 200000000)),
             (7, F(3, 4), '<', F(-1, 1250)), (7, F(1, 2), '>', F(3, 40))]
exact_neg = {(3, F(9, 100)): F(-117847836276734875103, 1010557980455366600000000),
             (7, F(3, 4)): F(-16133019053605603, 18758392466600000000)}
probes_json = json.loads((HERE/'inputs'/'SIX_PROBES.json').read_text())
probe_rows = []
for j, q, rel, bound in tex_table:
    pj, uj = (p3, (C, S)) if j == 3 else (p7, (P, Q))
    m = M(pj, uj, q)
    ok = (m == bound) if rel == '==' else (m < bound) if rel == '<' else (m > bound)
    need(ok, f'probe j={j} q={q}')
    if (j, q) in exact_neg:
        need(m == exact_neg[(j, q)], f'exact displayed value j={j} q={q}')
    js = [r for r in probes_json if r['obstacle'] == j and F(r['q']) == q]
    need(len(js) == 1 and F(js[0]['exact_max_separation']) == m, f'SIX_PROBES.json agrees j={j} q={q}')
    probe_rows.append({'j': j, 'q': str(q), 'margin': str(m), 'sign': (m > 0) - (m < 0)})
out['six_probes_independent'] = probe_rows

# Corollary 3 / connectedness consequence and the width arithmetic.
w = lambda q: frame(q)[0] + frame(q)[1]
need(w(F(9, 100)) == F(11719, 10081) and w(F(3, 4)) == F(31, 25), 'endpoint widths')
need(F(11719, 10081) - F(29, 25) == F(626, 252025), 'difference 626/252025')
need(a[0] + rho < F(501, 1000), 'a_x + rho < 501/1000')
need(2*(a[0] + rho) < F(29, 25), 'left-wall width bound')
out['a_x_plus_rho'] = str(a[0] + rho)

# Lemma 6 algebra: 3rho + (1-9rho)(1+3rho)/2 = 1/2 - 27rho^2/2, identically in rho.
for r in (F(1, 10**8), F(1, 10), F(1, 9) - F(1, 10**6), F(3, 101)):
    need(3*r + (1 - 9*r)*(1 + 3*r)/2 == F(1, 2) - 27*r*r/2, 'Lemma 6 identity')
need(F(9, 4) > 2, 'sqrt2 < 3/2 (squares)')
# (Lemma 6 itself is analytic; the two inequalities it uses, |<e,Ju>| <= rho*sqrt2 < 3rho/2 and
# |centre error along an axis| <= 2rho*sqrt2 < 3rho, reduce to sqrt2 < 3/2, checked above.)

# ---- Theorem 4 arithmetic ----
# cos(3 gamma) with cos gamma = 3/4
c = F(3, 4)
need(4*c**3 - 3*c == F(-9, 16) and F(-9, 16) < F(-1, 2), 'cos(3gamma)')
# derivative identity d/dr (r^2+s^2-1)/(2rs) = (r^2-s^2+1)/(2 r^2 s), at rational points
for r, s in [(F(1), F(1)), (F(5, 4), F(11, 10)), (F(7, 5), F(1))]:
    h = F(1, 10**12)
    fr = lambda rr: (rr*rr + s*s - 1)/(2*rr*s)
    # exact rational difference quotient identity: f(r+h)-f(r) = h*(r^2-s^2+1)/(2 r (r+h) s)
    need(fr(r + h) - fr(r) == h*(r*(r + h) - s*s + 1)/(2*r*(r + h)*s), 'difference quotient')
need((2 + 2 - 1)/F(2*2) == F(3, 4), 'max at r=s=sqrt2 gives 3/4')

# E1V graph: 28 edges, the stated independent set, maximum size 8.
e1 = json.loads((HERE/'inputs'/'e1v.json').read_text())
pc = [(F(q['x']), F(q['y'])) for q in e1['squares']]
d2 = lambda i, j: (pc[i][0] - pc[j][0])**2 + (pc[i][1] - pc[j][1])**2
need(all(d2(i, j) >= 1 for i, j in combinations(range(17), 2)), 'E1V distances >= 1')
edges = [(i, j) for i, j in combinations(range(17), 2) if d2(i, j) < 2]
need(len(edges) == 28, '28 edges')
I = (1, 2, 5, 10, 11, 13, 14, 15)
need(all(not (i in I and j in I) for i, j in edges), 'I independent')
adj = {i: set() for i in range(17)}
for i, j in edges:
    adj[i].add(j); adj[j].add(i)
need(max(len(x) for x in adj.values()) <= 8, 'degree <= 8 at E1V')


def max_indep(vs):
    if not vs:
        return 0
    x = max(vs, key=lambda t: (len(adj[t] & vs), t))
    if not (adj[x] & vs):
        return len(vs)
    return max(max_indep(vs - {x}), 1 + max_indep(vs - {x} - adj[x]))


mis = max_indep(frozenset(range(17)))
need(mis == 8, 'maximum independent set size 8')
# planarity of this concrete straight-line drawing: no two edges cross (exact orientation tests)


def orient(p, q, r):
    return (q[0] - p[0])*(r[1] - p[1]) - (q[1] - p[1])*(r[0] - p[0])


cross = 0
for (i, j), (k, l) in combinations(edges, 2):
    if len({i, j, k, l}) < 4:
        continue
    o1 = orient(pc[i], pc[j], pc[k]); o2 = orient(pc[i], pc[j], pc[l])
    o3 = orient(pc[k], pc[l], pc[i]); o4 = orient(pc[k], pc[l], pc[j])
    if o1*o2 < 0 and o3*o4 < 0:
        cross += 1
need(cross == 0, 'E1V straight-line graph has no proper crossing')
out['E1V'] = {'edges': len(edges), 'max_degree': max(len(x) for x in adj.values()),
              'maximum_independent_set_size': mis, 'proper_crossings': cross}

# Union-graph caution: five identical centre boxes [0,2]^2. Every pair has a
# realisation at distance 6/5 in [1, sqrt2) inside the boxes, so the union graph is
# K5 (non-planar); one joint realisation with all pairwise distances >= 1 exists.
joint = [(F(0), F(0)), (F(2), F(0)), (F(0), F(2)), (F(2), F(2)), (F(1), F(1))]
need(all((p[0] - q[0])**2 + (p[1] - q[1])**2 >= 1 for p, q in combinations(joint, 2)), 'joint realisation')
pair_real = ((F(0), F(0)), (F(6, 5), F(0)))
need(1 <= F(36, 25) < 2 and all(F(0) <= t <= F(2) for p in pair_real for t in p), 'pair realisation in box')
out['union_graph_K5_example'] = 'five boxes [0,2]^2: every pair realisable at distance 6/5; union graph K5'
# Degree: ten identical boxes [0,3]^2. Joint realisation: ten points of the 4x4 integer grid;
# every pair realisable at distance 6/5, so the union graph is K10 with degree 9 > 8.
grid = [(F(i), F(j)) for i in range(4) for j in range(4)][:10]
need(all((p[0] - q[0])**2 + (p[1] - q[1])**2 >= 1 for p, q in combinations(grid, 2)), 'K10 joint realisation')
out['union_graph_K10_example'] = 'ten boxes [0,3]^2: union graph K10, degree 9 > 8'

(HERE/'audit_probes_out.json').open('w', encoding='utf-8', newline='\n').write(json.dumps(out, indent=1) + '\n')
print(json.dumps({'six_probes': [(r['j'], r['q'], r['sign']) for r in probe_rows], 'E1V': out['E1V']}))
print('PART A PASS')
