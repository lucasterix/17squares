"""le5a PRIMARY: fixed-dual localisation certificates for E1's word over tree-coordinate boxes (model 'full' of S1.6).

Certificate (box B, branch beta of (b313, b48), objective sigma*zeta_xi, rational lam >= 0 on rows incl. LU, reference
zeta^ref, bounds W_j >= |zeta_j - zeta^ref_j| for all position coordinates):
   sigma*zeta_xi <= max_B T_s + max_B T_V + sum_j W_j sum_k H_k |sum_i lam_i d_k a_ij(B)| + U_loc sum_j |e_j|
with a_i(phi) the row normals, e = sum_i lam_i a_i(phi_c) - sigma e_xi,
   T_s(phi) = sum_i lam_i [rs_i(phi) - (a_i(phi) - a_i(phi_c)).zeta^ref]   (mean value form over B)
   T_V(phi) = sum_i lam_i vc_i |sin va_i(phi)|                             (direct enclosure).
Float design (robust LP) chooses lam; the arb evaluation is rigorous (python-flint arb, 96 bits)."""
import math, sys, json
from fractions import Fraction as F
import numpy as np
import highspy
from flint import arb, fmpq
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/experiments/e1-pocket-pilot/code')
import word, rig, e1data
PARAMS = word.PARAMS
NV = word.NVARS
VI = word.var_index()
IL = NV - 1
SQ = word.SQUARES
U = e1data.U
MERGE = ('b38', 'b80', 'b05', 'f26', 'f1112', 'f1116')
CORE = (0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16)
ULOC_Q = F(4675530093604551, 10**15) + F(1, 1600)       # U_HI + 1/1600 (S1.6's U_loc)
rig.LU_Q = ULOC_Q
TH0_DEG = math.degrees(e1data.TH0); P70_DEG = math.degrees(e1data.PHI7)
def qarb(x):
    x = F(x); return arb(fmpq(x.numerator, x.denominator))
# ------------------------------------------------------------------ float rows (design only)
def float_rows(br, pdeg):
    p = {k: math.radians(float(pdeg[k])) for k in PARAMS}
    ang = word.angles_from_params(p)
    return word.build_rows(br, ang, math.cos, math.sin, 0.5, 1.0, None, merge=MERGE, params=p)
def float_arrays(br, pdeg):
    rows = float_rows(br, pdeg)
    m = len(rows) + 1
    A = np.zeros((m, NV)); rs = np.zeros(m); vc = np.zeros(m); va = np.zeros(m); names = []
    for i, (nm, co, r_s, v_c, v_a) in enumerate(rows):
        for j, v in co.items(): A[i, j] = v
        rs[i] = r_s; vc[i] = v_c; va[i] = (v_a if v_c else 0.0); names.append(nm)
    A[-1, IL] = 1.0; rs[-1] = float(ULOC_Q); names.append('LU')
    return A, rs, vc, va, names
def design(br, lo, hi, obj, W, ref, Kfac=1.0):
    """float robust LP; lo/hi: dict param -> degrees; obj=(j, sgn); W, ref: arrays over NV.  Returns (val, lam dict)."""
    pc = {k: (F(lo[k]) + F(hi[k]))/2 for k in PARAMS}
    h = np.array([math.radians(float(F(hi[k]) - F(lo[k])))/2 for k in PARAMS])
    A, rs, vc, va, names = float_arrays(br, pc)
    m = len(names); K = len(PARAMS)
    r_c = rs + vc*np.abs(np.sin(va))
    Gs = np.zeros((m, K)); dA = []; dva = np.zeros((m, K))
    eps = 1e-7
    for k in range(K):
        p2 = dict(pc); p2[PARAMS[k]] = F(pc[PARAMS[k]]) + F(math.degrees(eps))
        A2, rs2, _, va2, _ = float_arrays(br, p2)
        Gs[:, k] = ((rs2 - A2 @ ref) - (rs - A @ ref))/eps
        dA.append((A2 - A)/eps)
        dva[:, k] = (va2 - va)/eps
    # V: vc<0 -> <= vc*min|sin| (0 if range contains 0), vc>0 -> vc*max|sin|
    Vt = np.zeros(m)
    for i in range(m):
        if vc[i] != 0:
            ga = float(np.abs(dva[i]) @ h)
            amin = max(0.0, abs(va[i]) - ga); amax = abs(va[i]) + ga
            Vt[i] = vc[i]*(math.sin(amin) if vc[i] < 0 else math.sin(min(amax, math.pi/2)))
    # 2nd order (crude, design only)
    Kt = np.zeros(m)
    for i in range(m):
        Kt[i] = Kfac*0.5*2.5*(np.abs(dA[0][i]).sum() > -1)*(h.sum()*0 + (2*h.max())**2)
    cost_lam = rs + Vt + Kt   # T(phi_c) = sum lam rs(phi_c) (+ V part)
    pairs = []
    for j in range(NV):
        if W[j] == 0: continue
        for k in range(K):
            col = dA[k][:, j]
            if np.abs(col).max() > 1e-9 and h[k] > 0: pairs.append((j, k, col))
    npr = len(pairs); ncol = m + K + npr
    hgs = highspy.Highs(); hgs.setOptionValue('output_flag', False); hgs.setOptionValue('threads', 1)
    inf = highspy.kHighsInf
    cost = np.concatenate([cost_lam, h, np.array([W[j]*h[k] for (j, k, _) in pairs])])
    rows_lo, rows_hi, mat = [], [], []
    tgt = np.zeros(NV); tgt[obj[0]] = obj[1]
    for j in range(NV):
        mat.append(np.concatenate([A[:, j], np.zeros(K + npr)])); rows_lo.append(tgt[j]); rows_hi.append(tgt[j])
    for k in range(K):
        for sg in (1, -1):
            v = np.concatenate([sg*Gs[:, k], np.zeros(K + npr)]); v[m + k] = -1.0
            mat.append(v); rows_lo.append(-inf); rows_hi.append(0.0)
    for p, (j, k, col) in enumerate(pairs):
        for sg in (1, -1):
            v = np.concatenate([sg*col, np.zeros(K + npr)]); v[m + K + p] = -1.0
            mat.append(v); rows_lo.append(-inf); rows_hi.append(0.0)
    M = np.array(mat)
    lp = highspy.HighsLp(); lp.num_col_ = ncol; lp.num_row_ = M.shape[0]
    lp.col_cost_ = cost; lp.col_lower_ = np.zeros(ncol); lp.col_upper_ = np.full(ncol, 1e3)
    lp.row_lower_ = np.array(rows_lo); lp.row_upper_ = np.array(rows_hi)
    starts, idx, vals = [0], [], []
    for j in range(ncol):
        nz = np.nonzero(M[:, j])[0]; idx.extend(nz.tolist()); vals.extend(M[nz, j].tolist()); starts.append(len(idx))
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_ = np.array(starts, dtype=np.int32); lp.a_matrix_.index_ = np.array(idx, dtype=np.int32)
    lp.a_matrix_.value_ = np.array(vals); lp.a_matrix_.num_col_ = ncol; lp.a_matrix_.num_row_ = M.shape[0]
    hgs.passModel(lp); hgs.run()
    if hgs.getModelStatus() != highspy.HighsModelStatus.kOptimal:
        return None, None
    x = np.array(hgs.getSolution().col_value)
    lam = x[:m]
    val = float(cost @ x) - obj[1]*ref[obj[0]]
    out = {}
    for i in range(m):
        if lam[i] > 1e-11:
            out[names[i]] = F(round(lam[i]*2**40), 2**40)
    return val, out
