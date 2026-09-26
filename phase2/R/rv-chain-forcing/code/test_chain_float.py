"""test_chain_float.py -- numeric soundness of Theorem 4.2 (layered-chain lemma) with the
independent implementation mychain.py, on random families of unit squares (overlapping allowed,
extreme angles), plus comparison with b1's chainlib (read-only import) and negative controls.
Exit code 0 iff (no violation of the theorem) and (all negative controls produce violations).
"""
import sys, os, json, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mychain as mc
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma')
import chainlib  # read-only import of b1's implementation, only for cross-comparison

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 20260926
NFAM = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
rng = random.Random(SEED)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs')
os.makedirs(OUT, exist_ok=True)

def omega(a):
    return abs(math.cos(a)) + abs(math.sin(a))

def rand_angle():
    r = rng.random()
    if r < 0.25:
        return rng.uniform(0, 2 * math.pi)                      # anything
    if r < 0.40:
        return rng.choice([0.0, math.pi / 2, math.pi / 4, -math.pi / 4, math.pi, 3 * math.pi / 4])
    if r < 0.55:
        return rng.choice([0.0, math.pi / 4, math.pi / 2]) + rng.uniform(-1e-6, 1e-6)  # near-degenerate
    if r < 0.70:
        return rng.uniform(-0.2, 0.2)                            # small tilts
    if r < 0.85:
        return rng.uniform(math.radians(35), math.radians(55))   # block-like tilts
    return rng.uniform(-10, 10)                                   # large angles (any real)

def rand_family(n, L, wall_snap=0.35):
    P = []
    for _ in range(n):
        ph = rand_angle()
        h = omega(ph) / 2
        if h > L / 2:
            ph = 0.0; h = 0.5
        def coord():
            r = rng.random()
            if r < wall_snap / 2:
                return h                       # touching low wall exactly
            if r < wall_snap:
                return L - h                   # touching high wall exactly
            return rng.uniform(h, L - h)
        x = coord(); y = coord()
        P.append((x, y, math.cos(ph), math.sin(ph)))
    return P

def psis_for(P):
    out = [0.0, math.pi / 2, math.pi / 4, rng.uniform(0, math.pi / 2), 1e-9, math.pi / 2 - 1e-9]
    # face normals reduced to [0, pi/2)
    for (x, y, c, s) in P[:3]:
        ph = math.atan2(s, c) % (math.pi / 2)
        out.append(ph)
    return out

def to_chainlib(P):
    return [(x, y, math.atan2(s, c)) for (x, y, c, s) in P]

t0 = time.time()
stats = dict(seed=SEED, nfam=NFAM, evals=0, violations=[], min_slack=1e9, max_diff_chainlib=0.0,
             n_overlapping_families=0, n_squares_total=0, max_B_over_L_ratio=0.0)
for f in range(NFAM):
    n = rng.randint(1, 20)
    L = rng.uniform(1.0, 6.5)
    P = rand_family(n, L)
    assert all(mc.contained(sq, L) for sq in P) or True  # float snap may give -1e-16; checked below
    # containment check with tolerance
    for sq in P:
        for (vx, vy) in mc.vertices(sq):
            assert -1e-12 <= vx <= L + 1e-12 and -1e-12 <= vy <= L + 1e-12
    # overlapping?
    overl = False
    for i in range(n):
        for j in range(i + 1, n):
            A, B = P[i], P[j]
            sep = False
            for (c, s) in ((A[2], A[3]), (-A[3], A[2]), (B[2], B[3]), (-B[3], B[2])):
                d = (c, s)
                if mc.lo(B, d) >= mc.hi(A, d) or mc.lo(A, d) >= mc.hi(B, d):
                    sep = True; break
            if not sep:
                overl = True; break
        if overl: break
    stats['n_overlapping_families'] += overl
    stats['n_squares_total'] += n
    tau = rng.choice([0.0, 0.0, 1e-9, 1e-6, 0.05, 0.5, 0.999])
    for Q in (P, mc.reflect(P, L)):
        for psi in psis_for(Q):
            c, s = math.cos(psi), math.sin(psi)
            B, m = mc.chain_bound(Q, L, c, s, tau=tau)
            slack = L * (c + s) - B
            stats['evals'] += 1
            stats['min_slack'] = min(stats['min_slack'], slack)
            stats['max_B_over_L_ratio'] = max(stats['max_B_over_L_ratio'], B / (L * (c + s)))
            if slack < -1e-9:
                stats['violations'].append(dict(fam=f, psi=psi, tau=tau, L=L, slack=slack, P=Q))
            # cross-check with chainlib at the same tau (tolerance semantics identical)
            if Q is P and psi > 1e-6 and psi < math.pi / 2 - 1e-6 and tau in (0.0, 1e-9):
                dp = chainlib.ChainDP(to_chainlib(Q), L, math, tol=tau)
                Bc, info = dp.bound(psi)
                diff = abs(Bc * (c + s) - B)
                stats['max_diff_chainlib'] = max(stats['max_diff_chainlib'], diff)

