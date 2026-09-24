"""HEURISTIC (float discovery only; never evidence).  Unit-type period s' (d' = V - 4s' < 1/sqrt2).
Phase window Pi' = [d', s']^2 split into n x n cells; nu = weights on cells (evaluated at cell centres).
For a unit square Q (tilt t, centre c): F_Q(p) = #((p + s'Z^2) cap int Q).
Value of the best separable count for the orthant (45 ; t^16):
   plain: max_nu 16 min_{Q tilt t} <F_Q,nu> + min_{Q any tilt} <F_Q,nu>  - 16    (> 0 would exclude)
   zone : max_nu  9 min_{Q tilt t} <F_Q,nu> + min_{Q any tilt} <F_Q,nu>  -  9    (zone refinement, needs t <= t*(s'))
Solved approximately by projected subgradient ascent (exponentiated), best iterate reported."""
import math, sys
V = 11689 / 2500
def rows_for(sp, tilts, npos, n):
    dp = V - 4 * sp; hp = sp - dp
    cells = [(dp + hp * (i + 0.5) / n, dp + hp * (j + 0.5) / n) for i in range(n) for j in range(n)]
    rows = []
    for td in tilts:
        for sgn in ((1, -1) if 0 < td < 45 else (1,)):
            t = math.radians(td) * sgn; c, s = math.cos(t), math.sin(t)
            for a in range(npos):
                for b in range(npos):
                    cx = 2.0 + sp * a / npos; cy = 2.0 + sp * b / npos
                    row = []
                    for (px, py) in cells:
                        k = 0
                        for i in range(-3, 4):
                            for j in range(-3, 4):
                                dx = px + i * sp - cx; dy = py + j * sp - cy
                                if abs(dx * c + dy * s) < 0.5 and abs(-dx * s + dy * c) < 0.5: k += 1
                        row.append(k)
                    rows.append(row)
    return rows
def game(Rt, RE, coef, n2, iters=400):
    nu = [1.0 / n2] * n2; best = (-1e9, None)
    for it in range(iters):
        vt = [sum(r[k] * nu[k] for k in range(n2)) for r in Rt]; ve = [sum(r[k] * nu[k] for k in range(n2)) for r in RE]
        it_ = min(range(len(vt)), key=vt.__getitem__); ie = min(range(len(ve)), key=ve.__getitem__)
        val = coef * vt[it_] + ve[ie] - coef
        if val > best[0]: best = (val, (vt[it_], ve[ie]))
        g = [coef * Rt[it_][k] + RE[ie][k] for k in range(n2)]
        eta = 0.5 / math.sqrt(it + 1)
        m = max(g); nu = [nu[k] * math.exp(eta * (g[k] - m) / (coef + 4)) for k in range(n2)]
        z = sum(nu); nu = [x / z for x in nu]
    return best
if __name__ == '__main__':
    sp = float(sys.argv[1]); td = float(sys.argv[2]); n = int(sys.argv[3]); npos = int(sys.argv[4])
    Rt = rows_for(sp, [td], npos, n)
    RE = rows_for(sp, [0, 5, 10, 15, 20, 25, 30, 35, 40, 42.5, 45], max(8, npos // 2), n) + Rt
    for coef, name in ((16, 'plain'), (9, 'zone')):
        b = game(Rt, RE, coef, n * n)
        print(f"s'={sp} t={td} n={n} npos={npos} {name}: best value {b[0]:+.4f} (m_t={b[1][0]:.4f}, m_any={b[1][1]:.4f})", flush=True)
