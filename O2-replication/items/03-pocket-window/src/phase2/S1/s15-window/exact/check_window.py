#!/usr/bin/env python3
"""check_window.py -- independent checker (second implementation) for the window trees of p2-s15-window.

Independence from the generator gen_window.py (python-flint arb):
  * arithmetic: numpy float64 intervals with outward rounding after every operation, sin/cos enclosed at every
    float endpoint with mpmath.iv -- all taken from phase2/S3/s3-repairs/b3/check_tree_v2.py (copied byte-identically
    as check_tree_v2_pinned.py, SHA-256 pinned below), written by another agent from the tex;
  * SAT test, container test and E1-branch W test (Lemmas branch, lp): v2's functions sat_overlap, container_out,
    w_parts in ABSOLUTE coordinates (the generator uses coordinates relative to the centre of S7);
  * theta-only quantities (u3t, P3, P8, P0, Yq_face, Xr_face, off_Q(0), x(V1)(0)): mean-value form with the
    derivative computed by FORWARD-MODE AUTOMATIC DIFFERENTIATION on dual intervals (the generator uses
    hand-derived derivative formulas), intersected with the naive enclosure;
  * own replay of the token list from the PINNED domain, own slack-cell logic, own Sigma bound.
Hard-coded theorem data: theta-domains of the window trees, pose domain, mode NONTIGHT+EXT+YQGEN (L = U),
admissible certificates C, O1, K; SHA-256 of each tree file (pinned after generation).

Claim verified for each leaf (box = theta x phi x cx x cy):
  'C'  : S7 leaves [0,U]^2 for all poses of the box;     'O1': S7 overlaps O1 = S1 for all poses of the box;
  ['K', N, S, A, B, D, cells]:  S >= Sigma(theta) on the theta-box, S dyadic with <= 24 fractional bits, N a power
        of 2; slack pieces I_i = [S i/N, S (i+1)/N];  every A[i] != '-' : obstacle A[i] (H3 / BL / O15) overlaps S7 for
        all poses of the box and all a in I_i (u3 = u3t + a);  B[j] != '-' : H8 with u8 = u3t + 1 + b, b in I_j;
        D[k] != '-' : H0 / BH / O10 with u0 = u3t + 2 + d, d in I_k;  every listed cell (i,j,k) passes the W test
        (branch conditions + W1 < 0 or W2 < 0) with a in I_i, b in I_j, d in I_k;  every cell i <= j <= k is covered.
Leaves whose claims do not all verify directly are bisected checker-side (same claims on each half).
Exit codes: 0 all verified; 1 verification failure; 2 usage / input error.
"""
import sys, os, json, time, hashlib, argparse
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
V2_SHA = '9b9aebea141537f0c2b475d5cf6e28872592aaee54a007fb81cae7b72ce7da18'
def sha256_file(fn):
    h = hashlib.sha256()
    with open(fn, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''): h.update(chunk)
    return h.hexdigest()
assert sha256_file(os.path.join(HERE, 'check_tree_v2_pinned.py')) == V2_SHA, "pinned v2 module changed"
import check_tree_v2_pinned as v2
from check_tree_v2_pinned import (dn, up, cst, add, sub, neg, addc, mulc, mul, div, iabs, imax, imin, inter, where,
                                  take, cos_sin, point_cs, U_LO, U_HI, f_box)

PHI_DOM = (-0.001, 1.5708); C_DOM = (0.5, 4.2)
WINDOW = (0.45, 0.65)
TREES = {   # theta sub-ranges of the window and pinned SHA-256 (filled in after generation)
    'WIN': dict(theta=(0.45, 0.65), sha256=None),
}
MODE = v2.Mode(nt=True, ext=True, yqgen=True)
PZ = [0.0]     # negative controls only (--perturb): shift of the strut bounds P3, P8, P0
V2ABS = [False]  # --v2abs: verify every obstacle / W claim with v2's own absolute-coordinate sat_overlap / w_parts
N_ALLOWED = (1, 2, 4, 8, 16, 32, 64)

