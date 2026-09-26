"""Independent re-check of a pocket_bnb.py tree (second implementation, no python-flint).

- Replays the DFS token list to rebuild every leaf box (the leaves tile the domain by construction:
  each split replaces [lo,hi] by [lo,m],[m,hi] with m = (lo+hi)/2 computed identically).
- Re-verifies every leaf certificate with numpy float interval arithmetic, outward rounding by
  np.nextafter after every operation, and an extra absolute margin TRIG_EPS on every sin/cos value
  (libm/numpy sin, cos are accurate to a few ulp; TRIG_EPS = 1e-12 is a very generous allowance).
- Recomputes the obstacle data from the formulas independently.
Exit code 0 iff every leaf certificate is re-verified and the tree is complete.
Usage: python check_tree.py tree.json [--perturb-P8 DELTA]
"""
import sys, json, math
import numpy as np

TRIG_EPS = 1e-12
NINF, PINF = -np.inf, np.inf
dn = lambda x: np.nextafter(x, NINF)
up = lambda x: np.nextafter(x, PINF)

class IV:
    __slots__ = ('lo', 'hi')
    def __init__(self, lo, hi=None):
        lo = np.asarray(lo, dtype=np.float64)
        self.lo = lo; self.hi = lo if hi is None else np.asarray(hi, dtype=np.float64)
    def __add__(a, b):
        b = b if isinstance(b, IV) else IV(b)
        return IV(dn(a.lo + b.lo), up(a.hi + b.hi))
    __radd__ = __add__
    def __neg__(a): return IV(-a.hi, -a.lo)
    def __sub__(a, b):
        b = b if isinstance(b, IV) else IV(b)
        return IV(dn(a.lo - b.hi), up(a.hi - b.lo))
    def __rsub__(a, b): return IV(b) - a
    def __mul__(a, b):
        b = b if isinstance(b, IV) else IV(b)
        p = [a.lo*b.lo, a.lo*b.hi, a.hi*b.lo, a.hi*b.hi]
        return IV(dn(np.minimum.reduce(p)), up(np.maximum.reduce(p)))
    __rmul__ = __mul__
    def recip(a):
        assert np.all((a.lo > 0) | (a.hi < 0)), "division by interval containing 0"
        return IV(dn(1.0/a.hi), up(1.0/a.lo))
    def __truediv__(a, b):
        b = b if isinstance(b, IV) else IV(b)
        return a*b.recip()
    def abs(a):
        lo = np.where(a.lo >= 0, a.lo, np.where(a.hi <= 0, -a.hi, 0.0))
        hi = np.maximum(np.abs(a.lo), np.abs(a.hi))
        return IV(lo, hi)

def cos_sin(lo, hi):
    """enclosures of cos, sin on [lo,hi]; exact monotonicity on [0, pi/2], generic otherwise."""
    lo = np.asarray(lo); hi = np.asarray(hi)
    inside = (lo >= 0) & (hi <= 1.5707963267948966)
    cl, ch = np.cos(hi), np.cos(lo); sl, sh = np.sin(lo), np.sin(hi)
    # generic fallback (boxes crossing 0 or pi/2): mid +- rad (Lipschitz 1)
    mid = (lo + hi)/2; rad = (hi - lo)/2
    cgl, cgh = np.cos(mid) - rad, np.cos(mid) + rad
    sgl, sgh = np.sin(mid) - rad, np.sin(mid) + rad
    # |cos(x)-cos(mid)| <= |x-mid| ; add rounding slack via TRIG_EPS
    cl = np.where(inside, cl, cgl); ch = np.where(inside, ch, cgh)
    sl = np.where(inside, sl, sgl); sh = np.where(inside, sh, sgh)
    return IV(dn(cl - TRIG_EPS), up(ch + TRIG_EPS)), IV(dn(sl - TRIG_EPS), up(sh + TRIG_EPS))

def fchain_pt(x):
    """enclosure of f(x) at a float point x."""
    c, s = cos_sin(x, x)
    return (IV(3.0) + 2.0*c + 3.0*s)/(c + s)

