"""rv_geom.py -- reviewer's OWN geometry of the window relaxation R(theta; a, b, d) of window_lemma.tex,
written from the tex definitions only (Definition R, Remarks 5/6 of v2 in their DIRECT form, Lemma Wcell).

Independence from the objects under review:
  * absolute coordinates (generator: relative to the centre of S7; check_window: relative; v2abs: absolute
    but with v2's code);
  * NO mean-value forms, NO hand or AD derivatives: plain interval evaluation on a sub-box, made sharp by
    adaptive bisection in the driver (rv_spot.py);
  * Y^gen and X^cl in their DIRECT definitional form (m_Q = V1 + min(1,t_Q) u, m = V1 + max(0, off_R + 1/2) u),
    NOT through the identities of Lemma ident (so the identities are tested, not assumed) -- an option
    USE_IDENT switches to the identities for comparison;
  * U from the exact rational isolating interval stored in phase1/shared/e1_exact.json (not from an own
    Sturm/bisection code, not from the checkers' constants);
  * arithmetic: python-flint arb balls (rigorous). The generator also uses arb; the ball library is the only
    shared component.  A float mode (plain Python floats) of the same code is used for validation at E1.

Conventions (v2 Section 1): u = (c, s), v = (-s, c), c = cos theta, s = sin theta; square at angle theta with
centre C is {z : |u.(z-C)| <= 1/2, |v.(z-C)| <= 1/2}; S7 has angle phi, e1' = (cos phi, sin phi),
e2' = (-sin phi, cos phi); V3 = C + (e1' - e2')/2.
"""
import json, os
from fractions import Fraction as Fr
from flint import arb, ctx
ctx.prec = 100

HERE = os.path.dirname(os.path.abspath(__file__))
E1 = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'))
_ulo, _uhi = (Fr(x) for x in E1['U_isolating_interval'])
assert Fr('4.6755') < _ulo < _uhi < Fr('4.6756')
U_ARB = (arb(_ulo.numerator)/arb(_ulo.denominator)).union(arb(_uhi.numerator)/arb(_uhi.denominator))
U_FLOAT = float((_ulo + _uhi)/2)
USE_IDENT = [False]
TRUNC = 8

# ---------------------------------------------------------------- generic helpers (arb or float)
def is_arb(x): return isinstance(x, arb)
def I(lo, hi): return arb(lo).union(arb(hi))
def iabs(x):
    if is_arb(x): return x.abs_lower().union(x.abs_upper())
    return abs(x)
def imax(x, y):
    if is_arb(x) or is_arb(y): return arb(x).max(arb(y))
    return max(x, y)
def imin(x, y):
    if is_arb(x) or is_arb(y): return arb(x).min(arb(y))
    return min(x, y)
def certain_pos(x):
    """x > 0 for every value of the ball (float: plain comparison)."""
    return bool(x > 0)
def certain_neg(x):
    return bool(x < 0)
def cossin(x):
    if is_arb(x): return x.cos(), x.sin()
    import math
    return math.cos(x), math.sin(x)