# --------------------------------------------------------------------------------------------------
# dual intervals: (value, derivative), both outward-rounded intervals (lo, hi) of numpy arrays
# --------------------------------------------------------------------------------------------------
def D_add(A, B): return (add(A[0], B[0]), add(A[1], B[1]))
def D_sub(A, B): return (sub(A[0], B[0]), sub(A[1], B[1]))
def D_mul(A, B): return (mul(A[0], B[0]), add(mul(A[1], B[0]), mul(A[0], B[1])))
def D_div(A, B): return (div(A[0], B[0]), div(sub(mul(A[1], B[0]), mul(A[0], B[1])), mul(B[0], B[0])))
def D_addc(A, k): return (addc(A[0], k), A[1])
def D_mulc(A, k): return (mulc(A[0], k), mulc(A[1], k))
def D_const(I_, n): return (I_, cst(0.0, n))

def theta_quantities(c, s, L, n):
    """dual evaluation (c, s are duals in theta; L a constant interval) of the theta-only quantities."""
    Ld = D_const(L, n)
    u3t = D_addc(D_add(c, D_mulc(s, 2.0)), 0.5)                              # u.(1,2) + 1/2
    P3 = D_addc(D_add(D_mulc(D_mul(s, D_addc(Ld, -2.0)), -1.0), c), 1.5 + PZ[0])     # v.(L-2,1) + 3/2
    P8 = D_addc(D_add(D_mulc(D_mul(s, D_addc(Ld, -1.0)), -1.0), D_mulc(c, 2.0)), 1.5 + PZ[0])   # v.(L-1,2) + 3/2
    cs_ = D_add(c, s)
    P0 = D_add(D_add(D_mulc(D_mul(s, Ld), -1.0), D_mulc(c, 2.0)), D_addc(D_mulc(D_mul(cs_, cs_), 0.5), 1.0 + PZ[0]))
    Yq = D_addc(D_div(D_add(D_addc(P3, 0.5), s), c), 1.0)                      # 1 + (P3 + 1/2 + s)/c
    Xr = D_addc(D_div(D_addc(D_sub(D_mul(c, D_addc(Ld, -1.0)), P0), -0.5), s), -1.0)   # (c(L-1) - P0 - 1/2)/s - 1
    gq = D_sub(D_add(c, D_mul(s, D_addc(Yq, -1.0))), u3t)                     # off_Q at a = 0
    gx = D_sub(D_sub(D_mul(c, D_addc(u3t, 2.0)), D_mul(s, P0)), D_mulc(cs_, 0.5))   # x(V1(S0(P0))) at d = 0
    return dict(u3t=u3t, P3=P3, P8=P8, P0=P0, Yq_face=Yq, Xr_face=Xr, gq=gq, gx=gx)

def theta_data(thlo, thhi):
    """tight enclosures of the theta-only quantities on theta-boxes (arrays): naive value intersected with the
    mean-value form Q(m) + Q'(box) (box - m), Q' by automatic differentiation."""
    n = len(thlo)
    L = (np.full(n, U_LO), np.full(n, U_HI))
    cb, sb = cos_sin(thlo, thhi)
    box = theta_quantities((cb, neg(sb)), (sb, cb), L, n)       # c' = -s, s' = c
    m = (thlo + thhi)/2
    cm, sm = point_cs(m)
    zero = cst(0.0, n)
    mid = theta_quantities((cm, zero), (sm, zero), L, n)        # values at the float midpoint
    Dm = (dn(thlo - m), up(thhi - m))
    out = {}
    for k in box:
        mv = add(mid[k][0], mul(box[k][1], Dm))
        out[k] = inter(box[k][0], mv)
    out['c'], out['s'], out['L'], out['n'] = cb, sb, L, n
    out['thlo'], out['thhi'] = thlo, thhi
    Lf = f_box(thlo, thhi)
    out['Lf'] = Lf
    out['Sig_hi'] = mul(sub(L, Lf), add(cb, sb))[1]           # upper bound of Sigma = (U - f)(c + s)
    return out