PERTURB_ALL = 0.0
NONTIGHT = False
def U_float_interval():
    """[U_lo, U_hi] with U = (T+1)(T+5)/(1+2T-T^2) at the exact rational isolating interval of t0
    (U increasing in T there), converted to floats with outward rounding."""
    from e1exact import isolate
    from fractions import Fraction as Fr
    a, b = isolate(bits=120)
    Uf = lambda T: (T + 1)*(T + 5)/(1 + 2*T - T*T)
    return float(np.nextafter(float(Uf(a)), -np.inf)), float(np.nextafter(float(Uf(b)), np.inf))
U_LO, U_HI = U_float_interval()

EXT = False
YQGEN = False
F_MIN_LB = 4.5615          # f >= f(th_m) = 4.561552812808830... (unique critical point th_m = 0.5474570385672400)
SLACKDIMS = False
def pocket(thlo, thhi, dP8=0.0, tau=None):
    c, s = cos_sin(thlo, thhi)
    Llo = fchain_pt(thlo); Lhi = fchain_pt(thhi)
    if not EXT:
        assert np.all(thlo >= 0.5476)   # f increasing on [0.5476, pi/2): f' num = 1+3(s-c) > 0
        L = IV(Llo.lo, Lhi.hi)
    else:
        # f unimodal: decreasing on (0, th_m], increasing on [th_m, pi/2)
        lo_ = np.minimum(Llo.lo, Lhi.lo); hi_ = np.maximum(Llo.hi, Lhi.hi)
        contains_m = (thlo <= 0.5474571) & (thhi >= 0.5474570)
        lo_ = np.where(contains_m, np.minimum(lo_, F_MIN_LB), lo_)
        L = IV(lo_, hi_)
    h = 0.5
    u3 = c + 2.0*s + h; u8 = u3 + 1.0; u0 = u3 + 2.0
    Lf = L
    if NONTIGHT:
        Uiv = IV(np.full(np.shape(thlo), U_LO), np.full(np.shape(thlo), U_HI))
        Sig = (Uiv - Lf)*(c + s)
        if tau is None:
            span = IV(np.zeros(np.shape(thlo)), np.maximum(Sig.hi, 0.0))
            u3 = u3 + span; u8 = u8 + span; u0 = u0 + span
        else:
            Sp = IV(np.maximum(Sig.lo, 0.0), np.maximum(Sig.hi, 0.0))
            t1 = IV(tau[:, 0, 0], tau[:, 0, 1]); t2 = IV(tau[:, 1, 0], tau[:, 1, 1]); t3 = IV(tau[:, 2, 0], tau[:, 2, 1])
            u3 = u3 + t1*Sp; u8 = u8 + (t1 + t2)*Sp; u0 = u0 + (t1 + t2 + t3)*Sp
        L = Uiv
    P3 = -(s*(L - 2.0)) + c + 1.5 + PERTURB_ALL
    P8 = -(s*(L - 1.0)) + 2.0*c + 1.5 + dP8 + PERTURB_ALL
    P0 = -(s*L) + 2.0*c + (c + s)*(c + s)*0.5 + 1.0 + PERTURB_ALL
    Yq = (P3 + h + s)/c + 1.0
    Xr = (c*(L - 1.0) - P0 - h)/s - 1.0
    if YQGEN:
        # general Y_q: S15 above S6 gives 3; if offQ + 1/2 > 0 on the whole box, the point
        # m = V1(S3(P3)) + min(1, offQ + 1/2) u of S3(P3) has x <= 1, so Y_q >= 1 + y(m).
        offQ = c + s*(Yq - 1.0) - u3
        tq = offQ + h
        okq = tq.lo > 0
        tqc = IV(np.minimum(tq.lo, 1.0), np.minimum(tq.hi, 1.0))
        yV1 = s*u3 + c*P3 + (c - s)*0.5
        cand = yV1 + tqc*s + 1.0
        lo_ = np.where(okq, np.maximum(cand.lo, 3.0), 3.0)
        hi_ = np.where(okq, np.maximum(cand.hi, 3.0), 3.0)
        Yq = IV(lo_, hi_)
    if EXT:
        offR = c*(Xr + 1.0) + s*(L - 1.0) - u0
        t_ = offR + h
        tau = IV(np.maximum(t_.lo, 0.0), np.maximum(t_.hi, 0.0))
        xV1 = c*u0 - s*P0 - (c + s)*0.5
        Xr = xV1 + tau*c - 1.0
    return dict(c=c, s=s, L=L, u3=u3, u8=u8, u0=u0, P3=P3, P8=P8, P0=P0, Yq=Yq, Xr=Xr, Lf=Lf)

