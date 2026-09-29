"""handover.py -- PRIMARY exact 'node inside type domain' test (exact rationals only; see xr.py).

Input: a residual node of the untied class B&B (bnb2 format, side T):
   classes = [ {name, n, box:[x0,x1,y0,y1] (rational strings), k0, k1, signs} ... ]
   (angle theta in (-45,45]deg with tan(|theta|/2) in [k0/6000, min(k1/6000, THI)] and sign in signs)
and a handover certificate
   cert = {type, domain, g:(swap,fx,fy), labels:{type label -> class index}, ref:{type label -> reference angle (deg, float,
           used only to pick the representative)}, s_int:(s_lo, s_hi) optional}
Test (all exact, Fractions):
  (0) multiplicity: #labels on class k <= n_k;
  (a) angles in the type's own coordinates (representatives phi_q = theta_q + 90 m_q, |phi_q| < 90): T1 domain,
      T2 tree edges |phi_B - phi_A| <= w, T3 frame tilts |phi_q| <= w; for S1.6: W*(theta, phi7) >= all deviations on
      the whole (theta, phi7) box (coverage by certified cells with w_c >= deviation);
  (b) forcing cells: for every link, every pose in the two boxes and every scale s = L/T in s_int:
      s*(z_B - z_A) in F_j (all non-candidate separating options strictly infeasible);
  (c) scaling: s_int = [L_min/T, 1] (L_min = 466001/100000; L <= T; the word types are side-free and position-free).
Returns a dict with verdict and exact margins (Fractions; floats only for display)."""
import sys, os, math, json
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xr import (tan_half_deg, cos_sin_box, tan_diff_sup, tan_diff_inf, imul, iadd, isub, iabs, rdown, rup)

T_SIDE = F(4675530093604551, 10 ** 15)
L_MIN = F(466001, 100000)
S_DEFAULT = (L_MIN / T_SIDE, F(1))
THI = F(20711, 50000)
NFULL = 2486


def chain_t(k0, k1):
    assert 0 <= k0 < k1 <= NFULL
    return F(k0, 6000), min(F(k1, 6000), THI)


def g_box(box, g, side=T_SIDE):
    x0, x1, y0, y1 = (F(v) for v in box)
    s, fx, fy = g
    if s:
        x0, x1, y0, y1 = y0, y1, x0, x1
    if fx:
        x0, x1 = side - x1, side - x0
    if fy:
        y0, y1 = side - y1, side - y0
    return (x0, x1), (y0, y1)


def g_reflects(g):
    return (g[0] + g[1] + g[2]) % 2 == 1


def theta_pieces(c, g):
    """list of signed half-angle-tangent intervals of theta (tau_theta = tan(theta/2)) after the D4 element g."""
    ta, tb = chain_t(c['k0'], c['k1'])
    signs = sorted(set(c['signs']))
    if g_reflects(g):
        signs = sorted(set(-s for s in signs))
    if signs == [-1, 1] and ta == 0:
        return [(-tb, tb)]
    out = []
    for sg in signs:
        out.append((ta, tb) if sg > 0 else (-tb, -ta))
    return out


def rep_piece(p, m):
    """tau of phi = theta + 90 m from tau of theta (monotone maps); None if |phi| < 90 fails somewhere."""
    lo, hi = p
    if m == 0:
        return (lo, hi)
    if m == 1:
        if not hi < 0:
            return None
        return ((1 + lo) / (1 - lo), (1 + hi) / (1 - hi))
    if m == -1:
        if not lo > 0:
            return None
        return ((lo - 1) / (1 + lo), (hi - 1) / (1 + hi))
    return None


def choose_rep(p, ref_deg):
    mid = (float(p[0]) + float(p[1])) / 2
    th = math.degrees(2 * math.atan(mid))
    best = None
    for m in (0, 1, -1):
        q = rep_piece(p, m)
        if q is None or not (-1 < q[0] <= q[1] < 1):
            continue
        d = abs(th + 90 * m - ref_deg)
        if best is None or d < best[0]:
            best = (d, m, q)
    return best


# ------------------------------------------------------------------ degree bounds of tau (rational, rigorous)
GRID = F(1, 10 ** 9)


def deg_lo_of_tau(t):
    """rational alpha (degrees) with alpha <= 2 atan(t) (verified via tan_half_deg upper bound)"""
    t = F(t)
    a = F(math.floor(math.degrees(2 * math.atan(float(t))) * 10 ** 9) - 2, 10 ** 9)
    while tan_half_deg(a)[1] > t:
        a -= 10 * GRID
    return a


def deg_hi_of_tau(t):
    t = F(t)
    a = F(math.ceil(math.degrees(2 * math.atan(float(t))) * 10 ** 9) + 2, 10 ** 9)
    while tan_half_deg(a)[0] < t:
        a += 10 * GRID
    return a


