"""test_chain_exact.py -- EXACT (rational) check of Theorem 4.2 on random families whose angles and
directions have rational cos/sin (t = tan(phi/2) rational), centres rational, tau = 0.
The inequality  L*(c+s) - max_i(p_i + p'_i) >= 0  is tested in exact arithmetic (Fractions).
Also an exact check that the argmax is attained and that chain-tight examples (s(5), s(10)-type,
axis chains filling the container) give slack exactly 0.
Exit code 0 iff no violation and the tight examples have slack 0 and the negative control fails.
"""
import sys, os, json, random, time
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mychain as mc

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 7
NFAM = int(sys.argv[2]) if len(sys.argv) > 2 else 1500
rng = random.Random(SEED)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs')
os.makedirs(OUT, exist_ok=True)

def rand_t():
    r = rng.random()
    if r < 0.3:
        return Fr(0)                                  # axis-parallel
    if r < 0.5:
        return Fr(rng.randint(-3, 3), rng.randint(1, 4))      # arbitrary rational tan(phi/2)
    if r < 0.7:
        return Fr(rng.randint(1, 20), 100)            # small tilts
    if r < 0.85:
        return Fr(rng.randint(-1000, 1000), rng.randint(1, 1000) + 7)
    return Fr(1)                                      # phi = 90 deg (same set as 0)

def halfwidth_axis(c, s):
    return (abs(c) + abs(s)) / 2

def rand_family(n, L):
    P = []
    for _ in range(n):
        t = rand_t(); c, s = mc.rat_cs(t)
        h = halfwidth_axis(c, s)
        if h > L / 2:
            c, s, h = Fr(1), Fr(0), Fr(1, 2)
        def coord():
            r = rng.random()
            if r < 0.2:
                return h
            if r < 0.4:
                return L - h
            return h + (L - 2 * h) * Fr(rng.randint(0, 1000), 1000)
        P.append((coord(), coord(), c, s))
    return P

def rand_dir():
    r = rng.random()
    if r < 0.15: return Fr(1), Fr(0)
    if r < 0.30: return Fr(0), Fr(1)
    if r < 0.45: return mc.rat_cs(Fr(1, 3))          # 36.87 deg... tan(psi/2)=1/3 -> (4/5, 3/5)
    t = Fr(rng.randint(0, 1000), 1000)               # psi in [0, pi/2]: t = tan(psi/2) in [0,1]
    return mc.rat_cs(t)

t0 = time.time()
viol = []; nev = 0; min_slack = None; nsq = 0
for f in range(NFAM):
    n = rng.randint(1, 12)
    L = Fr(rng.randint(10, 60), 10)
    P = rand_family(n, L)
    for sq in P:
        for (vx, vy) in mc.vertices(sq):
            assert 0 <= vx <= L and 0 <= vy <= L
    nsq += n
    for Q in (P, mc.reflect(P, L)):
        for _ in range(3):
            c, s = rand_dir()
            B, m = mc.chain_bound(Q, L, c, s, tau=Fr(0))
            slack = L * (c + s) - B
            nev += 1
            if min_slack is None or slack < min_slack:
                min_slack = slack
            if slack < 0:
                viol.append(dict(fam=f, c=str(c), s=str(s), L=str(L), slack=str(slack)))
print('exact random: families', NFAM, 'squares', nsq, 'evaluations', nev, 'violations', len(viol),
      'min slack', float(min_slack), 'time', round(time.time() - t0, 1))

# ---- exact chain-tight examples: slack must be EXACTLY 0 (Theorem 4.5 'if' direction) ----
tight = {}
# (1) two axis squares side by side filling [0,2]x[0,1] in a 2x2 container, psi = 0 (c=1,s=0)
P1 = [(Fr(1, 2), Fr(1, 2), Fr(1), Fr(0)), (Fr(3, 2), Fr(1, 2), Fr(1), Fr(0))]
B, m = mc.chain_bound(P1, Fr(2), Fr(1), Fr(0)); tight['two_axis_psi0'] = str(Fr(2) * 1 - B)
# (2) Remark 4.6 counterexample geometry: [0,1]x[1/2,3/2], [1,2]x[1/2,3/2], L=2, psi=0: p2+p2' = 2 = L(c+s)
P2 = [(Fr(1, 2), Fr(1), Fr(1), Fr(0)), (Fr(3, 2), Fr(1), Fr(1), Fr(0))]
B, m = mc.chain_bound(P2, Fr(2), Fr(1), Fr(0)); tight['remark46_psi0'] = str(Fr(2) - B)
# (3) a 3x3 staircase of axis squares in a 3x3 container, psi with (c,s) = (4/5, 3/5): corner (1,1) -> ... type (3,3,0)?
P3 = [(Fr(1, 2) + i, Fr(1, 2) + j, Fr(1), Fr(0)) for i in range(3) for j in range(3)]
c, s = Fr(4, 5), Fr(3, 5)
B, m = mc.chain_bound(P3, Fr(3), c, s); tight['grid3x3'] = str(Fr(3) * (c + s) - B)
# (4) s(5)-type with a rational 'diagonal' square: the 45-degree square has irrational data, so instead
#     test a (2,2,1)-type chain with an axis middle square: container L = 3, squares [0,1]^2, [1,2]^2, [2,3]^2 -> tight for every psi
P4 = [(Fr(1, 2), Fr(1, 2), Fr(1), Fr(0)), (Fr(3, 2), Fr(3, 2), Fr(1), Fr(0)), (Fr(5, 2), Fr(5, 2), Fr(1), Fr(0))]
for (c, s) in ((Fr(1), Fr(0)), (Fr(4, 5), Fr(3, 5)), (Fr(3, 5), Fr(4, 5))):
    B, m = mc.chain_bound(P4, Fr(3), c, s); tight[f'diag3_{c}_{s}'] = str(Fr(3) * (c + s) - B)
print('tight examples (slack must be 0):', tight)
tight_ok = all(Fr(v) == 0 for v in tight.values())

# ---- exact negative control: correction dropped with tau = 1/2 on overlapping pairs ----
ncv = 0; nct = 0
for f in range(200):
    n = rng.randint(3, 10); L = Fr(rng.randint(20, 50), 10)
    P = rand_family(n, L)
    c, s = rand_dir()
    B, m = mc.chain_bound(P, L, c, s, tau=Fr(1, 2), correct=False)
    nct += 1
    if L * (c + s) - B < 0:
        ncv += 1
print('exact negative control (correction dropped, tau=1/2): violations', ncv, 'of', nct)
res = dict(seed=SEED, nfam=NFAM, nsquares=nsq, evaluations=nev, violations=viol, min_slack=str(min_slack),
           tight=tight, tight_ok=tight_ok, negctl_violations=ncv, negctl_total=nct, time_s=time.time() - t0)
with open(os.path.join(OUT, f'test_chain_exact_{SEED}.json'), 'w') as fh:
    json.dump(res, fh, indent=1)
ok = (len(viol) == 0) and tight_ok and ncv > 0
print('RESULT', 'OK' if ok else 'FAIL')
sys.exit(0 if ok else 1)
