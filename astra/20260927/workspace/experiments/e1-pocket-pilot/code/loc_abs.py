"""le5a PRIMARY, absolute-angle mode: the box is a product of intervals for the 16 absolute word angles (degrees, fixed
frame).  Same certificate (Lemma cert) as loc.py; rows of S1.6's model 'full' built with params=None (relative angles
and merged normals from the absolute angles)."""
import math, sys
from fractions import Fraction as F
import numpy as np
import highspy
from flint import arb, fmpq
import word, rig, e1data
import loc
SQ = word.SQUARES
APAR = tuple('a%d' % q for q in SQ)
NV = loc.NV; IL = loc.IL; VI = loc.VI
MERGE = loc.MERGE
def e1_center():
    c = {}
    for q in SQ:
        if q in word.BLOCK: c[q] = F(round(loc.TH0_DEG*2**24), 2**24)
        elif q == 7: c[q] = F(round(loc.P70_DEG*2**24), 2**24)
        else: c[q] = F(0)
    return c
def float_arrays(br, adeg):
    ang = {q: math.radians(float(adeg[q])) for q in SQ}
    rows = word.build_rows(br, ang, math.cos, math.sin, 0.5, 1.0, None, merge=MERGE)
    m = len(rows) + 1
    A = np.zeros((m, NV)); rs = np.zeros(m); vc = np.zeros(m); va = np.zeros(m); names = []
    for i, (nm, co, r_s, v_c, v_a) in enumerate(rows):
        for j, v in co.items(): A[i, j] = v
        rs[i] = r_s; vc[i] = v_c; va[i] = (v_a if v_c else 0.0); names.append(nm)
    A[-1, IL] = 1.0; rs[-1] = float(loc.ULOC_Q); names.append('LU')
    return A, rs, vc, va, names
def design(br, lo, hi, obj, W, ref):
    pc = {q: (F(lo[q]) + F(hi[q]))/2 for q in SQ}
    h = np.array([math.radians(float(F(hi[q]) - F(lo[q])))/2 for q in SQ])
    A, rs, vc, va, names = float_arrays(br, pc)
    m = len(names); K = len(SQ)
    Gs = np.zeros((m, K)); dA = []; dva = np.zeros((m, K)); eps = 1e-7
    for k, q in enumerate(SQ):
        p2 = dict(pc); p2[q] = pc[q] + F(math.degrees(eps))
        A2, rs2, _, va2, _ = float_arrays(br, p2)
        Gs[:, k] = ((rs2 - A2 @ ref) - (rs - A @ ref))/eps
        dA.append((A2 - A)/eps); dva[:, k] = (va2 - va)/eps
    Vt = np.zeros(m)
    for i in range(m):
        if vc[i] != 0:
            ga = float(np.abs(dva[i]) @ h)
            amin = max(0.0, abs(va[i]) - ga); amax = abs(va[i]) + ga
            Vt[i] = vc[i]*(math.sin(amin) if vc[i] < 0 else math.sin(min(amax, math.pi/2)))
    Kt = np.full(m, 1.25*(2*h.max())**2)
    cost_lam = rs + Vt + Kt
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
    out = {names[i]: F(round(lam[i]*2**40), 2**40) for i in range(m) if lam[i] > 1e-11}
    return float(cost @ x) - obj[1]*ref[obj[0]], out
def rows_abs(br, lo, hi, wanted, point):
    if point:
        ang = {q: rig.q2arb((F(lo[q]) + F(hi[q]))/2)*rig.DEG for q in SQ}
    else:
        ang = {q: rig.AD(rig.box_arb(lo[q], hi[q]), {k: rig.ONE}) for k, q in enumerate(SQ)}
    if not rig.check_domain('full', ang):
        raise ValueError('domain')
    return word.build_rows(br, ang, rig.adcos, rig.adsin, rig.HALF, rig.ONE, None, squares=SQ, wanted=wanted,
                           merge=MERGE)
def rig_bound(br, lo, hi, obj, lam, W, ref):
    if any(v < 0 for v in lam.values()):
        raise ValueError('negative multiplier')
    wanted = set(lam) - {'LU'}
    rp = {r[0]: r for r in rows_abs(br, lo, hi, wanted, True)}
    rb = {r[0]: r for r in rows_abs(br, lo, hi, wanted, False)}
    if set(rp) != wanted or set(rb) != wanted:
        raise ValueError('missing rows')
    if 'LU' in lam:
        rp['LU'] = rig.lu_row('full', IL); rb['LU'] = rig.lu_row('full', IL)
    K = len(SQ)
    H = [(loc.qarb(hi[q]) - loc.qarb(lo[q]))*rig.DEG*rig.HALF for q in SQ]
    j0, sg = obj
    refa = [loc.qarb(v) for v in ref]; Wa = [loc.qarb(v) for v in W]
    e = [arb(0)]*NV; Tc = arb(0); grad = [arb(0)]*K; TV = arb(0); cross_g = {}
    for nm, l in lam.items():
        la = loc.qarb(l)
        _, cop, rsp, vcp, vap = rp[nm]
        _, cob, rsb, vcb, vab = rb[nm]
        for j, v in cop.items(): e[j] = e[j] + la*rig.val(v)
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
            vcv = vcb if isinstance(vcb, arb) else loc.qarb(vcb)
            TV = TV + la*vcv*sr
    e[j0] = e[j0] - sg
    smooth = Tc
    for k in range(K): smooth = smooth + abs(grad[k])*H[k]
    cross = arb(0)
    for (j, k), g in cross_g.items():
        if j != IL: cross = cross + Wa[j]*abs(g)*H[k]
    eterm = arb(0)
    for j in range(NV): eterm = eterm + abs(e[j])*loc.qarb(loc.ULOC_Q)
    tot = smooth + TV + cross + eterm - sg*refa[j0]
    return tot.upper(), dict(Tc=float((Tc - sg*refa[j0]).mid()), first=float((smooth - Tc).mid()), cross=float(cross.mid()))
