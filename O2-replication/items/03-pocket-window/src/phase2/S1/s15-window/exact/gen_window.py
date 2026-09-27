"""p2-s15-window: rigorous branch-and-bound GENERATOR (python-flint arb, ball arithmetic) for the open window
theta in [0.45, 0.65] rad of the non-tight pocket theorem (pocket_theorem_v2.tex, Theorem nontight).

Claim certified (Lemma WIN in window_lemma.tex):
  For every theta in [TH_LO, TH_HI], every pose z = (phi, cx, cy) in [-0.001, 1.5708] x [0.5, 4.2]^2 and every
  ordered chain slack triple 0 <= a <= b <= d <= Sigma(theta) = (U - f(theta))(cos theta + sin theta),
  the unit square S7(phi, cx, cy) is NOT relaxed-feasible at L = U, where
      u3 = u3t + a, u8 = u3t + 1 + b, u0 = u3t + 2 + d,   u3t = u.(1,2) + 1/2,
  and the relaxation is the one of Theorem nontight for theta < 0.65 (YQGEN = EXT = NONTIGHT = 1):
      container [0,U]^2;  O1 = [0,1]x[U-1,U];  O15 = [0,1]x(-inf, Yq_gen(u3)];  O10 = [Xr_cl(u0), inf)x[U-1, inf);
      H_k = {|u.z - u_k| <= 1/2, v.z <= P_k + 1/2} (k = 3, 8, 0);  BL = {u.z <= u3 - 1/2};  BH = {u.z >= u0 + 1/2}.

Tree: bisection over the 4 pose dimensions (theta, phi, cx, cy) only.  The chain slacks are NOT tree
dimensions; they are eliminated inside each leaf by the SLACK-CELL certificate 'K':
  the slack range [0, S] (S = dyadic float >= sup of Sigma over the theta-box) is cut into N equal pieces;
  for each piece of each slack variable the certificate names an obstacle that overlaps S7 for ALL poses of
  the box and ALL slack values of the piece  (a: H3, BL, O15 ; b: H8 ; d: H0, BH, O10);
  every cell (i <= j <= k) of the ordered slack set that is not covered through its a-, b- or d-piece is
  certified by the E1-branch certificate W on that cell (Lemmas branch, lp of pocket_theorem_v2.tex).
  Cells with i > j or j > k need no certificate: their points with a <= b <= d lie in cells with i <= j <= k.
Other leaf types: 'C' (S7 leaves [0,U]^2 for all poses of the box), 'O1' (S7 overlaps S1 = O1).

Enclosures: all theta-only quantities (u3t, P3, P8, P0, Yq_face, Xr_face, off_Q(0), x(V1)(0)) by the mean-value
form on the theta-box intersected with the naive form; all SAT tests in coordinates RELATIVE to the centre of
S7 (obstacle offsets anchored at the chain / strut reference points, mean-value form in theta).

Token list (DFS preorder): int k = bisect pose dimension k at the float midpoint (lo+hi)/2;
'C' / 'O1' = leaf; ['K', N, S, codesA, codesB, codesD, [cells]] = slack-cell leaf, codes are strings of
length N over {'3','L','Q','-'} (a), {'8','-'} (b), {'0','H','R','-'} (d); cells = i*N*N + j*N + k.
Usage: python gen_window.py OUT.json TH_LO TH_HI [MAXN]
"""
import sys, os, json, time, math, hashlib
from fractions import Fraction as Fr
from flint import arb, ctx
ctx.prec = 80

HALF = arb(1)/2
BIGT = 8                                   # truncation of unbounded obstacles (subsets)
PERTURB = float(os.environ.get('PERTURB', '0'))   # negative controls only: shift of P3, P8, P0
NLEVELS = [int(x) for x in os.environ.get('NLEVELS', '1,4,16').split(',')]
WTH = float(os.environ.get('WTH', '3.0'))  # split weight of theta (lever arm of the obstacles)
WPH = float(os.environ.get('WPH', '1.0'))  # split weight of phi
USE_W = os.environ.get('USE_W', '1') == '1'
PI2_DN = arb('1.5707963')                  # < pi/2

# ---------------------------------------------------------------- exact constants
P_T = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
def _horner(coef, x):
    r = 0
    for a in coef: r = r*x + a
    return r
