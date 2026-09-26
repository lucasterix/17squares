"""rev-b1-b4: independent checks of B1 claims (own code).
(A) E1 forcing margins (Prop 6.3 / b4 Cor 3.8): all 8 candidate relations A <_n B (n in N(A) u N(B)) for the five chain
    pairs, gaps by VERTEX PROJECTION at 60 digits (mpmath) from the 80-digit E1 data (probe-local-e1/e1.py).
(B) E1 chain tightness: the nine inequalities of B1's table.
(C) Theorem 5.4 at psi = 0: literal 'only if' fails (bent rule with zero coefficient on a non-contact wall).
(D) Corollary 3.4 numeric range claim at psi = theta_E1, eta = 15 deg: S - (c+2s) over beta in [-34.9, 44.2] deg,
    |alpha| <= 15 deg, delta in {alpha, beta}, Delta = 0 (hypothesis |alpha-beta| <= eta NOT imposed, as in the claim)."""
import sys, os, json, math
sys.dont_write_bytecode = True
import mpmath as mp
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1')
import e1 as E
mp.mp.dps = 60
res = {}
SQ = E.SQ; U = E.L; th = E.th
def verts(k):
    x, y, a = SQ[k]
    ca, sa = mp.cos(a), mp.sin(a)
    return [(x + (e1 * ca - e2 * sa) / 2, y + (e1 * sa + e2 * ca) / 2) for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
def gap(A, B, ang):
    n = (mp.cos(ang), mp.sin(ang))
    return min(n[0] * p[0] + n[1] * p[1] for p in verts(B)) - max(n[0] * p[0] + n[1] * p[1] for p in verts(A))
pairs = [(2, 6, 'e2'), (6, 3, 'u'), (3, 8, 'u'), (8, 0, 'u'), (0, 14, 'u')]
A_out = []
for A, B, chain in pairs:
    rels = []
    for owner in (A, B):
        for k in range(4):
            ang = SQ[owner][2] + k * mp.pi / 2
            g = gap(A, B, ang)
            rels.append((owner, k, float(mp.degrees(ang) % 360), g))
    cang = mp.pi / 2 if chain == 'e2' else th
    def is_chain(r):
        d = (r[2] - float(mp.degrees(cang))) % 360
        return min(d, 360 - d) < 1e-6
    ch = [r for r in rels if is_chain(r)]
    ot = [r for r in rels if not is_chain(r)]
    m = -max(r[3] for r in ot)
    dist = mp.sqrt((SQ[B][0] - SQ[A][0]) ** 2 + (SQ[B][1] - SQ[A][1]) ** 2)
    A_out.append(dict(pair='%d-%d' % (A, B), chain_gaps=[mp.nstr(r[3], 12) for r in ch], margin=mp.nstr(m, 15),
                      runner_up=[(r[0], r[1], round(r[2], 6)) for r in ot if -r[3] < m + mp.mpf('1e-40')], dist=mp.nstr(dist, 10)))
    print(A_out[-1])
res['A_margins'] = A_out
# (B) chain tightness
c, s = mp.cos(th), mp.sin(th)
x2, y2, _ = SQ[2]; x6, y6, _ = SQ[6]; x14, y14, _ = SQ[14]
Bchk = dict(y2=y2 - mp.mpf(1) / 2, y6_y2=y6 - y2 - 1, x6=x6 - mp.mpf(1) / 2, g63=gap(6, 3, th), g38=gap(3, 8, th), g80=gap(8, 0, th),
            g014=gap(0, 14, th), x14=U - x14 - mp.mpf(1) / 2, y14=U - y14 - mp.mpf(1) / 2, identity=U * (c + s) - (3 + 2 * c + 3 * s))
print({k: mp.nstr(v, 5) for k, v in Bchk.items()})
res['B_tightness'] = {k: mp.nstr(v, 5) for k, v in Bchk.items()}
# (C) Theorem 5.4 at psi=0: L=2, squares [0,1]x[0.5,1.5] and [1,2]x[0.5,1.5]
# potentials at psi=0 (c=1,s=0): a1=1/2, a2=3/2, b1=b2=1/2 (walls), a'2=1/2, p2=max(c a2+s b2, p1+1)=3/2, p'2=c a'2+s b'2=1/2
L = 2; p2 = 1.5; pp2 = 0.5
res['C_thm54_psi0'] = dict(L=L, p_plus_pprime=p2 + pp2, tight=(L * 1.0 == p2 + pp2),
    note='every certificate tree for p_2 contains the bent rule c*a+s*b with the y-wall rule b=1/2 while y=1: wall rule used but not a contact; statement needs "with positive coefficient" or 0<psi<pi/2')
print(res['C_thm54_psi0'])
# (D) Cor 3.4 range claim
def om(a): return abs(math.cos(a)) + abs(math.sin(a))
psi = float(th); cc, ss = math.cos(psi), math.sin(psi)
def S(al, be, de, Dl=0.0):
    return cc / 2 * om(be) + ss / 2 * om(al) + ss * (om(al - de) + om(be - de)) / (2 * math.cos(de)) - ss * Dl * math.tan(de) + 0.5 * om(be - psi)
worst = (1e9, None); worst_h = (1e9, None)
N = 400
for i in range(N + 1):
    be = math.radians(-34.9 + (44.2 + 34.9) * i / N)
    for j in range(N + 1):
        al = math.radians(-15 + 30 * j / N)
        for de in (al, be):
            v = S(al, be, de) - (cc + 2 * ss)
            if v < worst[0]: worst = (v, (math.degrees(al), math.degrees(be), math.degrees(de)))
            if abs(al - be) <= math.radians(15) + 1e-12 and v < worst_h[0]: worst_h = (v, (math.degrees(al), math.degrees(be)))
res['D_cor34'] = dict(min_S_minus_c2s_claim_range=worst, min_within_hypotheses=worst_h)
print(res['D_cor34'])
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs', 'b1_checks.json'), 'w'), indent=1, default=str)
