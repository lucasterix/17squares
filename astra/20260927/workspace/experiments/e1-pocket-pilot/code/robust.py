"""FLOAT design tool: robust fixed-dual localisation certificates over an angle box (absolute deviations, 16 word
squares).  For objective sigma*xi, minimise over lambda >= 0 with sum lambda_i a_i(phi_c) = sigma e_xi the box bound
   sum lam_i s_i(phi_c) + sum_k h_k |sum_i lam_i G_ik| + sum_i lam_i (V_i + K_i + C_i)
(s = slack of the reference configuration zeta^ref (E1), G = angle gradient of s, V = V-part losses, K = 2nd order,
C = cross term with position bounds W).  Produces lambda; the rigorous bound is computed elsewhere."""
import math, sys
import numpy as np
import highspy
import word, e1data
from fscan import ABS0, params_from_abs, M_MERGE, CORE
SQ = list(word.SQUARES)
NV = word.NVARS
VI = word.var_index()
U = e1data.U
def zeta_e1():
    z = np.zeros(NV)
    for q in SQ:
        z[VI[(q, 'x')]] = e1data.SQ[q][0]; z[VI[(q, 'y')]] = e1data.SQ[q][1]
    z[NV - 1] = U
    return z
ZE1 = zeta_e1()
def rows_at(dev, br, merge):
    p = params_from_abs({q: dev[k] for k, q in enumerate(SQ)})
    ang = word.angles_from_params(p)
    return word.build_rows(br, ang, math.cos, math.sin, 0.5, 1.0, None, merge=merge, params=None)
def row_arrays(dev, br, merge):
    rows = rows_at(dev, br, merge)
    m = len(rows)
    A = np.zeros((m, NV)); rs = np.zeros(m); vc = np.zeros(m); va = np.zeros(m); names = []
    for i, (nm, co, r_s, v_c, v_a) in enumerate(rows):
        for j, v in co.items(): A[i, j] = v
        rs[i] = r_s; vc[i] = v_c; va[i] = (v_a if v_c else 0.0); names.append(nm)
    return A, rs, vc, va, names
def row_squares(names):
    """squares whose angle enters row i (for 2nd-order / cross terms): from the coefficient pattern + link table."""
    out = []
    for nm in names:
        if nm[0] == 'W':
            q = int(''.join(ch for ch in nm[1:-3] if ch.isdigit()))
            out.append((q,))
        else:
            key = nm[1:].split('_')[0]
            A, B = word.LINKS[key][0], word.LINKS[key][1]
            out.append((A, B))
    return out