def _t0_bracket(bits=200):
    lo, hi = Fr(3, 8), Fr(1, 2)
    flo = _horner(P_T, lo)
    assert flo*_horner(P_T, hi) < 0
    for _ in range(bits):
        m = (lo + hi)/2; fm = _horner(P_T, m)
        assert fm != 0
        if (fm < 0) == (flo < 0): lo, flo = m, fm
        else: hi = m
    return lo, hi
_tlo, _thi = _t0_bracket()
_T = (arb(_tlo.numerator)/_tlo.denominator).union(arb(_thi.numerator)/_thi.denominator)
U_ARB = (_T + 1)*(_T + 5)/(1 + 2*_T - _T*_T)
assert U_ARB > arb('4.6755300936') and U_ARB < arb('4.6755300937')

def I(lo, hi):
    return arb(lo).union(arb(hi))

def cs_mono(lo, hi):
    """cos, sin on [lo, hi] inside [0, pi/2): cos decreasing, sin increasing (endpoint evaluation)."""
    assert 0 <= lo <= hi <= 1.5707963267948966
    c = arb(hi).cos().union(arb(lo).cos())
    s = arb(lo).sin().union(arb(hi).sin())
    return c, s

def cs_gen(lo, hi):
    """cos, sin on [lo, hi]: monotone endpoint evaluation inside [0, pi/2), ball evaluation otherwise."""
    if 0 <= lo and hi <= 1.5707963267948966:
        return cs_mono(lo, hi)
    x = I(lo, hi)
    return x.cos(), x.sin()

TH_M = arb.pi()/4 - (1/(3*arb(2).sqrt())).asin()       # unique critical point of f on (0, pi/2)
def _f(x):
    c, s = x.cos(), x.sin()
    return (3 + 2*c + 3*s)/(c + s)
F_MIN = _f(TH_M)
def f_box(lo, hi):
    """enclosure of f = (3+2c+3s)/(c+s) on [lo, hi]; f decreasing below TH_M, increasing above."""
    out = _f(arb(lo)).union(_f(arb(hi)))
    if not ((arb(hi) < TH_M) or (arb(lo) > TH_M)):
        out = out.union(F_MIN)
    return out

def dyadic_up(x_arb, q=2**24):
    """dyadic float S = m/q (m integer) with S > every element of x_arb."""
    m = math.ceil((float(x_arb.mid()) + float(x_arb.rad()))*q) + 2
    S = m/q
    assert arb(S) > x_arb
    return S

def narrower(x, y):
    """x, y rigorous enclosures of the same quantity: return the one with the smaller radius."""
    return x if x.rad() <= y.rad() else y

# ---------------------------------------------------------------- per-theta-box data (slack independent)
def _theta_funcs(c, s, L, pz):
    u3t = c + 2*s + HALF
    P3 = -s*(L - 2) + c + arb(3)/2 + pz
    P8 = -s*(L - 1) + 2*c + arb(3)/2 + pz
    P0 = -s*L + 2*c + (c + s)**2/2 + 1 + pz
    Yq = 1 + (P3 + HALF + s)/c
    Xr = (c*(L - 1) - P0 - HALF)/s - 1
    gq = c + s*(Yq - 1) - u3t                 # off_Q at a = 0
    gx = c*(u3t + 2) - s*P0 - (c + s)/2       # x(V1(S0(P0))) at d = 0
    return dict(u3t=u3t, P3=P3, P8=P8, P0=P0, Yq_face=Yq, Xr_face=Xr, gq=gq, gx=gx)

def _theta_derivs(c, s, L, F):
    """d/dtheta of _theta_funcs (c' = -s, s' = c), evaluated with box enclosures F."""
    du3t = -s + 2*c
    dP3 = -c*(L - 2) - s
    dP8 = -c*(L - 1) - 2*s
    dP0 = -c*L - 2*s + (c + s)*(c - s)
    dYq = ((dP3 + c)*c + (F['P3'] + HALF + s)*s)/(c*c)
    dXr = ((-s*(L - 1) - dP0)*s - (c*(L - 1) - F['P0'] - HALF)*c)/(s*s)
    dgq = -s + c*(F['Yq_face'] - 1) + s*dYq - du3t
    dgx = -s*(F['u3t'] + 2) + c*du3t - c*F['P0'] - s*dP0 + (s - c)/2
    return dict(u3t=du3t, P3=dP3, P8=dP8, P0=dP0, Yq_face=dYq, Xr_face=dXr, gq=dgq, gx=dgx)

