"""Lower bound on the CONTINUUM clique relaxation at U: primal LP over a fixed placement
set (critical placements from the dual optimizer, D4-completed), with point cliques on a
fine grid and triangle cliques separated exactly."""
import pickle, sys, numpy as np, highspy, time
from clique_lp3 import LP3, iterate
L = 4.675530093604551
d = pickle.load(open(sys.argv[1], 'rb'))
P = np.array(d['P'])
# D4-complete the placements
c = L / 2
def d4(p):
    x, y, th = p
    X, Y = x - c, y - c
    out = []
    for (a, b, flip) in [(X, Y, 0), (-X, Y, 1), (X, -Y, 1), (-X, -Y, 0), (Y, X, 1), (-Y, X, 0), (Y, -X, 0), (-Y, -X, 1)]:
        t = (-th if flip else th) % (np.pi / 2)
        out.append((a + c, b + c, t))
    return out
allp = []
for p in P:
    allp.extend(d4(p))
allp = np.unique(np.round(np.array(allp), 9), axis=0)
print('placements', len(allp), flush=True)
lp = LP3(allp)
g = np.arange(0.025, L, 0.05)
for x in g:
    for y in g:
        lp.add_row(lp.point_clique(x, y), -highspy.kHighsInf, 1.0)
val = iterate(lp, L, h=0.01)
print('RESULT primal continuum-clique lower bound on these placements:', val, flush=True)
pickle.dump({'mu': lp.mu, 'P': allp}, open('primal_check_out.pkl', 'wb'))