def yq_gen(T, a):
    """Y_q^gen for a in the interval a (Remark yqgen); tq = off_Q + 1/2 = gq + 1/2 - a.
    0 < tq <= 1 certain: the point m_Q = V1 + tq u is the face point q = (1, Yq_face - 1), so 1 + y(m_Q) = Yq_face;
    tq > 0 certain: general formula; otherwise the lower bound 3 (S15 above S6)."""
    n = T['n']
    tq = sub(addc(T['gq'], 0.5), a)
    three = cst(3.0, n)
    face = imax(T['Yq_face'], three)
    c, s = T['c'], T['s']
    u3 = add(T['u3t'], a)
    yV1 = add(add(mul(s, u3), mul(c, T['P3'])), mulc(sub(c, s), 0.5))
    tqc = (np.minimum(tq[0], 1.0), np.minimum(tq[1], 1.0))
    gen = imax(addc(add(yV1, mul(tqc, s)), 1.0), three)
    pos = tq[0] > 0; le1 = tq[1] <= 1.0
    return where(pos & le1, face, where(pos, gen, three))

def xr_cl(T, dsl):
    """X_r^cl = max(X_r^face, x(V1(S0(P0))) - 1), x(V1) = gx + c d (Remark clamp)."""
    return imax(T['Xr_face'], addc(add(T['gx'], mul(T['c'], dsl)), -1.0))

def ddict(T, idx, a=None, b=None, dsl=None):
    """v2-style data dict for rows idx (theta-data rows) with slack intervals a, b, d (or None)."""
    n = len(idx)
    g = lambda k: take(T[k], idx)
    d = dict(n=n, c=g('c'), s=g('s'), L=g('L'), P3=g('P3'), P8=g('P8'), P0=g('P0'),
             thlo=T['thlo'][idx], thhi=T['thhi'][idx], Lf=g('Lf'))
    TT = {k: g(k) for k in ('u3t', 'gq', 'gx', 'Yq_face', 'Xr_face', 'c', 's', 'P3')}
    TT['n'] = n
    z = cst(0.0, n)
    a = a if a is not None else z; b = b if b is not None else z; dsl = dsl if dsl is not None else z
    d['u3'] = add(TT['u3t'], a)
    d['u8'] = addc(add(TT['u3t'], b), 1.0)
    d['u0'] = addc(add(TT['u3t'], dsl), 2.0)
    d['Yq'] = yq_gen(TT, a)
    d['Xr'] = xr_cl(TT, dsl)
    d['xV1'] = cst(0.0, n)    # only used by v2's chain-tight EXT branch (not active: MODE.nt is True)
    return d

# --------------------------------------------------------------------------------------------------
# replay
# --------------------------------------------------------------------------------------------------
def replay(tokens, domain):
    stack = [tuple(float(x) for iv_ in domain for x in iv_)]
    boxes = []; certs = []; nsplit = 0
    for pos, tok in enumerate(tokens):
        if not stack: raise ValueError(f"extra tokens after the tree closed (position {pos})")
        b = stack.pop()
        if type(tok) is int:
            if tok not in (0, 1, 2, 3): raise ValueError(f"illegal split dimension {tok}")
            lo = b[2*tok]; hi = b[2*tok + 1]; m = (lo + hi)/2
            if not (lo < m < hi): raise ValueError("degenerate split")
            stack.append(b[:2*tok] + (m,) + b[2*tok + 1:])          # right
            stack.append(b[:2*tok + 1] + (m,) + b[2*tok + 2:])      # left (processed first)
            nsplit += 1
        elif type(tok) is str or type(tok) is list:
            boxes.append(b); certs.append(tok)
        else:
            raise ValueError(f"illegal token {tok!r}")
    if stack: raise ValueError(f"tree incomplete: {len(stack)} open boxes")
    return np.array(boxes, dtype=np.float64).reshape(-1, 4, 2), certs, nsplit

# --------------------------------------------------------------------------------------------------
# verification of leaves
# --------------------------------------------------------------------------------------------------
AC = {'3': 'H3', 'L': 'BL', 'Q': 'O15'}; BC = {'8': 'H8'}; DC = {'0': 'H0', 'H': 'BH', 'R': 'O10'}