def design(xi, sgn, br, merge, h, W, m=1/1600, Kfac=1.0, verbose=False):
    """h: array(16) half-widths (rad, absolute deviations) around E1; W: array(NV) position deviation bounds."""
    dev0 = np.zeros(len(SQ))
    A, rs, vc, va, names = row_arrays(dev0, br, merge)
    nr = len(names)
    # add LU row: L <= U + m
    A = np.vstack([A, np.eye(NV)[-1]]); rs = np.append(rs, U + m); vc = np.append(vc, 0); va = np.append(va, 0)
    names = names + ['LU']
    sq = row_squares(names[:-1]) + [()]
    # slack of E1 at centre (V parts at centre: |sin 0| = 0 for kinks)
    r_c = rs + vc*np.abs(np.sin(va))
    s_c = r_c - A @ ZE1
    # gradient of smooth slack wrt the 16 absolute angles
    G = np.zeros((len(names), len(SQ)))
    dA = np.zeros((len(names), len(SQ)))    # max |d a_i / d phi_k| row-norm (for cross term)
    eps = 1e-7
    for k in range(len(SQ)):
        d = dev0.copy(); d[k] = eps
        A2, rs2, vc2, va2, _ = row_arrays(d, br, merge)
        A2 = np.vstack([A2, np.eye(NV)[-1]]); rs2 = np.append(rs2, U + m)
        G[:, k] = ((rs2 - A2 @ ZE1) - (rs - A @ ZE1))/eps
        dA[:, k] = np.abs((A2 - A)/eps) @ W
    # V losses (vc > 0 rows only): vc * max|sin alpha| <= vc * (|alpha_c| + sum_k |d alpha/d phi_k| h_k)
    Vl = np.zeros(len(names))
    for i in range(len(names)):
        if vc[i] > 0:
            # alpha is linear in the angles; estimate its gradient numerically
            ga = 0.0
            for k in range(len(SQ)):
                d = dev0.copy(); d[k] = eps
                _, _, _, va2, _ = row_arrays(d, br, merge)
                ga += abs((va2[i] - va[i])/eps)*h[k]
            Vl[i] = vc[i]*min(1.0, abs(va[i]) + ga)
    # second-order (crude): 0.5 * H * (sum h over the row's squares)^2, H ~ 1 + |Delta zeta| (~2)
    K = np.zeros(len(names))
    for i, qs in enumerate(sq):
        if not qs: continue
        hh = sum(h[SQ.index(q)] for q in set(qs))*(2 if len(qs) == 2 else 1)
        K[i] = Kfac*0.5*2.5*hh*hh
    # cross term: sum_j W_j * sum_k h_k |sum_i lam_i dA_ijk|  (first order; per (j,k) auxiliaries)
    dAk = []
    for k in range(len(SQ)):
        d = dev0.copy(); d[k] = eps
        A2, _, _, _, _ = row_arrays(d, br, merge)
        A2 = np.vstack([A2, np.eye(NV)[-1]])
        dAk.append((A2 - A)/eps)
    pairs = []
    for j in range(NV):
        if W[j] == 0: continue
        for k in range(len(SQ)):
            col = dAk[k][:, j]
            if np.abs(col).max() > 1e-9 and h[k] > 0:
                pairs.append((j, k, col))
    cost_lam = s_c + Vl + K
    nr = len(names); nk = len(SQ); npr = len(pairs)
    hgs = highspy.Highs(); hgs.setOptionValue('output_flag', False); hgs.setOptionValue('threads', 1)
    inf = highspy.kHighsInf
    ncol = nr + nk + npr
    cost = np.concatenate([cost_lam, h, np.array([W[j]*h[k] for (j, k, _) in pairs])])
    lower = np.zeros(ncol); upper = np.full(ncol, inf)
    rows_lo = []; rows_hi = []; mat = []
    tgt = np.zeros(NV); tgt[VI[xi]] = sgn
    for j in range(NV):
        mat.append(np.concatenate([A[:, j], np.zeros(nk + npr)])); rows_lo.append(tgt[j]); rows_hi.append(tgt[j])
    for k in range(nk):
        for sg in (1, -1):
            v = np.concatenate([sg*G[:, k], np.zeros(nk + npr)]); v[nr + k] = -1.0
            mat.append(v); rows_lo.append(-inf); rows_hi.append(0.0)
    for p, (j, k, col) in enumerate(pairs):
        for sg in (1, -1):
            v = np.concatenate([sg*col, np.zeros(nk + npr)]); v[nr + nk + p] = -1.0
            mat.append(v); rows_lo.append(-inf); rows_hi.append(0.0)
    M = np.array(mat)
    lp = highspy.HighsLp(); lp.num_col_ = ncol; lp.num_row_ = M.shape[0]
    lp.col_cost_ = cost; lp.col_lower_ = lower; lp.col_upper_ = upper
    lp.row_lower_ = np.array(rows_lo); lp.row_upper_ = np.array(rows_hi)
    starts, idx, vals = [0], [], []
    for j in range(ncol):
        nz = np.nonzero(M[:, j])[0]; idx.extend(nz.tolist()); vals.extend(M[nz, j].tolist()); starts.append(len(idx))
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_ = np.array(starts, dtype=np.int32); lp.a_matrix_.index_ = np.array(idx, dtype=np.int32)
    lp.a_matrix_.value_ = np.array(vals); lp.a_matrix_.num_col_ = ncol; lp.a_matrix_.num_row_ = M.shape[0]
    hgs.passModel(lp); hgs.run()
    if hgs.getModelStatus() != highspy.HighsModelStatus.kOptimal:
        return None
    x = np.array(hgs.getSolution().col_value)
    lam = x[:nr]
    Cv = sum(W[j]*h[k]*abs(col @ lam) for (j, k, col) in pairs)
    gk = np.abs(G.T @ lam)
    parts = dict(s=float(lam @ s_c), first=float(h @ gk), V=float(lam @ Vl), K=float(lam @ K),
                 C=float(Cv), sumlam=float(lam.sum()))
    val = parts['s'] + parts['first'] + parts['V'] + parts['K'] + parts['C']
    if verbose:
        sup = [(names[i], round(lam[i], 4)) for i in np.argsort(-lam)[:12] if lam[i] > 1e-9]
        print(xi, sgn, 'bound %.5f' % val, {k: round(v, 5) for k, v in parts.items()}, sup)
        print('   |g_k|:', {SQ[k]: round(gk[k], 3) for k in range(len(SQ)) if gk[k] > 1e-3})
    return val, parts, lam, names
if __name__ == '__main__':
    eps = float(sys.argv[1])
    h = np.full(len(SQ), eps)
    W = np.full(NV, 0.03); W[NV - 1] = 0.0
    for q in (2, 4, 13):
        W[VI[(q, 'x')]] = 1.0; W[VI[(q, 'y')]] = 1.0
    worst = []
    for br in word.branches(('b313', 'b48')):
        for q in CORE:
            for c in 'xy':
                for sgn in (1, -1):
                    r = design((q, c), sgn, br, M_MERGE, h, W)
                    v = r[0] if r else math.inf
                    worst.append((v, '%s%d%s' % (c, q, '+' if sgn > 0 else '-'), str(br)))
    worst.sort(reverse=True)
    print('eps', eps, 'worst', [(round(v, 4), k, b) for v, k, b in worst[:6]])