THCACHE = {}
def theta_data(tlo, thi):
    key = (tlo, thi)
    if key in THCACHE: return THCACHE[key]
    c, s = cs_mono(tlo, thi)
    L = U_ARB
    pz = arb(PERTURB)
    Fb = _theta_funcs(c, s, L, pz)
    m = (tlo + thi)/2
    am = arb(m); cm, sm = am.cos(), am.sin()
    Fm = _theta_funcs(cm, sm, L, pz)
    dF = _theta_derivs(c, s, L, Fb)
    D = (arb(tlo) - am).union(arb(thi) - am)
    F = {k: narrower(Fb[k], Fm[k] + dF[k]*D) for k in Fb}
    f = f_box(tlo, thi)
    Sig = (L - f)*(c + s)
    S = dyadic_up(Sig)
    d = dict(c=c, s=s, L=L, f=f, S=S, tlo=tlo, thi=thi, cm=cm, sm=sm, D=D, pz=pz)
    d.update(F)
    if len(THCACHE) > 200000: THCACHE.clear()
    THCACHE[key] = d
    return d

def yq_gen(d, sa):
    """enclosure (or lower bound) of Yq_gen at u3 = u3t + a, a in sa (Remark yqgen).  tq = off_Q + 1/2 = gq + 1/2 - a.
    0 < tq <= 1 certainly: Yq_gen = max(3, Yq_face) (m_Q is the face point (1, Yq_face - 1));
    only tq > 0 certain: max(3, 1 + y(V1(S3(P3))) + min(1,tq) s);  otherwise the lower bound 3."""
    tq = d['gq'] + HALF - sa
    if tq > 0:
        if tq - 1 < 0:
            return d['Yq_face'].max(arb(3))
        c, s = d['c'], d['s']
        yV1 = s*(d['u3t'] + sa) + c*d['P3'] + (c - s)/2
        return (1 + yV1 + tq.min(arb(1))*s).max(arb(3))
    return arb(3)

def xr_cl(d, sd):
    """Xr_cl at u0 = u3t + 2 + d, d in sd: max(Xr_face, x(V1(S0(P0))) - 1) with x(V1) = gx + c d (Remark clamp)."""
    return d['Xr_face'].max(d['gx'] + d['c']*sd - 1)

# ---------------------------------------------------------------- pose data (relative coordinates)
class Pose: pass
def _mv(val_m, der_box, D):
    return val_m + der_box*D

def pose_data(box, d):
    (tl, th_), (pl, ph), (xl, xh), (yl, yh) = box
    P = Pose()
    P.cp, P.sp = cs_gen(pl, ph)
    P.cx, P.cy = I(xl, xh), I(yl, yh)
    P.dphi_lo = arb(pl) - arb(th_); P.dphi_hi = arb(ph) - arb(tl)
    dphi = P.dphi_lo.union(P.dphi_hi)
    kap, sig = dphi.cos(), dphi.sin()                  # kap = u.e1' = v.e2', sig = v.e1' = -u.e2'
    # tighter: kap, sig via monotonicity if phi - theta stays in (-pi/2, pi/2) (cos unimodal, sin increasing)
    P.kap, P.sig = kap, sig
    P.habs = (P.cp.abs_upper().union(P.cp.abs_lower()) + P.sp.abs_upper().union(P.sp.abs_lower()))/2
    P.huv = (kap.abs_upper().union(kap.abs_lower()) + sig.abs_upper().union(sig.abs_lower()))/2
    c, s, cm, sm, D, L, pz = d['c'], d['s'], d['cm'], d['sm'], d['D'], d['L'], d['pz']
    cx, cy = P.cx, P.cy
    # Ru = u.(C - (1,2)) - 1/2 = p_u - u3t ; mean-value form in theta (C-box as intervals)
    Ru_b = c*(cx - 1) + s*(cy - 2) - HALF
    Ru_m = cm*(cx - 1) + sm*(cy - 2) - HALF
    P.Ru = narrower(Ru_b, _mv(Ru_m, -s*(cx - 1) + c*(cy - 2), D))
    # Rv_k = p_v - P_k
    def rv(x0, y0, extra_m, extra_b, dextra):
        vb = -s*(cx - x0) + c*(cy - y0) - extra_b
        vm = -sm*(cx - x0) + cm*(cy - y0) - extra_m
        dv = -c*(cx - x0) - s*(cy - y0) - dextra
        return narrower(vb, _mv(vm, dv, D))
    P.Rv3 = rv(L - 2, 1, arb(3)/2 + pz, arb(3)/2 + pz, arb(0))
    P.Rv8 = rv(L - 1, 2, arb(3)/2 + pz, arb(3)/2 + pz, arb(0))
    P.Rv0 = rv(L, 2, (cm + sm)**2/2 + 1 + pz, (c + s)**2/2 + 1 + pz, (c + s)*(c - s))
    return P