def parse_K(tok):
    """syntax of a K certificate; returns (N, S, A, B, D, cells) or raises."""
    if not (len(tok) == 7 and tok[0] == 'K'): raise ValueError("bad K token")
    _, N, S, A, B, D, cells = tok
    if type(N) is not int or N not in N_ALLOWED: raise ValueError("bad N")
    S = float(S)
    if not (S > 0 and float(S*2**24).is_integer() and S*2**24 < 2**40): raise ValueError("S not a short dyadic")
    if not (len(A) == len(B) == len(D) == N): raise ValueError("code length")
    if any(ch not in '3LQ-' for ch in A) or any(ch not in '8-' for ch in B) or any(ch not in '0HR-' for ch in D):
        raise ValueError("bad code")
    cl = set()
    for q in cells:
        if type(q) is not int or not (0 <= q < N**3): raise ValueError("bad cell")
        i, j, k = q//(N*N), (q//N) % N, q % N
        if not (i <= j <= k): raise ValueError("cell not ordered")
        cl.add((i, j, k))
    # coverage of all ordered cells
    for i in range(N):
        if A[i] != '-': continue
        for j in range(i, N):
            if B[j] != '-': continue
            for k in range(j, N):
                if D[k] != '-': continue
                if (i, j, k) not in cl: raise ValueError(f"cell {(i, j, k)} not covered")
    return N, S, A, B, D, sorted(cl)

def piece(S, N, i):
    lo = S*i/N; hi = S*(i + 1)/N              # exact: S dyadic with <= 24 fractional bits, N power of 2
    return lo, hi

# --------------------------------------------------------------------------------------------------
# relative-coordinate geometry (own implementation; v2's absolute SAT is too loose on the generator's large leaves)
# --------------------------------------------------------------------------------------------------
def pose_rel(B, T):
    """per-box pose data: cos/sin of phi and of phi - theta, half-widths, and the centre of S7 relative to the
    chain / strut anchors, Ru = u.C - u3t, Rv_k = v.C - P_k (mean-value form in theta with AD derivatives)."""
    n = len(B)
    cp, sp = cos_sin(B[:, 1, 0], B[:, 1, 1])
    cx = (B[:, 2, 0], B[:, 2, 1]); cy = (B[:, 3, 0], B[:, 3, 1])
    dlo = dn(B[:, 1, 0] - B[:, 0, 1]); dhi = up(B[:, 1, 1] - B[:, 0, 0])
    kap, sig = cos_sin(dlo, dhi)                                 # kap = u.e1' = v.e2', sig = v.e1' = -u.e2'
    hxy = mulc(add(iabs(cp), iabs(sp)), 0.5)
    huv = mulc(add(iabs(kap), iabs(sig)), 0.5)
    thlo, thhi = B[:, 0, 0], B[:, 0, 1]
    L = (np.full(n, U_LO), np.full(n, U_HI))
    zero = cst(0.0, n)
    def rel(c, s):
        Cx = (cx, zero); Cy = (cy, zero)
        Q = theta_quantities(c, s, L, n)
        pu = D_add(D_mul(c, Cx), D_mul(s, Cy)); pv = D_sub(D_mul(c, Cy), D_mul(s, Cx))
        return dict(Ru=D_sub(pu, Q['u3t']), Rv3=D_sub(pv, Q['P3']), Rv8=D_sub(pv, Q['P8']), Rv0=D_sub(pv, Q['P0']),
                    pv=pv)
    cb, sb = cos_sin(thlo, thhi)
    Rb = rel((cb, neg(sb)), (sb, cb))
    m = (thlo + thhi)/2
    cm, sm = point_cs(m)
    Rm = rel((cm, zero), (sm, zero))
    Dm = (dn(thlo - m), up(thhi - m))
    R = {k: inter(Rb[k][0], add(Rm[k][0], mul(Rb[k][1], Dm))) for k in Rb}
    R.update(cp=cp, sp=sp, cx=cx, cy=cy, kap=kap, sig=sig, hxy=hxy, huv=huv, dlo=dlo, dhi=dhi)
    return R

def take_pose(Pp, idx):
    return {k: (take(v, idx) if isinstance(v, tuple) else v[idx]) for k, v in Pp.items()}

