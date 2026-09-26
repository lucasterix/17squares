"""test_clusters_exact.py -- exact (Fractions) stress test of Theorem 4.2 on pathological families:
near-coincident clusters (offsets 1/1000 .. 1/10), full coincidence, squares exactly abutting, many angles,
tau in {0, 1/1000, 1/2, 999/1000}.  0 violations expected; exit 0 iff so."""
import sys, os, json, random, time
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mychain as mc
rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 9)
NF = int(sys.argv[2]) if len(sys.argv) > 2 else 300
t0 = time.time(); nev = 0; viol = 0; minsl = None
for f in range(NF):
    L = Fr(rng.randint(30, 60), 10)
    n = rng.randint(2, 9)
    mode = rng.choice(['coincident', 'cluster', 'abut', 'mixed'])
    base = (Fr(rng.randint(8, 20), 10), Fr(rng.randint(8, 20), 10))
    P = []
    for k in range(n):
        t = rng.choice([Fr(0), Fr(1), Fr(1, 3), Fr(1, 7), Fr(-2, 5), Fr(rng.randint(-40, 40), 41)])
        c, s = mc.rat_cs(t); h = (abs(c) + abs(s)) / 2
        if mode == 'coincident':
            x, y = base
        elif mode == 'cluster':
            eps = rng.choice([Fr(1, 1000), Fr(1, 100), Fr(1, 10)])
            x = base[0] + eps * rng.randint(-3, 3); y = base[1] + eps * rng.randint(-3, 3)
        elif mode == 'abut':
            # place exactly abutting the previous square along a random axis (gap 0)
            if P:
                px, py, pc, ps = P[-1]; d = rng.choice([(Fr(1), Fr(0)), (Fr(0), Fr(1)), (pc, ps), (-ps, pc)])
                need = mc.hi(P[-1], d) - mc.lo((Fr(0), Fr(0), c, s), d)
                x = need * d[0] + rng.choice([Fr(0), Fr(1, 3)]) * (-d[1]); y = need * d[1] + rng.choice([Fr(0), Fr(1, 3)]) * d[0]
            else:
                x, y = base
        else:
            x = base[0] + Fr(rng.randint(-100, 100), 100); y = base[1] + Fr(rng.randint(-100, 100), 100)
        # clamp into the container
        x = min(max(x, h), L - h); y = min(max(y, h), L - h)
        P.append((x, y, c, s))
    for sq in P:
        for (vx, vy) in mc.vertices(sq): assert 0 <= vx <= L and 0 <= vy <= L
    for tau in (Fr(0), Fr(1, 1000), Fr(1, 2), Fr(999, 1000)):
        for (c, s) in ((Fr(1), Fr(0)), (Fr(0), Fr(1)), mc.rat_cs(Fr(1, 3)), mc.rat_cs(Fr(rng.randint(0, 100), 100))):
            for Q in (P, mc.reflect(P, L)):
                B, m = mc.chain_bound(Q, L, c, s, tau=tau)
                sl = L * (c + s) - B; nev += 1
                if minsl is None or sl < minsl: minsl = sl
                if sl < 0: viol += 1
print('cluster stress: families', NF, 'evaluations', nev, 'violations', viol, 'min slack', float(minsl), 'time', round(time.time() - t0, 1))
json.dump(dict(families=NF, evaluations=nev, violations=viol, min_slack=str(minsl)), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs', 'test_clusters_exact.json'), 'w'), indent=1)
print('RESULT', 'OK' if viol == 0 else 'FAIL'); sys.exit(0 if viol == 0 else 1)
