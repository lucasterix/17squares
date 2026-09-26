"""test_lemmas.py -- random tests (independent code, vertex-based support functions) of
  Lemma 2.7 (deviation), Lemma 3.2 (staircase), Lemma 3.3 (tilted 2-stack), Corollary 3.4 (V-shape),
  Theorem 4.5 (equality characterisation: argmax tree tight whenever B_psi = L(c+s)),
  forcing_v2 Theorem 3.7 (E1 word: H1-H4 + disjointness => chain inequality) with a negative control.
Exit code 0 iff no violation in any positive test and the negative control fails.
"""
import sys, os, json, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mychain as mc
rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 11)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs'); os.makedirs(OUT, exist_ok=True)
res = {}
def om(a): return abs(math.cos(a)) + abs(math.sin(a))
def SQ(x, y, ph): return (x, y, math.cos(ph), math.sin(ph))
def disjoint(A, B):
    for (c, s) in ((A[2], A[3]), (-A[3], A[2]), (B[2], B[3]), (-B[3], B[2])):
        d = (c, s)
        if mc.lo(B, d) >= mc.hi(A, d) - 1e-15 or mc.lo(A, d) >= mc.hi(B, d) - 1e-15:
            return True
    return False
t0 = time.time()

# ---------- Lemma 2.7 (deviation) ----------
viol = 0; tot = 0; minsl = 1e9
for _ in range(N):
    al, be = rng.uniform(-3, 3), rng.uniform(-3, 3)
    psn = rng.uniform(0, 2 * math.pi); n = (math.cos(psn), math.sin(psn)); m = (-n[1], n[0])
    A = SQ(0, 0, al)
    # B placed n-above A with a random gap >= 0 and random transverse offset
    g = rng.choice([0.0, rng.uniform(0, 1.5)]); tr = rng.uniform(-2.5, 2.5)
    off = mc.hi(A, n) + g + om(be - psn) / 2
    B = SQ(off * n[0] + tr * m[0], off * n[1] + tr * m[1], be)
    assert mc.lo(B, n) - mc.hi(A, n) >= -1e-12
    gn = mc.lo(B, n) - mc.hi(A, n)
    eps = rng.uniform(-math.pi / 2, math.pi / 2)
    u = (math.cos(eps) * n[0] + math.sin(eps) * m[0], math.cos(eps) * n[1] + math.sin(eps) * m[1])
    gu = mc.lo(B, u) - mc.hi(A, u)
    VA = mc.vertices(A); VB = mc.vertices(B)
    T = max(abs(m[0] * (bv[0] - av[0]) + m[1] * (bv[1] - av[1])) for av in VA for bv in VB)
    bound = math.cos(eps) * gn - abs(math.sin(eps)) * T
    sl = gu - bound; tot += 1; minsl = min(minsl, sl)
    if sl < -1e-9: viol += 1
res['lemma27_deviation'] = dict(tests=tot, violations=viol, min_slack=minsl); print(res['lemma27_deviation'])

