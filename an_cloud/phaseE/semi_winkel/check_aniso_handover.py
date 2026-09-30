#!/usr/bin/env python3
"""e2-semi-angle: exact handover checker  Step 2c residual node -> SEMI-ANISO (profile AN873) or SEMI-E1.

Extends the a3a checker (check_semi_handover.py, copied unchanged next to this file and used as a library for the
front end, the D4 action, the half-angle chain and the E1 data of both paths).

PROFILES AN873 / AN873P34 (anisotropic radii, all in the ONE fixed labelled E1 frame of SEMI-E1):
  positions |X*L/T + (U-L)/2 - a_i| <= RP (both coordinates, L in {L_min, U}), RP = 3/100 (AN873; as a3a with r = 3/100)
            or RP = 17/500 (AN873P34; as a3a with r = 17/500) -- each profile needs its own node certificate
            (data/an873 resp. data/an873p34) and T1-AN run (data/satA_an_cert_AN873[P34].json)
  angles    tilted core squares {0,3,5,7,8}: within RT = 873/10000 rad (5.002 deg) of theta_i^E1 (mod pi/2)
            other core squares:               within RA = 17/500 rad of theta_i^E1
SLOT FORM (optional "slot_labels": {"13": cls, "4": cls, "2": cls}, classes with n = 1, distinct from the core
classes): for the triples (H,S,K) = (3,13,12), (8,4,16) (STRUT lemma, local_e1_v2.tex Lemma 8.1, P = P_{K,1}) and the
pair (2,6) (SHELF lemma, midpoint form) the checker verifies over the node boxes (actual packing: centres X*L/T,
L in [L_min, U]; only centre differences enter):
  (i)  SAT designation: every edge line of (S,K) except edge 3 of S, of (S,H) except edge 3 of H [case A] and edge 1
       of S [case B], of (2,6) except edge 1 of 2 [A] and edge 3 of 6 [B] is EXCLUDED (some vertex strictly on the
       wrong side over the whole box, vertex form);
  (ii) for every designated line not excluded, its case condition: STRUT (A) tan(|phi|/2) <= 1/2 - |beta|,
       STRUT (B) |f| <= 1/2 and h >= 1/2; SHELF |x(M6) - x2| <= (cos phi2 - |sin phi2|)/2 with |phi2| < pi/4.
  Then S13 >= 0, S4 >= 0 and y(M6) >= 1 hold exactly for every packing realising the node (Lemma STRUT, Lemma SHELF).
VERDICTS (both paths must agree; PATH A = python-flint arb (exact arb endpoints, outward), PATH B = exact Fractions; formula code
for the slot form is shared, arithmetic differs):
  PASS-SEMI  : the a3a test at r = 17/500 passes (SEMI-E1 Theorem x(i)); nothing else used.
  PASS-Z4    : core in the zone Z4 (squares 0,3,5,8 within 17/500, square 7 within RT; both paths): unconditional
               (Prop. AN-node, T1-AN, T2, s12b T3 at 17/500 re-certified with square 7 at RT, s12c Prop. 7, s12a D034).
  PASS-SLOT  : core in AN873 (both paths) and slot form verified (both paths).  Uses Theorem x(i), Proposition AN-node
               (VERIFIZIERT-EXAKT), T1-AN (VERIFIZIERT-EXAKT), T2, Lemmas STRUT/SHELF (BEWIESEN), wall-touch, Kleddamag.
  PASS-COND  : core in AN873, slot form not given or not verified: conclusion holds only under hypothesis H-SLOT-AN
               (SLOT-CONFINEMENT on the AN domain, OFFEN).
  FAIL       : otherwise.  Exit codes: 0 PASS-SEMI/PASS-Z4/PASS-SLOT, 4 PASS-COND, 1 FAIL, 2 input error, 3 paths disagree.
Conclusion of PASS-*: no packing of 17 unit squares in a square of side L < U realises the node.
"""
import json, os, sys, copy
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import check_semi_handover as H

