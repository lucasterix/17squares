"""rev-b3: re-verify the 'W' leaves of a b3 tree with the MODE-CORRECT W1 (own formulas, python-flint arb).
Also reports how many W leaves the b3 checker could only pass because it used the chain-tight closed forms
g2=2t^2/(1-t^2), g3=t(t+1)^2/(1+t^2) for W1 (which is wrong in NONTIGHT/EXT/YQGEN modes).
Usage: python rev_wcheck.py tree.json [maxleaves]"""
import sys, json, time
from flint import arb, ctx
from rev_common import t0_isolating, U_of_t
ctx.prec = 100
H = arb(1)/2

def ivl(lo, hi):
    return arb(lo).union(arb(hi))

a, b = t0_isolating()
Ta = arb(a.numerator)/a.denominator; Tb = arb(b.numerator)/b.denominator
U = U_of_t(Ta).union(U_of_t(Tb))       # U increasing in t near t0 (f increasing in th there)

def fpt(x):
    x = arb(x); c, s = x.cos(), x.sin()
    return (3 + 2*c + 3*s)/(c + s)

import os as _os
PERTURB = arb(_os.environ.get('REV_PERTURB', '0'))   # negative controls only: shifts all strut bounds P3,P8,P0
def data(tl, th, mode):
    x = ivl(tl, th)
    c, s = x.cos(), x.sin()
    # enclosure of f on [tl,th] by monotonicity (sign of 1+3(s-c)), else crude hull incl. min 4.5615
    fl, fh = fpt(tl), fpt(th)
    d = 1 + 3*(s - c)
    if d > 0: Lf = fl.union(fh)
    elif d < 0: Lf = fl.union(fh)
    else: Lf = fl.union(fh).union(arb('4.5615'))
    if mode['nt']:
        L = U
        Sig = (U - Lf)*(c + s)
        up_ = Sig.upper()
        span = arb(0).union(up_) if up_ > 0 else arb(0)
    else:
        L = Lf; span = arb(0)
    u3t = c + 2*s + H
    u3 = u3t + span; u8 = u3t + 1 + span; u0 = u3t + 2 + span
    P3 = -s*(L - 2) + c + arb(3)/2 + PERTURB
    P8 = -s*(L - 1) + 2*c + arb(3)/2 + PERTURB
    P0 = 1 + (-s*(L - (c + s)/2) + c*(2 + (c + s)/2)) + PERTURB
    Yq = (P3 + H + s)/c + 1
    Xr = (c*(L - 1) - P0 - H)/s - 1
    if mode['yqgen']:
        offQ = c + s*(Yq - 1) - u3
        tq = offQ + H
        if tq > 0:
            tq = tq.min(arb(1))
            yV1 = s*(u3 - H) + c*(P3 + H)          # V1 = (u3-1/2) u + (P3+1/2) v
            Yq = (1 + yV1 + tq*s).max(arb(3))
        else:
            Yq = arb(3)
    if mode['ext']:
        offR = c*(Xr + 1) + s*(L - 1) - u0
        tt = (offR + H).max(arb(0))
        xV1 = c*(u0 - H) - s*(P0 + H)                # V1 of S0(P0)
        Xr = xV1 + tt*c - 1
    return dict(c=c, s=s, L=L, u8=u8, P8=P8, Yq=Yq, Xr=Xr, Lf=Lf)