def sat_rel(frame, x1, x2, y1, y2, Pp):
    """strict overlap on all four SAT axes of S7 (centred at 0) and the rectangle [x1,x2]x[y1,y2] given in
    coordinates relative to the centre of S7, in the frame 'xy' or 'uv'."""
    if frame == 'xy':
        h = Pp['hxy']; e1a, e1b, e2a, e2b = Pp['cp'], Pp['sp'], neg(Pp['sp']), Pp['cp']
    else:
        h = Pp['huv']; e1a, e1b, e2a, e2b = Pp['kap'], Pp['sig'], neg(Pp['sig']), Pp['kap']
    ok = (x1[1] < x2[0]) & (y1[1] < y2[0])                        # non-empty rectangle
    ok &= (x1[1] < h[0]) & (add(x2, h)[0] > 0)                   # axis n1: [-h, h] vs [x1, x2]
    ok &= (y1[1] < h[0]) & (add(y2, h)[0] > 0)                   # axis n2
    for ea, eb in ((e1a, e1b), (e2a, e2b)):                      # S7's own axes: [-1/2, 1/2] vs corner projections
        q = [add(mul(X, ea), mul(Y, eb)) for X in (x1, x2) for Y in (y1, y2)]
        ok &= np.minimum.reduce([t[1] for t in q]) < 0.5
        ok &= np.maximum.reduce([t[0] for t in q]) > -0.5
    return ok

def claim_ok(nm, Pp, d, slack):
    """obstacle nm overlaps S7 for all parameters (rows); slack = interval of the obstacle's slack variable."""
    cx, cy, L = Pp['cx'], Pp['cy'], d['L']
    n = len(cx[0])
    if nm == 'O1':  return sat_rel('xy', neg(cx), addc(neg(cx), 1.0), sub(addc(L, -1.0), cy), sub(L, cy), Pp)
    if nm == 'O15': return sat_rel('xy', neg(cx), addc(neg(cx), 1.0), addc(neg(cy), -2.0), sub(d['Yq'], cy), Pp)
    if nm == 'O10': return sat_rel('xy', sub(d['Xr'], cx), sub(addc(L, 2.0), cx), sub(addc(L, -1.0), cy),
                                   sub(addc(L, 2.0), cy), Pp)
    if nm in ('H3', 'H8', 'H0'):
        off = {'H3': 0.0, 'H8': 1.0, 'H0': 2.0}[nm]
        du = sub(addc(slack, off), Pp['Ru'])                     # u_k - p_u
        top = sub(cst(0.5, n), Pp['Rv' + nm[1]])                 # P_k + 1/2 - p_v
        return sat_rel('uv', addc(du, -0.5), addc(du, 0.5), addc(top, -8.0), top, Pp)
    if nm == 'BL':
        a2 = sub(addc(slack, -0.5), Pp['Ru'])                    # u3 - 1/2 - p_u
        vv = neg(Pp['pv'])
        return sat_rel('uv', addc(a2, -8.0), a2, addc(vv, -8.0), addc(vv, 8.0), Pp)
    if nm == 'BH':
        a1 = sub(addc(slack, 2.5), Pp['Ru'])                     # u0 + 1/2 - p_u
        vv = neg(Pp['pv'])
        return sat_rel('uv', a1, addc(a1, 8.0), addc(vv, -8.0), addc(vv, 8.0), Pp)
    raise KeyError(nm)

def w_rel(Pp, d, b):
    """E1-branch certificate: phi - theta in (-pi/2, 0) (so sig < 0 < kap), branch conditions (BV) and W1 < 0 or
    W2 < 0 (Lemmas branch, lp); b = slack interval of u8."""
    cp, sp, cx, cy, L = Pp['cp'], Pp['sp'], Pp['cx'], Pp['cy'], d['L']
    ok = (Pp['dhi'] < 0) & (Pp['dlo'] > -1.5707963)
    PCx = addc(neg(cx), 1.0); PCy = sub(addc(L, -1.0), cy)
    QCy = sub(d['Yq'], cy); RCx = sub(d['Xr'], cx)
    e1 = lambda x, y: add(mul(cp, x), mul(sp, y)); e2 = lambda x, y: sub(mul(cp, y), mul(sp, x))
    a1 = e1(PCx, PCy); a2 = e2(PCx, PCy)
    ok &= (a1[1] < 0.5) & (a1[0] > -0.5) & (a2[0] > -0.5)
    b1 = e1(PCx, QCy); b2 = e2(PCx, QCy)
    ok &= (b2[1] < 0.5) & (b2[0] > -0.5) & (b1[1] < 0.5)
    r1 = e1(RCx, PCy); r2 = e2(RCx, PCy)
    ok &= (r2[1] < 0.5) & (r2[0] > -0.5) & (r1[0] > -0.5)
    du = sub(addc(add(Pp['Ru'], mulc(add(Pp['kap'], Pp['sig']), 0.5)), -1.0), b)     # u.V3 - u8
    ok &= (du[1] < 0.5) & (du[0] > -0.5)
    Lm1 = addc(L, -1.0)
    W1 = addc(add(mul(addc(d['Xr'], -1.0), cp), mul(sub(Lm1, d['Yq']), sp)), -1.0)
    alo = addc(add(cp, mul(sp, d['Yq'])), 0.5)
    bhi = addc(sub(mul(cp, Lm1), sp), -0.5)
    W2 = addc(sub(add(mul(Pp['sig'], addc(alo, 0.5)), mul(Pp['kap'], addc(bhi, -0.5))), d['P8']), -0.5)
    return ok & ((W1[1] < 0) | (W2[1] < 0))

