"""a5 (FLOAT): try to build genuine packings near E1 (core within rho=0.01, L <= U+1e-4) in which one non-core
square is forced into a pose OUTSIDE a4b's certified SLOT bins (fixed angle far from the family angle). A feasible
result would refute SLOT (b)/(c). Expected: infeasible in every scenario."""
import json, numpy as np
from a5_break import solve, objL, gradL, unpack, core_bounds, NV, v_of, select_lines, build
from a5_model import E1, U, CORE, NONCORE, check_packing, chart_z, THB
from scipy.optimize import minimize
rng = np.random.default_rng(91)
rho = 0.01
SCEN = {'13_axis': (13, 0.0), '4_axis': (4, 0.0), '13_+20deg': (13, THB + 0.35), '13_-20deg': (13, THB - 0.35),
        '4_+15deg': (4, THB + 0.26), '4_-15deg': (4, THB - 0.26), '2_+12deg': (2, 0.21), '2_-12deg': (2, -0.21),
        '9_45deg': (9, np.pi / 4)}
res = {}
for name, (sq, th) in SCEN.items():
    best = None
    for s in range(25):
        X = E1.copy()
        for i in CORE:
            X[i] += rng.uniform(-rho, rho, 3)
        for i in NONCORE:
            X[i, :2] += rng.uniform(-0.05, 0.05, 2)
        X[sq, 2] = th
        v = v_of(X, U + 1e-4)
        bnds = core_bounds(rho, L_hi=U + 1e-4)
        bnds[3 * sq + 2] = (th, th)
        lo = np.array([b[0] for b in bnds]); hi = np.array([b[1] for b in bnds]); v = np.clip(v, lo, hi)
        # phase 1: minimise total violation via slack t (maximise t s.t. constraints >= t)
        for rd in range(3):
            Xc, L = unpack(v)
            rows = select_lines(Xc, list(range(17)))
            cons, jac = build(rows, list(range(17)))
            w = np.concatenate([v, [-1.0]])
            r1 = minimize(lambda w: -w[-1], w, jac=lambda w: -np.eye(NV + 1)[-1],
                          bounds=bnds + [(-2, 0.0)],
                          constraints=[{'type': 'ineq', 'fun': lambda w: cons(w[:-1]) - w[-1],
                                        'jac': lambda w: np.hstack([jac(w[:-1]), -np.ones((len(cons(w[:-1])), 1))])}],
                          method='SLSQP', options={'maxiter': 400, 'ftol': 1e-14})
            v = r1.x[:-1]
        Xs, L = unpack(v)
        ok, wp, ww = check_packing(Xs, L, tol=1e-9)
        viol = min(wp, ww)
        if best is None or viol > best['min_violation']:
            best = dict(scenario=name, min_violation=float(viol), genuine=bool(ok), L_minus_U=float(L - U),
                        dz=float(np.abs(chart_z(Xs)).max()))
    res[name] = best
    print(name, best, flush=True)
json.dump(res, open('swap_scenarios.json', 'w'), indent=1)
print('any genuine:', any(b['genuine'] for b in res.values()))
