"""Resolver sc1-audit-f1: exact re-derivation of the family-B REPORT Sec. 3 control statements (rectangles disabled).
Own code only (sc1f1_kernel.py); nothing imported from family-B or sc1-audit.  Fractions / exact surds a+b*sqrt2 only.
Replay: cd teams/team-a/runs/20260923-01/resolve/sc1-audit-f1 && /opt/homebrew/bin/python3 check_controls.py
Writes out/check_controls.json (small).  Expected last line: CONTROLS RESOLUTION CHECKS: PASS
"""
import json, os, sys
from fractions import Fraction as Fr
from math import isqrt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sc1f1_kernel as K
V, s, d, gam, D = K.V, K.s, K.d, K.gam, K.D
OUT = {}; ALL = []


def ok(name, cond, val=None):
    ALL.append(bool(cond)); OUT[name] = {'pass': bool(cond), 'value': None if val is None else str(val)}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if val is None else '  [' + str(val) + ']'), flush=True)


# ---------- exact surds a + b*sqrt2 ----------
def sgn(a, b):
    """sign of a + b*sqrt(2), exact."""
    a, b = Fr(a), Fr(b)
    if a >= 0 and b >= 0: return (a > 0 or b > 0) and 1 or 0
    if a <= 0 and b <= 0: return -1 if (a < 0 or b < 0) else 0
    # opposite signs: compare a^2 with 2 b^2
    if a > 0: return 1 if a * a > 2 * b * b else (-1 if a * a < 2 * b * b else 0)
    return 1 if 2 * b * b > a * a else (-1 if 2 * b * b < a * a else 0)


# ===== A. (0 deg, 45 deg) exactly, cell (0,0), rectangles disabled (cell (0,0) has no Lemma-2 quadrants) =====
# Q1: theta=0, w1=f1=1.  Q2: theta=pi/4, w2=sqrt2, f2=sqrt2-gamma.  Numbers written as (a,b) = a + b sqrt2.
# R1 = [max(1/2, 1/2), min(V-1/2, D-1/2)]^2 = [1/2, D-1/2]^2 (D-1/2 < V-1/2 rational).
ok('A0 R1 box upper is D-1/2 (D < V)', D < V)
# R2 lower: max(sqrt2/2, f2/2) = sqrt2/2 since sqrt2/2 - f2/2 = gamma/2 >= 0.  Upper: min(V - sqrt2/2, D - f2/2) = D - f2/2
# since (V - sqrt2/2) - (D - sqrt2/2 + gamma/2) = V - D - gamma/2 > 0.  Nonempty: sqrt2/2 <= D - sqrt2/2 + gamma/2.
ok('A1 R2 upper is D - f2/2', V - D - gam / 2 > 0, V - D - gam / 2)
ok('A2 R2 nonempty (sqrt2 <= D + gamma/2)', sgn(D + gam / 2, -1) >= 0)
ok('A3 regime F > D at (0,45): 1 + sqrt2 - gamma - D > 0', sgn(1 - gam - D, 1) > 0)
lo1, hi1 = (Fr(1, 2), Fr(0)), (D - Fr(1, 2), Fr(0))
lo2, hi2 = (Fr(0), Fr(1, 2)), (D + gam / 2, Fr(-1, 2))     # sqrt2/2 ; D - (sqrt2 - gamma)/2
cn = (Fr(1, 2), Fr(1, 2))                                    # (1 + W)/2 with W(-pi/4) = sqrt2 for every normal
def add(*xs): return (sum(x[0] for x in xs), sum(x[1] for x in xs))
def neg(x): return (-x[0], -x[1])
def mul_r2(x): return (2 * x[1], x[0])                       # (a + b sqrt2) * sqrt2
def half(x): return (x[0] / 2, x[1] / 2)
# branch margins: c_n - (max_{R1} sigma n.z1 - min_{R2} sigma n.z2); box supports are attained at corners.
m = {}
m['+x'] = add(cn, neg(hi1), lo2)             # sigma n = e1:  max x1 - min x2
m['-x'] = add(cn, lo1, neg(hi2))             # sigma n = -e1: max(-x1) - min(-x2) = -lo1 + hi2
# diagonal n=(1,1)/sqrt2: n.z = (x+y)/sqrt2 = (x+y) sqrt2 / 2
m['+diag'] = add(cn, neg(mul_r2(add(hi1, neg(lo2)))))       # (2 hi1 - 2 lo2) * sqrt2/2 = (hi1-lo2) sqrt2
m['-diag'] = add(cn, neg(mul_r2(add(hi2, neg(lo1)))))
# antidiagonal n=(-1,1)/sqrt2: max over boxes of (-x1+y1) - (-x2+y2) = (hi1 - lo1) + (hi2 - lo2)  (both signs equal)
m['anti'] = add(cn, neg(half(mul_r2(add(hi1, neg(lo1), hi2, neg(lo2))))))
for kk, v in m.items():
    ok('A4 exact (0,45) rect-free margin %s > 0' % kk, sgn(*v) > 0, '%s + %s*sqrt2 ~ %.6e' % (v[0], v[1], float(v[0]) + float(v[1]) * 2 ** 0.5))