RT = Fr(873, 10000); RA = Fr(17, 500)
PROFILES = {"AN873": Fr(3, 100), "AN873P34": Fr(17, 500)}     # profile -> position radius RP
RP = Fr(3, 100)                                               # set per request in check()
TILT = (0, 3, 5, 7, 8)
THB_SQ = (0, 3, 4, 5, 8, 13)          # E1 angle theta_B = 50.195 deg = psi_B + 90 deg (psi_B = -39.805 deg)
SQRT2M1_LO = Fr(41421, 100000)        # < sqrt(2) - 1
PROFILE = "AN873"                 # default profile


Z4_MODE = False                   # set per call: angle radii of the zone Z4 (only square 7 extended)
# Z4_CERTIFIED: SLOT-CONFINEMENT (s12b T3 at 17/500) re-certified with core square 7 at angle radius RT (queue 5 of
# e2-semi-angle: slot search + patched checkers A and B, final bins identical to s12b r0.034).  Set only after that.
Z4_CERTIFIED = True              # 30.09.2026 15:28: queue 5 done (search7 bins set-identical to s12b r0.034; checkers A7 and B7:
                                 # all stage lines identical to the certified s12b runs; control A7 with radius 1/2 fails stage 1)


def r_ang(i):
    if Z4_MODE:
        return RT if i == 7 else RA
    return RT if i in TILT else RA


# ------------------------------------------------------------------ core test, PATH A (arb) -------------------------
def core_a(nz):
    from flint import arb, fmpq
    from e1a import q
    A = H.get_A()
    M = H.D4_MATRIX[nz['g']]
    det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    Tq = q(H.T_STR)
    tau = [Tq if -1 in row else fmpq(0) for row in M]
    rP = arb(q(str(RP)))
    Lmin = q(str(nz['L_min'])); U = A.U; Ls = (arb(Lmin), U)
    half_pi = arb.pi() / 2
    out = dict(path='A', squares={}, pass_=not nz['structural_fails'])
    for i in H.CORE:
        if i not in nz['lab']:
            continue
        c = nz['classes'][nz['lab'][i]]
        bx = [q(str(v)) for v in c['box']]
        corners = [(bx[0], bx[2]), (bx[0], bx[3]), (bx[1], bx[2]), (bx[1], bx[3])]
        img = [(M[0][0] * px + M[0][1] * py + tau[0], M[1][0] * px + M[1][1] * py + tau[1]) for px, py in corners]
        X0, X1 = min(p[0] for p in img), max(p[0] for p in img)
        Y0, Y1 = min(p[1] for p in img), max(p[1] for p in img)
        ax, ay, th = A.pose(i)
        pos_ok = True
        for (V0, V1, a) in ((X0, X1, ax), (Y0, Y1, ay)):
            for V in (V0, V1):
                for L in Ls:
                    e = arb(V) * L / arb(Tq) + (U - L) / 2 - a
                    if not (e <= rP and e >= -rP):
                        pos_ok = False
        rA = arb(q(str(r_ang(i))))
        kk = round(float((th / half_pi).mid()))
        psi = th - kk * half_pi
        assert abs(psi) < arb.pi() / 4 - arb('0.001')
        a_t = arb(q(str(H.chain_a(c['k0'], nz['chain']))))
        b_t = arb(q(str(H.chain_b(c['k1'] - 1, nz['chain']))))
        signs_img = set(det * int(s) for s in c['signs'])
        if A.red(A.sq[i]['s']) == 0:
            ang_ok = bool(b_t <= (rA / 2).tan())
        else:
            sigma = 1 if psi > 0 else -1
            apsi = abs(psi)
            assert apsi + rA < arb.pi() / 4 and apsi - rA > 0, 'AN window crosses 0 or 45 deg'
            ang_ok = signs_img == {sigma} and bool(a_t >= ((apsi - rA) / 2).tan()) and bool(b_t <= ((apsi + rA) / 2).tan())
        if not (pos_ok and ang_ok):
            out['pass_'] = False
        out['squares'][i] = dict(cls=c['name'], pos_ok=pos_ok, ang_ok=ang_ok)
    return out


