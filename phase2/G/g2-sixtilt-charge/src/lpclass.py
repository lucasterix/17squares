# lpclass.py -- class-conditioned weight LP (FLOAT design tool, not part of any proof)
#   variables: w_o >= 0 (orbit weights), gs, ga (free)
#   max  ns*gs + na*ga   s.t.  F(p) w - gs >= 0 (p small), F(p) w - ga >= 0 (p large),
#                              gs - ga >= 0,  Mo w = 1,  [optional w_o <= cap]
#   => at the optimum gs = Gamma_small, ga = min(Gamma_small, Gamma_large); value = (ns Gs + na Ga)/M.
import numpy as np
import scipy.sparse as sp
import highspy


def solve(Rs, Rl, Mo, ns=12, na=5, wcap=None, fixed_zero=None, time_limit=600.0):
    Rs = sp.csr_matrix(Rs) if Rs is not None and len(Rs) else sp.csr_matrix((0, len(Mo)))
    Rl = sp.csr_matrix(Rl) if Rl is not None and len(Rl) else sp.csr_matrix((0, len(Mo)))
    n = len(Mo)
    ms, ml = Rs.shape[0], Rl.shape[0]
    # columns: w (n), gs, ga
    gs_col = sp.csr_matrix(np.concatenate([-np.ones((ms, 1)), np.zeros((ml, 1))]))
    ga_col = sp.csr_matrix(np.concatenate([np.zeros((ms, 1)), -np.ones((ml, 1))]))
    A1 = sp.hstack([sp.vstack([Rs, Rl]), gs_col, ga_col])
    A2 = sp.csr_matrix(np.concatenate([np.zeros(n), [1.0, -1.0]])[None, :])
    A3 = sp.csr_matrix(np.concatenate([Mo, [0.0, 0.0]])[None, :])
    A = sp.vstack([A1, A2, A3]).tocsc()
    m = A.shape[0]
    rl = np.concatenate([np.zeros(ms + ml), [0.0], [1.0]])
    ru = np.concatenate([np.full(ms + ml, highspy.kHighsInf), [highspy.kHighsInf], [1.0]])
    cl = np.concatenate([np.zeros(n), [-highspy.kHighsInf, -highspy.kHighsInf]])
    cu = np.concatenate([np.full(n, highspy.kHighsInf if wcap is None else wcap), [highspy.kHighsInf] * 2])
    if fixed_zero is not None:
        cu[:n][fixed_zero] = 0.0
    c = np.concatenate([np.zeros(n), [float(ns), float(na)]])
    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('threads', 1)
    h.setOptionValue('time_limit', float(time_limit))
    lp = highspy.HighsLp()
    lp.num_col_ = n + 2
    lp.num_row_ = m
    lp.col_cost_ = c
    lp.col_lower_ = cl
    lp.col_upper_ = cu
    lp.row_lower_ = rl
    lp.row_upper_ = ru
    lp.sense_ = highspy.ObjSense.kMaximize
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_ = A.indptr
    lp.a_matrix_.index_ = A.indices
    lp.a_matrix_.value_ = A.data
    lp.a_matrix_.num_col_ = n + 2
    lp.a_matrix_.num_row_ = m
    h.passModel(lp)
    h.run()
    st = h.getModelStatus()
    sol = h.getSolution()
    x = np.array(sol.col_value)
    rd = np.array(sol.row_dual)
    return dict(status=h.modelStatusToString(st), w=x[:n], gs=x[n], ga=x[n + 1],
                value=ns * x[n] + na * x[n + 1], dual_s=rd[:ms], dual_l=rd[ms:ms + ml], dual_M=rd[-1])
