"""local_chain_check.py -- FLOAT sanity check of Theorem 6 (local chain lemma at E1):
random perturbations of the six chain squares 2,6,3,8,0,14 of E1 (centres by <= rho, angles by <= a),
kept only if the six squares are pairwise interior-disjoint and lie in the positive quadrant; L' := the
smallest side with all six inside [0,L']^2.  Checks
 (F) forcing: every separating relation that holds for a chain pair is one of the admitted chain versions;
 (C) the local chain inequality  L' om(psi') >= RHS  with psi' = phi_3'.
Also run OUTSIDE the admissible radius to see forcing fail (informative, not a violation)."""
import sys, json, math, random
HERE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma'
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1')
import e1 as E   # SOLUTION-file numbering (block angle +50.195 deg), as in local_forcing.py
E1 = [(float(x), float(y), float(a)) for (x, y, a) in E.SQ]; U = float(E.L)
rng = random.Random(99)
def om(t): return abs(math.cos(t)) + abs(math.sin(t))
def verts(q):
    x, y, ph = q; c, s = math.cos(ph), math.sin(ph)
    return [(x + (e1*c - e2*s)/2, y + (e1*s + e2*c)/2) for e1, e2 in ((1,1),(-1,1),(-1,-1),(1,-1))]
def g(A, B, psi):
    n = (math.cos(psi), math.sin(psi))
    return min(n[0]*v[0] + n[1]*v[1] for v in verts(B)) - max(n[0]*v[0] + n[1]*v[1] for v in verts(A))
def relations(A, B):
    """list of (owner_tag, k, psi, gap) for A <_n B, n = 4 face normals of A and of B"""
    out = []
    for tag, Q in (('A', A), ('B', B)):
        for k in range(4):
            psi = Q[2] + k*math.pi/2
            out.append((tag, k, psi, g(A, B, psi)))
    return out
def T(A, B, n):
    m = (-n[1], n[0])
    return max(abs(m[0]*(b[0]-a[0]) + m[1]*(b[1]-a[1])) for a in verts(A) for b in verts(B))
# E1 reference: which (owner,k) is the chain relation of each pair
PAIRS = [(2, 6), (6, 3), (3, 8), (8, 0), (0, 14)]
ALLOWED = {(2, 6): {('A', 1), ('B', 1)},        # upward normal of 2 or of 6
           (6, 3): {('B', 0)},                  # u-normal of 3
           (3, 8): {('A', 0), ('B', 0)},        # u-normal of 3 or of 8
           (8, 0): {('A', 0), ('B', 0)},
           (0, 14): {('A', 0)}}                 # u-normal of 0
def normalise(ph):
    """reduce an angle to (-pi/4, pi/4] modulo pi/2 -- the SET of the square is unchanged (Convention 1.1);
    used only to express face-normal k-indices consistently with E1's data"""
    return (ph + math.pi/4) % (math.pi/2) - math.pi/4
def chain_rhs(Q):
    psi = Q[3][2] % (math.pi/2)
    c, s = math.cos(psi), math.sin(psi)
    al, be = normalise(Q[2][2]), normalise(Q[6][2]); Dl = Q[2][0] - Q[6][0]
    def S(de):
        return (c*om(be)/2 + s*om(al)/2 + s*(om(al-de) + om(be-de))/(2*math.cos(de)) - s*Dl*math.tan(de) + om(be-psi)/2)
    Sst = min(S(al), S(be))
    e8 = normalise(Q[8][2] - Q[3][2]); e0 = normalise(Q[0][2] - Q[3][2])
    n8 = (math.cos(psi + e8), math.sin(psi + e8)); n0 = (math.cos(psi + e0), math.sin(psi + e0))
    loss38 = abs(math.sin(e8))*T(Q[3], Q[8], n8)
    loss80 = max(abs(math.sin(e8))*T(Q[8], Q[0], n8), abs(math.sin(e0))*T(Q[8], Q[0], n0))
    loss014 = abs(math.sin(e0))*T(Q[0], Q[14], n0)
    rhs = (Sst + 1 + om(Q[8][2] - psi) + om(Q[0][2] - psi) + (c + s)*om(Q[14][2])/2 + om(Q[14][2] - psi)/2
           - loss38 - loss80 - loss014)
    return rhs, c + s