def verify_boxes(B, certs):
    """B: (n,4,2) boxes, certs: list of certificates. Returns boolean array (all claims of the leaf verified)."""
    n = len(B)
    ok = np.ones(n, dtype=bool)
    T = theta_data(B[:, 0, 0], B[:, 0, 1])
    Pp = pose_rel(B, T)
    kinds = np.array([c if isinstance(c, str) else 'K' for c in certs])
    for kind in ('C', 'O1'):
        idx = np.nonzero(kinds == kind)[0]
        if len(idx) == 0: continue
        d = ddict(T, idx); Pi = take_pose(Pp, idx)
        if kind == 'C':
            ok[idx] &= v2.container_out(B[idx], d, (Pi['cp'], Pi['sp'], Pi['cx'], Pi['cy']))
        elif V2ABS[0]:
            ok[idx] &= v2.sat_overlap('O1', B[idx], d, v2.pose(B[idx]))
        else:
            ok[idx] &= claim_ok('O1', Pi, d, None)
    ok[~np.isin(kinds, ['C', 'O1', 'K'])] = False
    rows = {nm: ([], [], []) for nm in ('H3', 'BL', 'O15', 'H8', 'H0', 'BH', 'O10')}
    wrows = ([], [], [], [], [], [], [])
    for li in np.nonzero(kinds == 'K')[0]:
        try:
            N, S, A, Bc, D, cells = parse_K(certs[li])
        except Exception:
            ok[li] = False; continue
        if not (S >= T['Sig_hi'][li]):
            ok[li] = False; continue
        for i in range(N):
            lo, hi = piece(S, N, i)
            for code, table in ((A[i], AC), (Bc[i], BC), (D[i], DC)):
                if code != '-':
                    r = rows[table[code]]; r[0].append(li); r[1].append(lo); r[2].append(hi)
        for (i, j, k) in cells:
            al, ah = piece(S, N, i); bl, bh = piece(S, N, j); dl, dh = piece(S, N, k)
            for lst, val in zip(wrows, (li, al, ah, bl, bh, dl, dh)): lst.append(val)
    for nm, (li, lo, hi) in rows.items():
        if not li: continue
        li = np.array(li); I_ = (np.array(lo), np.array(hi))
        if nm in ('H3', 'BL', 'O15'): d = ddict(T, li, a=I_)
        elif nm == 'H8': d = ddict(T, li, b=I_)
        else: d = ddict(T, li, dsl=I_)
        if V2ABS[0]:
            P2 = v2.pose(B[li]); res = v2.sat_overlap(nm, B[li], d, P2)
        else:
            res = claim_ok(nm, take_pose(Pp, li), d, I_)
        np.logical_and.at(ok, li, res)
    if wrows[0]:
        li = np.array(wrows[0])
        a = (np.array(wrows[1]), np.array(wrows[2])); b = (np.array(wrows[3]), np.array(wrows[4]))
        dd = (np.array(wrows[5]), np.array(wrows[6]))
        d = ddict(T, li, a=a, b=b, dsl=dd)
        if V2ABS[0]:
            bv, w1, w2, _ = v2.w_parts(B[li], d, MODE, v2.pose(B[li])); res = bv & (w1 | w2)
        else:
            res = w_rel(take_pose(Pp, li), d, b)
        np.logical_and.at(ok, li, res)
    return ok