def obst(nm, d):
    c, s, L = d['c'], d['s'], d['L']
    n = c.lo.shape
    Z = IV(np.zeros(n)); O = IV(np.ones(n))
    def P(a, b):  # a*u + b*v, u=(c,s), v=(-s,c)
        return (a*c - b*s, a*s + b*c)
    if nm == 'O1':
        V = [(Z, L - 1.0), (O, L - 1.0), (O, L), (Z, L)]; Nn = [(O, Z), (Z, O)]
    elif nm == 'O15':
        V = [(Z, IV(np.full(n, -2.0))), (O, IV(np.full(n, -2.0))), (O, d['Yq']), (Z, d['Yq'])]; Nn = [(O, Z), (Z, O)]
    elif nm == 'O10':
        V = [(d['Xr'], L - 1.0), (L + 2.0, L - 1.0), (L + 2.0, L + 2.0), (d['Xr'], L + 2.0)]; Nn = [(O, Z), (Z, O)]
    elif nm in ('H3', 'H8', 'H0'):
        uk = d['u' + nm[1]]; top = d['P' + nm[1]] + 0.5
        V = [P(uk - 0.5, top), P(uk + 0.5, top), P(uk + 0.5, top - 8.0), P(uk - 0.5, top - 8.0)]
        Nn = [(c, s), (-s, c)]
    elif nm == 'BL':
        a = d['u3'] - 0.5; B = IV(np.full(n, 8.0))
        V = [P(a, B), P(a, -B), P(a - 8.0, -B), P(a - 8.0, B)]; Nn = [(c, s), (-s, c)]
    elif nm == 'BH':
        b = d['u0'] + 0.5; B = IV(np.full(n, 8.0))
        V = [P(b, B), P(b, -B), P(b + 8.0, -B), P(b + 8.0, B)]; Nn = [(c, s), (-s, c)]
    return V, Nn

def verify_sat(nm, boxes, dP8=0.0):
    th = boxes[:, 0]; ph = boxes[:, 1]; X = boxes[:, 2]; Y = boxes[:, 3]
    d = pocket(th[:, 0], th[:, 1], dP8, boxes[:, 4:7] if SLACKDIMS else None)
    cp, sp = cos_sin(ph[:, 0], ph[:, 1])
    cx = IV(X[:, 0], X[:, 1]); cy = IV(Y[:, 0], Y[:, 1])
    V, Nn = obst(nm, d)
    e1 = (cp, sp); e2 = (-sp, cp)
    ok = np.ones(len(boxes), dtype=bool)
    for (nx, ny), own in [(e1, True), (e2, True)] + [(q, False) for q in Nn]:
        pc = cx*nx + cy*ny
        if own:
            hh = IV(np.full(len(boxes), 0.5))
        else:
            hh = ((e1[0]*nx + e1[1]*ny).abs() + (e2[0]*nx + e2[1]*ny).abs())*0.5
        mx7 = pc + hh; mn7 = pc - hh
        proj = [ox*nx + oy*ny for (ox, oy) in V]
        c1 = np.zeros(len(boxes), dtype=bool); c2 = np.zeros(len(boxes), dtype=bool)
        for p in proj:
            c1 |= (mx7 - p).lo > 0
            c2 |= (p - mn7).lo > 0
        ok &= c1 & c2
    return ok

