"""a4-lemmas (FLOAT): capacity of the pocket component Omega_P of the free pose set of one square against the
E1 core (tolerance tau).  Centre set on a grid; search for 4 centres pairwise >= 1 - 2*h*sqrt2 (conservative:
any genuine 4-set of centres pairwise >= 1 would be found up to grid rounding). Exhaustive clique search."""
import numpy as np, sys, json
import slot_joint as S
tau = float(sys.argv[1]) if len(sys.argv) > 1 else 0.01
h = 0.02
xs, ys, ths, lab = S.free_map([S.pose(i) for i in S.CORE], tau, h, 1.0)
lp = S.comp_of(xs, ys, ths, lab, S.pose(9))
cen = np.array([(xs[i], ys[j]) for i, j in set(zip(*np.nonzero((lab == lp).any(-1))))])
# also include the degenerate slots of 2 and 13 explicitly (grid may miss them)
cen = np.vstack([cen, [S.pose(2)[:2], S.pose(13)[:2]]])
dmin = 1 - 2*h*np.sqrt(2)
D = np.linalg.norm(cen[:, None] - cen[None], axis=-1); A = D >= dmin
n = len(cen); best = 0; found = None
order = np.argsort(cen[:, 0])
for a in range(n):
    Na = np.nonzero(A[a])[0]; Na = Na[Na > a]
    for b in Na:
        Nab = Na[A[b, Na]]; Nab = Nab[Nab > b]
        best = max(best, 2 + (len(Nab) > 0))
        for c in Nab:
            Nabc = Nab[A[c, Nab]]; Nabc = Nabc[Nabc > c]
            if len(Nabc): best = 4; found = (cen[a], cen[b], cen[c], cen[Nabc[0]]); break
        if found is not None: break
    if found is not None: break
print("tau=%g grid h=%g: pocket centres %d, dmin=%.4f, max clique size found %d%s" % (tau, h, n, dmin, best,
      "" if found is None else " EXAMPLE " + str([list(map(float, p)) for p in found])))
json.dump(dict(tau=tau, h=h, ncentres=int(n), dmin=float(dmin), max_clique=int(best)), open("cap4_tau%g.json" % tau, "w"))