# ---------------------------------------------------------------- the relaxation's data
def relax_data(theta, L, a, b, d, pz=0):
    """all obstacle parameters of R(theta; a, b, d) at side L (Definition R; v2 Section 4 and Remarks 5, 6).
    pz: perturbation of the strut bounds (negative controls only)."""
    c, s = cossin(theta)
    half = arb(1)/2 if is_arb(c) else 0.5
    one = arb(1) if is_arb(c) else 1.0
    u3t = c + 2*s + half                           # u.(1,2) + 1/2
    u3 = u3t + a; u8 = u3t + 1 + b; u0 = u3t + 2 + d
    P3 = -s*(L - 2) + c + 3*half + pz              # v.K12 + 3/2, K12 = (L-2, 1)
    P8 = -s*(L - 1) + 2*c + 3*half + pz            # v.K16 + 3/2, K16 = (L-1, 2)
    P0 = -s*L + 2*c + (c + s)**2*half + one + pz   # v.(L,2) + (c+s)^2/2 + 1
    Yq = 1 + (P3 + half + s)/c                     # face point q = (1, Yq - 1) on v.z = P3 + 1/2
    Xr = (c*(L - 1) - P0 - half)/s - 1             # face point r = (Xr + 1, L - 1) on v.z = P0 + 1/2
    # general Y (v2 Remark yqgen, direct form): t_Q = off_Q + 1/2, off_Q = u.(1, Yq-1) - u3
    tQ = c + s*(Yq - 1) - u3 + half
    # V1(S3(P3)) = u3 u + P3 v + (-u + v)/2 ; y(V1) = u3 s + P3 c + (c - s)/2
    yV1 = u3*s + P3*c + (c - s)*half
    if USE_IDENT[0] and certain_pos(tQ) and certain_neg(tQ - 1):
        Ygen = imax(3*one, Yq)
    elif certain_pos(tQ):
        Ygen = imax(3*one, 1 + yV1 + imin(one, tQ)*s)
    else:
        Ygen = 3*one                               # lower bound (S15 above S6); valid in every case
    # clamped X (v2 Remark clamp, direct form): off_R = u.(Xr+1, L-1) - u0; m = V1(S0(P0)) + max(0, off_R+1/2) u
    offR = c*(Xr + 1) + s*(L - 1) - u0
    xV1 = u0*c - P0*s - (c + s)*half               # x(V1(S0(P0)))
    if USE_IDENT[0]:
        Xcl = imax(Xr, xV1 - 1)
    else:
        Xcl = xV1 + imax(0*one, offR + half)*c - 1
    return dict(c=c, s=s, L=L, u3=u3, u8=u8, u0=u0, P3=P3, P8=P8, P0=P0, Yq=Yq, Xr=Xr, tQ=tQ, Ygen=Ygen,
                offR=offR, Xcl=Xcl, half=half, one=one)

def relax_data_refined(theta, L, a, b, d, pz=0, K=1):
    """arb mode only: the theta-only quantities are enclosed as the union over K equal sub-intervals of the
    theta ball (derivative-free sharpening of the plain interval evaluation; no mean-value form).  The slack
    intervals a, b, d are kept whole.  Every returned entry is the union of the per-piece entries, hence a valid
    enclosure over the whole ball."""
    if K <= 1 or not is_arb(theta):
        return relax_data(theta, L, a, b, d, pz)
    lo, hi = theta.lower(), theta.upper()
    out = None
    for i in range(K):
        piece = (lo + (hi - lo)*i/K).union(lo + (hi - lo)*(i + 1)/K)
        Di = relax_data(piece, L, a, b, d, pz)
        if out is None:
            out = dict(Di)
        else:
            for k, v in Di.items():
                if is_arb(v): out[k] = out[k].union(v)
    return out

def pose_data(phi, cx, cy, theta_c, theta_s):
    cp, sp = cossin(phi)
    half = arb(1)/2 if is_arb(cp) else 0.5
    kap = cp*theta_c + sp*theta_s                  # cos(phi - theta) = u.e1' = v.e2'
    sig = sp*theta_c - cp*theta_s                  # sin(phi - theta) = v.e1' = -u.e2'
    return dict(cp=cp, sp=sp, cx=cx, cy=cy, kap=kap, sig=sig, half=half)

