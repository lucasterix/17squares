"""FLOAT joint NLP over (positions, L, 16 absolute angle deviations) for E1's word (S1.6 rows, merged pairs, branch of
b313/b48).  V parts on lower-bound rows are split into two smooth rows (exact); cell rows keep |sin| (inactive near E1).
Used only to map the feasible set F_m = {L <= U + m} and position extremes.  Never a bound."""
import math, sys
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/experiments/e1-pocket-pilot/code')
import word, e1data
from fscan import params_from_abs, ABS0, M_MERGE, CORE
U = e1data.U
SQ = word.SQUARES
NP = word.NVARS          # 33 position vars incl. L (last)
NA = len(SQ)             # 16 angle deviations
def rows_num(dev, br, merge=M_MERGE):
    p = params_from_abs({q: dev[k] for k, q in enumerate(SQ)})
    ang = word.angles_from_params(p)
    rows = word.build_rows(br, ang, math.cos, math.sin, 0.5, 1.0, None, merge=merge)
    A = []; r = []
    for (nm, co, rs, vc, va) in rows:
        a = np.zeros(NP)
        for j, v in co.items(): a[j] = v
        if vc < 0:
            s = math.sin(va)
            A.append(a); r.append(rs + vc*s)
            A.append(a); r.append(rs - vc*s)
        elif vc > 0:
            A.append(a); r.append(rs + vc*abs(math.sin(va)))
        else:
            A.append(a); r.append(rs)
    return np.array(A), np.array(r)
class Prob:
    def __init__(self, br, eps, fix=None, merge=M_MERGE):
        self.br = br; self.eps = eps; self.fix = fix or {}; self.merge = merge
        self._cache = {}
    def Ar(self, dev):
        key = tuple(np.round(dev, 15))
        if key not in self._cache:
            if len(self._cache) > 200: self._cache.clear()
            self._cache[key] = rows_num(dev, self.br, self.merge)
        return self._cache[key]
    def cons(self, v):
        zeta, dev = v[:NP], v[NP:]
        A, r = self.Ar(dev)
        return r - A @ zeta
    def jac(self, v):
        zeta, dev = v[:NP], v[NP:]
        A, r = self.Ar(dev)
        J = np.zeros((len(r), NP + NA))
        J[:, :NP] = -A
        h = 1e-7
        for k in range(NA):
            d2 = dev.copy(); d2[k] += h
            A2, r2 = rows_num(d2, self.br, self.merge)
            J[:, NP + k] = ((r2 - A2 @ zeta) - (r - A @ zeta))/h
        return J
def e1_start():
    v = np.zeros(NP + NA)
    vi = word.var_index()
    for q in SQ:
        v[vi[(q, 'x')]] = e1data.SQ[q][0]; v[vi[(q, 'y')]] = e1data.SQ[q][1]
    v[NP - 1] = U
    return v
def solve(obj_vec, br, eps, x0, Lmax=None, fix=None, maxiter=300, merge=M_MERGE):
    """minimise obj_vec . v  s.t. word rows, |dev| <= eps (dev fixed where fix given), L <= Lmax."""
    pr = Prob(br, eps, merge=merge)
    bounds = [(None, None)]*NP + [(-eps, eps)]*NA
    if fix:
        for k, val in fix.items(): bounds[NP + k] = (val, val)
    cons = [{'type': 'ineq', 'fun': pr.cons, 'jac': pr.jac}]
    if Lmax is not None:
        g = np.zeros(NP + NA); g[NP - 1] = -1
        cons.append({'type': 'ineq', 'fun': lambda v: Lmax - v[NP - 1], 'jac': lambda v: g})
    res = minimize(lambda v: obj_vec @ v, x0, jac=lambda v: obj_vec, bounds=bounds, constraints=cons,
                   method='SLSQP', options={'maxiter': maxiter, 'ftol': 1e-12})
    viol = -min(0.0, pr.cons(res.x).min())
    return res, viol