def deg_box(p):
    return deg_lo_of_tau(p[0]), deg_hi_of_tau(p[1])


def rect_covered(R, rects):
    """closed rectangle R=((x0,x1),(y0,y1)) inside the union of closed rectangles rects (exact)."""
    (x0, x1), (y0, y1) = R
    rel = [r for r in rects if r[0][0] <= x1 and r[0][1] >= x0 and r[1][0] <= y1 and r[1][1] >= y0]
    xs = sorted(set([x0, x1] + [v for r in rel for v in r[0] if x0 < v < x1]))
    strips = [(a, b) for a, b in zip(xs[:-1], xs[1:])] if len(xs) > 1 else [(x0, x1)]
    for a, b in strips:
        ys = sorted((r[1][0], r[1][1]) for r in rel if r[0][0] <= a and r[0][1] >= b)
        cur = y0; ok = False
        for lo, hi in ys:
            if lo > cur:
                break
            cur = max(cur, hi)
            if cur >= y1:
                ok = True
                break
        if not ok:
            return False
    return True


# ------------------------------------------------------------------ main test
def axis_box(cs, k, sgn=1):
    c, s = cs
    if k == 0:
        v = (c, s)
    else:
        v = ((-s[1], -s[0]), c)
    if sgn < 0:
        v = ((-v[0][1], -v[0][0]), (-v[1][1], -v[1][0]))
    return v


def dot(v, d):
    return iadd(imul(v[0], d[0]), imul(v[1], d[1]))


def split_piece(p, K):
    lo, hi = p
    if K <= 1 or lo == hi:
        return [p]
    return [(lo + (hi - lo) * i / K, lo + (hi - lo) * (i + 1) / K) for i in range(K)]


def link_margins(A, B, N, TT, boxA, boxB, pa, pb, s_int, K=1):
    """exact minimal margins of the cell F_j over the product (pieces pa, pb; boxes; s in s_int).
    returns (min_T, min_N, binding) with Fractions (positive = satisfied)."""
    s_lo, s_hi = s_int
    D = (isub(boxB[0], boxA[0]), isub(boxB[1], boxA[1]))
    worst_T = None; worst_N = None; bind = None
    for qa in split_piece(pa, K):
        csA = cos_sin_box(qa)
        for qb in split_piece(pb, K):
            csB = cos_sin_box(qb)
            cA, sA = csA; cB, sB = csB
            # relative angle delta = phiA - phiB through its half-angle tangent (exact, monotone; Lemma tan)
            td = (tan_diff_inf(qa, qb), tan_diff_sup(qa, qb))
            if -1 < td[0] and td[1] < 1:                   # |delta| < 90 deg: exact cos/sin box of delta
                cd, sd = cos_sin_box(td)
            else:                                          # fallback: product formula (enclosure)
                cd = iadd(imul(cA, cB), imul(sA, sB))      # cos(phiA - phiB)
                sd = isub(imul(sA, cB), imul(cA, sB))      # sin(phiA - phiB)
            rho_lo = max(F(1), (1 + iabs(cd)[0] + iabs(sd)[0]) / 2)
            cs = {A: csA, B: csB}
            for (q, k) in TT:
                v = dot(axis_box(cs[q], k), D)
                sup = s_hi * max(abs(v[0]), abs(v[1]))
                mT = rho_lo - sup
                if worst_T is None or mT < worst_T:
                    worst_T = mT; bindT = ('T', q, k)
            for (q, k, sg) in N:
                v = dot(axis_box(cs[q], k, sg), D)
                inf = s_hi * v[0] if v[0] < 0 else s_lo * v[0]
                mN = inf + rho_lo
                if worst_N is None or mN < worst_N:
                    worst_N = mN
    return worst_T, worst_N


def build_labels(typ, cert, classes):
    """type label -> dict(box=((x0,x1),(y0,y1)) in the type frame, pieces=[tau-intervals of representatives])"""
    g = tuple(cert['g'])
    cnt = {}
    out = {}
    for q in typ['squares']:
        k = cert['labels'][q]
        cnt[k] = cnt.get(k, 0) + 1
        c = classes[k]
        bx = g_box(c['box'], g)
        pcs = []
        for p in theta_pieces(c, g):
            ch = choose_rep(p, cert['ref'][q])
            if ch is None:
                return None, 'no representative with |phi|<90 for label %s' % q
            pcs.append(ch[2])
        out[q] = dict(box=bx, pieces=pcs)
    for k, v in cnt.items():
        if v > classes[k]['n']:
            return None, 'multiplicity: %d labels on class %d with n=%d' % (v, k, classes[k]['n'])
    return out, None