# ------------------------------------------------------------------ rigorous evaluation
def rig_bound(br, lo, hi, obj, lam, W, ref):
    """Rigorous upper bound (arb) of sigma*(zeta_xi - ref_xi) for all packings of the type with tree coordinates in the
    box [lo, hi] (degrees), realising branch br, with L <= U_loc and |zeta_j - ref_j| <= W_j (all j).
    lam: dict row name -> Fraction >= 0 ('LU' allowed); W, ref: lists of Fractions (length NV; W[IL] unused)."""
    if any(v < 0 for v in lam.values()):
        raise ValueError('negative multiplier')
    wanted = set(lam) - {'LU'}
    pc = {k: (F(lo[k]) + F(hi[k]))/2 for k in PARAMS}
    rp = {r[0]: r for r in rig.rows_point('full', br, pc, wanted)}
    rb = {r[0]: r for r in rig.rows_box('full', br, lo, hi, wanted)}
    if set(rp) != wanted or set(rb) != wanted:
        raise ValueError('missing rows %s' % (wanted - set(rp)))
    if 'LU' in lam:
        rp['LU'] = rig.lu_row('full', IL); rb['LU'] = rig.lu_row('full', IL)
    K = len(PARAMS)
    H = [(qarb(hi[k]) - qarb(lo[k]))*rig.DEG*rig.HALF for k in PARAMS]
    j0, sg = obj
    refa = [qarb(v) for v in ref]
    Wa = [qarb(v) for v in W]
    e = [arb(0)]*NV
    Tc = arb(0)
    grad = [arb(0)]*K
    TV = arb(0)
    cross_g = {}        # (j, k) -> arb
    for nm, l in lam.items():
        la = qarb(l)
        _, cop, rsp, vcp, vap = rp[nm]
        _, cob, rsb, vcb, vab = rb[nm]
        for j, v in cop.items():
            e[j] = e[j] + la*rig.val(v)
        Tc = Tc + la*rig.val(rsp)
        if isinstance(rsb, rig.AD):
            for k, a in rsb.g.items(): grad[k] = grad[k] + la*a
        for j, v in cob.items():
            if isinstance(v, rig.AD):
                for k, a in v.g.items():
                    grad[k] = grad[k] - la*a*refa[j]
                    cross_g[(j, k)] = cross_g.get((j, k), arb(0)) + la*a
        if vcb:
            sr = rig.abs_sin_range(rig.val(vab))
            vcv = vcb if isinstance(vcb, arb) else qarb(vcb)
            TV = TV + la*vcv*sr
    e[j0] = e[j0] - sg
    smooth = Tc
    for k in range(K):
        smooth = smooth + abs(grad[k])*H[k]
    cross = arb(0)
    for (j, k), g in cross_g.items():
        if j == IL: continue
        cross = cross + Wa[j]*abs(g)*H[k]
    eterm = arb(0)
    for j in range(NV):
        eterm = eterm + abs(e[j])*qarb(ULOC_Q)
    tot = smooth + TV + cross + eterm - sg*refa[j0]
    perk = [float((abs(grad[k])*H[k]).mid()) for k in range(K)]
    for (j, k), g in cross_g.items():
        if j != IL: perk[k] += float((Wa[j]*abs(g)*H[k]).mid())
    return tot.upper(), dict(Tc=float((Tc - sg*refa[j0]).mid()), first=float((smooth - Tc).mid()),
                             V=float(TV.upper().mid()), cross=float(cross.mid()), e=float(eterm.mid()), perk=perk)
