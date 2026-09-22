"""Target (3)/(4): can ONE constant multiplier vector lambda cover all branch
assignments?  Ceiling experiments at the all-axis-parallel point theta = 0."""
import numpy as np, itertools, time
from core import *
rng = np.random.default_rng(3)
n = 17; P = pairs_of(n); idx = {p:k for k,p in enumerate(P)}

def D_of(lamv, sig, th):
    G = np.zeros((n,2))
    for k,(i,j) in enumerate(P):
        if lamv[k]==0: continue
        d = pair_dirs(th[i],th[j])[sig[k]]
        G[i] -= lamv[k]*d; G[j] += lamv[k]*d
    return G

def Val_of(lamv, sig, th):
    G = D_of(lamv,sig,th); g1 = np.abs(G).sum(axis=1); D = g1.sum()
    if D<=1e-14: return max(w(t) for t in th)
    wv = np.array([w(t) for t in th])
    C = sum(lamv[k]*(1+w(th[i]-th[j])) for k,(i,j) in enumerate(P))
    return (float((wv*g1).sum())+C)/D

# --------- theta = 0 : branch dirs are exactly {+-e1,+-e2}; branch codes 0,1,2,3
th0 = np.zeros(n)
def cut_sigma(xi):
    """Bipartition adversary: cut pairs aligned along e1 so that NO cancellation
    occurs in G_i^x; same-part pairs pushed along e2."""
    sig = []
    for (i,j) in P:
        if xi[i] != xi[j]:
            # want contribution to G_i (= -lam*d) to equal +xi_i*lam*e1 -> d = -xi_i*e1
            sig.append(0 if -xi[i] > 0 else 1)     # branch 0 = +e1, 1 = -e1
        else:
            sig.append(2)                          # +e2
    return sig

def maxcut_weight(lamv):
    """Local-search max cut of the weighted K_17 (lower bound on the true max cut)."""
    best = -1; bestxi = None
    W = np.zeros((n,n))
    for k,(i,j) in enumerate(P): W[i,j]=W[j,i]=lamv[k]
    for _ in range(400):
        xi = rng.choice([-1,1], n)
        improved = True
        while improved:
            improved = False
            for v in range(n):
                g = xi[v]*np.dot(W[v], xi)          # gain from flipping v = 2*g
                if g > 1e-15: xi[v] = -xi[v]; improved = True
        c = sum(lamv[k] for k,(i,j) in enumerate(P) if xi[i]!=xi[j])
        if c > best: best, bestxi = c, xi.copy()
    return best, bestxi

def sigma_local_search(lamv, th, sig, iters=4000):
    """Push D up (i.e. Val down) by coordinate search over branches."""
    sig = list(sig)
    cur = Val_of(lamv, sig, th)
    for _ in range(iters):
        k = int(rng.integers(0,len(P))); old = sig[k]; bestb, bestv = old, cur
        for b in range(8):
            sig[k]=b; v = Val_of(lamv,sig,th)
            if v < bestv - 1e-15: bestb, bestv = b, v
        sig[k]=bestb; cur = bestv
    return cur, sig

print("=== theta = 0 (all axis-parallel).  TRUTH: v_17(0) = 5 exactly. ===")
Lam = 1.0
cands = {}
cands["uniform on K_17"] = np.ones(len(P))
# path 1-2-...-17 (the 'chain' certificate)
pv = np.zeros(len(P))
for i in range(n-1): pv[idx[(i,i+1)]] = 1.0
cands["path 1-2-...-17"] = pv
# 4x4+1 grid-like: pairs inside rows/cols of a 4x4 arrangement
gv = np.zeros(len(P))
for a in range(4):
    for b in range(3):
        i = 4*a+b; j = 4*a+b+1
        if j < n: gv[idx[(min(i,j),max(i,j))]] = 1.0
cands["4 disjoint paths of 4"] = gv
cands["random"] = rng.random(len(P))

for name, lamv in cands.items():
    lamv = lamv/ lamv.sum()
    mc, xi = maxcut_weight(lamv)
    sig = cut_sigma(xi)
    v_cut = Val_of(lamv, sig, th0)
    v_ls, sig_ls = sigma_local_search(lamv, th0, sig, iters=1500)
    print(f"  lambda = {name:22s}  maxcut/Lambda={mc:.4f}  "
          f"theory bound 1+1/maxcut={1+1/mc:.4f}  Val(cut sigma)={v_cut:.4f}  "
          f"Val after local search={v_ls:.4f}")

print()
print("=== optimise lambda to maximise min_sigma Val  (outer loop, heuristic) ===")
# min_sigma Val = 1 + 2*Lambda / max_sigma D  at theta=0; maximise => minimise maxcut ratio
lamv = np.ones(len(P))/len(P)
best = None
for it in range(60):
    mc,xi = maxcut_weight(lamv)
    val = 1 + 1.0/mc              # = 1 + 2*Lambda/(2*maxcut)
    if best is None or val > best[0]: best = (val, lamv.copy(), mc)
    # subgradient: decrease weight on cut edges
    g = np.array([1.0 if xi[i]!=xi[j] else 0.0 for (i,j) in P])
    lamv = np.maximum(lamv - 0.02*g/len(P), 1e-6); lamv /= lamv.sum()
print(f"  best over 60 subgradient steps: 1+1/maxcut = {best[0]:.6f}  (maxcut ratio {best[2]:.6f})")
print(f"  uniform K_17 exact max cut = 72/136 = {72/136:.6f} -> ceiling {1+136/72:.6f}")
print(f"  UNIVERSAL ceiling (maxcut >= Lambda/2):  min_sigma Val <= 3  for EVERY lambda>=0.")
print(f"  TRUTH at theta=0 is 5.  Minimax gap >= 2.")