mn = m['-diag']
ok('A5 minimal branch = 3/2 - (21213/20000) sqrt2', mn == (Fr(3, 2), Fr(-21213, 20000)))
ok('A6 positivity certificate 30000^2 > 2*21213^2', 30000 ** 2 > 2 * 21213 ** 2, 30000 ** 2 - 2 * 21213 ** 2)
# TA1 second alternative at (0,45): F + 2 p12 - 2D with p12 = (1+|cos|+|sin|)/(2 max w) = (1+sqrt2)/(2 sqrt2)
ta1 = add((1 - gam - 2 * D, Fr(1)), (Fr(1), Fr(1, 2)))        # F = 1 + sqrt2 - gamma ; 2 p12 = (1+sqrt2)/sqrt2 = 1 + sqrt2/2
ok('A7 TA1 excess F+2p12-2D = sqrt2 * (minimal SAT margin)  (TA1 alone excludes (0,45))', ta1 == mul_r2(mn) and sgn(*ta1) > 0,
   '%s + %s sqrt2 ~ %.4e' % (ta1[0], ta1[1], float(ta1[0]) + float(ta1[1]) * 2 ** 0.5))
eps = (-(gam + d), Fr(1))
ok('A8 eps = sqrt2 - gamma - d > 0 (same order as the margin)', sgn(*eps) > 0, '~%.4e' % (float(eps[0]) + 2 ** 0.5))

# ===== B. exact point tests at the producer's control centres (u from limit_denominator(tan(theta/2), 10^5)) =====
u0, u18, u45, u1d, u44 = Fr(0), Fr(9039, 57070), Fr(33461, 80782), Fr(141, 16157), Fr(21876, 54145)
# the rational literals above are the producer's control centres (rule: limit_denominator(tan(theta/2), 10^5)); B0 re-checks them.
# floats only select the points; every decision is exact.
import math
u18c = Fr(math.tan(math.radians(18.0) / 2)).limit_denominator(10 ** 5)
u45c = Fr(math.tan(math.radians(45.0) / 2)).limit_denominator(10 ** 5)
ok('B0 producer centres', u18c == u18 and u45c == u45 and u1d == Fr(math.tan(math.radians(1.0) / 2)).limit_denominator(10 ** 5) and u44 == Fr(math.tan(math.radians(44.0) / 2)).limit_denominator(10 ** 5), 'u18=%s u45=%s u1=%s u44=%s' % (u18, u45, u1d, u44))
tab = {}
for lab, (k, r, a, b) in (('(18,18) cell(1,1)', (1, 1, u18, u18)), ('(0,45) cell(0,0)', (0, 0, u0, u45)),
                          ('(1,-44) cell(0,1)', (0, 1, u1d, -u44))):
    row = {}
    for rr, l2 in ((True, True), (False, True), (False, False), (True, False)):
        res = K.branch_margins(k, r, a, b, rr, l2)
        row['rects=%s L2=%s' % (rr, l2)] = res['min_margin']
        row['F-D'] = res['F'] - D
    tab[lab] = row
    print(lab, {kk: '%.6g' % float(v) for kk, v in row.items()}, flush=True)
