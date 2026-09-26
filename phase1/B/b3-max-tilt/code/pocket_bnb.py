"""Rigorous branch-and-bound (python-flint arb, ball arithmetic) for the relaxed E1 pocket.

Claim certified (Lemma G in pocket_theorem.tex):
  For every z = (th, phi, cx, cy) in the domain
      D = [TH_LO, TH_HI] x [PHI_LO, PHI_HI] x [C_LO, C_HI]^2
  either z lies in the local region R_loc (handled by the local lemma, see local_lemma.py),
  or the unit square S7(phi, cx, cy) is infeasible for the relaxed pocket at block angle th
  with chain-tight L = f(th): it overlaps (interior-wise) one of the obstacles
      O1, O15, O10, H3, H8, H0, BL, BH
  or it is not contained in [0,L]^2.

Output: a replayable tree (DFS preorder list of tokens) + leaf certificates -> JSON; independently
re-checked by check_tree.py (mpmath interval arithmetic, separate code).
Usage: python pocket_bnb.py OUT.json [TH_LO TH_HI]   (angles in radians, floats)
"""
import sys, json, time, math, hashlib
from flint import arb, ctx
ctx.prec = 80

HALF = arb(1)/2
BIGT = 8     # truncation length for unbounded obstacles (subsets of the true obstacles)
import os
PERTURB_P8 = float(os.environ.get('PERTURB_P8', '0'))   # negative controls only
PERTURB_ALL = float(os.environ.get('PERTURB_ALL', '0'))  # negative controls only
USE_W = os.environ.get('USE_W', '1') == '1'
NO_RLOC = os.environ.get('NO_RLOC', '0') == '1'        # negative controls only

def I(lo, hi):
    return arb(lo).union(arb(hi))

def trig_interval(lo, hi):
    """rigorous enclosures of cos, sin on [lo,hi] (radians)."""
    if 0 <= lo and hi <= 1.5707963267948966:   # inside [0, pi/2): cos decreasing, sin increasing
        c = arb(hi).cos().union(arb(lo).cos())
        s = arb(lo).sin().union(arb(hi).sin())
        return c, s
    x = I(lo, hi)
    return x.cos(), x.sin()

EXT = os.environ.get('EXT', '0') == '1'   # extension to small angles: unimodal f, clamped X_r, cert G
YQGEN = os.environ.get('YQGEN', '0') == '1'  # general Y_q (S3 may leave the column; S15 above S6)
def _fx(x):
    c, s = x.cos(), x.sin()
    return (3 + 2*c + 3*s)/(c + s)
TH_M = arb.pi()/4 - (1/(3*arb(2).sqrt())).asin()   # unique critical point of f on (0, pi/2)
F_MIN = _fx(TH_M)
def f_chain_endpoints(lo, hi):
    """enclosure of L = f(th) on [lo,hi]: f' has numerator 1+3(s-c), negative below TH_M, positive above,
    so f is monotone on each side of TH_M (unimodal)."""
    if not EXT:
        assert lo >= 0.5476
    fa, fb = _fx(arb(lo)), _fx(arb(hi))
    out = fa.union(fb)
    if not ((arb(hi) < TH_M) or (arb(lo) > TH_M)):
        out = out.union(F_MIN)
    return out

NONTIGHT = os.environ.get('NONTIGHT', '0') == '1'
def _U_arb():
    from e1exact import isolate
    lo, hi = isolate(bits=200)
    T = (arb(lo.numerator)/lo.denominator).union(arb(hi.numerator)/hi.denominator)
    return (T + 1)*(T + 5)/(1 + 2*T - T*T)
U_ARB = _U_arb()