# ---------------------------------------------------------------- SAT overlap expressions (absolute coordinates)
def sat_exprs(rect, frame, D, P):
    """rect = (x1, x2, y1, y2): rectangle in frame 'xy' (axes (1,0),(0,1)) or 'uv' (axes u, v), ABSOLUTE coordinates.
    Returns a list of expressions that must ALL be > 0 for the interiors of S7 and the rectangle to meet
    (separating-axis theorem, strict overlap of the projections on the 4 edge normals).
    Also returned: the non-emptiness expressions x2 - x1 > 0, y2 - y1 > 0."""
    x1, x2, y1, y2 = rect
    cp, sp, cx, cy, half = P['cp'], P['sp'], P['cx'], P['cy'], P['half']
    if frame == 'xy':
        n1e1, n2e1 = cp, sp                       # (1,0).e1', (0,1).e1'
        n1e2, n2e2 = -sp, cp                      # (1,0).e2', (0,1).e2'
        p1, p2 = cx, cy                           # C on the axes
    else:
        c, s = D['c'], D['s']
        n1e1, n2e1 = P['kap'], P['sig']           # u.e1', v.e1'
        n1e2, n2e2 = -P['sig'], P['kap']          # u.e2', v.e2'
        p1 = c*cx + s*cy; p2 = -s*cx + c*cy       # u.C, v.C
    ex = [x2 - x1, y2 - y1]
    # obstacle axes: S7's projection is p +- h, h = (|n.e1'| + |n.e2'|)/2
    for (p, ea, eb, lo, hi) in ((p1, n1e1, n1e2, x1, x2), (p2, n2e1, n2e2, y1, y2)):
        h = (iabs(ea) + iabs(eb))*half
        ex.append(p + h - lo); ex.append(hi - (p - h))
    # S7's axes e1', e2': S7's projection is C.e +- 1/2; obstacle corners (x - p1)*(n1.e) + (y - p2)*(n2.e) relative
    # to the centre (p1, p2 = coordinates of C in the rectangle's frame), i.e. (corner - C).e
    for (na, nb) in ((n1e1, n2e1), (n1e2, n2e2)):
        corners = [(x - p1)*na + (y - p2)*nb for x in (x1, x2) for y in (y1, y2)]
        mn = corners[0]; mx = corners[0]
        for q in corners[1:]: mn = imin(mn, q); mx = imax(mx, q)
        ex.append(half - mn); ex.append(mx + half)
    return ex

def obstacle_rect(nm, D):
    """the obstacle nm as (frame, rectangle) in absolute coordinates; unbounded obstacles truncated to subsets."""
    L, half = D['L'], D['half']
    if nm == 'O1':  return 'xy', (0*half, 1 + 0*half, L - 1, L)
    if nm == 'O15': return 'xy', (0*half, 1 + 0*half, -2 + 0*half, D['Ygen'])
    if nm == 'O10': return 'xy', (D['Xcl'], L + 2, L - 1, L + 2)
    if nm in ('H3', 'H8', 'H0'):
        uk = D['u' + nm[1]]; top = D['P' + nm[1]] + half
        return 'uv', (uk - half, uk + half, top - TRUNC, top)
    if nm == 'BL':
        a2 = D['u3'] - half
        return 'uv', (a2 - TRUNC, a2, -TRUNC + 0*half, TRUNC + 0*half)
    if nm == 'BH':
        a1 = D['u0'] + half
        return 'uv', (a1, a1 + TRUNC, -TRUNC + 0*half, TRUNC + 0*half)
    raise KeyError(nm)

def overlap_exprs(nm, D, P):
    frame, rect = obstacle_rect(nm, D)
    return sat_exprs(rect, frame, D, P)

def container_out_exprs(D, P):
    """S7 leaves [0, L]^2 if ANY of these is > 0."""
    h = (iabs(P['cp']) + iabs(P['sp']))*P['half']
    L = D['L']; cx, cy = P['cx'], P['cy']
    return [h - cx, h - cy, cx + h - L, cy + h - L]

def w_exprs(D, P, X, Y):
    """Lemma Wcell with the point values X >= X^cl, Y <= Y^gen.  Returns (bv_exprs, W1, W2):
    all bv_exprs must be > 0 (phi - theta in (-pi/2, 0) is checked by the caller), and then relaxed-feasibility
    implies W1 >= 0 and W2 >= 0; the certificate needs W1 < 0 or W2 < 0."""
    cp, sp, cx, cy, half = P['cp'], P['sp'], P['cx'], P['cy'], P['half']
    L, P8 = D['L'], D['P8']
    Ppt = (1 + 0*half, L - 1); Qpt = (1 + 0*half, Y); Rpt = (X, L - 1)
    def e1(pt): return cp*(pt[0] - cx) + sp*(pt[1] - cy)
    def e2(pt): return -sp*(pt[0] - cx) + cp*(pt[1] - cy)
    bv = []
    bv += [half - e1(Ppt), half + e1(Ppt), e2(Ppt) + half]         # |e1'.(P-C)| < 1/2, e2'.(P-C) > -1/2
    bv += [half - e2(Qpt), half + e2(Qpt), half - e1(Qpt)]         # |e2'.(Q-C)| < 1/2, e1'.(Q-C) < 1/2
    bv += [half - e2(Rpt), half + e2(Rpt), e1(Rpt) + half]         # |e2'.(R-C)| < 1/2, e1'.(R-C) > -1/2
    V3x = cx + (cp + sp)*half; V3y = cy + (sp - cp)*half            # V3 = C + (e1' - e2')/2
    du = D['c']*V3x + D['s']*V3y - D['u8']
    bv += [half - du, half + du]                                    # |u.V3 - u8| < 1/2
    alo = cp + sp*Y + half                                          # Q.e1' + 1/2
    ahi = cp*X + sp*(L - 1) - half                                  # R.e1' - 1/2
    bhi = -sp + cp*(L - 1) - half                                   # P.e2' - 1/2
    W1 = ahi - alo
    W2 = P['sig']*(alo + half) + P['kap']*(bhi - half) - P8 - half
    return bv, W1, W2