OUT['B_table'] = {lab: {kk: '%.9g' % float(v) for kk, v in row.items()} for lab, row in tab.items()}
t18 = tab['(18,18) cell(1,1)']
ok('B1 (18,18) cell(1,1): in regime', t18['F-D'] > 0, t18['F-D'])
ok('B2 (18,18) cell(1,1): rects OFF, Lemma 2 ON  -> EXCLUDED (exact margin > 0): producer sentence false as written',
   t18['rects=False L2=True'] > 0, '%.6g' % float(t18['rects=False L2=True']))
ok('B3 (18,18) cell(1,1): rects OFF, Lemma 2 OFF -> NOT excluded (exact margin < 0)', t18['rects=False L2=False'] < 0,
   '%.6g' % float(t18['rects=False L2=False']))
ok('B4 (18,18) cell(1,1): rects ON (with or without Lemma 2) -> excluded',
   t18['rects=True L2=True'] > 0 and t18['rects=True L2=False'] > 0, '%.6g' % float(t18['rects=True L2=True']))
t45 = tab['(0,45) cell(0,0)']
ok('B5 (0,45~) cell(0,0): rects OFF -> EXCLUDED at the exact centre point (margin ~ 1.44e-5 > 0)',
   t45['rects=False L2=True'] > 0 and t45['rects=False L2=False'] > 0, '%.6g' % float(t45['rects=False L2=True']))
ok('B6 (0,45~) cell(0,0): rects ON -> excluded', t45['rects=True L2=True'] > 0, '%.6g' % float(t45['rects=True L2=True']))
t44 = tab['(1,-44) cell(0,1)']
ok('B7 (1,-44) cell(0,1): rects OFF -> excluded too (so no producer control exhibits rectangle load-bearing)',
   t44['rects=False L2=True'] > 0 and t44['F-D'] > 0, '%.6g' % float(t44['rects=False L2=True']))
# explicit witness for B3 (rectangles and Lemma 2 both off) with independent verification
res = K.branch_margins(1, 1, u18, u18, False, False)
b = min((x for x in res['branches'] if x[0] is not None), key=lambda x: x[0])
v = K.verify_pair(1, 1, u18, u18, b[3], b[4], False, False)
ok('B8 (18,18) cell(1,1) box-only witness: contained, eq:box, interiors disjoint, and a double poke (so Lemma 2 excludes it)',
   v['Q1']['contained'] and v['Q2']['contained'] and v['Q1']['eq_box'] and v['Q2']['eq_box'] and v['interiors_disjoint']
   and (v['Q1']['double_poke'] or v['Q2']['double_poke']), 'z1=%s z2=%s dp=%s/%s' % (b[3], b[4], v['Q1']['double_poke'], v['Q2']['double_poke']))

# ===== C. enclosure decomposition of the producer's robust (0,45) value, own implementation of SAME_CELL.tex Sec. 3 =====
h = Fr(1, 200000)
def eps_of(lo, hi):
    c = (lo + hi) / 2
    return c, max(2 * (hi - c) / (1 + hi * c), 2 * (c - lo) / (1 + c * lo))