SLACKDIMS = os.environ.get('SLACKDIMS', '0') == '1'   # chain slacks sigma_i = tau_i * Sigma as B&B dims
def pocket_data(thlo, thhi, tau=None):
    c, s = trig_interval(thlo, thhi)
    if NONTIGHT and tau is not None:
        L = U_ARB
        Lf = f_chain_endpoints(thlo, thhi)
        Sig = (U_ARB - Lf)*(c + s)
        lo_, hi_ = Sig.lower(), Sig.upper()
        Sp = (lo_ if lo_ > 0 else arb(0)).union(hi_ if hi_ > 0 else arb(0))   # Sigma^+ enclosure
        t1, t2, t3 = (I(a, b) for (a, b) in tau)
        u3m = c + 2*s + HALF
        u3 = u3m + t1*Sp; u8 = u3m + 1 + (t1 + t2)*Sp; u0 = u3m + 2 + (t1 + t2 + t3)*Sp
        extra = dict(Lf=Lf)
    elif NONTIGHT:
        # non-tight chain (Theorem 2): relaxation evaluated at L = U (monotone in L), chain squares'
        # u-positions anywhere in [tight, tight + Sigma], Sigma = (U - f(th))(c+s) >= total chain slack.
        L = U_ARB
        Lf = f_chain_endpoints(thlo, thhi)
        Sig = (U_ARB - Lf)*(c + s)
        up_ = Sig.upper()
        span = arb(0).union(up_) if up_ > 0 else arb(0)
        u3m = c + 2*s + HALF
        u3 = u3m + span; u8 = u3m + 1 + span; u0 = u3m + 2 + span
        extra = dict(Lf=Lf)
    else:
        L = f_chain_endpoints(thlo, thhi)
        u3 = c + 2*s + HALF; u8 = u3 + 1; u0 = u3 + 2
        extra = {}
    P3 = -s*(L - 2) + c + arb(3)/2 + arb(PERTURB_ALL)
    P8 = -s*(L - 1) + 2*c + arb(3)/2 + arb(PERTURB_P8) + arb(PERTURB_ALL)
    P0 = -s*L + 2*c + (c + s)**2/2 + 1 + arb(PERTURB_ALL)
    Yq = 1 + (P3 + HALF + s)/c
    Xr = (c*(L - 1) - P0 - HALF)/s - 1
    if YQGEN:
        # general lower bound for the top of S15 (Remark yqgen): 15 above 6 gives Yq >= 3; if offQ + 1/2 > 0
        # certainly, m = V1(S3(P3)) + min(1, offQ + 1/2) u lies in S3(P3) with x(m) <= 1, so Yq >= 1 + y(m).
        offQ = c*1 + s*(Yq - 1) - u3
        tq = offQ + HALF
        if tq > 0:
            tq = tq.min(arb(1))
            yV1 = s*u3 + c*P3 + (c - s)/2
            Yq = (1 + yV1 + tq*s).max(arb(3))
        else:
            Yq = arb(3)
    if EXT:
        # clamped X_r: m = V1(S0(P0)) + max(0, offR + 1/2) u lies in S0(P0) with y(m) >= L-1 (needs offR <= 1/2)
        offR = c*(Xr + 1) + s*(L - 1) - u0
        tau = (offR + HALF).max(arb(0))
        xV1 = c*u0 - s*P0 - (c + s)/2
        Xr = xV1 + tau*c - 1
    out = dict(c=c, s=s, L=L, u3=u3, u8=u8, u0=u0, P3=P3, P8=P8, P0=P0, Yq=Yq, Xr=Xr)
    out.update(extra)
    return out

def obstacles(d):
    c, s, L = d['c'], d['s'], d['L']
    ux, uy, vx, vy = c, s, -s, c
    def pt(a, b):  # a*u + b*v
        return (a*ux + b*vx, a*uy + b*vy)
    ax = [(arb(1), arb(0)), (arb(0), arb(1))]
    uv = [(ux, uy), (vx, vy)]
    obs = {}
    obs['O1'] = ([(arb(0), L - 1), (arb(1), L - 1), (arb(1), L), (arb(0), L)], ax)
    obs['O15'] = ([(arb(0), arb(-2)), (arb(1), arb(-2)), (arb(1), d['Yq']), (arb(0), d['Yq'])], ax)
    obs['O10'] = ([(d['Xr'], L - 1), (L + 2, L - 1), (L + 2, L + 2), (d['Xr'], L + 2)], ax)
    for nm, uk, Pk in (('H3', d['u3'], d['P3']), ('H8', d['u8'], d['P8']), ('H0', d['u0'], d['P0'])):
        top = Pk + HALF
        obs[nm] = ([pt(uk - HALF, top), pt(uk + HALF, top), pt(uk + HALF, top - BIGT), pt(uk - HALF, top - BIGT)], uv)
    a = d['u3'] - HALF
    obs['BL'] = ([pt(a, arb(BIGT)), pt(a, arb(-BIGT)), pt(a - BIGT, arb(-BIGT)), pt(a - BIGT, arb(BIGT))], uv)
    b = d['u0'] + HALF
    obs['BH'] = ([pt(b, arb(BIGT)), pt(b, arb(-BIGT)), pt(b + BIGT, arb(-BIGT)), pt(b + BIGT, arb(BIGT))], uv)
    return obs

ORDER = ['O1', 'O15', 'O10', 'H8', 'H3', 'H0', 'BL', 'BH']