# ---------------------------------------------------------------- SAT in relative coordinates
def _ov4(h, lo, hi):
    """projections [-h, h] (S7, relative) and [lo, hi] overlap strictly."""
    return bool((h - lo > 0) and (hi + h > 0))

def _ov_axis_corners(proj):
    """S7's own axis: S7 extent [-1/2, 1/2]; obstacle corner projections proj (list)."""
    return any(HALF - q > 0 for q in proj) and any(q + HALF > 0 for q in proj)

def ov_xy(P, x1, x2, y1, y2):
    """rectangle [x1,x2]x[y1,y2] given RELATIVE to the centre of S7 (dx = x - cx, dy = y - cy)."""
    if not (_ov4(P.habs, x1, x2) and _ov4(P.habs, y1, y2)):
        return False
    cp, sp = P.cp, P.sp
    if not _ov_axis_corners([x*cp + y*sp for x in (x1, x2) for y in (y1, y2)]):
        return False
    return _ov_axis_corners([y*cp - x*sp for x in (x1, x2) for y in (y1, y2)])

def ov_uv(P, a1, a2, b1, b2):
    """rectangle [a1,a2]x[b1,b2] in (u,v) coordinates RELATIVE to the centre of S7."""
    if not (_ov4(P.huv, a1, a2) and _ov4(P.huv, b1, b2)):
        return False
    k, g = P.kap, P.sig
    if not _ov_axis_corners([a*k + b*g for a in (a1, a2) for b in (b1, b2)]):   # e1' = kap u + sig v
        return False
    return _ov_axis_corners([-a*g + b*k for a in (a1, a2) for b in (b1, b2)])   # e2' = -sig u + kap v

def container_out(P, d):
    h = P.habs; L = d['L']
    return bool((P.cx - h < 0) or (P.cy - h < 0) or (P.cx + h - L > 0) or (P.cy + h - L > 0))

def ov_O1(P, d):
    L = d['L']
    return ov_xy(P, -P.cx, 1 - P.cx, L - 1 - P.cy, L - P.cy)
def ov_O15(P, d, Yq):
    return ov_xy(P, -P.cx, 1 - P.cx, -2 - P.cy, Yq - P.cy)
def ov_O10(P, d, Xr):
    L = d['L']
    return ov_xy(P, Xr - P.cx, L + 2 - P.cx, L - 1 - P.cy, L + 2 - P.cy)
def ov_H(P, uoff, Rv):
    """H_k with u_k - u3t = uoff (interval, incl. slack), relative v-top = P_k + 1/2 - p_v = 1/2 - Rv."""
    du = uoff - P.Ru                                   # u_k - p_u  (p_u = u3t + Ru)
    top = HALF - Rv
    return ov_uv(P, du - HALF, du + HALF, top - BIGT, top)
# ---------------------------------------------------------------- per-piece covers
def cover_a(P, d, sl):
    if ov_H(P, sl, P.Rv3): return '3'
    if ov_uv(P, sl - HALF - P.Ru - BIGT, sl - HALF - P.Ru, arb(-2), arb(2)): return 'L'
    if ov_O15(P, d, yq_gen(d, sl)): return 'Q'
    return '-'
def cover_b(P, d, sl):
    if ov_H(P, 1 + sl, P.Rv8): return '8'
    return '-'
def cover_d(P, d, sl):
    if ov_H(P, 2 + sl, P.Rv0): return '0'
    a1 = 2 + sl + HALF - P.Ru
    if ov_uv(P, a1, a1 + BIGT, arb(-2), arb(2)): return 'H'
    if ov_O10(P, d, xr_cl(d, sl)): return 'R'
    return '-'