# ------------------------------------------------------------------ core test, PATH B (Fractions) -------------------
def core_b(nz):
    import e1b
    from e1b import iadd, isub, iscal, tan_lower
    B = H.get_B()
    sw, fx, fy = H.D4_FLAGS[nz['g']]
    eps = (-1) ** (sw + fx + fy)
    Lmin = Fr(nz['L_min']); U = B.U; T = H.T
    out = dict(path='B', squares={}, pass_=not nz['structural_fails'])
    for i in H.CORE:
        if i not in nz['lab']:
            continue
        c = nz['classes'][nz['lab'][i]]
        x0, x1, y0, y1 = (Fr(str(v)) for v in c['box'])
        Xi, Yi = ((y0, y1), (x0, x1)) if sw else ((x0, x1), (y0, y1))
        if fx:
            Xi = (T - Xi[1], T - Xi[0])
        if fy:
            Yi = (T - Yi[1], T - Yi[0])
        ax, ay = B.cen[i]
        pos_ok = True
        for (V0, V1), a in ((Xi, ax), (Yi, ay)):
            for V in (V0, V1):
                e1_ = isub(iadd((V * Lmin / T - Lmin / 2, V * Lmin / T - Lmin / 2), iscal(U, Fr(1, 2))), a)
                e2_ = isub(iscal(U, V / T), a)
                for e in (e1_, e2_):
                    if not (e[0] >= -RP and e[1] <= RP):
                        pos_ok = False
        kd, tau, sgn = B.kind[i]
        rho = tan_lower(r_ang(i) / 2)
        a_t, b_t = H.chain_a(c['k0'], nz['chain']), H.chain_b(c['k1'] - 1, nz['chain'])
        signs_img = set(eps * int(s) for s in c['signs'])
        if kd == 'axis':
            ang_ok = b_t <= rho
        else:
            lo_hi = (tau[1] - rho) / (1 + tau[1] * rho)
            hi_lo = (tau[0] + rho) / (1 - tau[0] * rho)
            assert tau[0] - rho > 0 and hi_lo < SQRT2M1_LO, 'AN window crosses 0 or 45 deg'
            ang_ok = signs_img == {sgn} and a_t >= lo_hi and b_t <= hi_lo
        if not (pos_ok and ang_ok):
            out['pass_'] = False
        out['squares'][i] = dict(cls=c['name'], pos_ok=pos_ok, ang_ok=ang_ok)
    return out


# ------------------------------------------------------------------ slot form: interval types -----------------------
class IB:
    """closed rational interval (PATH B)"""
    __slots__ = ('lo', 'hi')

    def __init__(self, lo, hi=None):
        self.lo = Fr(lo); self.hi = Fr(lo if hi is None else hi)
        assert self.lo <= self.hi

    def __add__(s, o):
        o = o if isinstance(o, IB) else IB(o)
        return IB(s.lo + o.lo, s.hi + o.hi)
    __radd__ = __add__

    def __neg__(s):
        return IB(-s.hi, -s.lo)

    def __sub__(s, o):
        o = o if isinstance(o, IB) else IB(o)
        return IB(s.lo - o.hi, s.hi - o.lo)

    def __rsub__(s, o):
        return (-s) + o

    def __mul__(s, o):
        o = o if isinstance(o, IB) else IB(o)
        p = (s.lo * o.lo, s.lo * o.hi, s.hi * o.lo, s.hi * o.hi)
        return IB(min(p), max(p))
    __rmul__ = __mul__

    def up(s):
        return s.hi

    def dn(s):
        return s.lo

    def absup(s):
        return max(abs(s.lo), abs(s.hi))


