"""Census part 2 (FLOAT): TILT-DICHOTOMY data-margin grid, BLOCK predicates, central square, contact clusters."""
import numpy as np, math
from collections import Counter
U = 4.675530093604550951634
N = 17
T = np.load('../data/census_table.npz', allow_pickle=False)
L = T['L']; tau = T['tau'].astype(float); sg = T['sg'].astype(float); xy = T['xy'].astype(float)
wg = T['wg'].astype(float); pg = T['pg'].astype(float); src = T['src']; key = T['key']
M = len(L)
iu = np.triu_indices(N, 1)
LEV = (0.01, 0.02, 0.05)


def report(name, ok):
    row = [name]
    for e in LEV:
        sel = L <= U + e
        row.append('%.4f(%d)' % (ok[sel].mean(), sel.sum()))
    viol = ~ok
    if viol.any():
        k = np.argmin(np.where(viol, L, 9)); row.append('minLviol %.6f [%s] (+%.2e)' % (L[k], key[k], L[k] - U))
    else:
        row.append('no violator <= U+0.05')
    print(' | '.join(row), flush=True)


def minviol(ok):
    v = ~ok
    return (np.min(np.where(v, L, 9.0)) - U) if v.any() else np.inf


print('== TD data margin grid (m=1): rows t1, cols t2; entry = minL(violators)-U')
t1s = (3, 5, 6, 7, 8, 10, 12, 15)
t2s = (25, 28, 30, 32, 33, 34, 35, 36)
print('t1\\t2 ' + ' '.join('%8d' % b for b in t2s))
for a in t1s:
    print('%5d ' % a + ' '.join('%8.4f' % minviol((((tau > a) & (tau < b)).sum(1) <= 1)) for b in t2s))
print('== same, m=2')
for a in t1s:
    print('%5d ' % a + ' '.join('%8.4f' % minviol((((tau > a) & (tau < b)).sum(1) <= 2)) for b in t2s))
print('== same, m=0')
for a in t1s:
    print('%5d ' % a + ' '.join('%8.4f' % minviol((((tau > a) & (tau < b)).sum(1) == 0)) for b in t2s))

# ---------------- BLOCK
def gapmat(k):
    G = np.full((N, N), np.inf)
    G[iu] = pg[k]; G[(iu[1], iu[0])] = pg[k]
    return G


def comps(nodes, A):
    nodes = list(nodes); seen = set(); out = []
    for s in nodes:
        if s in seen:
            continue
        st = [s]; seen.add(s); c = []
        while st:
            u = st.pop(); c.append(u)
            for v in nodes:
                if v not in seen and A[u, v]:
                    seen.add(v); st.append(v)
        out.append(c)
    return out


def block_feats(k, w, ctol, steep=20.0):
    """largest set with signed tilts in a circular window of width w (mod 90) among squares with tau>steep;
    size of its largest contact-connected component; diagonal alignment angle of that component."""
    s = sg[k]; t = tau[k]
    idx = np.where(t > steep)[0]
    best = []
    for i in idx:
        d = (s[idx] - s[i]) % 90.0
        S = idx[d <= w]
        if len(S) > len(best):
            best = S
    if len(best) == 0:
        return 0, 0, np.nan, 0
    G = gapmat(k)
    A = G < ctol
    cs = comps(best, A)
    c = max(cs, key=len)
    ang = np.nan
    if len(c) >= 3:
        P = np.stack([xy[k, 0, c], xy[k, 1, c]], 1)
        P = P - P.mean(0)
        ev, evec = np.linalg.eigh(P.T @ P)
        v = evec[:, -1]
        ang = math.degrees(math.atan2(v[1], v[0])) % 180.0
    # steep components overall
    cs_all = comps(idx, A)
    return len(best), len(c), ang, len(cs_all)


sel = np.where(L <= U + 0.05)[0]
res = {}
for w in (3.5, 5.0):
    for ctol in (1e-3, 0.05):
        B = np.array([block_feats(k, w, ctol) for k in sel], float)
        res[(w, ctol)] = B
        for m in (5, 6):
            ok = np.ones(M, bool)
            ok[sel] = B[:, 1] >= m
            report('BLOCK-EXISTS w=%.1f ctol=%g m>=%d (connected)' % (w, ctol, m), ok)
            okd = np.ones(M, bool)
            diag = np.abs(((B[:, 2] - 45.0) % 90.0) - 0.0)
            diag = np.minimum(diag, 90.0 - diag)
            okd[sel] = (B[:, 1] >= m) & (diag <= 20.0)
            report('BLOCK-EXISTS-DIAG w=%.1f ctol=%g m>=%d |axis-45|<=20' % (w, ctol, m), okd)
        okc = np.ones(M, bool)
        okc[sel] = B[:, 3] <= 1
        report('STEEP-CONNECTED (all tau>20 in one contact cluster) ctol=%g' % ctol, okc)
        okc2 = np.ones(M, bool)
        okc2[sel] = B[:, 3] <= 2
        report('STEEP-<=2-CLUSTERS ctol=%g' % ctol, okc2)
    sub = res[(w, 0.05)]
    print('w=%.1f block size distribution (window count, connected count) at L<=U+0.01:' % w,
          Counter([(int(a), int(b)) for a, b in sub[L[sel] <= U + 0.01][:, :2]]).most_common(8))

# ---------------- central square
cx = L / 2
cen_t = np.zeros(M); cen_d = np.zeros(M)
for k in sel:
    d = np.hypot(xy[k, 0] - cx[k], xy[k, 1] - cx[k])
    j = np.argmin(d)
    cen_t[k] = tau[k, j]; cen_d[k] = d[j]
ok = np.ones(M, bool); ok[sel] = cen_t[sel] > 20
report('CENTRAL-TILTED (square with centre nearest to container centre has tau>20)', ok)
ok = np.ones(M, bool); ok[sel] = cen_t[sel] <= 5
report('CENTRAL-AXIS (nearest-centre square has tau<=5)', ok)
