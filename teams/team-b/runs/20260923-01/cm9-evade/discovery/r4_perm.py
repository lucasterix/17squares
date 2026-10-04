"""DISCOVERY ONLY: build a y-assignment y_i = x_{pi(i)} with pi preserving tilt
classes and mapping the x-box-conflict graph into its complement, then anneal R4."""
import json, math, random, sys
import r4_anneal as R
src = json.load(open(sys.argv[1])); src = src[-1] if isinstance(src, list) else src
X, T, L, chain, nn = src['P'], src['T'], src['L'], src['chain'], src['nnarrow']
n = len(X)
def wof(t): return math.cos(t)+math.sin(t)
E = set()
for a in range(n):
    for b in range(a):
        if abs(X[a]-X[b]) < (1/wof(T[a])+1/wof(T[b]))/2 + 1e-3:
            E.add((a,b)); E.add((b,a))
cls = {}
for i in range(n):
    k = 'a'
    cls.setdefault(k, []).append(i)
seed = int(sys.argv[2]); rnd = random.Random(seed)
def search():
    order = sorted(range(n), key=lambda i: -sum(1 for j in range(n) if (i,j) in E))
    pi = {}; used = set()
    def bt(k):
        if k == n: return True
        i = order[k]
        k_ = [key for key, v in cls.items() if i in v][0]
        cands = cls[k_][:]; rnd.shuffle(cands)
        for c in cands:
            if c in used: continue
            ok = True
            for j, pj in pi.items():
                if (i, j) in E and (c, pj) in E: ok = False; break
            if ok:
                pi[i] = c; used.add(c)
                if bt(k+1): return True
                del pi[i]; used.discard(c)
        return False
    return pi if bt(0) else None
pi = search()
print('pi', pi)
Y = [X[pi[i]] for i in range(n)]
rnd2 = random.Random(seed)
Xc, Yc, Tc = X[:], Y[:], T[:]
for r in range(int(sys.argv[4]) if len(sys.argv) > 4 else 5):
    _, Xc, Yc, Tc = R.anneal(Xc, Yc, Tc, L, chain, nn, 8000, rnd2, temp0=0.005 if r else 0.01, sig=0.01)
    o, mx, my = R.total(Xc, Yc, Tc, L, chain, L-0.02)
    print('round', r, 'maxFx', round(mx,5), 'maxFy', round(my,5), 'box', round(R.boxpen(Xc,Yc,Tc),6),
          'chain', round(R.chainpen(Xc,Tc,chain),6), 'cont', round(R.contain(Xc,Tc,L)+R.contain(Yc,Tc,L),6), flush=True)
json.dump({'L': L, 'X': Xc, 'Y': Yc, 'T': Tc, 'chain': chain, 'nnarrow': nn}, open(sys.argv[3], 'w'), indent=1)