class IA:
    """PATH A interval: pair of EXACT arb endpoints (python-flint); every operation forms arb products/sums of the
    endpoints and keeps the outward ends (.lower() of the lower candidates, .upper() of the upper ones)."""
    __slots__ = ('lo', 'hi')

    @staticmethod
    def _fr(a):
        m, e = a.man_exp()
        return Fr(int(m)) * Fr(2) ** int(e)

    def __init__(self, lo, hi=None):
        from flint import arb, fmpq
        lo = Fr(lo); hi = Fr(lo if hi is None else hi)
        self.lo = arb(fmpq(lo.numerator, lo.denominator)).lower()
        self.hi = arb(fmpq(hi.numerator, hi.denominator)).upper()
        assert IA._fr(self.lo) <= IA._fr(self.hi)

    @staticmethod
    def of(lo, hi):
        x = IA.__new__(IA); x.lo = lo; x.hi = hi; return x

    def __add__(s, o):
        o = o if isinstance(o, IA) else IA(o)
        return IA.of((s.lo + o.lo).lower(), (s.hi + o.hi).upper())
    __radd__ = __add__

    def __neg__(s):
        return IA.of(-s.hi, -s.lo)

    def __sub__(s, o):
        o = o if isinstance(o, IA) else IA(o)
        return IA.of((s.lo - o.hi).lower(), (s.hi - o.lo).upper())

    def __rsub__(s, o):
        return (-s) + o

    def __mul__(s, o):
        o = o if isinstance(o, IA) else IA(o)
        ps = [x * y for x in (s.lo, s.hi) for y in (o.lo, o.hi)]
        return IA.of(min((p.lower() for p in ps), key=IA._fr), max((p.upper() for p in ps), key=IA._fr))
    __rmul__ = __mul__

    def up(s):
        return IA._fr(s.hi)

    def dn(s):
        return IA._fr(s.lo)

    def absup(s):
        return max(abs(s.up()), abs(s.dn()))


def _cs_from_t(tl, th):
    """exact rational enclosure of cos, sin of theta = 2 atan t, t in [tl, th] subset (-1, 1)"""
    c = lambda t: (1 - t * t) / (1 + t * t)
    s = lambda t: 2 * t / (1 + t * t)
    if tl <= 0 <= th:
        clo, chi = min(c(tl), c(th)), Fr(1)
    else:
        m, M = min(abs(tl), abs(th)), max(abs(tl), abs(th))
        clo, chi = c(M), c(m)
    return (clo, chi), (s(tl), s(th))


def slot_geometry(nz, slot_lab, IT, Uenc):
    """per square in {2,4,13,3,12,8,16,6}: g-image centre interval (node coordinates, side T), E1-frame cos/sin
    intervals, signed half-angle tangent interval.  IT = interval type; Uenc = rational enclosure (lo, hi) of U."""
    M = H.D4_MATRIX[nz['g']]
    det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    T = H.T
    tau = [T if -1 in row else Fr(0) for row in M]
    geo = {}
    cls_of = dict(nz['lab']); cls_of.update(slot_lab)
    for i in (2, 4, 13, 3, 12, 8, 16, 6):
        c = nz['classes'][cls_of[i]]
        bx = [Fr(str(v)) for v in c['box']]
        corners = [(bx[0], bx[2]), (bx[0], bx[3]), (bx[1], bx[2]), (bx[1], bx[3])]
        img = [(M[0][0] * px + M[0][1] * py + tau[0], M[1][0] * px + M[1][1] * py + tau[1]) for px, py in corners]
        X = (min(p[0] for p in img), max(p[0] for p in img)); Y = (min(p[1] for p in img), max(p[1] for p in img))
        a_t, b_t = H.chain_a(c['k0'], nz['chain']), H.chain_b(c['k1'] - 1, nz['chain'])
        sg = set(det * int(s) for s in c['signs'])
        if b_t >= SQRT2M1_LO:
            raise ValueError('class %s: angle window reaches 45 deg' % c['name'])
        if sg == {1}:
            tl, th = a_t, b_t
        elif sg == {-1}:
            tl, th = -b_t, -a_t
        else:
            tl, th = -b_t, b_t
        (clo, chi), (slo, shi) = _cs_from_t(tl, th)
        C, S = IT(clo, chi), IT(slo, shi)
        if i in THB_SQ:                      # E1 frame: theta = theta_rep + 90 deg
            if sg != {-1}:
                raise ValueError('square %d: E1-type angle needs the negative sign class (psi_B < 0)' % i)
            C, S = -S, C
        geo[i] = dict(X=X, Y=Y, C=C, S=S, t=(tl, th), name=c['name'])
    Lr = (H.L_KLEDDAMAG if False else Fr(str(nz['L_min'])), Uenc[1])
    lam = IT(Lr[0] / T, Lr[1] / T)        # L/T, L in [L_min, U]
    return geo, lam