def pair_forcing(rho, a, N):
    """(F) per pair: perturb the two squares of E1 by <= (rho, a); if disjoint, the holding relations must be admitted ones"""
    st = {}
    for (i, j) in PAIRS:
        kept = fail = 0
        for _ in range(N):
            Q = {}
            for k in (i, j):
                x, y, ph = E1[k]; r = rho*math.sqrt(rng.random()); t = rng.uniform(0, 2*math.pi)
                Q[k] = (x + r*math.cos(t), y + r*math.sin(t), ph + rng.uniform(-a, a))
            rel = relations(Q[i], Q[j])
            if max(r[3] for r in rel) < 0: continue           # overlapping -> not a packing, skip
            kept += 1
            hold = {(tag, k) for tag, k, psi, gg in rel if gg >= 0}
            if not hold <= ALLOWED[(i, j)]: fail += 1
        st[f'{i}-{j}'] = dict(kept=kept, fail=fail)
    return st

def chain_ineq(lam, rho, a, N):
    """(C) dilate E1's six chain squares by lam about the origin, perturb by <= (rho, a); keep valid ones"""
    st = dict(lam=lam, rho=rho, a=a, kept=0, relations_ok=0, viol=0, min_slack=1e9, max_disp=0.0, max_rot=0.0)
    for _ in range(N):
        Q = {}; disp = 0.0; rot = 0.0
        for i in (2, 6, 3, 8, 0, 14):
            x, y, ph = E1[i]; r = rho*math.sqrt(rng.random()); t = rng.uniform(0, 2*math.pi); dph = rng.uniform(-a, a)
            Q[i] = (lam*x + r*math.cos(t), lam*y + r*math.sin(t), ph + dph)
            disp = max(disp, math.hypot(Q[i][0] - x, Q[i][1] - y)); rot = max(rot, abs(dph))
        V = {i: verts(q) for i, q in Q.items()}
        if min(v[0] for i in V for v in V[i]) < 0 or min(v[1] for i in V for v in V[i]) < 0: continue
        ids = list(Q)
        if any(max(r[3] for r in relations(Q[ids[p]], Q[ids[q]])) < 0 for p in range(6) for q in range(p+1, 6)): continue
        st['kept'] += 1; st['max_disp'] = max(st['max_disp'], disp); st['max_rot'] = max(st['max_rot'], rot)
        good = all({(tag, k) for tag, k, psi, gg in relations(Q[i], Q[j]) if gg >= 0} <= ALLOWED[(i, j)] for (i, j) in PAIRS)
        if not good: continue
        st['relations_ok'] += 1
        Lp = max(max(v[0], v[1]) for i in V for v in V[i])
        rhs, w = chain_rhs(Q)
        sl = Lp*w - rhs
        st['min_slack'] = min(st['min_slack'], sl)
        if sl < -1e-12: st['viol'] += 1
    return st

res = {}
rhs0, w0 = chain_rhs({i: E1[i] for i in (2, 6, 3, 8, 0, 14)})
res['E1_slack'] = U*w0 - rhs0; print('E1 slack', res['E1_slack'])
for rho, a in ((0.005, 0.0198), (0.01, 0.0154), (0.02, 0.0067)):
    res[f'forcing rho={rho},a={a}'] = pair_forcing(rho, a, 20000); print('F', rho, a, res[f'forcing rho={rho},a={a}'])
res['forcing OUTSIDE rho=0.1,a=0.1'] = pair_forcing(0.1, 0.1, 20000); print('F-outside', res['forcing OUTSIDE rho=0.1,a=0.1'])
for lam, rho, a in ((1.0008, 0.0005, 0.0015), (1.002, 0.001, 0.004), (1.01, 0.004, 0.02), (1.03, 0.02, 0.06)):
    st = chain_ineq(lam, rho, a, 30000); res[f'ineq lam={lam},rho={rho},a={a}'] = st; print('C', st)
json.dump(res, open(HERE + '/results/local_chain_check.json', 'w'), indent=1)