# ---------- Lemma 3.3 (tilted 2-stack) and Corollary 3.4 ----------
viol = 0; tot = 0; minsl = 1e9; ntight = 0; violC = 0; totC = 0; minC = 1e9
for _ in range(N):
    psi = rng.uniform(0, math.pi / 2); c, s = math.cos(psi), math.sin(psi)
    al = rng.uniform(-math.pi / 4, math.pi / 4) * rng.choice([1, 1, 0.1, 0.01]); be = rng.uniform(-math.pi / 4, math.pi / 4) * rng.choice([1, 1, 0.1, 0.01])
    if rng.random() < 0.2: al = 0.0
    if rng.random() < 0.2: be = 0.0
    delta = rng.choice([al, be]) if rng.random() < 0.8 else rng.uniform(-1.4, 1.4)
    nd = (-math.sin(delta), math.cos(delta))
    L = rng.uniform(2.5, 5)
    xA = rng.choice([om(al) / 2, rng.uniform(om(al) / 2, L - om(al) / 2)]); yA = rng.choice([om(al) / 2, rng.uniform(om(al) / 2, L - om(al) / 2)])
    A = SQ(xA, yA, al)
    xB = rng.choice([om(be) / 2, rng.uniform(om(be) / 2, L - om(be) / 2)])
    # B on top of A across the line with normal nd: choose yB from the gap condition
    g = rng.choice([0.0, 0.0, rng.uniform(0, 1.0)])
    # lo_B(nd) = nd.zB - om(be-delta)/2 ; need = hi_A(nd) + g
    need = mc.hi(A, nd) + g + om(be - delta) / 2
    yB = (need - nd[0] * xB) / nd[1]
    B = SQ(xB, yB, be)
    if not (mc.contained(B, L + 1e-12) and mc.contained(A, L + 1e-12)):
        continue
    Delta = xA - xB
    S = c / 2 * om(be) + s / 2 * om(al) + s * (om(al - delta) + om(be - delta)) / (2 * math.cos(delta)) - s * Delta * math.tan(delta) + om(be - psi) / 2
    hB = mc.hi(B, (c, s))
    sl = hB - S; tot += 1; minsl = min(minsl, sl)
    if sl < -1e-9: viol += 1
    if abs(sl) < 1e-12: ntight += 1
    # Corollary 3.4 (needs delta in {al, be}, |al|,|be| <= pi/4, eta with |al| <= eta, |al-be| <= eta)
    if delta in (al, be):
        eta = max(abs(al), abs(al - be), 1e-3) * rng.uniform(1.0, 3.0); eta = min(eta, math.pi / 2)
        chi = (math.cos(eta) + math.sin(eta) - 1) / eta
        kappa = s if math.sin(be) >= 0 else 2 * c - s
        bnd = c + 2 * s + 0.5 * (kappa * abs(math.sin(be)) + s * chi * abs(be)) - 0.5 * (2 * c + s) * (1 - math.cos(be)) - s * Delta * math.tan(delta)
        slC = hB - bnd; totC += 1; minC = min(minC, slC)
        if slC < -1e-9: violC += 1
res['lemma33_stack'] = dict(tests=tot, violations=viol, min_slack=minsl, n_tight=ntight); print(res['lemma33_stack'])
res['cor34_vshape'] = dict(tests=totC, violations=violC, min_slack=minC); print(res['cor34_vshape'])