def _diff(geo, IT, lam, q, o):
    """centre difference a_q - a_o of the actual packing (interval vector)"""
    dx = IT(geo[q]['X'][0] - geo[o]['X'][1], geo[q]['X'][1] - geo[o]['X'][0]) * lam
    dy = IT(geo[q]['Y'][0] - geo[o]['Y'][1], geo[q]['Y'][1] - geo[o]['Y'][0]) * lam
    return dx, dy


EPS = ((1, 1), (-1, 1), (-1, -1), (1, -1))


def _normal(g, m):
    C, S = g['C'], g['S']
    return [(C, S), (-S, C), (-C, -S), (S, -C)][m]


def _vertex_rel(geo, IT, lam, q, k, o):
    """P_{q,k} - a_o"""
    dx, dy = _diff(geo, IT, lam, q, o)
    e1, e2 = EPS[k]
    Cq, Sq = geo[q]['C'], geo[q]['S']
    return dx + (Cq * e1 - Sq * e2) * Fr(1, 2), dy + (Sq * e1 + Cq * e2) * Fr(1, 2)


def line_excluded(geo, IT, lam, o, m, q):
    n = _normal(geo[o], m)
    for k in range(4):
        px, py = _vertex_rel(geo, IT, lam, q, k, o)
        if (n[0] * px + n[1] * py - Fr(1, 2)).up() < 0:
            return True
    return False


def strut_check(geo, IT, lam, Hh, S, K):
    rep = {}
    # (S,K): only edge 3 of S may separate
    bad = [(o, m) for (o, qq) in ((S, K), (K, S)) for m in range(4) if (o, m) != (S, 3) and not line_excluded(geo, IT, lam, o, m, qq)]
    rep['SK_not_excluded'] = bad
    okSK = not bad
    # (S,H): only edge 3 of H (case A) or edge 1 of S (case B)
    badH = [(o, m) for (o, qq) in ((S, Hh), (Hh, S)) for m in range(4) if (o, m) not in ((Hh, 3), (S, 1)) and not line_excluded(geo, IT, lam, o, m, qq)]
    rep['SH_not_excluded'] = badH
    okSH = not badH
    needA = not line_excluded(geo, IT, lam, Hh, 3, S)
    needB = not line_excluded(geo, IT, lam, S, 1, Hh)
    # P - a_H, P - a_S with P = P_{K,1}
    pHx, pHy = _vertex_rel(geo, IT, lam, K, 1, Hh)
    pSx, pSy = _vertex_rel(geo, IT, lam, K, 1, S)
    CH, SH_ = geo[Hh]['C'], geo[Hh]['S']
    CS, SS = geo[S]['C'], geo[S]['S']
    okA = True
    if needA:
        tS, tH = geo[S]['t'], geo[Hh]['t']
        F = lambda a, b: (a - b) / (1 + a * b)
        tanhalf = max(abs(F(tS[1], tH[0])), abs(F(tS[0], tH[1])))
        beta = CS * pSx + SS * pSy
        rep['A'] = dict(tan_half_phi_up=float(tanhalf), beta_absup=float(beta.absup()))
        okA = tanhalf < SQRT2M1_LO and tanhalf <= Fr(1, 2) - beta.absup()
    okB = True
    if needB:
        f = CH * pHx + SH_ * pHy
        h = SH_ * pHx - CH * pHy
        rep['B'] = dict(f_absup=float(f.absup()), h_dn=float(h.dn()))
        okB = f.absup() <= Fr(1, 2) and h.dn() >= Fr(1, 2)
    rep.update(needA=needA, needB=needB, okA=okA, okB=okB)
    rep['ok'] = bool(okSK and okSH and okA and okB and (needA or needB))
    return rep


