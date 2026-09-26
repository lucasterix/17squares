"""a4-lemmas (FLOAT): pocket of rattler 9 in the E1 family. Core + 4 frozen at E1 except:
square 2 at slide s2, square 13 at slide d13 (E1-relative, along t=e_theta). For each rotation w of 9,
maximise the min SAT clearance over the centre (x9,y9) (Nelder-Mead + grid starts). Also max s2."""
import numpy as np
from scipy.optimize import minimize
from geom import Z0, vert, sep_gap, wall_margin, N, IL
th = Z0[3*0+2]; tvec = np.array([np.cos(th), np.sin(th)])
NB9 = [2, 3, 6, 12, 13, 15, 1, 7, 10, 8, 4, 0, 5, 11, 14, 16]
def config(s2=0.0, d13=0.0, d4=0.0, p9=None):
    z = Z0.copy()
    z[3*2] += s2
    z[3*13:3*13+2] += d13*tvec
    z[3*4:3*4+2] += d4*tvec
    if p9 is not None: z[3*9:3*9+3] = p9
    return z
def clear9(z):
    return min([wall_margin(z, 9)] + [sep_gap(z, 9, j) for j in NB9])
def best_clear(w, s2, d13, d4):
    best = (-9, None)
    for dx in np.linspace(0.0, 0.12, 7):
        for dy in np.linspace(0.0, 0.1, 6):
            x0 = np.array([1.5 + s2 + dx, 0.5 + dy])
            f = lambda p: -clear9(config(s2, d13, d4, np.array([p[0], p[1], w])))
            r = minimize(f, x0, method='Nelder-Mead', options=dict(xatol=1e-10, fatol=1e-12, maxiter=4000))
            if -r.fun > best[0]: best = (-r.fun, r.x)
    return best
if __name__ == "__main__":
    import json, sys
    res = {}
    for (lab, s2, d13, d4) in [("E1 (13,4 frozen)", 0.0, 0.0, 0.0), ("coupled d4=+0.023161,d13=+0.047161", 0.0, 0.0471613, 0.0231613)]:
        # check the configuration itself is a packing apart from 9
        z = config(s2, d13, d4)
        worst = min(sep_gap(z, i, j) for i in range(N) for j in range(i+1, N) if 9 not in (i, j))
        print(lab, "min pair gap without 9: %.3e" % worst)
        rows = []
        for wdeg in [-8, -6, -5, -4, -3, -2.5, -2, -1.5, -1, 0, 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8]:
            c, p = best_clear(np.radians(wdeg), s2, d13, d4)
            rows.append((wdeg, c, None if p is None else list(p)))
            print("  w9=%5.1f deg  max clearance %.5f  at (%.4f, %.4f)" % (wdeg, c, p[0], p[1]))
        res[lab] = rows
    # max slide of 2 with 9 axis-parallel on the floor pushed right, coupled 13
    for d13 in [0.0, 0.0471613]:
        lo, hi = 0.0, 0.3
        for _ in range(60):
            m = (lo+hi)/2
            z = config(m, d13, 0.0231613, np.array([1.5+m, 0.5, 0.0]))
            ok = clear9(z) >= 0 and min(sep_gap(z, 2, j) for j in range(N) if j != 2) >= -1e-15
            lo, hi = (m, hi) if ok else (lo, m)
        print("d13=%.6f : max s2 with axis 9 flush = %.6f" % (d13, lo))
    json.dump(res, open("pocket9_result.json", "w"), indent=1)