def verify_container(boxes, dP8=0.0):
    th = boxes[:, 0]; ph = boxes[:, 1]
    d = pocket(th[:, 0], th[:, 1], dP8, boxes[:, 4:7] if SLACKDIMS else None)
    cp, sp = cos_sin(ph[:, 0], ph[:, 1])
    cx = IV(boxes[:, 2, 0], boxes[:, 2, 1]); cy = IV(boxes[:, 3, 0], boxes[:, 3, 1])
    ok = np.zeros(len(boxes), dtype=bool)
    for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        x = cx + (e1*cp - e2*sp)*0.5
        y = cy + (e1*sp + e2*cp)*0.5
        ok |= (x.hi < 0) | (y.hi < 0) | ((x - d['L']).lo > 0) | ((y - d['L']).lo > 0)
    return ok

def tan_half(lo, hi):
    """enclosure of t = tan(th/2) for th in [lo,hi] within [0, pi/2): tan increasing."""
    a = np.tan(lo/2); b = np.tan(hi/2)
    return IV(dn(a - TRIG_EPS*(1 + abs(a))), up(b + TRIG_EPS*(1 + abs(b))))

def verify_w(boxes, dP8=0.0):
    """independent re-check of the E1-branch certificate 'W' (see pocket_theorem.tex, Lemma W):
    branch validity on the box, sin(phi-th) < 0 < cos(phi-th), and W1 < 0 or W2 < 0.
    W1 is evaluated via the closed forms g2 = 2t^2/(1-t^2), g3 = t(t+1)^2/(1+t^2) (exact identities,
    exact_identities.py), W2 via the obstacle formulas."""
    th = boxes[:, 0]; ph = boxes[:, 1]
    d = pocket(th[:, 0], th[:, 1], dP8, boxes[:, 4:7] if SLACKDIMS else None)
    cp, sp = cos_sin(ph[:, 0], ph[:, 1])
    cx = IV(boxes[:, 2, 0], boxes[:, 2, 1]); cy = IV(boxes[:, 3, 0], boxes[:, 3, 1])
    dlo = dn(ph[:, 0] - th[:, 1]); dhi = up(ph[:, 1] - th[:, 0])
    mid = (dlo + dhi)/2; rad = up((dhi - dlo)/2) + 1e-15
    sig = IV(dn(np.sin(mid) - rad - TRIG_EPS), up(np.sin(mid) + rad + TRIG_EPS))
    kap = IV(dn(np.cos(mid) - rad - TRIG_EPS), up(np.cos(mid) + rad + TRIG_EPS))
    ok = (sig.hi < 0) & (kap.lo > 0)
    L = d['L']; h = 0.5
    e1 = (cp, sp); e2 = (-sp, cp)
    def dot(a, b): return a[0]*b[0] + a[1]*b[1]
    PC = (1.0 - cx, L - 1.0 - cy); QC = (1.0 - cx, d['Yq'] - cy); RC = (d['Xr'] - cx, L - 1.0 - cy)
    a1 = dot(e1, PC); a2 = dot(e2, PC)
    ok &= ((h - a1).lo > 0) & ((a1 + h).lo > 0) & ((a2 + h).lo > 0)
    b1 = dot(e1, QC); b2 = dot(e2, QC)
    ok &= ((h - b2).lo > 0) & ((b2 + h).lo > 0) & ((h - b1).lo > 0)
    r1 = dot(e1, RC); r2 = dot(e2, RC)
    ok &= ((h - r2).lo > 0) & ((r2 + h).lo > 0) & ((r1 + h).lo > 0)
    v3x = cx + (cp + sp)*0.5; v3y = cy + (sp - cp)*0.5
    du = d['c']*v3x + d['s']*v3y - d['u8']
    ok &= ((h - du).lo > 0) & ((du + h).lo > 0)
    t = tan_half(th[:, 0], th[:, 1])
    g2 = (2.0*t*t)/(1.0 - t*t)
    g3 = (t*(t + 1.0)*(t + 1.0))/(t*t + 1.0)
    W1 = g3*cp + g2*sp - 1.0
    alo = cp + sp*d['Yq'] + h
    bhi = -sp + cp*(L - 1.0) - h
    W2 = sig*(alo + h) + kap*(bhi - h) - d['P8'] - h
    ok &= (W1.hi < 0) | (W2.hi < 0)
    return ok