def w_cell(P, d, sa, sb, sd):
    """E1-branch certificate on a slack cell (Lemmas branch, lp): phi - theta in (-pi/2, 0), branch conditions
    (BV) for all parameters, and W1 < 0 or W2 < 0."""
    if not ((P.dphi_hi < 0) and (P.dphi_lo + PI2_DN > 0)):
        return False
    L = d['L']
    Yq = yq_gen(d, sa)
    Xr = xr_cl(d, sd)
    cp, sp, cx, cy = P.cp, P.sp, P.cx, P.cy
    PCx, PCy = 1 - cx, L - 1 - cy
    QCy = Yq - cy
    RCx = Xr - cx
    a1 = cp*PCx + sp*PCy; a2 = cp*PCy - sp*PCx
    if not ((HALF - a1 > 0) and (HALF + a1 > 0) and (a2 + HALF > 0)): return False
    b1 = cp*PCx + sp*QCy; b2 = cp*QCy - sp*PCx
    if not ((HALF - b2 > 0) and (HALF + b2 > 0) and (HALF - b1 > 0)): return False
    r1 = cp*RCx + sp*PCy; r2 = cp*PCy - sp*RCx
    if not ((HALF - r2 > 0) and (HALF + r2 > 0) and (r1 + HALF > 0)): return False
    du = P.Ru + (P.kap + P.sig)/2 - 1 - sb       # u.V3 - u8
    if not ((HALF - du > 0) and (HALF + du > 0)): return False
    alo = cp + sp*Yq + HALF
    ahi = cp*Xr + sp*(L - 1) - HALF
    bhi = -sp + cp*(L - 1) - HALF
    W1 = ahi - alo
    if W1 < 0: return True
    W2 = P.sig*(alo + HALF) + P.kap*(bhi - HALF) - d['P8'] - HALF
    return bool(W2 < 0)

def w_branch(P, d, sa, sb, sd):
    """(split heuristic only) branch conditions hold on the cell."""
    if not ((P.dphi_hi < 0) and (P.dphi_lo + PI2_DN > 0)):
        return False
    L = d['L']; Yq = yq_gen(d, sa); Xr = xr_cl(d, sd)
    cp, sp, cx, cy = P.cp, P.sp, P.cx, P.cy
    PCx, PCy = 1 - cx, L - 1 - cy
    a1 = cp*PCx + sp*PCy; a2 = cp*PCy - sp*PCx
    b1 = cp*PCx + sp*(Yq - cy); b2 = cp*(Yq - cy) - sp*PCx
    r1 = cp*(Xr - cx) + sp*PCy; r2 = cp*PCy - sp*(Xr - cx)
    du = P.Ru + (P.kap + P.sig)/2 - 1 - sb
    return bool((HALF - a1 > 0) and (HALF + a1 > 0) and (a2 + HALF > 0) and (HALF - b2 > 0) and (HALF + b2 > 0)
                and (HALF - b1 > 0) and (HALF - r2 > 0) and (HALF + r2 > 0) and (r1 + HALF > 0)
                and (HALF - du > 0) and (HALF + du > 0))

# ---------------------------------------------------------------- leaf certificate
STATS = dict(wtried=0, wok=0)
LAST_BRANCH = [False]

def piece(S, N, i):
    return I(S*i/N, S*(i + 1)/N)            # S dyadic (24 fractional bits), N a power of 2: exact floats