LAST_BRANCH = False
def wcert(box, mode, want_tight_compare=False):
    global LAST_BRANCH
    LAST_BRANCH = False
    (tl, th), (pl, ph), (xl, xh), (yl, yh) = box[:4]
    d = data(tl, th, mode)
    phi = ivl(pl, ph); cp, sp = phi.cos(), phi.sin()
    cx, cy = ivl(xl, xh), ivl(yl, yh)
    dphi = ivl(pl, ph) - ivl(tl, th)
    if not (dphi < 0): return False, None
    sig, kap = dphi.sin(), dphi.cos()
    if not (sig < 0 and kap > 0): return False, None
    L = d['L']
    # branch validity (BV)
    Px, Py = 1 - cx, L - 1 - cy
    Qx, Qy = 1 - cx, d['Yq'] - cy
    Rx, Ry = d['Xr'] - cx, L - 1 - cy
    e1P = cp*Px + sp*Py; e2P = -sp*Px + cp*Py
    e1Q = cp*Qx + sp*Qy; e2Q = -sp*Qx + cp*Qy
    e1R = cp*Rx + sp*Ry; e2R = -sp*Rx + cp*Ry
    if not (e1P.abs_upper() < H and e2P > -H): return False, None
    if not (e2Q.abs_upper() < H and e1Q < H): return False, None
    if not (e2R.abs_upper() < H and e1R > -H): return False, None
    V3x = cx + (cp + sp)/2; V3y = cy + (sp - cp)/2
    du = d['c']*V3x + d['s']*V3y - d['u8']
    if not (du.abs_upper() < H): return False, None
    LAST_BRANCH = True
    W1 = (d['Xr'] - 1)*cp + (L - 1 - d['Yq'])*sp - 1
    alo = cp + sp*d['Yq'] + H
    bhi = -sp + cp*(L - 1) - H
    W2 = sig*(alo + H) + kap*(bhi - H) - d['P8'] - H
    ok = bool(W1 < 0) or bool(W2 < 0)
    extra = None
    if want_tight_compare:
        t = ivl(tl, th)/2; t = t.tan()
        g2 = 2*t*t/(1 - t*t); g3 = t*(t + 1)**2/(1 + t*t)
        W1t = g3*cp + g2*sp - 1
        extra = dict(W1_correct_neg=bool(W1 < 0), W2_neg=bool(W2 < 0), W1tight_neg=bool(W1t < 0),
                     W1_upper=float(W1.upper()), W1t_upper=float(W1t.upper()))
    return ok, extra

def replay(tokens, domain):
    stack = [tuple(tuple(x) for x in domain)]
    for tok in tokens:
        box = stack.pop()
        if isinstance(tok, int):
            lo, hi = box[tok]; m = (lo + hi)/2
            L_ = list(box); R_ = list(box); L_[tok] = (lo, m); R_[tok] = (m, hi)
            stack.append(tuple(R_)); stack.append(tuple(L_))
        else:
            yield tok, box
    assert not stack

def subdiv_check(box, mode, depth):
    ok, _ = wcert(box, mode)
    if ok: return True
    if depth == 0: return False
    w = [box[k][1] - box[k][0] for k in range(4)]
    k = 0 if 3*w[0] >= w[1] else 1
    if max(3*w[0], w[1]) < 1e-7: k = max(range(4), key=lambda j: w[j])
    lo, hi = box[k]; m = (lo + hi)/2
    L_ = list(box); R_ = list(box); L_[k] = (lo, m); R_[k] = (m, hi)
    return subdiv_check(tuple(L_), mode, depth - 1) and subdiv_check(tuple(R_), mode, depth - 1)

if __name__ == "__main__":
    fn = sys.argv[1]
    maxl = int(sys.argv[2]) if len(sys.argv) > 2 else 10**9
    T = json.load(open(fn))
    mode = dict(nt=bool(T.get('nontight')), ext=bool(T.get('ext')), yqgen=bool(T.get('yqgen')))
    assert not T.get('slackdims')
    print(fn, "mode", mode, "domain", T['domain'], flush=True)
    n = 0; ok_direct = 0; ok_sub = 0; bad = []; spurious = 0; w1only_tight = 0; t0 = time.time()
    for tok, box in replay(T['tokens'], T['domain']):
        if tok != 'W': continue
        n += 1
        if n > maxl: break
        ok, ex = wcert(box, mode, want_tight_compare=True)
        if ok:
            ok_direct += 1
        else:
            if subdiv_check(box, mode, 10): ok_sub += 1
            else: bad.append(box)
        if ex is not None and ex['W1tight_neg'] and not ex['W1_correct_neg'] and not ex['W2_neg']:
            spurious += 1      # b3-checker could pass this leaf only via the (wrong) tight W1
        if ex is not None and ex['W1tight_neg'] and not ex['W1_correct_neg']:
            w1only_tight += 1
    print(f"W leaves {n}: verified directly {ok_direct}, after subdivision {ok_sub}, FAILED {len(bad)}; "
          f"leaves whose W1<0 holds only with the tight closed form: {w1only_tight}; "
          f"of these not rescued by W2<0 on the whole leaf: {spurious}; time {time.time()-t0:.0f}s")
    for b_ in bad[:10]: print("  FAILED leaf", b_)
    sys.exit(0 if not bad else 1)