def shelf_check(geo, IT, lam):
    rep = {}
    bad = [(o, m) for (o, qq) in ((2, 6), (6, 2)) for m in range(4) if (o, m) not in ((2, 1), (6, 3)) and not line_excluded(geo, IT, lam, o, m, qq)]
    rep['not_excluded'] = bad
    dx, _ = _diff(geo, IT, lam, 6, 2)
    xm = dx + geo[6]['S'] * Fr(1, 2)                    # x(M6) - x2
    C2, S2 = geo[2]['C'], geo[2]['S']
    rhs = (C2 - IT(S2.absup(), S2.absup())) * Fr(1, 2)  # (cos phi2 - |sin phi2|)/2 (lower bound via |sin| <= absup)
    rep.update(xm_absup=float(xm.absup()), rhs_dn=float(rhs.dn()))
    rep['ok'] = bool(not bad and xm.absup() <= rhs.dn())
    return rep


def slot_path(nz, slot_lab, path):
    if path == 'A':
        from e1a import q
        A = H.get_A()
        U = A.U
        m, e = U.upper().man_exp(); Uhi = Fr(int(m)) * Fr(2) ** int(e)
        IT = IA
    else:
        B = H.get_B(); Uhi = B.U[1]; IT = IB
    geo, lam = slot_geometry(nz, slot_lab, IT, (None, Uhi))
    r13 = strut_check(geo, IT, lam, 3, 13, 12)
    r4 = strut_check(geo, IT, lam, 8, 4, 16)
    r2 = shelf_check(geo, IT, lam)
    return dict(path=path, S13=r13, S4=r4, shelf=r2, pass_=bool(r13['ok'] and r4['ok'] and r2['ok']))