def check_labels(typ, dom, lab, s_int=S_DEFAULT, K=1, want_margins=True):
    """lab: type label -> dict(box, pieces). Exact verdict. Returns dict."""
    res = dict(ok=True, fails=[], margins={})
    # ---- (a) T1
    def cond_ok(cond):
        kind = cond[0]
        if kind == 'in' or kind == 'in90m':
            _, q, lo, hi = cond
            if kind == 'in90m':
                lo, hi = 90 - hi, 90 - lo
            tlo = tan_half_deg(lo)[1] if lo > -90 else F(-1)
            thi = tan_half_deg(hi)[0] if hi < 90 else F(1)
            return all(p[0] >= tlo and p[1] <= thi for p in lab[q]['pieces'])
        if kind == 'gap':
            _, a, b, d = cond
            td = tan_half_deg(d)[1]
            return all(tan_diff_inf(pa, pb) >= td for pa in lab[a]['pieces'] for pb in lab[b]['pieces'])
        if kind == 'any':
            return any(all(cond_ok(c) for c in alt) for alt in cond[1])
        if kind == 'cells2':
            _, (qa, fa), (qb, fb), cells, srt = cond
            for pa in lab[qa]['pieces']:
                for pb in lab[qb]['pieces']:
                    da = deg_box(pa); db = deg_box(pb)
                    if fa == 'in90m':
                        da = (90 - da[1], 90 - da[0])
                    if fb == 'in90m':
                        db = (90 - db[1], 90 - db[0])
                    if srt:
                        if da[1] <= db[0]:
                            pass
                        elif db[1] <= da[0]:
                            da, db = db, da
                        else:
                            return False
                    if not rect_covered((da, db), [c for c in cells]):
                        return False
            return True
        raise ValueError(kind)
    for cond in dom['t1']:
        if not cond_ok(cond):
            res['ok'] = False; res['fails'].append(('T1', repr(cond[:2])))
    # ---- (a) T2/T3
    win = dom['window']
    devs = []   # sup tan(dev/2) per condition (rational)
    for (A, B) in typ['edges']:
        for pa in lab[A]['pieces']:
            for pb in lab[B]['pieces']:
                devs.append((max(tan_diff_sup(pb, pa), -tan_diff_inf(pb, pa)), ('T2', A, B)))
    for q in typ['frame']:
        for p in lab[q]['pieces']:
            devs.append((max(abs(p[0]), abs(p[1])), ('T3', q)))
    dmax = max(d for d, _ in devs)
    res['margins']['dev_tan_max'] = dmax
    if win[0] == 'const':
        tw = tan_half_deg(win[1])[0]
        for d, tag in devs:
            if d > tw:
                res['ok'] = False; res['fails'].append(tag)
        res['margins']['T23'] = tw - dmax
    else:   # S1.6 W*: coverage of the (theta, phi7) box by certified cells with w_c >= every deviation
        usable = [(c[0], c[1]) for c in typ['s16cells'] if tan_half_deg(c[2])[0] >= dmax]
        okc = True
        for pt in lab[8]['pieces']:
            for p7 in lab[7]['pieces']:
                if not rect_covered((deg_box(pt), deg_box(p7)), usable):
                    okc = False
        if not okc:
            res['ok'] = False; res['fails'].append(('T23-W*', 'no cover by cells with w_c >= deviation'))
        res['margins']['W*usable'] = len(usable)
    # ---- (b) cells
    worst = None
    for nm, (A, B, N, TT) in typ['links'].items():
        mt_all = None; mn_all = None
        for pa in lab[A]['pieces']:
            for pb in lab[B]['pieces']:
                mt, mn = link_margins(A, B, N, TT, lab[A]['box'], lab[B]['box'], pa, pb, s_int, K)
                if min(mt, mn) <= 0 and K < 8:          # sound refinement: split both angle pieces into 8 (union of cases)
                    mt, mn = link_margins(A, B, N, TT, lab[A]['box'], lab[B]['box'], pa, pb, s_int, 8)
                mt_all = mt if mt_all is None else min(mt_all, mt)
                mn_all = mn if mn_all is None else min(mn_all, mn)
        m = min(mt_all, mn_all)
        res['margins']['cell_' + nm] = m
        if m <= 0:
            res['ok'] = False; res['fails'].append(('T4', nm, 'T' if mt_all <= 0 else 'N'))
        if worst is None or m < worst[0]:
            worst = (m, nm)
    res['margins']['cell_min'] = worst[0]; res['margins']['cell_bind'] = worst[1]
    return res


def check_node(types, cert, classes, s_int=S_DEFAULT, K=1):
    typ = types[cert['type']]
    dom = typ['domains'][cert['domain']]
    lab, err = build_labels(typ, cert, classes)
    if lab is None:
        return dict(ok=False, fails=[('build', err)], margins={})
    return check_labels(typ, dom, lab, s_int, K)


def fmt(res):
    m = res['margins']
    out = {k: (float(v) if isinstance(v, F) else v) for k, v in m.items() if not k.startswith('cell_') or k in ('cell_min', 'cell_bind')}
    return dict(ok=res['ok'], fails=[list(map(str, f)) for f in res['fails']][:6], **out)
