"""e1word.py -- independent (third) recomputation of the E1 forcing margins of forcing_v2.tex
Corollary 3.8 / chain_lemma_v2.tex Proposition 6.3, directly from the exact K-elements of
phase1/shared/e1_exact.json evaluated at t0 (bisection on P_t, 100 digits), and of the E1
chain certificate with mychain.py at 80 digits.  Also the eight candidate-relation gaps per chain pair.
Exit code 0 iff every margin agrees with the tex values to 1e-9 and the chain identity residual < 1e-60.
"""
import sys, os, json
from fractions import Fraction as Fr
import mpmath as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mychain as mc
mp.mp.dps = 100
d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'))
Pt = [Fr(x) for x in d['P_t_desc']]
a, b = Fr(d['t0_isolating_interval'][0]), Fr(d['t0_isolating_interval'][1])
def ev_desc(coefs, t):   # descending: leading coefficient first
    v = Fr(0)
    for cco in coefs: v = v * t + cco
    return v
def ev_asc(coefs, t):
    v = Fr(0)
    for cco in reversed(coefs): v = v * t + cco
    return v
mid = (a + b) / 2
print('P_t(mid) descending', float(ev_desc(Pt, mid)), 'ascending', float(ev_asc(Pt, mid)))
desc = abs(ev_desc(Pt, mid)) < abs(ev_asc(Pt, mid))
evP = ev_desc if desc else ev_asc
assert evP(Pt, a) * evP(Pt, b) < 0, 'isolating interval does not bracket a root'
# bisection in exact rationals until width < 10^-95
lo, hi = a, b
flo = evP(Pt, lo)
for _ in range(400):
    m = (lo + hi) / 2
    fm = evP(Pt, m)
    if fm == 0: lo = hi = m; break
    if (fm < 0) == (flo < 0): lo, flo = m, fm
    else: hi = m
    if hi - lo < Fr(1, 10 ** 95): break
t0 = mp.mpf(lo.numerator) / lo.denominator
print('t0 =', mp.nstr(t0, 40), ' (json float', d['t0_float'][:30], ')')

def K(el):   # K-element (ascending rational coefficients) at t0
    v = mp.mpf(0)
    for cco in reversed(el): v = v * t0 + mp.mpf(Fr(cco).numerator) / Fr(cco).denominator
    return v
U = K(d['K']['L']); c = K(d['K']['c']); s = K(d['K']['s'])
print('U =', mp.nstr(U, 45)); print('U json', d['U_float'][:47])
print('c, s =', mp.nstr(c, 20), mp.nstr(s, 20), ' theta deg =', mp.nstr(mp.degrees(mp.atan2(s, c)), 20))
print('identity U(c+s) - (3+2c+3s) =', mp.nstr(U * (c + s) - (3 + 2 * c + 3 * s), 5))
sq = {}
for e in d['squares']:
    sq[e['i']] = (K(e['x']), K(e['y']), K(e['cos']), K(e['sin']))
for i in (2, 6, 3, 8, 0, 14):
    x, y, cc, ss = sq[i]
    print(f'square {i}: x={mp.nstr(x,15)} y={mp.nstr(y,15)} phi={mp.nstr(mp.degrees(mp.atan2(ss,cc)),12)} deg')
# angle pattern check: 2, 6, 14 axis; 3, 8, 0 at theta (cos=c, sin=s)
ok = True
for i in (2, 6, 14):
    ok &= abs(sq[i][2] - 1) < mp.mpf(10) ** -60 and abs(sq[i][3]) < mp.mpf(10) ** -60
for i in (3, 8, 0):
    ok &= abs(sq[i][2] - c) < mp.mpf(10) ** -60 and abs(sq[i][3] - s) < mp.mpf(10) ** -60