# ------------------------------------------------------------------ driver -------------------------------------------
def check(req):
    global RP
    prof = req.get('profile', PROFILE)
    if prof not in PROFILES:
        raise H.InputError('profile must be one of %s' % sorted(PROFILES))
    RP = PROFILES[prof]
    base = copy.deepcopy(req); base['r'] = '17/500'; base.pop('slot_labels', None); base.pop('profile', None)
    semi = H.check(base)
    nz = H.normalize(base)
    res = dict(profile=prof, RP=str(RP), node_id=nz['node'].get('id'), g=nz['g'], L_min=str(nz['L_min']),
               semi_17_500=semi['verdict'], provenance=H.provenance())
    if semi['verdict'] == 'PASS':
        res['verdict'] = 'PASS-SEMI'; res['theorem'] = 'SEMI-E1 Theorem x(i)'
        return res
    ca, cb = core_a(nz), core_b(nz)
    agree = ca['pass_'] == cb['pass_'] and all((ca['squares'][i]['pos_ok'], ca['squares'][i]['ang_ok']) ==
                                                 (cb['squares'][i]['pos_ok'], cb['squares'][i]['ang_ok']) for i in ca['squares'])
    res['core'] = dict(A=ca['pass_'], B=cb['pass_'], agree=agree,
                       failing=sorted(i for i in ca['squares'] if not (ca['squares'][i]['pos_ok'] and ca['squares'][i]['ang_ok'])))
    if not agree:
        res['verdict'] = 'DISAGREE'; return res
    if not ca['pass_']:
        res['verdict'] = 'FAIL'; return res
    global Z4_MODE
    if Z4_CERTIFIED:
        Z4_MODE = True
        try:
            za, zb = core_a(nz), core_b(nz)
        finally:
            Z4_MODE = False
        res['core_Z4'] = dict(A=za['pass_'], B=zb['pass_'])
        if za['pass_'] != zb['pass_']:
            res['verdict'] = 'DISAGREE'; return res
        if za['pass_']:
            res['verdict'] = 'PASS-Z4'
            res['theorem'] = ('SEMI-ANISO in the zone Z4 (profile %s): Prop. AN-node + T1-AN + T2 + [TF] T3 at 17/500 with square 7 '
                              'at angle radius 873/10000 (e2 queue 5) + [SL4] Prop. 7 + [S4] STRUT-4 D034; Theorem x(i) on the SEMI cube' % prof)
            return res
    sl = req.get('slot_labels')
    if not sl:
        res['verdict'] = 'PASS-COND'; res['hypothesis'] = 'H-SLOT-AN (OFFEN)'; return res
    names = {}
    for idx, c in enumerate(nz['classes']):
        names.setdefault(c['name'], []).append(idx)
    slot_lab = {}
    for k in ('13', '4', '2'):
        if k not in sl:
            raise H.InputError('slot_labels needs 13, 4, 2')
        v = sl[k]
        j = int(v[1:]) if isinstance(v, str) and v.startswith('#') else (names[v][0] if v in names and len(names[v]) == 1 else None)
        if j is None or not (0 <= j < len(nz['classes'])):
            raise H.InputError('slot label %s -> unknown/ambiguous class %r' % (k, v))
        slot_lab[int(k)] = j
    used = list(nz['lab'].values()) + list(slot_lab.values())
    sf = []
    if len(set(used)) != len(used):
        sf.append('slot labels not injective / collide with core classes')
    for k, j in slot_lab.items():
        if nz['classes'][j]['n'] != 1:
            sf.append('slot label %d -> class with n != 1' % k)
    if sf:
        res['verdict'] = 'PASS-COND'; res['slot_structural_fails'] = sf; res['hypothesis'] = 'H-SLOT-AN (OFFEN)'; return res
    try:
        sa, sb = slot_path(nz, slot_lab, 'A'), slot_path(nz, slot_lab, 'B')
    except ValueError as e:
        res['verdict'] = 'PASS-COND'; res['slot_error'] = str(e); res['hypothesis'] = 'H-SLOT-AN (OFFEN)'; return res
    res['slot'] = dict(A=sa, B=sb)
    same = all(sa[k]['ok'] == sb[k]['ok'] for k in ('S13', 'S4', 'shelf'))
    if not same:
        res['verdict'] = 'DISAGREE'; return res
    if sa['pass_']:
        res['verdict'] = 'PASS-SLOT'
        res['theorem'] = 'SEMI-ANISO Theorem AN-slot, profile %s (Theorem x(i) + Prop. AN-node + T1-AN + T2 + Lemmas STRUT/SHELF)' % prof
    else:
        res['verdict'] = 'PASS-COND'; res['hypothesis'] = 'H-SLOT-AN (OFFEN)'
    return res


EXIT = {'PASS-SEMI': 0, 'PASS-SLOT': 0, 'PASS-Z4': 0, 'PASS-COND': 4, 'FAIL': 1, 'DISAGREE': 3}


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('request'); ap.add_argument('--out')
    a = ap.parse_args(argv)
    try:
        res = check(json.load(open(a.request)))
    except H.InputError as e:
        print('INPUT ERROR:', e); return 2
    if a.out:
        json.dump(res, open(a.out, 'w'), indent=1, default=str)
    print(res['verdict'], json.dumps({k: v for k, v in res.items() if k in ('core', 'semi_17_500', 'hypothesis')}, default=str))
    return EXIT[res['verdict']]


if __name__ == '__main__':
    sys.exit(main())