# ---------------------------------------------------------------- float validation at E1
def validate_e1(verbose=True):
    """At E1 (theta0, phi0, C0), L = U, slacks 0: O1, O15, O10, H8 must be TANGENT (SAT margin 0 to ~1e-12),
    all other obstacles must be strictly separated (some axis expression <= 0), W1 = W2 = 0 and BV holds."""
    import math
    sq = {r['i']: r['float'] for r in E1['squares'] and [{'i': s['i'], 'float': s['float']} for s in E1['squares']]}
    cb, sb = sq[3][2], sq[3][3]; theta = math.atan2(sb, cb)
    cx, cy, c7, s7 = sq[7]; phi = math.atan2(s7, c7)
    D = relax_data(theta, U_FLOAT, 0.0, 0.0, 0.0)
    P = pose_data(phi, cx, cy, D['c'], D['s'])
    res = {}
    for nm in ('O1', 'O15', 'O10', 'H3', 'H8', 'H0', 'BL', 'BH'):
        ex = overlap_exprs(nm, D, P)
        res[nm] = min(ex[2:])                      # SAT margin (non-emptiness excluded)
    bv, W1, W2 = w_exprs(D, P, D['Xcl'], D['Ygen'])
    res['W1'] = W1; res['W2'] = W2; res['BVmin'] = min(bv)
    res['C'] = max(container_out_exprs(D, P))
    # E1's own sliders and struts (v2 Prop exact (ii)): y15 + 1/2 = Yq, x10 - 1/2 = Xr, p_k = P_k
    res['y15+1/2 - Yq'] = sq[15][1] + 0.5 - D['Yq']; res['x10-1/2 - Xr'] = sq[10][0] - 0.5 - D['Xr']
    res['Ygen - Yq'] = D['Ygen'] - D['Yq']; res['Xcl - Xr'] = D['Xcl'] - D['Xr']
    for k in (3, 8, 0):
        pk = -D['s']*sq[k][0] + D['c']*sq[k][1]
        res[f'p{k} - P{k}'] = pk - D[f'P{k}']
    res['theta'] = theta; res['phi'] = phi; res['tQ'] = D['tQ']; res['offR'] = D['offR']
    if verbose:
        for k, v in res.items(): print(f"  {k:14s} {v:+.3e}" if isinstance(v, float) else f"  {k} {v}")
    return res

if __name__ == '__main__':
    print("U_ARB", U_ARB, "U_FLOAT", U_FLOAT)
    r = validate_e1()
    tang = all(abs(r[k]) < 1e-9 for k in ('O1', 'O15', 'O10', 'H8', 'W1', 'W2'))
    sep = all(r[k] < -1e-3 for k in ('H3', 'H0', 'BL', 'BH')) and r['C'] < -1e-3 and r['BVmin'] > 0
    ident = all(abs(r[k]) < 1e-9 for k in ('y15+1/2 - Yq', 'x10-1/2 - Xr', 'Ygen - Yq', 'Xcl - Xr', 'p3 - P3', 'p8 - P8', 'p0 - P0'))
    print("E1 tangency of O1,O15,O10,H8 and W1=W2=0:", tang, "| others separated, BV holds:", sep, "| E1 identities:", ident)
    import sys; sys.exit(0 if (tang and sep and ident) else 1)