print('angle pattern exact:', ok)
u = (c, s); v = (-s, c); rho = (1 + c + s) / 2
def dz(i, j): return (sq[j][0] - sq[i][0], sq[j][1] - sq[i][1])
def dot(p, q): return p[0] * q[0] + p[1] * q[1]
D = dz(2, 6); H1 = min(1 - abs(D[0]), D[1] + 1)
D = dz(6, 3); H2 = min(rho - abs(D[0]), rho - abs(D[1]), rho - abs(dot(v, D)), dot(u, D) + rho)
H2parts = [rho - abs(D[0]), rho - abs(D[1]), rho - abs(dot(v, D)), dot(u, D) + rho]
D = dz(3, 8); H3a = min(1 - abs(dot(v, D)), dot(u, D) + 1)
D = dz(8, 0); H3b = min(1 - abs(dot(v, D)), dot(u, D) + 1)
D = dz(0, 14); H4 = min(rho - abs(D[0]), rho - abs(D[1]), rho - abs(dot(v, D)), dot(u, D) + rho)
margins = dict(H1=H1, H2=H2, H3a=H3a, H3b=H3b, H4=H4)
for k, val in margins.items(): print(k, mp.nstr(val, 20))
print('H2 parts (rho-|dx|, rho-|dy|, rho-|v.D|, u.D+rho):', [mp.nstr(p, 12) for p in H2parts])
tex = dict(H1=1, H2=mp.mpf('0.0557998465751972'), H3a=mp.mpf('0.871948073543497'), H3b=mp.mpf('0.72357323317962'), H4=mp.mpf('0.268158661659293'))
agree = all(abs(margins[k] - tex[k]) < 1e-9 for k in tex)
print('agree with tex to 1e-9:', agree, {k: mp.nstr(margins[k] - tex[k], 3) for k in tex})
# the five separation gaps (vertex-based, my code) and the wall contacts
P = [sq[i] for i in range(17)]
def gap(i, j, dd): return mc.lo(sq[j], dd) - mc.hi(sq[i], dd)
gaps = dict(g26_e2=gap(2, 6, (0, 1)), g63_u=gap(6, 3, u), g38_u=gap(3, 8, u), g80_u=gap(8, 0, u), g014_u=gap(0, 14, u))
print('chain gaps:', {k: mp.nstr(val, 5) for k, val in gaps.items()})
walls = dict(y2=mc.lo(sq[2], (0, 1)), x6=mc.lo(sq[6], (1, 0)), Lx14=U - mc.hi(sq[14], (1, 0)), Ly14=U - mc.hi(sq[14], (0, 1)))
print('wall residuals:', {k: mp.nstr(val, 5) for k, val in walls.items()})
# runner-up margins: all 8 candidate relations A <_n B, n in N(A) u N(B), for each chain pair
def candidates(i, j):
    out = {}
    for who, k in (('A', i), ('B', j)):
        cc, ss = sq[k][2], sq[k][3]
        for name, n in (('+u', (cc, ss)), ('+v', (-ss, cc)), ('-u', (-cc, -ss)), ('-v', (ss, -cc))):
            out[f'{who}{name}'] = gap(i, j, n)
    return out
runner = {}
for (i, j) in ((2, 6), (6, 3), (3, 8), (8, 0), (0, 14)):
    cands = candidates(i, j)
    chain = [k for k, g in cands.items() if abs(g) < mp.mpf(10) ** -60]
    others = {k: g for k, g in cands.items() if k not in chain}
    mkey = max(others, key=lambda k: others[k])
    runner[f'{i}-{j}'] = dict(chain=chain, margin=mp.nstr(-others[mkey], 15), runner_up=mkey,
                              dist=mp.nstr(mp.sqrt(dz(i, j)[0] ** 2 + dz(i, j)[1] ** 2), 12))
    print(f'pair {i}-{j}: chain relations {chain}, margin {mp.nstr(-others[mkey],15)} (runner-up {mkey}), |dz| {runner[f"{i}-{j}"]["dist"]}')
# E1 chain certificate with mychain at 80 digits, psi = theta, class Q1
B0, m0 = mc.chain_bound(P, U, c, s, tau=mp.mpf(0))
print('mychain at E1, psi=theta, tau=0 (links with gap -3e-95 NOT admitted): U(c+s) - B =', mp.nstr(U * (c + s) - B0, 5), ' argmax square', m0)
B, m = mc.chain_bound(P, U, c, s, tau=mp.mpf(10) ** -80)
print('mychain at E1, psi=theta, tau=1e-80: U(c+s) - B =', mp.nstr(U * (c + s) - B, 5), ' argmax square', m)
# certificate reconstruction: which squares carry the potentials?  (tightness check of Theorem 4.5 at E1)
Bref, mref = mc.chain_bound(mc.reflect(P, U), U, c, s, tau=mp.mpf(10) ** -80)
print('reflected class at psi=theta: defect', mp.nstr(U * (c + s) - Bref, 5))
res = dict(t0=mp.nstr(t0, 50), U=mp.nstr(U, 50), margins={k: mp.nstr(val, 30) for k, val in margins.items()}, agree=agree,
           gaps={k: mp.nstr(val, 5) for k, val in gaps.items()}, walls={k: mp.nstr(val, 5) for k, val in walls.items()},
           runner=runner, chain_defect=mp.nstr(U * (c + s) - B, 5), identity=mp.nstr(U * (c + s) - (3 + 2 * c + 3 * s), 5))
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs'), exist_ok=True)
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs', 'e1word_margins.json'), 'w'), indent=1)
fine = agree and ok and abs(U * (c + s) - B) < mp.mpf(10) ** -60 and all(abs(g) < mp.mpf(10) ** -60 for g in gaps.values())
print('RESULT', 'OK' if fine else 'FAIL')
sys.exit(0 if fine else 1)
