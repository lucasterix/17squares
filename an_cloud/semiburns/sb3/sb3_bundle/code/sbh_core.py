"""sbh_core.py -- sb3-handover PATH A (producer side): exact SEMI-Burns handover search for UNTIED nodes.

Node semantics (frame programme, FRAMEWORK sec. 0/5; bnb2 untied classes, n = 1 each, 17 classes): a packing P of 17
closed unit squares in [0,L]^2, L <= T, stretched to side T (centres times T/L about the origin, angles unchanged),
has one square in each class k: centre in the closed box [x0,x1]x[y0,y1] (side-T coordinates), tan(theta/2) in
[k0/6000, min(k1/6000, THI)] with sign in `signs` (theta modulo pi/2).  L >= L_min = 466001/100000 (Kleddamag, EXTERN).

Handover witness (one per L-piece [La,Lb] of a tiling of [L_min, T]):  g in D4 (convention of check_geo2 / tg10:
g = r + 4f, r quarter turns (x,y) -> (T-y, x), then (x,y) -> (y,x) if f = 1; angles negated iff f = 1), tau in [0,1],
layer X of SEMI-Burns (sb2-cert Table 1; 'EF' = union of the certified layers E and F, identical except for I_beta,
which are adjacent), injective pi: pocket label -> class index.
Transfer (BEWIESEN, note sec. 2): for L in [La,Lb] the points z' = xi*L/T + tau*(T-L) (xi = g-image of the stretched
centre) are the centres of the packing g_L(P) + tau(T-L)(1,1), which lies in [0,T]^2; angles of g_L(P) are the image
angles.  If every such packing lies in the chart set C_X (sb2 Definition 1, anchored at (0,0)), SEMI-Burns (sb2
Theorem 2) gives T > L* = 4675540093604551/10^15, false.  Hence the node contains no packing with L in [La,Lb].
Chart rows are affine in z', z' is bilinear in (xi, L): the rows are checked at the 8 corners (x0|x1, y0|y1, La|Lb).
Angles (arb, 200 bits): frame q: image angle interval inside theta_q^R + [-ra, ra] + m pi/2; block q: deviations
d_q = theta - theta_q^R - m_q pi/2 in [a_q, b_q]; for EVERY packing a common beta in I_beta exists iff (per packing)
max d - ra <= min d + ra, max d - ra <= beta1, min d + ra >= beta0; over the box this holds iff
  b_q - a_q' <= 2 ra (q != q'),  b_q <= beta1 + ra,  a_q >= beta0 - ra   (all q, q' in the block).
"""
import os, sys, json, hashlib, itertools
from fractions import Fraction as Q
import flint

flint.ctx.prec = 200
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
T = Q(4675530093604551, 10 ** 15); LMIN = Q(466001, 100000); THI = Q(20711, 50000); NFULL = 2486
LSTAR = Q(4675540093604551, 10 ** 15)
F2_PATH = os.path.join(ROOT, 'data', 'burns_F2_exact.json')
F2_SHA = 'c84301ab5af66bffc84bba9cb0a9e2ba2c71120343cf3b77fbf8d5dd0f2bb0bc'
SPEC_SHA = {'A': ('spec_v3.json', '7c68d5f00ef19c880d0e5981a0aefdfd6476474e1ef5358a5740200e0796cade'),
            'B': ('spec_v5.json', '59ae1ab9b3bfbfc02bbb02df59870ab7d9fae4503fa0c94938799583150a66e7'),
            'C': ('spec_v6.json', 'f4a986d79d39f4aadb17439ec023e649a22e7c77d66b56b67aad90240f3c3c58'),
            'E': ('spec_v8.json', 'b03fc435d56ccdb20649a51ee2e81a20b2479d2a3371535a2b65a3f84a059247'),
            'F': ('spec_v9.json', '194dbac637ed687a60882de4a5c943bc0178eb514b9e5146ea643d73d990b95b')}