ALLCERTS = ['C', 'O1', 'O15', 'O10', 'H3', 'H8', 'H0', 'BL', 'BH']
def any_cert(B, dP8):
    ok = verify_container(B, dP8)
    if SLACKDIMS:
        ok |= dn(dn(B[:, 4, 0] + B[:, 5, 0]) + B[:, 6, 0]) > 1.0
    ok |= verify_w(B, dP8)
    for nm in ALLCERTS[1:]:
        if ok.all(): break
        idx = ~ok
        ok[idx] |= verify_sat(nm, B[idx], dP8)
    return ok

def refine(B, dP8, maxdepth=22, angles_first=False):
    """checker-side subdivision of leaves the float checker could not verify directly:
    bisect along the widest dimension and verify each piece with any certificate type
    (the pieces cover the leaf). Returns the number of original leaves fully verified."""
    n = len(B)
    owner = np.arange(n)
    pending = B.copy()
    bad_owner = np.zeros(n, dtype=bool)
    for depth in range(maxdepth + 1):
        if len(pending) == 0: break
        ok = any_cert(pending, dP8)
        pending = pending[~ok]; owner = owner[~ok]
        if depth == maxdepth or len(pending) > 400000:
            bad_owner[owner] = True; break
        w = pending[:, :, 1] - pending[:, :, 0]
        k = np.argmax(w, axis=1)
        if angles_first:   # for 'W' leaves: W1, W2 depend on (th, phi) only
            ka = np.where(3*w[:, 0] >= w[:, 1], 0, 1)
            k = np.where(np.maximum(3*w[:, 0], w[:, 1]) > 2e-6, ka, k)
        m = (pending[np.arange(len(pending)), k, 0] + pending[np.arange(len(pending)), k, 1])/2
        left = pending.copy(); right = pending.copy()
        left[np.arange(len(pending)), k, 1] = m
        right[np.arange(len(pending)), k, 0] = m
        pending = np.concatenate([left, right]); owner = np.concatenate([owner, owner])
    return int(n - bad_owner.sum())

def replay_arrays(tokens, domain):
    """memory-efficient replay: leaf boxes stored per certificate in float64 arrays (n, dim, 2)."""
    from array import array
    nd = len(domain)
    store = {}
    stack = [tuple(tuple(x) for x in domain)]
    for tok in tokens:
        box = stack.pop()
        if isinstance(tok, int):
            lo, hi = box[tok]; m = (lo + hi)/2
            assert lo <= m <= hi
            left = list(box); right = list(box)
            left[tok] = (lo, m); right[tok] = (m, hi)
            stack.append(tuple(right)); stack.append(tuple(left))
        else:
            a = store.get(tok)
            if a is None:
                a = store[tok] = array('d')
            for (lo, hi) in box:
                a.append(lo); a.append(hi)
    assert not stack, "tree incomplete: %d open boxes" % len(stack)
    return {k: np.frombuffer(v, dtype=np.float64).reshape(-1, nd, 2) for k, v in store.items()}

def replay(tokens, domain):
    leaves = []
    stack = [tuple(tuple(x) for x in domain)]
    it = iter(tokens)
    for tok in it:
        box = stack.pop()
        if isinstance(tok, int):
            lo, hi = box[tok]; m = (lo + hi)/2
            assert lo <= m <= hi
            left = list(box); right = list(box)
            left[tok] = (lo, m); right[tok] = (m, hi)
            stack.append(tuple(right)); stack.append(tuple(left))
        else:
            leaves.append((tok, box))
    assert not stack, "tree incomplete: %d open boxes" % len(stack)
    return leaves

