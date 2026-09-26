"""FLOAT: word LP at E1's angles (all 256 branches), E1 feasibility and cell margins."""
import math, time, numpy as np
import word, flp, e1data
p = e1data.base_params()
t0 = time.process_time()
(best, allv) = flp.G(p, return_all=True)
print('G(E1 angles) = %.15f  U = %.15f  diff %.3e  (branches %d, min %.12f max %.12f)  cpu %.2fs' % (
    best[0], e1data.U, best[0]-e1data.U, len(allv), min(allv), max(allv), time.process_time()-t0))
# E1 configuration: check every row of branch 0 (slack), and cell margins
ang = word.angles_from_params(p)
rows = flp.float_rows(word.branches()[0], ang)
vi = word.var_index()
z = np.zeros(word.NVARS)
for q in word.SQUARES:
    z[vi[(q,'x')]] = e1data.SQ[q][0]; z[vi[(q,'y')]] = e1data.SQ[q][1]
z[vi['L']] = e1data.U
A, r, names = flp.to_matrix(rows, word.NVARS)
sl = r - A @ z
print('min slack over rows: %.3e at %s' % (sl.min(), names[int(np.argmin(sl))]))
# cell margins per link: min slack over T and N rows (cell openness margin), and S row slack (contact)
for j in word.LINKS:
    idx = [i for i,n in enumerate(names) if n.startswith('T%s_'%j) or n.startswith('N%s_'%j)]
    sidx = [i for i,n in enumerate(names) if n.startswith('S%s'%j)]
    k = idx[int(np.argmin(sl[idx]))]
    print('%-6s cell margin %.4f (%s)   sep slack %.2e' % (j, sl[k], names[k], min(sl[sidx])))
res = flp.lp_at(word.branches()[0], p)
x = res['x']
print('LP solution vs E1 (max |dz| over squares):')
for q in word.SQUARES:
    dx = x[vi[(q,'x')]]-e1data.SQ[q][0]; dy = x[vi[(q,'y')]]-e1data.SQ[q][1]
    if abs(dx)>1e-7 or abs(dy)>1e-7: print('  sq %d  dx %.4f dy %.4f' % (q, dx, dy))
lam = res['lam']; nz = [(names[i], lam[i]) for i in range(len(lam)) if abs(lam[i])>1e-9]
print('nonzero duals (%d):' % len(nz)); print('  ' + '  '.join('%s:%.4f'%t for t in sorted(nz, key=lambda t:-t[1])))
