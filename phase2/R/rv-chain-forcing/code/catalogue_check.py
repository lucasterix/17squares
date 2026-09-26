"""catalogue_check.py -- mychain on (a) b1's rational Burns F2 data at psi = psi_B (tightness claim, Section 5.2),
(b) all 194 catalogue basins (T4c: chain <= L), (c) FULL-RING slot-square geometry of forcing_v2 Remark 4.6."""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mychain as mc
from fractions import Fraction as Fr
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs'); os.makedirs(OUT, exist_ok=True)
res = {}
# (a) Burns F2
d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns/ref/burns_F2_exact.json'))
print('F2 keys:', list(d.keys()), ' L:', str(d['L'])[:60], ' n:', len(d['squares']), ' sq0:', str(d['squares'][0])[:160])
LB = 4.677648294965133
def tofloat(v):
    return float(Fr(v)) if isinstance(v, str) else float(v)
P = []
for sq in d['squares']:
    if isinstance(sq, dict):
        x, y = tofloat(sq['x']), tofloat(sq['y'])
        if 'cos' in sq: c, s = tofloat(sq['cos']), tofloat(sq['sin'])
        else: ph = tofloat(sq.get('phi', sq.get('theta', 0))); c, s = math.cos(ph), math.sin(ph)
    else:
        x, y, ph = [tofloat(v) for v in sq[:3]]; c, s = math.cos(ph), math.sin(ph)
    P.append((x, y, c, s))
L = tofloat(d['L'])
print('L_F2 - L_B =', L - LB)
best = (-1, None, None)
for cls, Q in (('Q1', P), ('Q2', mc.reflect(P, L))):
    for psi_deg in [50.368118772447, 39.631881227553] + [k * 0.5 for k in range(0, 181)]:
        psi = math.radians(psi_deg); c, s = math.cos(psi), math.sin(psi)
        B, m = mc.chain_bound(Q, L, c, s, tau=1e-9)
        val = B / (c + s)
        if val > best[0]: best = (val, cls, psi_deg)
print('Burns F2: best chain value', best, ' defect L_F2 - chain =', L - best[0], ' (tex: 9.36e-12 at 50.368 deg, class Q1)')
res['burns'] = dict(L_F2_minus_L_B=L - LB, chain=best[0], cls=best[1], psi_deg=best[2], defect=L - best[0])
# (b) catalogue basins
bas = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-structure/basins_all.json'))
t0 = time.time(); worst = -1e9; ntight = 0; nviol = 0; tight_list = []
for k, e in enumerate(bas):
    L = float(e['L']); sq = json.loads(e['sq']) if isinstance(e['sq'], str) else e['sq']
    P = [(x, y, math.cos(a), math.sin(a)) for (x, y, a) in sq]
    # containment tolerance: catalogue data are float; clamp check
    bestv = -1e9
    for Q in (P, mc.reflect(P, L)):
        dirs = set([0.0, math.pi / 4, math.pi / 2] + [math.atan2(s, c) % (math.pi / 2) for (x, y, c, s) in Q] + [math.radians(5 * j) for j in range(1, 18)])
        for psi in dirs:
            c, s = math.cos(psi), math.sin(psi)
            B, m = mc.chain_bound(Q, L, c, s, tau=1e-9)
            bestv = max(bestv, B / (c + s))
    ex = bestv - L; worst = max(worst, ex)
    if ex > 1e-9: nviol += 1
    if abs(ex) < 1e-8: ntight += 1; tight_list.append((k, L))
print('catalogue: 194 basins, violations', nviol, ' max(chain-L) =', worst, ' chain-tight (|defect|<1e-8):', ntight, ' time', round(time.time() - t0, 1))
res['catalogue'] = dict(n=len(bas), violations=nviol, max_excess=worst, n_tight=ntight, tight_first=tight_list[:12])
# (c) FULL-RING slot square (Remark 4.6): for g in (sqrt2-1, 1/sqrt2): S in C_L, no interior point in a ring square, none of the four points in S
def check_slot(g):
    L = 4 + g; xc = 2 + g / 2; yc = 1 - g / 2 + 1 / math.sqrt(2)
    S = (xc, yc, math.cos(math.pi / 4), math.sin(math.pi / 4))
    inC = mc.contained(S, L + 1e-12)
    ring = [(0.5, 0.5), (1.5, 0.5), (2.5 + g, 0.5), (3.5 + g, 0.5), (0.5, L - 0.5), (1.5, L - 0.5), (2.5 + g, L - 0.5), (3.5 + g, L - 0.5),
            (0.5, 1.5), (0.5, 2.5 + g), (L - 0.5, 1.5), (L - 0.5, 2.5 + g)]   # 4 corners + 2 per wall, slots symmetric
    def disjoint(A, B):
        for (c, s) in ((A[2], A[3]), (-A[3], A[2]), (B[2], B[3]), (-B[3], B[2])):
            dd = (c, s)
            if mc.lo(B, dd) >= mc.hi(A, dd) - 1e-12 or mc.lo(A, dd) >= mc.hi(B, dd) - 1e-12: return True
        return False
    ok_ring = all(disjoint(S, (x, y, 1.0, 0.0)) for (x, y) in ring)
    pts = [(2, 2), (2 + g, 2), (2, 2 + g), (2 + g, 2 + g)]
    inS = [abs(px - xc) + abs(py - yc) <= 1 / math.sqrt(2) + 1e-12 for (px, py) in pts]
    return inC, ok_ring, inS
slot = {str(round(g, 4)): check_slot(g) for g in (0.4143, 0.45, 0.55, 0.65, 0.7)}
print('FULL-RING slot square (in C_L, disjoint from ring, four points inside?):', slot)
res['slot'] = slot
json.dump(res, open(os.path.join(OUT, 'catalogue_check.json'), 'w'), indent=1)
