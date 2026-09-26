"""Relaxation tests (FLOAT): which hypotheses of the words are load-bearing.
(a) drop one link: M = min over the common angles of G (exact pattern otherwise);
(b) free one square's angle (deviation d in [-45,45] deg, jointly minimised with the common angles);
(c) cells off (whole word)."""
import sys, math, json, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from windows import *
from scipy.optimize import minimize

out = {}
which = sys.argv[1:] or list(CASES)
for nm in which:
    t0 = time.time()
    case = CASES[nm]()
    M0, p0 = case.Gmin({})
    case.best_p = p0
    keep_links = [l[0] for l in case.W.LINKS if l[0] not in case.drop]
    print('== %s: M0 = %.9f at (%.3f, %.3f)' % (nm, M0, p0[0], p0[1]), flush=True)
    rows = {'drop': {}, 'free': {}}
    for ln in keep_links:
        c2 = Case(nm, case.W, [k for k in keep_links if k != ln], case.angfun, case.p0, case.squares, case.lo, case.hi)
        starts = [p0] + [[a, b] for a in (20, 35, 50, 65) for b in (15, 30, 45, 60)]
        best = (math.inf, None)
        for s in starts:
            r = minimize(lambda p: c2.G(p, {}), s, method='Nelder-Mead', options=dict(xatol=1e-6, fatol=1e-11, maxiter=600))
            if r.fun < best[0]:
                best = (r.fun, list(r.x))
        rows['drop'][ln] = best
        print('  drop %-6s -> M = %.7f at (%.2f, %.2f)  %s' % (ln, best[0], best[1][0], best[1][1], 'BELOW U' if best[0] < U else 'still > U'), flush=True)
    for q in ([] if nm.endswith('full') else case.squares):
        best = (math.inf, None)
        for d0 in (-30, -8, 8, 30):
            f = lambda z: case.G([z[0], z[1]], {q: z[2]}) if -40 <= z[2] <= 40 else 1e3
            r = minimize(f, [p0[0], p0[1], d0], method='Nelder-Mead', options=dict(xatol=1e-6, fatol=1e-11, maxiter=1500))
            if r.fun < best[0]:
                best = (r.fun, list(r.x))
        rows['free'][q] = best
        print('  free sq%-2d -> M = %.7f at (%.2f, %.2f, d=%.2f)  %s' % (q, best[0], best[1][0], best[1][1], best[1][2], 'BELOW U' if best[0] < U else 'still > U'), flush=True)
    # cells off
    c3 = Case(nm, case.W, keep_links, case.angfun, case.p0, case.squares)
    c3.W = case.W
    Mnc = minimize(lambda p: case.W.G(case.angfun(p, {}), drop=case.drop, cells=False), p0, method='Nelder-Mead').fun
    rows['cells_off'] = Mnc
    print('  cells off -> M = %.9f' % Mnc)
    out[nm] = dict(M0=M0, p0=p0, rows=rows, secs=time.time() - t0)
    print('   (%.0fs)' % (time.time() - t0), flush=True)
    json.dump(out, open(DIR + '/runs/relax2_%s.json' % '_'.join(which), 'w'), indent=1)
