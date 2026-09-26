"""e1_exact_check.py -- EXACT check (rational polynomial arithmetic in K = Q[t]/(P_t)) that at E1
the nine certificate inequalities of chain_lemma_v2.tex Section 5.1 are equalities, that (H1)-(H4)
of forcing_v2.tex Theorem 3.7 hold with the certified margins (sign checks in exact arithmetic via
the isolating interval), and that U(c+s) = 3+2c+3s in K.  Independent of sympy's rational functions:
plain Fraction-coefficient polynomials reduced modulo P_t.
"""
import sys, json
from fractions import Fraction as Fr
d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'))
Pt_desc = [Fr(x) for x in d['P_t_desc']]          # leading coefficient first (checked in e1word.py)
Pt = list(reversed(Pt_desc))                       # ascending
def trim(p):
    while p and p[-1] == 0: p.pop()
    return p
def add(p, q):
    n = max(len(p), len(q)); return trim([(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)])
def sub(p, q): return add(p, [-x for x in q])
def mul(p, q):
    if not p or not q: return []
    out = [Fr(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q): out[i + j] += a * b
    return red(trim(out))
def red(p):
    p = list(p); n = len(Pt) - 1
    while len(p) > n:
        c = p[-1] / Pt[-1]; k = len(p) - 1 - n
        for i in range(len(Pt)): p[k + i] -= c * Pt[i]
        p = trim(p)
    return p
def K(el): return red(trim([Fr(x) for x in el]))
def const(x): return trim([Fr(x)])
t = K(d['K']['t']); L = K(d['K']['L']); c = K(d['K']['c']); s = K(d['K']['s'])
sq = {e['i']: (K(e['x']), K(e['y'])) for e in d['squares']}
zero = lambda p: len(p) == 0
half = const(Fr(1, 2)); one = const(1)
def udot(z): return add(mul(c, z[0]), mul(s, z[1]))
# c, s consistency: c^2 + s^2 = 1, c = (1-t^2)/(1+t^2) i.e. c(1+t^2) = 1-t^2, s(1+t^2) = 2t
t2 = mul(t, t)
checks = {}
checks['c^2+s^2=1'] = zero(sub(add(mul(c, c), mul(s, s)), one))
checks['c(1+t^2)=1-t^2'] = zero(sub(mul(c, add(one, t2)), sub(one, t2)))
checks['s(1+t^2)=2t'] = zero(sub(mul(s, add(one, t2)), mul(const(2), t)))
checks['L(1+2t-t^2)=(t+1)(t+5)'] = zero(sub(mul(L, add(add(one, mul(const(2), t)), [-x for x in t2])), mul(add(t, one), add(t, const(5)))))
# the nine certificate equalities
checks['y2=1/2'] = zero(sub(sq[2][1], half)); checks['x6=1/2'] = zero(sub(sq[6][0], half)); checks['y6-y2=1'] = zero(sub(sub(sq[6][1], sq[2][1]), one))
rho = mul(half, add(one, add(c, s)))
checks['u.z3-u.z6=rho'] = zero(sub(sub(udot(sq[3]), udot(sq[6])), rho))
checks['u.(z8-z3)=1'] = zero(sub(sub(udot(sq[8]), udot(sq[3])), one))
checks['u.(z0-z8)=1'] = zero(sub(sub(udot(sq[0]), udot(sq[8])), one))
checks['u.z14-u.z0=rho'] = zero(sub(sub(udot(sq[14]), udot(sq[0])), rho))
checks['x14=L-1/2'] = zero(sub(sq[14][0], sub(L, half))); checks['y14=L-1/2'] = zero(sub(sq[14][1], sub(L, half)))
checks['L(c+s)=3+2c+3s'] = zero(sub(mul(L, add(c, s)), add(const(3), add(mul(const(2), c), mul(const(3), s)))))
# angle pattern: cos_i, sin_i for 3, 8, 0 equal c, s; for 2, 6, 14 equal 1, 0
for e in d['squares']:
    if e['i'] in (3, 8, 0): checks[f'angle{e["i"]}=theta'] = zero(sub(K(e['cos']), c)) and zero(sub(K(e['sin']), s))
    if e['i'] in (2, 6, 14): checks[f'angle{e["i"]}=0'] = zero(sub(K(e['cos']), one)) and zero(K(e['sin']))
# strict inequalities of (H1)-(H4): evaluate the K-elements on the isolating interval with exact interval arithmetic (Horner, monotone bound)
a, b = Fr(d['t0_isolating_interval'][0]), Fr(d['t0_isolating_interval'][1])
def evalK(p, x):
    v = Fr(0)
    for co in reversed(p): v = v * x + co
    return v
def enclose(p):
    # crude but rigorous enclosure on [a,b]: value at a, plus |derivative| bound * (b - a)
    dp = [i * p[i] for i in range(1, len(p))]
    M = sum(abs(co) * max(abs(a), abs(b)) ** i for i, co in enumerate(dp))
    va = evalK(p, a); w = M * (b - a)
    return va - w, va + w
def positive(p):
    lo, hi = enclose(p); return lo > 0
v_dot = lambda z: add(mul([-x for x in s], z[0]), mul(c, z[1]))
D26 = (sub(sq[6][0], sq[2][0]), sub(sq[6][1], sq[2][1]))
checks['H1: 1-|x6-x2|>0'] = positive(sub(one, D26[0])) and positive(add(one, D26[0])); checks['H1: y6-y2+1>0'] = positive(add(D26[1], one))
def cell(D, name):
    checks[f'{name}: rho-|Dx|>0'] = positive(sub(rho, D[0])) and positive(add(rho, D[0]))
    checks[f'{name}: rho-|Dy|>0'] = positive(sub(rho, D[1])) and positive(add(rho, D[1]))
    checks[f'{name}: rho-|v.D|>0'] = positive(sub(rho, v_dot(D))) and positive(add(rho, v_dot(D)))
    checks[f'{name}: u.D+rho>0'] = positive(add(udot(D), rho))
cell((sub(sq[3][0], sq[6][0]), sub(sq[3][1], sq[6][1])), 'H2')
for (i, j, nm) in ((3, 8, 'H3a'), (8, 0, 'H3b')):
    D = (sub(sq[j][0], sq[i][0]), sub(sq[j][1], sq[i][1]))
    checks[f'{nm}: 1-|v.D|>0'] = positive(sub(one, v_dot(D))) and positive(add(one, v_dot(D))); checks[f'{nm}: u.D+1>0'] = positive(add(udot(D), one))
cell((sub(sq[14][0], sq[0][0]), sub(sq[14][1], sq[0][1])), 'H4')
# margin of H2 as an interval (rho - |Dx|), to compare with 0.0557998465751972
m2 = enclose(sub(rho, sub(sq[3][0], sq[6][0])))
print('H2 binding margin rho-(x3-x6) in [', float(m2[0]), ',', float(m2[1]), ']')
for k, v in checks.items(): print(('OK  ' if v else 'FAIL'), k)
allok = all(checks.values())
print('interval width of t0:', float(b - a))
json.dump(dict(checks=checks, all_ok=allok, H2_margin_interval=[str(m2[0]), str(m2[1])]), open(sys.argv[1] if len(sys.argv) > 1 else '/dev/null', 'w'), indent=1) if len(sys.argv) > 1 else None
print('RESULT', 'OK' if allok else 'FAIL')
sys.exit(0 if allok else 1)
