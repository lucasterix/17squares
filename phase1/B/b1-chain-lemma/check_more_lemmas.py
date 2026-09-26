"""check_more_lemmas.py -- FLOAT checks of Corollary 2.4 (same-angle dichotomy), Lemma 2.5 (vertex-on-face) and
the staircase lemma (general m,l with tilts, both inequalities) on random configurations
-> results/check_more_lemmas.json.  Helpers copied from check_random.py (independent clipping overlap test)."""
import math, random, json
rng = random.Random(31337)
def om(a): return abs(math.cos(a)) + abs(math.sin(a))
def verts(x, y, ph):
    c, s = math.cos(ph), math.sin(ph)
    return [(x + (e1*c - e2*s)/2, y + (e1*s + e2*c)/2) for e1, e2 in ((1,1),(-1,1),(-1,-1),(1,-1))]
def clip_area(A, B):
    P = verts(*A); Q = verts(*B)
    def inside(p, a, b): return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0]) >= 0
    def inter(p, q, a, b):
        x1, y1 = p; x2, y2 = q; x3, y3 = a; x4, y4 = b
        den = (x1-x2)*(y3-y4) - (y1-y2)*(x3-x4)
        if abs(den) < 1e-300: return q
        t = ((x1-x3)*(y3-y4) - (y1-y3)*(x3-x4))/den
        return (x1 + t*(x2-x1), y1 + t*(y2-y1))
    out = P
    for i in range(4):
        a, b = Q[i], Q[(i+1) % 4]; inp = out; out = []
        if not inp: break
        for j in range(len(inp)):
            p, q = inp[j-1], inp[j]
            if inside(q, a, b):
                if not inside(p, a, b): out.append(inter(p, q, a, b))
                out.append(q)
            elif inside(p, a, b): out.append(inter(p, q, a, b))
    if len(out) < 3: return 0.0
    return abs(sum(out[i][0]*out[(i+1) % len(out)][1] - out[(i+1) % len(out)][0]*out[i][1] for i in range(len(out))))/2
def proj(Q, psi):
    u = (math.cos(psi), math.sin(psi)); V = verts(*Q)
    return min(u[0]*v[0] + u[1]*v[1] for v in V), max(u[0]*v[0] + u[1]*v[1] for v in V)
res = {}
# Cor 2.4 same-angle dichotomy vs clipping
agree = dis = skip = 0
for _ in range(50000):
    ph = rng.uniform(-math.pi/4, math.pi/4)
    A = (0.0, 0.0, ph); B = (rng.uniform(-1.6, 1.6), rng.uniform(-1.6, 1.6), ph + rng.choice([0, math.pi/2, -math.pi/2]))
    u = (math.cos(ph), math.sin(ph)); v = (-u[1], u[0])
    du = u[0]*B[0] + u[1]*B[1]; dv = v[0]*B[0] + v[1]*B[1]
    crit = max(abs(du), abs(dv)) >= 1
    ar = clip_area(A, B)
    if abs(max(abs(du), abs(dv)) - 1) < 1e-9 or 1e-12 < ar < 1e-8: skip += 1; continue
    if crit == (ar <= 1e-12): agree += 1
    else: dis += 1
    # ordering criterion A <_u B iff du >= 1
    ordered = proj(B, ph)[0] - proj(A, ph)[1] >= -1e-12
    if ordered != (du >= 1 - 1e-12): dis += 1
res['cor2.4_same_angle'] = dict(agree=agree, disagree=dis, skipped=skip)
print(res['cor2.4_same_angle'])
# Lemma 2.5 vertex-on-face: place a vertex v of A on the -u face line of B; A <_u B iff v is u-maximal in A
ok = bad = 0
for _ in range(50000):
    phB = rng.uniform(-math.pi/4, math.pi/4); psi = phB  # u = face normal of B
    u = (math.cos(psi), math.sin(psi))
    B = (rng.uniform(-1, 1), rng.uniform(-1, 1), phB)
    lo = proj(B, psi)[0]
    phA = rng.uniform(-math.pi/4, math.pi/4); k = rng.randrange(4)
    # choose A's centre so that its k-th vertex lies on the line u.x = lo
    VA0 = verts(0.0, 0.0, phA)
    t = rng.uniform(-2, 2); w = (-u[1], u[0])
    target = (lo*u[0] + t*w[0], lo*u[1] + t*w[1])
    A = (target[0] - VA0[k][0], target[1] - VA0[k][1], phA)
    VA = verts(*A)
    vmax = max(u[0]*p[0] + u[1]*p[1] for p in VA)
    is_max = abs((u[0]*VA[k][0] + u[1]*VA[k][1]) - vmax) < 1e-12
    ordered = vmax <= lo + 1e-12
    if is_max == ordered: ok += 1
    else: bad += 1
res['lemma2.5_vertex_on_face'] = dict(ok=ok, bad=bad)
print(res['lemma2.5_vertex_on_face'])
# staircase lemma: random x-chain (m squares) and y-chain (l squares) ending at Q_b, with tilts; check both inequalities
viol1 = viol2 = n = 0; minsl1 = minsl2 = 1e9
for _ in range(40000):
    psi = rng.uniform(0, math.pi/2); c, s = math.cos(psi), math.sin(psi)
    m = rng.randint(1, 4); l = rng.randint(1, 4)
    tau = rng.choice([0.0, 0.05, 0.3, math.pi/4])
    beta = rng.uniform(-tau, tau)
    xi = [rng.uniform(-tau, tau) for _ in range(m - 1)] + [beta]
    eta = [rng.uniform(-tau, tau) for _ in range(l - 1)] + [beta]
    # x-chain: centres' x-coordinates with random nonnegative gaps; the last one is Q_b
    x = om(xi[0])/2 + rng.choice([0, rng.uniform(0, 0.5)])
    for k in range(1, m): x += (om(xi[k-1]) + om(xi[k]))/2 + rng.choice([0, rng.uniform(0, 0.5)])
    y = om(eta[0])/2 + rng.choice([0, rng.uniform(0, 0.5)])
    for k in range(1, l): y += (om(eta[k-1]) + om(eta[k]))/2 + rng.choice([0, rng.uniform(0, 0.5)])
    top = max(c*p[0] + s*p[1] for p in verts(x, y, beta))
    b1 = c*(sum(om(t) for t in xi) - om(beta)/2) + s*(sum(om(t) for t in eta) - om(beta)/2) + om(beta - psi)/2
    kap = s if math.sin(beta) >= 0 else c
    b2 = c*m + s*l + kap*abs(math.sin(beta)) - (c + s)*(1 - math.cos(beta))
    n += 1; minsl1 = min(minsl1, top - b1); minsl2 = min(minsl2, b1 - b2)
    if top - b1 < -1e-12: viol1 += 1
    if b1 - b2 < -1e-12: viol2 += 1
res['staircase_lemma'] = dict(samples=n, viol_first=viol1, viol_second=viol2, min_slack_first=minsl1, min_slack_second=minsl2)
print(res['staircase_lemma'])
json.dump(res, open('results/check_more_lemmas.json', 'w'), indent=1)