POCKET = (3, 14, 11, 10, 16, 13, 9, 4); BLOCK = (14, 11, 10, 4); FRAME = (3, 16, 13, 9)
LAYER_ORDER = ('EF', 'A', 'C', 'B')
TAUS = (Q(1, 2), Q(0), Q(1), Q(1, 4), Q(3, 4))


def sha_file(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def load_ref():
    assert sha_file(F2_PATH) == F2_SHA, 'F2 reference hash'
    d = json.load(open(F2_PATH))
    ref = [dict(x=Q(s['x']), y=Q(s['y']), c=Q(s['cos']), s=Q(s['sin'])) for s in d['squares']]
    assert len(ref) == 17 and all(r['c'] ** 2 + r['s'] ** 2 == 1 for r in ref)
    return ref


def load_layers():
    L = {}
    for X, (fn, h) in SPEC_SHA.items():
        p = os.path.join(ROOT, 'data', fn)
        assert sha_file(p) == h, 'spec hash ' + fn
        s = json.load(open(p))
        L[X] = dict(rp=Q(s['rp']), ra=Q(s['ra']), beta=tuple(Q(v) for v in s['beta_range']),
                    s14=tuple(Q(v) for v in s['s14_range']), s4=tuple(Q(v) for v in s['s4_range']),
                    s16=tuple(Q(v) for v in s['s16_range']))
    E, Fl = L['E'], L['F']
    assert all(E[k] == Fl[k] for k in ('rp', 'ra', 's14', 's4', 's16')) and Fl['beta'][1] == E['beta'][0]
    L['EF'] = dict(E, beta=(Fl['beta'][0], E['beta'][1]))
    return L


REF = load_ref(); LAYERS = load_layers()
U_ = (REF[14]['c'], REF[14]['s']); V_ = (-REF[14]['s'], REF[14]['c'])
_A = lambda z: flint.arb(z.numerator) / flint.arb(z.denominator)
HALFPI = flint.arb.pi() / 2
THR = {q: flint.arb.atan2(_A(REF[q]['s']), _A(REF[q]['c'])) for q in POCKET}


def qhi(x):
    m, e = x.upper().mid().man_exp(); return Q(int(m)) * Q(2) ** int(e)


def qlo(x):
    m, e = x.lower().mid().man_exp(); return Q(int(m)) * Q(2) ** int(e)


def tang(k):
    return THI if k >= NFULL else Q(k, 6000)


def class_angle(c):
    """superset interval [lo, hi] (arb, radians, one representative) of the class angle set theta (mod pi/2)"""
    a, b = tang(int(c['k0'])), tang(int(c['k1']))
    A, B = 2 * _A(a).atan(), 2 * _A(b).atan()
    s = sorted(int(v) for v in c['signs'])
    if s == [1]:
        return A, B
    if s == [-1]:
        return -B, -A
    assert s == [-1, 1]
    if int(c['k0']) == 0:
        return -B, B
    if int(c['k1']) >= NFULL:                    # |theta| in [A, 45 deg] both signs: contiguous mod pi/2
        return A, HALFPI - A
    return -B, B                                 # hull of the two sign pieces (superset)


def d4_box(g, box):
    x0, x1, y0, y1 = box
    r, f = g % 4, g // 4
    pts = []
    for (x, y) in ((x0, y0), (x1, y1)):
        for _ in range(r):
            x, y = T - y, x
        if f:
            x, y = y, x
        pts.append((x, y))
    return (min(pts[0][0], pts[1][0]), max(pts[0][0], pts[1][0]), min(pts[0][1], pts[1][1]), max(pts[0][1], pts[1][1]))


def node_squares(classes):
    """validate an untied node (17 classes, or 8..16 kept squares after the sub-packing lemma) and return
    [(box (Fractions), (lo, hi) arb)]"""
    assert 8 <= len(classes) <= 17, '8 <= number of squares <= 17'
    out = []
    for c in classes:
        assert int(c.get('n', 1)) == 1, 'untied: n == 1'
        box = tuple(Q(str(v)) for v in c['box'])
        assert box[0] >= 0 and box[2] >= 0 and box[0] <= box[1] <= T and box[2] <= box[3] <= T, 'box range'
        assert 0 <= int(c['k0']) < int(c['k1']) <= NFULL
        out.append((box, class_angle(c)))
    return out


def rows_ok(q, X, pts):
    """exact position rows of pocket label q (layer X) at the given points z'"""
    ly = LAYERS[X]; rp = ly['rp']; R = REF[q]
    for (x, y) in pts:
        dx, dy = x - R['x'], y - R['y']
        if q == 14:
            s = dx * U_[0] + dy * U_[1]; t = dx * V_[0] + dy * V_[1]; lo, hi = ly['s14']
        elif q == 4:
            s = dx * V_[0] + dy * V_[1]; t = dx * U_[0] + dy * U_[1]; lo, hi = ly['s4']
        elif q == 16:
            s, t = dx, dy; lo, hi = ly['s16']
        else:
            s, t = dx, dy; lo = hi = Q(0)
        if not (lo - rp <= s <= hi + rp and -rp <= t <= rp):
            return False
    return True


def placed_points(box, La, Lb, tau):
    x0, x1, y0, y1 = box
    return [(x * L / T + tau * (T - L), y * L / T + tau * (T - L)) for x in (x0, x1) for y in (y0, y1) for L in (La, Lb)]


def dev_interval(q, lo, hi):
    """(m, a, b): deviations theta - theta_q^R - m pi/2 in [a, b] (arb) with m nearest"""
    mid = (lo + hi) / 2 - THR[q]
    m = int(round(float((mid / HALFPI).mid())))
    return m, lo - THR[q] - m * HALFPI, hi - THR[q] - m * HALFPI


def angle_cand(q, X, lo, hi):
    """None if impossible, else ('F',) or ('B', a, b) for block labels"""
    ly = LAYERS[X]; ra = _A(ly['ra'])
    m, a, b = dev_interval(q, lo, hi)
    if q in FRAME:
        return ('F',) if (a >= -ra and b <= ra) else None
    b0, b1 = _A(ly['beta'][0]), _A(ly['beta'][1])
    if (b <= b1 + ra) and (a >= b0 - ra) and (b - a <= 4 * ra):
        return ('B', a, b)
    return None


def block_pair_ok(X, ab1, ab2):
    ra2 = 2 * _A(LAYERS[X]['ra'])
    return (ab1[1] - ab2[0] <= ra2) and (ab2[1] - ab1[0] <= ra2)


EPS = 1e-9                                        # float pre-filter margin (skips only; every PASS is exact)
_REFF = {q: (float(REF[q]['x']), float(REF[q]['y'])) for q in POCKET}
_UF = (float(U_[0]), float(U_[1])); _VF = (float(V_[0]), float(V_[1]))
_THRF = {q: float(THR[q].mid()) for q in POCKET}
_LYF = {X: dict(rp=float(ly['rp']), ra=float(ly['ra']), b0=float(ly['beta'][0]), b1=float(ly['beta'][1]),
                s14=tuple(map(float, ly['s14'])), s4=tuple(map(float, ly['s4'])), s16=tuple(map(float, ly['s16'])))
        for X, ly in LAYERS.items()}
_HPF = math_pi_half = 1.5707963267948966


def _rows_float(q, X, pts):
    ly = _LYF[X]; rp = ly['rp']; rx, ry = _REFF[q]
    for (x, y) in pts:
        dx, dy = x - rx, y - ry
        if q == 14:
            s_ = dx * _UF[0] + dy * _UF[1]; t_ = dx * _VF[0] + dy * _VF[1]; lo, hi = ly['s14']
        elif q == 4:
            s_ = dx * _VF[0] + dy * _VF[1]; t_ = dx * _UF[0] + dy * _UF[1]; lo, hi = ly['s4']
        elif q == 16:
            s_, t_ = dx, dy; lo, hi = ly['s16']
        else:
            s_, t_ = dx, dy; lo = hi = 0.0
        if not (lo - rp - EPS <= s_ <= hi + rp + EPS and -rp - EPS <= t_ <= rp + EPS):
            return False
    return True


class Ctx:
    """per-node caches: D4 images (exact + float), angle candidates per (layer, label, square, g)"""
    def __init__(self, sq):
        self.sq = sq; self.img = {}; self.acache = {}

    def image(self, g):
        if g not in self.img:
            out = []
            for box, (lo, hi) in self.sq:
                b = d4_box(g, box)
                ilo, ihi = (lo, hi) if g < 4 else (-hi, -lo)
                out.append((b, tuple(float(v) for v in b), ilo, ihi, float(ilo.mid()), float(ihi.mid())))
            self.img[g] = out
        return self.img[g]

    def angle(self, X, q, j, g):
        key = (X, q, j, g)
        if key not in self.acache:
            b, bf, ilo, ihi, flo, fhi = self.image(g)[j]
            ly = _LYF[X]; ra = ly['ra']
            m = round(((flo + fhi) / 2 - _THRF[q]) / _HPF)
            fa, fb = flo - _THRF[q] - m * _HPF, fhi - _THRF[q] - m * _HPF
            if q in FRAME:
                ok = fa >= -ra - EPS and fb <= ra + EPS
            else:
                ok = fb <= ly['b1'] + ra + EPS and fa >= ly['b0'] - ra - EPS and fb - fa <= 4 * ra + EPS
            self.acache[key] = angle_cand(q, X, ilo, ihi) if ok else None
        return self.acache[key]


def search_piece(sq, La, Lb, layers=LAYER_ORDER, taus=TAUS, gs=range(8), ctx=None):
    """witness dict for the L-piece [La, Lb] or None"""
    ctx = ctx or Ctx(sq)
    Laf, Lbf, Tf = float(La), float(Lb), float(T)
    for X in layers:
        for tau in taus:
            tf = float(tau)
            for g in gs:
                img = ctx.image(g)
                cand = {}
                for q in POCKET:
                    cq = []
                    for j, (b, bf, ilo, ihi, flo, fhi) in enumerate(img):
                        ac = ctx.angle(X, q, j, g)
                        if ac is None:
                            continue
                        ptsf = [(x * L / Tf + tf * (Tf - L), y * L / Tf + tf * (Tf - L)) for x in (bf[0], bf[1])
                                for y in (bf[2], bf[3]) for L in (Laf, Lbf)]
                        if not _rows_float(q, X, ptsf):
                            continue
                        if not rows_ok(q, X, placed_points(b, La, Lb, tau)):
                            continue
                        cq.append((j, ac))
                    if not cq:
                        break
                    cand[q] = cq
                if len(cand) < len(POCKET):
                    continue
                order = sorted(POCKET, key=lambda q: len(cand[q]))

                def dfs(k, used, chosen):
                    if k == len(order):
                        return dict(chosen)
                    q = order[k]
                    for j, ac in cand[q]:
                        if j in used:
                            continue
                        if ac[0] == 'B' and not all(block_pair_ok(X, ac[1:], chosen_ac[1:])
                                                    for q2, (j2, chosen_ac) in chosen.items() if chosen_ac[0] == 'B'):
                            continue
                        chosen[q] = (j, ac)
                        r = dfs(k + 1, used | {j}, chosen)
                        if r:
                            return r
                        del chosen[q]
                    return None
                r = dfs(0, frozenset(), {})
                if r:
                    return dict(L=[str(La), str(Lb)], tau=str(tau), layer=X, g=g, pi={str(q): r[q][0] for q in POCKET})
    return None


def search(classes, max_split=3, **kw):
    """witness {'pieces': [...]} covering [L_min, T] by 2^s equal L-pieces (s <= max_split), or None"""
    sq = node_squares(classes); ctx = Ctx(sq)
    for s in range(max_split + 1):
        n = 2 ** s; pieces = []
        for i in range(n):
            La = LMIN + (T - LMIN) * i / n; Lb = LMIN + (T - LMIN) * (i + 1) / n
            w = search_piece(sq, La, Lb, ctx=ctx, **kw)
            if w is None:
                break
            pieces.append(w)
        else:
            return dict(format='sb3-semiburns-untied/1', L_min=str(LMIN), T=str(T), nsq=len(classes), pieces=pieces)
    return None


def canon_untied(classes):
    return [dict(name=str(c.get('name', 'c')), n=int(c.get('n', 1)), box=[str(Q(str(v))) for v in c['box']],
                 k0=int(c['k0']), k1=int(c['k1']), signs=sorted(int(v) for v in c['signs'])) for c in classes]


def binding_sha256(classes):
    return hashlib.sha256(json.dumps(canon_untied(classes), sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def verify_witness(classes, w):
    """PATH A re-verification of a GIVEN witness (producer-side code, exact): returns True/False"""
    try:
        sq = node_squares(classes)
        if w.get('format') != 'sb3-semiburns-untied/1' or int(w.get('nsq', -1)) != len(classes):
            return False
        if w.get('binding_sha256') != binding_sha256(classes):
            return False
        ivs = []
        for p in w['pieces']:
            X = p['layer']; g = int(p['g']); tau = Q(p['tau']); La, Lb = Q(p['L'][0]), Q(p['L'][1])
            if X not in LAYERS or not (0 <= g <= 7) or not (0 <= tau <= 1) or not (LMIN <= La < Lb <= T):
                return False
            pi = {int(k): int(v) for k, v in p['pi'].items()}
            if sorted(pi) != sorted(POCKET) or len(set(pi.values())) != 8 or not all(0 <= j < len(sq) for j in pi.values()):
                return False
            blk = {}
            for q, j in pi.items():
                box, (lo, hi) = sq[j]
                b = d4_box(g, box); ilo, ihi = (lo, hi) if g < 4 else (-hi, -lo)
                ac = angle_cand(q, X, ilo, ihi)
                if ac is None or not rows_ok(q, X, placed_points(b, La, Lb, tau)):
                    return False
                if ac[0] == 'B':
                    blk[q] = ac[1:]
            for q in blk:
                for q2 in blk:
                    if q != q2 and not block_pair_ok(X, blk[q], blk[q2]):
                        return False
            ivs.append((La, Lb))
        ivs.sort()
        if not ivs or ivs[0][0] != LMIN or ivs[-1][1] != T or any(b != c for (a, b), (c, d) in zip(ivs, ivs[1:])):
            return False
        return True
    except (AssertionError, KeyError, ValueError, TypeError):
        return False


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == '--verify':
    # path A re-verification of a stored witness: sbh_core.py --verify CERT.json NODE.json  (exit 0 PASS, 1 FAIL)
    w_ = json.load(open(sys.argv[2])); nd_ = json.load(open(sys.argv[3])); cl_ = nd_['classes'] if isinstance(nd_, dict) else nd_
    ok_ = verify_witness(cl_, w_) and ('classes' not in w_ or w_['classes'] == canon_untied(cl_))
    print(json.dumps(dict(verdict='PASS' if ok_ else 'FAIL', path='A'))); sys.exit(0 if ok_ else 1)
elif __name__ == '__main__':
    node = json.load(open(sys.argv[1]))
    cls = node['classes'] if isinstance(node, dict) else node
    w = search(cls)
    if w is None:
        print(json.dumps(dict(verdict='FAIL'))); sys.exit(1)
    w['binding_sha256'] = binding_sha256(cls); w['classes'] = canon_untied(cls)
    if len(sys.argv) > 2:
        open(sys.argv[2], 'w').write(json.dumps(w, indent=1, sort_keys=True) + '\n')
    print(json.dumps(dict(verdict='PASS', pieces=[(p['L'], p['layer'], p['g'], p['tau']) for p in w['pieces']])))