# ---------- Lemma 3.2 (staircase) ----------
viol = 0; tot = 0; minsl = 1e9; viol2 = 0
for _ in range(N // 2):
    psi = rng.uniform(0, math.pi / 2); c, s = math.cos(psi), math.sin(psi)
    mlen = rng.randint(1, 4); llen = rng.randint(1, 4)
    beta = rng.uniform(-math.pi / 4, math.pi / 4) * rng.choice([0, 1, 0.1])
    xis = [rng.uniform(-math.pi / 4, math.pi / 4) * rng.choice([0, 1, 0.1]) for _ in range(mlen - 1)] + [beta]
    etas = [rng.uniform(-math.pi / 4, math.pi / 4) * rng.choice([0, 1, 0.1]) for _ in range(llen - 1)] + [beta]
    # x-chain: centres increasing in x with gaps; y-chain likewise; the last square Q_b must be consistent:
    x = om(xis[0]) / 2 + rng.choice([0.0, rng.uniform(0, 0.5)]); xs = [x]
    for k in range(1, mlen):
        x += (om(xis[k - 1]) + om(xis[k])) / 2 + rng.choice([0.0, rng.uniform(0, 0.5)]); xs.append(x)
    y = om(etas[0]) / 2 + rng.choice([0.0, rng.uniform(0, 0.5)]); ys = [y]
    for k in range(1, llen):
        y += (om(etas[k - 1]) + om(etas[k])) / 2 + rng.choice([0.0, rng.uniform(0, 0.5)]); ys.append(y)
    xb, yb = xs[-1], ys[-1]
    L = max(xb, yb) + 2  # container large enough (other squares' y / x coordinates irrelevant for the bound)
    Qb = SQ(xb, yb, beta)
    hb = mc.hi(Qb, (c, s))
    b1 = c * (sum(om(t) for t in xis) - om(beta) / 2) + s * (sum(om(t) for t in etas) - om(beta) / 2) + om(beta - psi) / 2
    kap = s if math.sin(beta) >= 0 else c
    b2 = c * mlen + s * llen + kap * abs(math.sin(beta)) - (c + s) * (1 - math.cos(beta))
    tot += 1; sl = hb - b1; minsl = min(minsl, sl)
    if sl < -1e-9: viol += 1
    if b1 - b2 < -1e-9: viol2 += 1
res['lemma32_staircase'] = dict(tests=tot, violations_first=viol, violations_second=viol2, min_slack=minsl); print(res['lemma32_staircase'])

# ---------- Theorem 4.5: argmax tree tight whenever B_psi = L(c+s) ----------
def tree_tight(P, L, c, s, tau=1e-12):
    """rebuild an argmax certificate tree of mychain's DP and check that every inequality used is tight
    (walls: contact; links: gap <= tol).  returns (all_tight, n_ineq)"""
    n = len(P); e1 = (1, 0); e2 = (0, 1); u = (c, s)
    halfx = [mc.width(sq, e1) / 2 for sq in P]; halfy = [mc.width(sq, e2) / 2 for sq in P]
    a = mc._potentials(P, e1, halfx, tau, False); b = mc._potentials(P, e2, halfy, tau, False)
    a2 = mc._potentials(P, e1, halfx, tau, True); b2 = mc._potentials(P, e2, halfy, tau, True)
    halfu = [mc.width(sq, u) / 2 for sq in P]
    init_lo = [max(c * a[i] + s * b[i], halfu[i]) for i in range(n)]; init_hi = [max(c * a2[i] + s * b2[i], halfu[i]) for i in range(n)]
    p = mc._potentials(P, u, init_lo, tau, False); p2 = mc._potentials(P, u, init_hi, tau, True)
    i0 = max(range(n), key=lambda i: p[i] + p2[i])
    TOL = 1e-9
    used = []
    def walk(kind, i):
        pot, d, rev, init = dict(a=(a, e1, False, halfx), b=(b, e2, False, halfy), a2=(a2, e1, True, halfx), b2=(b2, e2, True, halfy), p=(p, u, False, init_lo), p2=(p2, u, True, init_hi))[kind]
        # link rule attaining the value?
        for j in range(n):
            if j == i: continue
            if not rev:
                gap = mc.lo(P[i], d) - mc.hi(P[j], d); dz = d[0] * (P[i][0] - P[j][0]) + d[1] * (P[i][1] - P[j][1])
            else:
                gap = mc.lo(P[j], d) - mc.hi(P[i], d); dz = d[0] * (P[j][0] - P[i][0]) + d[1] * (P[j][1] - P[i][1])
            if gap >= -tau:
                lam = min(dz, (mc.width(P[i], d) + mc.width(P[j], d)) / 2)
                if abs(pot[j] + lam - pot[i]) < 1e-11 and pot[j] + lam > init[i] + 1e-11:
                    used.append(('link', kind, j, i, gap <= TOL)); walk(kind, j); return
        # initial rule
        if kind in ('a', 'b', 'a2', 'b2'):
            w = halfx[i] if kind in ('a', 'a2') else halfy[i]
            coord = P[i][0] if kind in ('a', 'a2') else P[i][1]
            if kind in ('a2', 'b2'): coord = L - coord
            used.append(('wall', kind, i, abs(coord - w) < TOL))
        else:
            aa, bb = (a, b) if kind == 'p' else (a2, b2)
            if abs(c * aa[i] + s * bb[i] - pot[i]) < 1e-11:
                used.append(('bent', kind, i, True)); walk('a' if kind == 'p' else 'a2', i); walk('b' if kind == 'p' else 'b2', i)
            else:
                used.append(('container_u', kind, i, abs(mc.lo(P[i], u) - 0) < TOL if kind == 'p' else abs(L * (c + s) - mc.hi(P[i], u)) < TOL))
    walk('p', i0); walk('p2', i0)
    return all(x[-1] for x in used), len(used), p[i0] + p2[i0]
# tight families by construction: random monotone axis chains snapped tight along both axes, plus random extra squares
ntf = 0; nfail = 0; nnontight_examples = 0
for _ in range(2000):
    psi = rng.uniform(0.05, math.pi / 2 - 0.05); c, s = math.cos(psi), math.sin(psi)
    k = rng.randint(1, 5); L = float(k) + rng.choice([0, 1, 2])
    # a diagonal staircase of k axis squares [i,i+1]^2 is tight for every psi in a container of side k
    P = [SQ(i + 0.5, i + 0.5, 0.0) for i in range(k)]
    if L > k:   # add a corner square at the far corner and fill with a u-ordered random chain? keep simple: add random squares
        for _ in range(rng.randint(0, 6)):
            ph = rng.uniform(-0.3, 0.3); h = om(ph) / 2
            P.append(SQ(rng.uniform(h, L - h), rng.uniform(h, L - h), ph))
    B, m = mc.chain_bound(P, L, c, s, tau=1e-12)
    if abs(B - L * (c + s)) < 1e-9:
        ntf += 1
        ok, nin, val = tree_tight(P, L, c, s)
        if not ok: nfail += 1
    else:
        nnontight_examples += 1
res['thm45_equality'] = dict(tight_families=ntf, argmax_tree_not_tight=nfail, nontight_families=nnontight_examples); print(res['thm45_equality'])

# ---------- forcing_v2 Theorem 3.7 (E1 word) ----------
def e1word_sample(theta, break_h2=False):
    c, s = math.cos(theta), math.sin(theta); u = (c, s); v = (-s, c); rho = (1 + c + s) / 2
    x2 = rng.uniform(0.5, 2.5); y2 = 0.5 + rng.choice([0.0, 0.0, rng.uniform(0, 0.5)])
    A2 = SQ(x2, y2, 0.0)
    x6 = x2 + rng.uniform(-0.999, 0.999); y6 = y2 + 1 + rng.choice([0.0, 0.0, rng.uniform(0, 0.5)])
    if x6 < 0.5: x6 = 0.5 + rng.uniform(0, 0.3)
    A6 = SQ(x6, y6, 0.0)
    def cell_sample(rr, along):
        # Delta with |Dx|<rr, |Dy|<rr, |v.D|<rr and u.D >= along (>= rr for a genuine separation)
        for _ in range(200):
            D = (rng.uniform(-rr, rr), rng.uniform(-rr, rr))
            if abs(v[0] * D[0] + v[1] * D[1]) < rr and u[0] * D[0] + u[1] * D[1] >= along:
                return D
        return None
    D = cell_sample(rho, rho + rng.choice([0.0, 0.0, rng.uniform(0, 0.3)]))
    if D is None: return None
    if break_h2:   # violate H2: put square 3 to the right of 6 (e1-separated), with u.D < rho
        D = (rho + rng.uniform(0, 0.5), rng.uniform(-rho, rho))
        if u[0] * D[0] + u[1] * D[1] >= rho: return None
    T3 = SQ(x6 + D[0], y6 + D[1], theta)
    def blk(z):
        for _ in range(200):
            t = rng.uniform(-0.999, 0.999); a = 1 + rng.choice([0.0, 0.0, rng.uniform(0, 0.3)])
            D = (a * u[0] + t * v[0], a * u[1] + t * v[1])
            return (z[0] + D[0], z[1] + D[1])
    z8 = blk((T3[0], T3[1])); T8 = SQ(z8[0], z8[1], theta)
    z0 = blk(z8); T0 = SQ(z0[0], z0[1], theta)
    D = cell_sample(rho, rho + rng.choice([0.0, 0.0, rng.uniform(0, 0.3)]))
    if D is None: return None
    A14 = SQ(z0[0] + D[0], z0[1] + D[1], 0.0)
    P = [A2, A6, T3, T8, T0, A14]
    for i in range(6):
        for j in range(i + 1, 6):
            if not disjoint(P[i], P[j]): return None
    vs = [vv for sq in P for vv in mc.vertices(sq)]
    if min(min(vx, vy) for (vx, vy) in vs) < -1e-12: return None
    L = max(max(vx, vy) for (vx, vy) in vs)   # smallest container containing all six
    # H1-H4 check (as stated)
    Dd = (x6 - x2, y6 - y2); H1 = abs(Dd[0]) < 1 and Dd[1] > -1
    def cellok(D, rr): return abs(D[0]) < rr and abs(D[1]) < rr and abs(v[0] * D[0] + v[1] * D[1]) < rr and u[0] * D[0] + u[1] * D[1] > -rr
    H2 = cellok((T3[0] - x6, T3[1] - y6), rho)
    H3 = all(abs(v[0] * D[0] + v[1] * D[1]) < 1 and u[0] * D[0] + u[1] * D[1] > -1 for D in ((z8[0] - T3[0], z8[1] - T3[1]), (z0[0] - z8[0], z0[1] - z8[1])))
    H4 = cellok((A14[0] - z0[0], A14[1] - z0[1]), rho)
    return P, L, (H1, H2, H3, H4), c, s
tot = 0; viol = 0; minsl = 1e9; nH = 0; forced_fail = 0
while tot < N // 4:
    theta = rng.uniform(0.02, math.pi / 2 - 0.02)
    out = e1word_sample(theta)
    if out is None: continue
    P, L, H, c, s = out
    if not all(H): nH += 1; continue
    # forcing claim: the five separations hold
    u = (c, s)
    seps = [mc.lo(P[1], (0, 1)) - mc.hi(P[0], (0, 1)), mc.lo(P[2], u) - mc.hi(P[1], u), mc.lo(P[3], u) - mc.hi(P[2], u), mc.lo(P[4], u) - mc.hi(P[3], u), mc.lo(P[5], u) - mc.hi(P[4], u)]
    if min(seps) < -1e-9: forced_fail += 1
    sl = L * (c + s) - (3 + 2 * c + 3 * s); tot += 1; minsl = min(minsl, sl)
    if sl < -1e-9: viol += 1
res['thm37_e1word'] = dict(tests=tot, violations=viol, min_slack=minsl, hypotheses_failed_skipped=nH, forced_separation_failures=forced_fail); print(res['thm37_e1word'])
# negative control: H2 broken (square 3 to the right of 6, not u-above it)
tot = 0; violn = 0
while tot < 2000:
    theta = rng.uniform(0.3, 1.2)
    out = e1word_sample(theta, break_h2=True)
    if out is None: continue
    P, L, H, c, s = out
    tot += 1
    if L * (c + s) - (3 + 2 * c + 3 * s) < -1e-9: violn += 1
res['thm37_negctl_H2_broken'] = dict(tests=tot, violations=violn); print(res['thm37_negctl_H2_broken'])
res['time_s'] = time.time() - t0
json.dump(res, open(os.path.join(OUT, 'test_lemmas.json'), 'w'), indent=1)
ok = (res['lemma27_deviation']['violations'] == 0 and res['lemma33_stack']['violations'] == 0 and res['cor34_vshape']['violations'] == 0
      and res['lemma32_staircase']['violations_first'] == 0 and res['lemma32_staircase']['violations_second'] == 0
      and res['thm45_equality']['argmax_tree_not_tight'] == 0 and res['thm37_e1word']['violations'] == 0
      and res['thm37_e1word']['forced_separation_failures'] == 0 and violn > 0)
print('RESULT', 'OK' if ok else 'FAIL', round(res['time_s'], 1), 's')
sys.exit(0 if ok else 1)