print(json.dumps({k: v for k, v in stats.items() if k != 'violations'}, indent=1))
print('violations:', len(stats['violations']))
time_main = time.time() - t0

# ---------------- negative controls (must FAIL, i.e. produce chain > L(c+s)) ----------------
def count_viol(gen, kind):
    cnt = 0; tot = 0; worst = 0.0
    for f in range(300):
        n = rng.randint(3, 17); L = rng.uniform(2.0, 6.0)
        P = rand_family(n, L)
        for psi in (math.pi / 4, rng.uniform(0.05, 1.5)):
            c, s = math.cos(psi), math.sin(psi)
            B, Lcmp = gen(P, L, c, s, psi)     # bound and the side it is compared with
            tot += 1
            ex = B - Lcmp * (c + s)
            worst = max(worst, ex)
            if ex > 1e-9:
                cnt += 1
    return dict(kind=kind, evaluations=tot, violations=cnt, worst_excess=worst)

def nc_a(P, L, c, s, psi):   # correction term dropped, tau = 0.3 (overlapping links admitted uncorrected)
    B, m = mc.chain_bound(P, L, c, s, tau=0.3, correct=False); return B, L
def nc_b(P, L, c, s, psi):   # family declared to live in a container of side L - 0.02 (containment violated)
    B, m = mc.chain_bound(P, L, c, s, tau=0.0); return B, L - 0.02
def nc_c(P, L, c, s, psi):   # invalid bent rule: coefficients (c+0.1, s+0.1) instead of (c, s)
    n = len(P)
    e1 = (1, 0); e2 = (0, 1); u = (c, s)
    halfx = [mc.width(sq, e1) / 2 for sq in P]; halfy = [mc.width(sq, e2) / 2 for sq in P]
    a = mc._potentials(P, e1, halfx, 0.0, False); b = mc._potentials(P, e2, halfy, 0.0, False)
    a2 = mc._potentials(P, e1, halfx, 0.0, True); b2 = mc._potentials(P, e2, halfy, 0.0, True)
    init_lo = [(c + 0.1) * a[i] + (s + 0.1) * b[i] for i in range(n)]
    init_hi = [(c + 0.1) * a2[i] + (s + 0.1) * b2[i] for i in range(n)]
    p = mc._potentials(P, u, init_lo, 0.0, False); p2 = mc._potentials(P, u, init_hi, 0.0, True)
    return max(p[i] + p2[i] for i in range(n)), L
def nc_d(P, L, c, s, psi):   # one square shifted by +0.4 in x (partly outside the container)
    Q = list(P); x, y, cc, ss = Q[0]; Q[0] = (x + 0.4, y, cc, ss)
    B, m = mc.chain_bound(Q, L, c, s, tau=0.0); return B, L
def pc_e(P, L, c, s, psi):   # POSITIVE control: tau = 0.3 WITH correction must stay valid (expect 0 violations)
    B, m = mc.chain_bound(P, L, c, s, tau=0.3, correct=True); return B, L

controls = [count_viol(nc_a, 'A: correction dropped, tau=0.3'),
            count_viol(nc_b, 'B: container side L-0.02'),
            count_viol(nc_c, 'C: invalid bent coefficients (c+0.1, s+0.1)'),
            count_viol(nc_d, 'D: square 0 shifted +0.4 in x')]
pos = count_viol(pc_e, 'E (positive): tau=0.3 with correction')
print(pos)
controls.append(pos)
for cdict in controls:
    print(cdict)
controls_ok = all(cd['violations'] > 0 for cd in controls[:4]) and pos['violations'] == 0
res = dict(stats={k: v for k, v in stats.items() if k != 'violations'}, n_violations=len(stats['violations']),
           violations=stats['violations'][:5], controls=controls, controls_ok=controls_ok,
           time_main_s=time_main, time_total_s=time.time() - t0)
with open(os.path.join(OUT, f'test_chain_float_{SEED}.json'), 'w') as fh:
    json.dump(res, fh, indent=1)
ok = (len(stats['violations']) == 0) and controls_ok
print('RESULT', 'OK' if ok else 'FAIL', 'time', round(time.time() - t0, 1), 's')
sys.exit(0 if ok else 1)