def main():
    fn = sys.argv[1]
    global PERTURB_ALL
    dP8 = float(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == '--perturb-P8' else 0.0
    if len(sys.argv) > 3 and sys.argv[2] == '--perturb-all':
        PERTURB_ALL = float(sys.argv[3]); print("NEGATIVE CONTROL: all strut bounds shifted by", PERTURB_ALL)
    T = json.load(open(fn))
    global NONTIGHT, EXT, YQGEN, SLACKDIMS
    SLACKDIMS = bool(T.get('slackdims', False))
    print("SLACKDIMS (chain slacks as tree dimensions):", SLACKDIMS)
    NONTIGHT = bool(T.get('nontight', False))
    EXT = bool(T.get('ext', False))
    YQGEN = bool(T.get('yqgen', False))
    print("YQGEN (general Y_q, S15 above S6):", YQGEN)
    print("EXT (small angles, clamped X_r, unimodal f):", EXT)
    print("mode:", "NON-TIGHT (L=U, chain slack)" if NONTIGHT else "chain-tight")
    if 'FAIL' in T['tokens'] or T.get('fail'):
        print("tree reports FAIL"); sys.exit(3)
    bycert = replay_arrays(T['tokens'], T['domain'])
    del T['tokens']
    rloc = T['rloc']
    total_ok = True
    print("leaves:", {k: len(v) for k, v in bycert.items()}, " total", sum(len(v) for v in bycert.values()))
    CH = 400000
    for cert, BA in bycert.items():
      nbad_tot = 0; nfix_tot = 0
      for c0 in range(0, len(BA), CH):
        B = BA[c0:c0 + CH]
        bl = B
        if cert == 'R':
            (a, b), (p, q), (x0, x1), (y0, y1) = rloc
            ok = (B[:, 0, 0] >= a) & (B[:, 0, 1] <= b) & (B[:, 1, 0] >= p) & (B[:, 1, 1] <= q) & \
                 (B[:, 2, 0] >= x0) & (B[:, 2, 1] <= x1) & (B[:, 3, 0] >= y0) & (B[:, 3, 1] <= y1)
        elif cert == 'C':
            ok = verify_container(B, dP8)
        elif cert == 'W':
            ok = verify_w(B, dP8)
        elif cert == 'S':
            assert SLACKDIMS
            ok = dn(dn(B[:, 4, 0] + B[:, 5, 0]) + B[:, 6, 0]) > 1.0
        elif cert == 'G':
            assert EXT and not NONTIGHT
            d = pocket(B[:, 0, 0], B[:, 0, 1], dP8, B[:, 4:7] if SLACKDIMS else None)
            ok = d['L'].lo > U_HI
        elif cert == 'F':
            assert NONTIGHT
            d = pocket(B[:, 0, 0], B[:, 0, 1], dP8, B[:, 4:7] if SLACKDIMS else None)
            ok = d['Lf'].lo > U_HI
        else:
            ok = verify_sat(cert, B, dP8)
        nbad = int((~ok).sum())
        nfix = 0
        if nbad and cert != 'R':
            nfix = refine(B[~ok], dP8, angles_first=(cert == 'W'))
        nbad_tot += nbad; nfix_tot += nfix
      print(f"  cert {cert:4s}: {len(BA):8d} leaves, re-verified directly {len(BA)-nbad_tot}, "
            f"re-verified after checker-side subdivision {nfix_tot}, FAILED {nbad_tot-nfix_tot}")
      total_ok &= (nbad_tot - nfix_tot == 0)
    # domain volume check (exactly additive by construction; reported as sanity)
    vol = sum(float(np.prod(BA[:, :, 1] - BA[:, :, 0], axis=1).sum()) for BA in bycert.values())
    dvol = np.prod([h - l for (l, h) in T['domain']])
    print("volume ratio leaves/domain = %.15f" % (vol/dvol))
    print("TREE VERIFIED" if total_ok else "TREE VERIFICATION FAILED")
    sys.exit(0 if total_ok else 1)

if __name__ == "__main__":
    main()