def sat_overlap_certain(cx, cy, cp, sp, verts, normals):
    """True if for all parameter values in the box, int(S7) meets int(O) (every SAT axis overlaps)."""
    e1 = (cp, sp); e2 = (-sp, cp)
    axes = [(e1, True), (e2, True)] + [(n, False) for n in normals]
    for (nx, ny), own in axes:
        pc = cx*nx + cy*ny
        if own:
            h = HALF
        else:
            h = ((e1[0]*nx + e1[1]*ny).abs_upper().union((e1[0]*nx + e1[1]*ny).abs_lower())
                 + (e2[0]*nx + e2[1]*ny).abs_upper().union((e2[0]*nx + e2[1]*ny).abs_lower()))/2
        mx7 = pc + h; mn7 = pc - h
        proj = [ox*nx + oy*ny for (ox, oy) in verts]
        if not any((mx7 - p) > 0 for p in proj):
            return False
        if not any((p - mn7) > 0 for p in proj):
            return False
    return True

def container_violation(cx, cy, cp, sp, L):
    for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        x = cx + (e1*cp - e2*sp)/2
        y = cy + (e1*sp + e2*cp)/2
        if (x < 0) or (y < 0) or (x - L > 0) or (y - L > 0):
            return True
    return False

def w_cert(d, cp, sp, cx, cy, sig, kap):
    """E1-branch certificate: branch validity on the box (so feasibility => gP,gQ,gR,g8 >= 0),
    sin(phi-th) < 0 < cos(phi-th) (so gP..g8 >= 0 => W1 >= 0 and W2 >= 0), and W1 < 0 or W2 < 0."""
    global LAST_BRANCH
    LAST_BRANCH = False
    if not ((sig < 0) and (kap > 0)):
        return False
    L = d['L']
    e1 = (cp, sp); e2 = (-sp, cp)
    PC = (1 - cx, L - 1 - cy); QC = (1 - cx, d['Yq'] - cy); RC = (d['Xr'] - cx, L - 1 - cy)
    dot = lambda a, b: a[0]*b[0] + a[1]*b[1]
    a1, a2 = dot(e1, PC), dot(e2, PC)
    if not ((HALF - a1 > 0) and (HALF + a1 > 0) and (a2 + HALF > 0)): return False
    b1, b2 = dot(e1, QC), dot(e2, QC)
    if not ((HALF - b2 > 0) and (HALF + b2 > 0) and (HALF - b1 > 0)): return False
    r1, r2 = dot(e1, RC), dot(e2, RC)
    if not ((HALF - r2 > 0) and (HALF + r2 > 0) and (r1 + HALF > 0)): return False
    v3x = cx + (cp + sp)/2; v3y = cy + (sp - cp)/2
    du = d['c']*v3x + d['s']*v3y - d['u8']
    if not ((HALF - du > 0) and (HALF + du > 0)): return False
    LAST_BRANCH = True    # box lies in the E1 branch: only (th, phi) matter for W1, W2
    alo = cp + sp*d['Yq'] + HALF
    ahi = cp*d['Xr'] + sp*(L - 1) - HALF
    bhi = -sp + cp*(L - 1) - HALF
    W1 = ahi - alo
    W2 = sig*(alo + HALF) + kap*(bhi - HALF) - d['P8'] - HALF
    return bool(W1 < 0) or bool(W2 < 0)

def box_cert(box, rloc):
    (tl, th_), (pl, ph), (xl, xh), (yl, yh) = box[:4]
    tau = box[4:7] if SLACKDIMS else None
    if SLACKDIMS and (arb(tau[0][0]) + arb(tau[1][0]) + arb(tau[2][0]) - 1 > 0):
        return 'S'      # tau_1 + tau_2 + tau_3 > 1: exceeds the total chain slack
    if rloc is not None:
        (a, b), (p, q), (x0, x1), (y0, y1) = rloc
        if a <= tl and th_ <= b and p <= pl and ph <= q and x0 <= xl and xh <= x1 and y0 <= yl and yh <= y1:
            return 'R'
    global LAST_BRANCH
    LAST_BRANCH = False
    d = pocket_data(tl, th_, tau)
    if NONTIGHT and (d['Lf'] - U_ARB > 0):
        return 'F'      # f(th) > U on the whole box: no configuration with L <= U (chain inequality)
    if EXT and (not NONTIGHT) and (d['L'] - U_ARB > 0):
        return 'G'      # chain-tight: L = f(th) > U on the whole box, nothing to prove
    cp, sp = trig_interval(pl, ph)
    cx, cy = I(xl, xh), I(yl, yh)
    if USE_W and pl - th_ > -1.5 and ph - tl < 0:
        dphi = (arb(pl) - arb(th_)).union(arb(ph) - arb(tl))   # rigorous enclosure of phi - th
        sig, kap = dphi.sin(), dphi.cos()
        if w_cert(d, cp, sp, cx, cy, sig, kap):
            return 'W'
    if container_violation(cx, cy, cp, sp, d['L']):
        return 'C'
    obs = obstacles(d)
    for nm in ORDER:
        v, n = obs[nm]
        if sat_overlap_certain(cx, cy, cp, sp, v, n):
            return nm
    return None

