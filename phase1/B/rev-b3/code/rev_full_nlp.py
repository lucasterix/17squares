"""rev-b3: full 17-square NLP (own code, SLSQP, separating-line variables per near pair) to test whether a
configuration change suggested by the referee (S5 axis-parallel in the corner above S16) can lower L below U.
min L  s.t.  all vertices in [0,L]^2 ; for each near pair (i,j): exists line n(g).z = d separating them.
Any result with L < U is re-checked by an independent SAT overlap test; if it passes -> ALERT (rule 8)."""
import sys, math, json, time
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1')
import e1
U = float(e1.L)

def verts(X):
    x, y, a = X[:, 0], X[:, 1], X[:, 2]
    ca, sa = np.cos(a), np.sin(a)
    V = []
    for e1_, e2_ in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        V.append(np.stack([x + (e1_*ca - e2_*sa)/2, y + (e1_*sa + e2_*ca)/2], -1))
    return np.stack(V, 1)   # (17,4,2)

def sat_gap(Vi, Vj):
    """max over the 4 edge normals of the separation gap (>0 separated, <0 overlap)."""
    best = -np.inf
    for V in (Vi, Vj):
        for k in range(2):
            e = V[(k + 1) % 4] - V[k]; n = np.array([-e[1], e[0]]); n /= np.linalg.norm(n)
            pi, pj = Vi @ n, Vj @ n
            best = max(best, pj.min() - pi.max(), pi.min() - pj.max())
    return best

def check(X, L):
    V = verts(X)
    cont = min(V[..., 0].min(), V[..., 1].min(), L - V[..., 0].max(), L - V[..., 1].max())
    gmin = np.inf; worst = None
    for i in range(17):
        for j in range(i + 1, 17):
            g = sat_gap(V[i], V[j])
            if g < gmin: gmin, worst = g, (i, j)
    return cont, gmin, worst

def solve(X0, L0, pairs=None, maxiter=400):
    V0 = verts(X0)
    C0 = X0[:, :2]
    if pairs is None:
        pairs = [(i, j) for i in range(17) for j in range(i + 1, 17) if np.linalg.norm(C0[i] - C0[j]) < 2.2]
    # init separating lines: best SAT axis
    lines = []
    for (i, j) in pairs:
        best = (-np.inf, None, None)
        for V in (V0[i], V0[j]):
            for k in range(2):
                e = V[(k + 1) % 4] - V[k]; n = np.array([-e[1], e[0]]); n /= np.linalg.norm(n)
                for sgn in (1, -1):
                    nn = sgn*n; gap = (V0[j] @ nn).min() - (V0[i] @ nn).max()
                    if gap > best[0]: best = (gap, nn, ((V0[j] @ nn).min() + (V0[i] @ nn).max())/2)
        lines.append((math.atan2(best[1][1], best[1][0]), best[2]))
    npair = len(pairs); I = np.array([p[0] for p in pairs]); J = np.array([p[1] for p in pairs])
    def pack(X, L, lines): return np.concatenate([X.ravel(), [L], np.array(lines).ravel()])
    def unpack(z):
        X = z[:51].reshape(17, 3); L = z[51]; ln = z[52:].reshape(npair, 2); return X, L, ln
    def cons(z):
        X, L, ln = unpack(z)
        V = verts(X)
        c1 = np.concatenate([V.ravel(), (L - V).ravel()])
        n = np.stack([np.cos(ln[:, 0]), np.sin(ln[:, 0])], -1)
        pi = np.einsum('pkd,pd->pk', V[I], n); pj = np.einsum('pkd,pd->pk', V[J], n)
        c2 = (ln[:, 1:2] - pi).ravel(); c3 = (pj - ln[:, 1:2]).ravel()
        return np.concatenate([c1, c2, c3])
    z0 = pack(X0, L0, lines)
    obj = lambda z: z[51]
    grad = lambda z: np.eye(len(z))[51]
    r = minimize(obj, z0, jac=grad, constraints=[dict(type='ineq', fun=cons)], method='SLSQP',
                 options=dict(maxiter=maxiter, ftol=1e-13))
    X, L, ln = unpack(r.x)
    return X, L, r

def e1_state():
    X = np.array([[float(x), float(y), float(a)] for (x, y, a) in e1.SQ]); return X

if __name__ == "__main__":
    variant = sys.argv[1] if len(sys.argv) > 1 else 'e1'
    X = e1_state(); L = U + 1e-6
    if variant == 's5axis':
        X[5] = [L - 0.5, 2.5, 0.0]
    elif variant == 's5axis_shift':
        X[5] = [L - 0.5, 2.5, 0.0]; X[0, 0] += 0.02; X[0, 1] -= 0.02
    print("start:", variant, "check", check(X, L), flush=True)
    t0 = time.time()
    for it in range(4):
        X, L, r = solve(X, L)
        cont, gmin, worst = check(X, L)
        print(f"round {it}: L={L:.10f} (U={U:.10f}, L-U={L-U:+.3e}) success={r.success} msg={r.message} cont={cont:+.2e} min SAT gap={gmin:+.2e} worst pair={worst} ({time.time()-t0:.0f}s)", flush=True)
        if gmin < -1e-9 or cont < -1e-9:
            L += 1e-4; continue
    ang = {i: round(math.degrees(X[i, 2]) % 90, 4) for i in range(17)}
    print("angles mod 90:", ang)
    json.dump(dict(variant=variant, L=float(L), X=X.tolist(), cont=float(cont), gmin=float(gmin)), open('../runs/full_nlp_%s.json' % variant, 'w'), indent=1)
    if L < U - 1e-9 and gmin >= -1e-12 and cont >= -1e-12:
        print("!!! CANDIDATE BELOW U — write ALERT and try exact admission")
