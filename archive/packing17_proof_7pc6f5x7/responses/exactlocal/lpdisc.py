"""Floating-point LP DISCOVERY of supports (not a proof: only a proposal)."""
import numpy as np, sys
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactlocal')
from scipy.optimize import linprog
from setup import A, NV, IL, N

def solve_I1(rowset):
    """min sum lam  s.t.  A_S lam = e_L, lam >= 0.  Returns (ok, lam, support)."""
    S = list(rowset); M = A[:, S]; b = np.zeros(NV); b[IL] = 1.0
    r = linprog(np.ones(len(S)), A_eq=M, b_eq=b, bounds=[(0, None)]*len(S), method='highs-ds')
    if not r.success: return False, None, None, r
    lam = r.x
    sup = [S[i] for i in range(len(S)) if lam[i] > 1e-9]
    return True, lam, sup, r

def solve_I2(rowset, j, s):
    """min sum mu + rho s.t. A_S mu - rho e_L = -s e_tj, mu>=0, rho>=0."""
    S = list(rowset); M = A[:, S]; b = np.zeros(NV); b[3*j+2] = -s
    Mt = np.hstack([M, -np.eye(NV)[:, [IL]]])
    r = linprog(np.ones(len(S)+1), A_eq=Mt, b_eq=b, bounds=[(0, None)]*(len(S)+1), method='highs-ds')
    if not r.success: return False, None, None, None, r
    x = r.x; mu = x[:len(S)]; rho = x[-1]
    sup = [S[i] for i in range(len(S)) if mu[i] > 1e-9]
    return True, mu, rho, sup, r