SCALE = (1.0, 1.0, 1.0, 1.0)
LAST_BRANCH = False

def run(domain, rloc, max_nodes=5_000_000, min_width=1e-9, log_every=200000):
    tokens = []           # DFS preorder: int k>=0 means split dim k; str means leaf certificate
    stack = [tuple(domain)]
    nodes = 0; leaves = {}; t0 = time.time(); fail = None
    while stack:
        box = stack.pop()
        nodes += 1
        cert = box_cert(box, rloc)
        if cert is not None:
            tokens.append(cert); leaves[cert] = leaves.get(cert, 0) + 1
            continue
        widths = [(box[k][1] - box[k][0])*SCALE[k] for k in range(4)] + \
                 [(box[k][1] - box[k][0])*0.15 for k in range(4, len(box))]
        if LAST_BRANCH and max(3*widths[0], widths[1]) > 2e-5:
            # heuristic only (does not affect validity): in the E1 branch W1, W2 depend on (th, phi) only
            k = 0 if 3*widths[0] >= widths[1] else 1
        else:
            k = max(range(len(widths)), key=lambda j: widths[j])
        if widths[k] < min_width or nodes > max_nodes:
            fail = box; tokens.append('FAIL'); break
        lo, hi = box[k]; m = (lo + hi)/2
        left = list(box); right = list(box)
        left[k] = (lo, m); right[k] = (m, hi)
        tokens.append(k)
        stack.append(tuple(right)); stack.append(tuple(left))   # left processed first (preorder)
        if nodes % log_every == 0:
            print(f"  nodes {nodes} stack {len(stack)} leaves {leaves} t={time.time()-t0:.0f}s", flush=True)
    return tokens, leaves, nodes, fail, time.time() - t0

if __name__ == "__main__":
    out = sys.argv[1]
    TH_LO = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5585053606381855   # 32 deg
    TH_HI = float(sys.argv[3]) if len(sys.argv) > 3 else 0.8761               # > th0 = 0.876078...
    PHI_LO, PHI_HI = -0.001, 1.5708   # 7's angle mod 90 deg: [-0.001, 1.5708] covers a full period
    C_LO, C_HI = 0.5, 4.2
    th0 = 0.8760687339766656; phi0 = 0.6392056569382095; cx0 = 1.430456380947585; cy0 = 3.372493861493854
    # local region R_loc (must match local_lemma.py)
    RLOC = ((th0 - 0.01, th0 + 0.01), (phi0 - 0.02, phi0 + 0.02), (cx0 - 0.04, cx0 + 0.04), (cy0 - 0.04, cy0 + 0.04))
    domain = [(TH_LO, TH_HI), (PHI_LO, PHI_HI), (C_LO, C_HI), (C_LO, C_HI)]
    print("domain", domain, "\nR_loc", RLOC, flush=True)
    if NO_RLOC: RLOC = None
    if len(sys.argv) > 5:
        domain[1] = (float(sys.argv[4]), float(sys.argv[5]))
    if len(sys.argv) > 9:
        domain[2] = (float(sys.argv[6]), float(sys.argv[7])); domain[3] = (float(sys.argv[8]), float(sys.argv[9]))
    MAXN = int(os.environ.get('MAXN', '5000000'))
    if SLACKDIMS:
        assert NONTIGHT
        domain += [(0.0, 1.0), (0.0, 1.0), (0.0, 1.0)]
    tokens, leaves, nodes, fail, dt = run(domain, RLOC, max_nodes=MAXN)
    res = dict(domain=domain, rloc=RLOC, use_w=USE_W, nontight=NONTIGHT, ext=EXT, yqgen=YQGEN, slackdims=SLACKDIMS, perturb_P8=PERTURB_P8, perturb_all=PERTURB_ALL, prec=ctx.prec, bigt=BIGT, nodes=nodes, leaves=leaves,
               fail=fail, seconds=dt, tokens=tokens)
    s = json.dumps(res)
    open(out, 'w').write(s)
    print("nodes", nodes, "leaves", leaves, "fail", fail, "time %.1fs" % dt)
    print("sha256", hashlib.sha256(s.encode()).hexdigest())
    sys.exit(0 if fail is None else 2)