def split_boxes(B):
    """bisect every box along its widest weighted dimension (theta weight 3)."""
    w = (B[:, :, 1] - B[:, :, 0])*np.array([4.0 if V2ABS[0] else 3.0, 1.0, 1.0, 1.0])
    k = np.argmax(w, axis=1); r = np.arange(len(B))
    m = (B[r, k, 0] + B[r, k, 1])/2
    L_ = B.copy(); R_ = B.copy()
    L_[r, k, 1] = m; R_[r, k, 0] = m
    return np.concatenate([L_, R_]), np.concatenate([r, r])

def verify_all(B, certs, maxdepth=12, chunk=100000, group=16, cap=2_000_000):
    """verify every leaf; leaves whose claims do not verify directly are bisected checker-side (the SAME claims must
    verify on every piece), in groups of `group` leaves, up to `maxdepth` levels and `cap` pending pieces."""
    n = len(B)
    ok = np.zeros(n, dtype=bool); nsub = np.zeros(n, dtype=np.int64)
    for c0 in range(0, n, chunk):
        Bc = B[c0:c0 + chunk]; cc = certs[c0:c0 + chunk]
        okc = verify_boxes(Bc, cc)
        ok[c0:c0 + chunk] = okc
        fails = np.nonzero(~okc)[0]
        for g0 in range(0, len(fails), group):
            gidx = fails[g0:g0 + group]
            pB = Bc[gidx]; owner = gidx.copy(); failed = False
            for depth in range(maxdepth):
                pB, sel = split_boxes(pB); owner = owner[sel]
                if len(pB) > cap: failed = True; break
                okp = np.zeros(len(pB), dtype=bool)
                for q0 in range(0, len(pB), chunk):
                    okp[q0:q0 + chunk] = verify_boxes(pB[q0:q0 + chunk], [cc[o] for o in owner[q0:q0 + chunk]])
                nsub[c0 + gidx] = depth + 1
                pB = pB[~okp]; owner = owner[~okp]
                if len(pB) == 0: break
            bad = set(owner.tolist()) if (len(pB) or failed) else set()
            for o in gidx:
                if o not in bad: ok[c0 + o] = True
    return ok, nsub

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('json'); ap.add_argument('--theta', nargs=2, type=float, required=True,
                                             help='theta-range of the tree (must be a pinned sub-range of the window)')
    ap.add_argument('--sha256', default=None, help='pinned SHA-256 of the tree file')
    ap.add_argument('--control', action='store_true', help='control run (non-pinned file allowed)')
    ap.add_argument('--maxdepth', type=int, default=12)
    ap.add_argument('--perturb', type=float, default=0.0, help='NEGATIVE CONTROL ONLY: shift P3, P8, P0')
    ap.add_argument('--v2abs', action='store_true', help="use v2's absolute-coordinate SAT/W tests (third verification)")
    ap.add_argument('--summary', default=None)
    a = ap.parse_args(argv)
    t0 = time.time(); cpu0 = time.process_time()
    fail = []
    if a.v2abs:
        V2ABS[0] = True
        print("  geometry: v2's own absolute-coordinate sat_overlap / w_parts (third verification mode)")
    if a.perturb != 0.0:
        PZ[0] = a.perturb; a.control = True
        print(f"  *** NEGATIVE CONTROL: strut bounds shifted by {a.perturb} ***")
    th = tuple(a.theta)
    if not (WINDOW[0] <= th[0] < th[1] <= WINDOW[1]):
        print("theta-range outside the window"); return 2
    h = sha256_file(a.json)
    print(f"check_window: file {a.json} sha256 {h}; theta {th}; mode {MODE}")
    if a.sha256 is not None and h != a.sha256:
        print("  SHA-256 MISMATCH with the pinned value"); fail.append('sha256')
    if a.sha256 is None and not a.control:
        print("  no pinned SHA-256 given (use --control for development runs)"); fail.append('no pinned sha256')
    T = json.load(open(a.json))
    dom = [th, PHI_DOM, C_DOM, C_DOM]
    jd = [tuple(map(float, x)) for x in T.get('domain', [])]
    if jd != [tuple(x) for x in dom]:
        print(f"  header domain {jd} != pinned {dom}"); fail.append('domain')
    if float(T.get('perturb', 0.0)) != PZ[0]: fail.append('perturb'); print("  tree perturbation differs from the checker's")
    if T.get('fail') is not None or 'FAIL' in T['tokens']: fail.append('FAIL'); print("  tree contains FAIL")
    # constants and validity of the slider bounds on the window (v2's rigorous validity cover, NONTIGHT+EXT+YQGEN)
    cc = v2.CONSTS
    const_ok = (cc['sturm_roots_P_t_in_[3/8,1/2]'] == 1 and cc['theta_m bracket certified (g(A)<0<g(B))'] and
                cc['f(theta_m) > FMIN_LB'] and cc['HALFPI_DN < pi/2 < HALFPI_UP'] and cc['PHI_DOM covers [0, pi/2]'])
    print(f"  constants: U in [{U_LO!r}, {U_HI!r}] (own exact isolating interval of t0), ok={const_ok}")
    if not const_ok: fail.append('constants')
    vok, vpieces, vskip, vfirst = v2.validity_cover(WINDOW, MODE)
    print(f"  validity (VR') off_R < 1/2 on the window for all L in [f, U] and all chain shifts: {vok} "
          f"({vpieces} pieces, first failure {vfirst})")
    if not vok: fail.append('validity')
    cover_ok = (U_HI - 0.5 <= C_DOM[1]) and (C_DOM[0] <= 0.5) and PHI_DOM[0] <= 0 and PHI_DOM[1] > 1.5707963267948966
    print(f"  pose domain covers every pose of S7 in [0,U]^2: {cover_ok}")
    if not cover_ok: fail.append('pose domain')
    tokens = [] if 'FAIL' in T['tokens'] else T['tokens']
    try:
        B, certs, nsplit = replay(tokens, dom)
    except Exception as e:
        print("  REPLAY ERROR", e); fail.append('replay'); B, certs, nsplit = np.zeros((0, 4, 2)), [], 0
    nleaves = len(certs)
    print(f"  replay: {nsplit} splits, {nleaves} leaves, {nsplit + nleaves} nodes (json {T.get('nodes')}); "
          f"leaves = splits + 1: {nleaves == nsplit + 1}")
    if T.get('nodes') != nsplit + nleaves or nleaves != nsplit + 1: fail.append('tree shape / node count')
    kinds = {}
    for c in certs:
        k = c if isinstance(c, str) else 'K%d%s' % (c[1], 'w' if c[6] else '')
        kinds[k] = kinds.get(k, 0) + 1
    print(f"  leaf types {kinds} (json {T.get('leaves')})")
    if kinds != T.get('leaves'): fail.append('leaf counts')
    vol = float(np.prod(B[:, :, 1] - B[:, :, 0], axis=1).sum()) if nleaves else 0.0
    dvol = float(np.prod([hi - lo for lo, hi in dom]))
    print(f"  volume(leaves)/volume(domain) = {vol/dvol:.15f}")
    ok, nsub = verify_all(B, certs, maxdepth=a.maxdepth) if nleaves else (np.zeros(0, bool), np.zeros(0))
    nd = int((ok & (nsub == 0)).sum()); ns = int((ok & (nsub > 0)).sum()); nf = int((~ok).sum())
    print(f"  leaves verified directly {nd}, after checker-side subdivision {ns}, FAILED {nf}")
    if nf:
        fail.append(f'{nf} leaves failed')
        for i in np.nonzero(~ok)[0][:5]:
            c = certs[i]
            print("    FAILED leaf", B[i].tolist(), c if isinstance(c, str) else c[:6])
    okall = not fail
    wall = time.time() - t0; cpu = time.process_time() - cpu0
    print(f"  mpmath.iv trig evaluations {v2.TRIG.n_eval}; wall {wall:.1f} s, cpu {cpu:.1f} s")
    print(("WINDOW TREE VERIFIED" if okall else "WINDOW TREE VERIFICATION FAILED: " + "; ".join(fail))
          + ("   [CONTROL RUN]" if a.control else ''))
    if a.summary:
        json.dump(dict(file=a.json, sha256=h, theta=th, ok=okall, fail=fail, nodes=nsplit + nleaves, leaves=nleaves,
                       kinds=kinds, direct=nd, after_subdivision=ns, failed=nf, wall_s=round(wall, 1),
                       cpu_s=round(cpu, 1), validity=dict(ok=bool(vok), pieces=vpieces)),
                  open(a.summary, 'w'), indent=1)
    return 0 if okall else 1

if __name__ == '__main__':
    sys.exit(main())