def box_cert(box):
    LAST_BRANCH[0] = False
    d = theta_data(box[0][0], box[0][1])
    P = pose_data(box, d)
    if container_out(P, d):
        return 'C'
    if ov_O1(P, d):
        return 'O1'
    S = d['S']
    prevA = prevB = prevD = None
    for N in NLEVELS:
        A = []; B = []; D = []
        for i in range(N):
            sl = piece(S, N, i)
            pa = prevA[i*len(prevA)//N] if prevA is not None else '-'
            A.append(pa if pa != '-' else cover_a(P, d, sl))
            pb = prevB[i*len(prevB)//N] if prevB is not None else '-'
            B.append(pb if pb != '-' else cover_b(P, d, sl))
            pd = prevD[i*len(prevD)//N] if prevD is not None else '-'
            D.append(pd if pd != '-' else cover_d(P, d, sl))
        if all(x != '-' for x in A) or all(x != '-' for x in B) or all(x != '-' for x in D):
            return ['K', N, S, ''.join(A), ''.join(B), ''.join(D), []]
        cells = []; ok = True
        for i in range(N):
            if A[i] != '-': continue
            for j in range(i, N):
                if B[j] != '-': continue
                for k in range(j, N):
                    if D[k] != '-': continue
                    STATS['wtried'] += 1
                    if USE_W and w_cell(P, d, piece(S, N, i), piece(S, N, j), piece(S, N, k)):
                        STATS['wok'] += 1
                        cells.append(i*N*N + j*N + k)
                    else:
                        ok = False
                        if N == NLEVELS[0] and w_branch(P, d, piece(S, N, i), piece(S, N, j), piece(S, N, k)):
                            LAST_BRANCH[0] = True
                        break
                if not ok: break
            if not ok: break
        if ok:
            return ['K', N, S, ''.join(A), ''.join(B), ''.join(D), cells]
        prevA, prevB, prevD = A, B, D
    return None

# ---------------------------------------------------------------- DFS
def run(domain, max_nodes, log_every=100000, min_width=1e-9, logf=None):
    tokens = []; stack = [tuple(domain)]
    nodes = 0; leaves = {}; t0 = time.time(); fail = None
    W = (WTH, WPH, 1.0, 1.0)
    while stack:
        box = stack.pop(); nodes += 1
        cert = box_cert(box)
        if cert is not None:
            tokens.append(cert)
            key = cert if isinstance(cert, str) else 'K%d%s' % (cert[1], 'w' if cert[6] else '')
            leaves[key] = leaves.get(key, 0) + 1
        else:
            widths = [(box[k][1] - box[k][0])*W[k] for k in range(4)]
            if LAST_BRANCH[0] and max(widths[0], widths[1]) > 1e-7:
                k = 0 if widths[0] >= widths[1] else 1      # E1 branch: W depends on (theta, phi) only
            else:
                k = max(range(4), key=lambda j: widths[j])
            if widths[k] < min_width or nodes > max_nodes:
                fail = box; tokens.append('FAIL'); break
            lo, hi = box[k]; m = (lo + hi)/2
            left = list(box); right = list(box); left[k] = (lo, m); right[k] = (m, hi)
            tokens.append(k)
            stack.append(tuple(right)); stack.append(tuple(left))
        if nodes % log_every == 0:
            print(f"  nodes {nodes} stack {len(stack)} leaves {leaves} W {STATS} t={time.time()-t0:.0f}s "
                  f"box={[tuple(round(x, 5) for x in b) for b in box]}", flush=True)
    return tokens, leaves, nodes, fail, time.time() - t0

if __name__ == "__main__":
    out = sys.argv[1]; TH_LO = float(sys.argv[2]); TH_HI = float(sys.argv[3])
    MAXN = int(sys.argv[4]) if len(sys.argv) > 4 else 5_000_000
    domain = [(TH_LO, TH_HI), (-0.001, 1.5708), (0.5, 4.2), (0.5, 4.2)]
    if len(sys.argv) > 10:   # optional pose sub-box (diagnostics / negative controls only)
        domain[1] = (float(sys.argv[5]), float(sys.argv[6]))
        domain[2] = (float(sys.argv[7]), float(sys.argv[8])); domain[3] = (float(sys.argv[9]), float(sys.argv[10]))
    print("domain", domain, "NLEVELS", NLEVELS, "WTH", WTH, "WPH", WPH, "PERTURB", PERTURB, "USE_W", USE_W, flush=True)
    tokens, leaves, nodes, fail, dt = run(domain, MAXN)
    res = dict(kind='s15-window', domain=domain, nlevels=NLEVELS, perturb=PERTURB, use_w=USE_W, prec=ctx.prec,
               bigt=BIGT, wth=WTH, wph=WPH, nodes=nodes, leaves=leaves, fail=fail, seconds=dt, wstats=STATS,
               tokens=tokens)
    s = json.dumps(res)
    open(out, 'w').write(s)
    print("nodes", nodes, "leaves", leaves, "W", STATS, "fail", fail, "time %.1fs" % dt)
    print("sha256", hashlib.sha256(s.encode()).hexdigest())
    sys.exit(0 if fail is None else 2)