uc1, e1 = eps_of(u0 - h, u0 + h); uc2, e2 = eps_of(u45 - h, u45 + h)
q2, q2u = Fr(141421356, 10 ** 8), Fr(141421357, 10 ** 8)
assert q2 * q2 < 2 < q2u * q2u
f_of = lambda w: w - gam * (w * w - 1)
# box 1 contains u=0: w_min=1; w_max at an endpoint; box 2 reaches |u| >= 41421/10^5: w_max -> q2u, f_min -> q2 - gamma
wmin1 = Fr(1); wmax1 = max(K.wf(*K.frame(u0 - h))[0], K.wf(*K.frame(u0 + h))[0]); fmin1 = f_of(wmax1)
wmin2 = min(K.wf(*K.frame(u45 - h))[0], K.wf(*K.frame(u45 + h))[0]); fmin2 = q2 - gam
ok('C0 box 2 reaches 41421/10^5', u45 + h >= Fr(41421, 10 ** 5))
bx1 = (max(wmin1 / 2, fmin1 / 2), min(V - wmin1 / 2, D - fmin1 / 2)); bx2 = (max(wmin2 / 2, fmin2 / 2), min(V - wmin2 / 2, D - fmin2 / 2))
dx = max(bx1[1] - bx2[0], bx2[1] - bx1[0]); Dg2 = 2 * dx * dx
Dg = Fr(isqrt(Dg2.numerator * Dg2.denominator) + 1, Dg2.denominator); assert Dg * Dg >= Dg2
c2, s2 = K.frame(u45); c1, s1 = K.frame(u0)
cnc = Fr(1, 2) + (abs(c1 * c2 + s1 * s2) + abs(s1 * c2 - c1 * s2)) / 2
n = (-c2, -s2)       # the tight branch: sigma n_c = -(normal of Q2)  [equivalently the '-diag' branch of A]
sup = lambda bx, nn: max(nn[0] * x + nn[1] * y for x in bx for y in bx)
core = cnc - (sup(bx1, n) + sup(bx2, (-n[0], -n[1])))
slack_W = Fr(3, 4) * (e1 + e2); slack_n = e2 * Dg
robust = core - slack_W - slack_n
print('C: centre-frame margin %.6e ; (3/4)(eps1+eps2) = %.6e ; eps_n*Dg = %.6e ; robust = %.6e (producer printed -9.821467e-06)'
      % (float(core), float(slack_W), float(slack_n), float(robust)))
OUT['C_decomposition'] = {'centre_margin': '%.9e' % float(core), 'slack_W': '%.9e' % float(slack_W),
                          'slack_normal': '%.9e' % float(slack_n), 'robust': '%.9e' % float(robust)}
ok('C1 robust box value < 0 < exact centre-frame margin (the FAIL is enclosure slack)', robust < 0 < core)
ok('C2 own robust value reproduces the producer figure -9.8215e-6 to 1e-9', abs(robust + Fr(98214671, 10 ** 13)) < Fr(1, 10 ** 9),
   '%.9e' % float(robust))

# ===== D. certified rectangle NON-VACUITY control (the repair) =====
k, r, a, b_ = 0, 1, Fr(-1, 6), Fr(-7, 48)
off = K.branch_margins(k, r, a, b_, False, True)
bb = min((x for x in off['branches'] if x[0] is not None), key=lambda x: x[0])
vv = K.verify_pair(k, r, a, b_, bb[3], bb[4], False, False)
ok('D1 regime F > D at u=(-1/6,-7/48)', off['F'] > D, off['F'] - D)
ok('D2 rectangle-free relaxation NOT excluded: exact separated pair (independently: contained, eq:box, zero overlap area)',
   bb[0] < 0 and vv['Q1']['contained'] and vv['Q2']['contained'] and vv['Q1']['eq_box'] and vv['Q2']['eq_box']
   and vv['interiors_disjoint'], 'z1=%s z2=%s sep=%s' % (bb[3], bb[4], -bb[0]))
ok('D3 the witness violates rectangles (positive-area overlap with open rectangles)', len(vv['Q1']['rects_hit']) + len(vv['Q2']['rects_hit']) > 0,
   'Q1:%s Q2:%s' % (vv['Q1']['rects_hit'], vv['Q2']['rects_hit']))
on = K.branch_margins(k, r, a, b_, True, True)
ok('D4 with the 24 rectangles the exact point test excludes ALL placements at this orientation pair', on['min_margin'] > 0,
   '%.6g' % float(on['min_margin']))
OUT['D_witness'] = {'cell': [0, 1], 'u1': '-1/6', 'u2': '-7/48', 'z1': [str(x) for x in bb[3]], 'z2': [str(x) for x in bb[4]],
                    'branch': [bb[1], bb[2]], 'separation_gap': str(-bb[0]), 'F_minus_D': str(off['F'] - D),
                    'rects_hit': [vv['Q1']['rects_hit'], vv['Q2']['rects_hit']], 'margin_with_rects': str(on['min_margin'])}

OUT['all_pass'] = all(ALL)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
json.dump(OUT, open(os.path.join(HERE, 'out', 'check_controls.json'), 'w'), indent=1)
print('CONTROLS RESOLUTION CHECKS:', 'PASS' if all(ALL) else 'FAIL', '(%d/%d)' % (sum(ALL), len(ALL)))
