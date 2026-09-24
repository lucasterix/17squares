"""bit-audit (Team B, B-20260924-010 rev 5): symbolic coefficient-size certificate
for the event polynomials of the FREE-SQUARE-Q4 construction (ROTATION_ARCS.tex
Thm 8 at bcaef021, as summarised by the reduction hypothesis of
BIT_COMPLEXITY.tex at 493b301e).

What is computed (exact, stdlib only, fractions.Fraction, explicit raises):
  Every input rational is a symbol.  Roles 1,2,3 carry the data of the obstacles
  owning line 1, line 2 and the tested row (X,Y centre, K side, C,S frame); A is
  the moving side, L the container side.  Distinct roles use distinct symbols;
  coinciding obstacles are obtained by substitution, which cannot increase the
  bound below (max of a sum of exponents <= sum of maxima; |c1+c2|<=|c1|+|c2|).
  Each row is written in q=tan(theta/2) after multiplication by D=1+q^2, exactly
  as in solver.py (normal components and right-hand side are q-polynomials).
  All 36 row kinds are enumerated: 4 walls, 16 obstacle-owned fixed normals
  (2 axes x 2 signs x 4 sector sign patterns), 16 moving-owned rotating normals
  (4 normals x 4 sector sign patterns).  Every sector sign pattern is included,
  so the result covers every sector.
  For every ordered pair of line kinds with det not identically 0 and every
  tested row kind: num = t2*det - t0*nx - t1*ny (Cramer numerator, = det*slack);
  P4 = num/(1+q^2) must be exact and have q-degree <= 4.
  For mixed (fixed, rotating) pairs the paper's forms (3) and (4) are checked to
  be identical to P4 as polynomials in q and all symbols.
  Size bound: if every input is n/d with |n|,|d| <= 2^B - 1, then for a
  q-polynomial E with coefficients in Q[symbols], with delta_s the maximal
  exponent of symbol s, M the lcm of all rational denominators and l1 the
  maximal sum of |M c| over the monomials of one q-coefficient, the integer
  polynomial M * prod_s d_s^delta_s * E has every coefficient of bit length
  <= alpha*B + beta, alpha = sum_s delta_s, beta = ceil(log2 l1).
  The same bound is computed for det (centre denominator) and nx, ny (centre
  numerators).  The case list does not depend on m.

Replay:  python bitsize_symbolic.py   (never with -O; about 1-3 min)
Writes bitsize_symbolic_out.json; the last stdout line must be
BITSIZE_SYMBOLIC PASS.
"""
from fractions import Fraction as F
from math import lcm
import json, pathlib, itertools, time

HERE = pathlib.Path(__file__).resolve().parent


class AuditError(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise AuditError(msg)


SYMS = ['A', 'L'] + [v + str(r) for r in (1, 2, 3) for v in 'XYKCS']
NS = len(SYMS)
IDX = {s: i for i, s in enumerate(SYMS)}
ZERO_E = (0,) * NS

# ---- multivariate polynomials over Q: dict exponent-tuple -> Fraction ----


def mconst(c):
    c = F(c)
    return {ZERO_E: c} if c else {}


def mvar(s, coef=1):
    e = [0] * NS
    e[IDX[s]] = 1
    return {tuple(e): F(coef)}


def madd(a, b):
    r = dict(a)
    for k, v in b.items():
        nv = r.get(k, 0) + v
        if nv:
            r[k] = nv
        else:
            r.pop(k, None)
    return r


def mneg(a):
    return {k: -v for k, v in a.items()}


def mmul(a, b):
    r = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            k = tuple(x + y for x, y in zip(ka, kb))
            r[k] = r.get(k, 0) + va * vb
    return {k: v for k, v in r.items() if v}


# ---- q-polynomials with Q[symbols] coefficients: tuple of dicts ----


def qnorm(p):
    p = list(p)
    while p and not p[-1]:
        p.pop()
    return tuple(p)


def qc(coeffs):
    return qnorm(tuple(mconst(c) for c in coeffs))


def qadd(p, r):
    n = max(len(p), len(r))
    return qnorm(tuple(madd(p[i] if i < len(p) else {}, r[i] if i < len(r) else {}) for i in range(n)))


def qneg(p):
    return tuple(mneg(c) for c in p)


def qsub(p, r):
    return qadd(p, qneg(r))


def qmul(p, r):
    if not p or not r:
        return ()
    out = [dict() for _ in range(len(p) + len(r) - 1)]
    for i, a in enumerate(p):
        if not a:
            continue
        for j, b in enumerate(r):
            if b:
                out[i + j] = madd(out[i + j], mmul(a, b))
    return qnorm(tuple(out))


def qsm(p, m):
    """multiply q-poly p by multivariate constant m"""
    return qnorm(tuple(mmul(c, m) for c in p))


def qdiv_D(p):
    """exact division by D=1+q^2; raise if not exact"""
    p = [dict(c) for c in p]
    n = len(p)
    if n == 0:
        return ()
    need(n >= 3, 'division by 1+q^2 of a polynomial of degree < 2')
    quo = [dict() for _ in range(n - 2)]
    for k in range(n - 1, 1, -1):
        c = p[k]
        quo[k - 2] = c
        p[k] = {}
        p[k - 2] = madd(p[k - 2], mneg(c))
    need(not p[0] and not p[1], 'remainder of division by 1+q^2 is nonzero')
    return qnorm(tuple(quo))


D = qc([1, 0, 1])
Cq = qc([1, 0, -1])
Sq = qc([0, 2])
U = (Cq, Sq)
V = (qneg(Sq), Cq)


def sym(v, r):
    return mvar(v + str(r))


def half(m):
    return {k: v / 2 for k, v in m.items()}


def dotq(n, z):
    """n: pair of q-polys, z: pair of multivariate constants"""
    return qadd(qsm(n[0], z[0]), qsm(n[1], z[1]))


def row(kind, r):
    """Return (n0, n1, rhs) as q-polys, exactly as solver.make_rows scales them."""
    A = mvar('A')
    L = mvar('L')
    width = qsm(qadd(Cq, Sq), half(A))
    if kind[0] == 'wall':
        w = kind[1]
        nvec, b = {'left': ((-1, 0), None), 'right': ((1, 0), L),
                   'bottom': ((0, -1), None), 'top': ((0, 1), L)}[w]
        rhs = qneg(width) if b is None else qsub(qsm(D, b), width)
        return (qsm(D, mconst(nvec[0])), qsm(D, mconst(nvec[1])), rhs)
    X, Y, K, Cs, Ss = (sym(v, r) for v in 'XYKCS')
    if kind[0] == 'fixed':
        _, axis, s, s1, s2 = kind
        e = (Cs, Ss) if axis == 0 else (mneg(Ss), Cs)
        n = (mmul(mconst(s), e[0]), mmul(mconst(s), e[1]))
        proj_u = dotq(U, n)
        proj_v = dotq(V, n)
        h = qsm(qadd(qsm(proj_u, mconst(s1)), qsm(proj_v, mconst(s2))), half(A))
        c0 = madd(madd(mmul(n[0], X), mmul(n[1], Y)), mneg(half(K)))
        rhs = qsub(qsm(D, c0), h)
        return (qsm(D, n[0]), qsm(D, n[1]), rhs)
    if kind[0] == 'rot':
        _, which, t1, t2 = kind
        N = {'U': U, 'V': V, '-U': (qneg(U[0]), qneg(U[1])), '-V': (qneg(V[0]), qneg(V[1]))}[which]
        pu = dotq(N, (Cs, Ss))
        pv = dotq(N, (mneg(Ss), Cs))
        h = qsm(qadd(qsm(pu, mconst(t1)), qsm(pv, mconst(t2))), half(K))
        rhs = qsub(qsub(dotq(N, (X, Y)), qsm(D, half(A))), h)
        return (N[0], N[1], rhs)
    raise AuditError('unknown kind')


KINDS = [('wall', w) for w in ('left', 'right', 'bottom', 'top')]
KINDS += [('fixed', ax, s, s1, s2) for ax in (0, 1) for s in (1, -1) for s1 in (1, -1) for s2 in (1, -1)]
KINDS += [('rot', w, t1, t2) for w in ('U', 'V', '-U', '-V') for t1 in (1, -1) for t2 in (1, -1)]
need(len(KINDS) == 36, 'kind count')


def cls(kind):
    return 'R' if kind[0] == 'rot' else 'F'


def size_bound(p):
    """(alpha, beta, qdeg) for a q-poly with Q[symbols] coefficients."""
    if not p:
        return (0, 0, -1)
    delta = [0] * NS
    M = 1
    for c in p:
        for k, v in c.items():
            for i, e in enumerate(k):
                if e > delta[i]:
                    delta[i] = e
            M = lcm(M, v.denominator)
    l1 = 0
    for c in p:
        s = sum(abs(v * M) for v in c.values())
        need(s.denominator == 1, 'l1 not integral')
        l1 = max(l1, int(s))
    beta = (l1 - 1).bit_length() if l1 > 1 else 0
    return (sum(delta), beta, len(p) - 1)


def const_of_fixed(t):
    """fixed-normal row: normal = D * (h_x, h_y); return (h_x, h_y)"""
    hx, hy = (t[0][0] if t[0] else {}), (t[1][0] if len(t[1]) else {})
    need(qsm(D, hx) == t[0] and qsm(D, hy) == t[1], 'fixed row not D*constant')
    return hx, hy


def main():
    t0 = time.time()
    rows = {}
    for r in (1, 2, 3):
        for k in KINDS:
            rows[(k, r)] = row(k, r)
    stats = {}
    worst = {'P4': [0, 0], 'det': [0, 0], 'nxny': [0, 0]}
    n_pairs = n_par = n_tri = n_id3 = n_id4a = n_id4b = 0
    maxdeg = {'P4': -1, 'det': -1, 'nxny': -1}
    for k1 in KINDS:
        for k2 in KINDS:
            r1, r2 = rows[(k1, 1)], rows[(k2, 2)]
            det = qsub(qmul(r1[0], r2[1]), qmul(r1[1], r2[0]))
            if not det:
                n_par += 1
                continue
            n_pairs += 1
            nx = qsub(qmul(r1[2], r2[1]), qmul(r1[1], r2[2]))
            ny = qsub(qmul(r1[0], r2[2]), qmul(r1[2], r2[0]))
            pc = cls(k1) + cls(k2)
            for name, poly in (('det', det), ('nxny', nx), ('nxny', ny)):
                a, b, dg = size_bound(poly)
                key = (name, pc)
                old = stats.get(key, (0, 0, -1))
                stats[key] = (max(old[0], a), max(old[1], b), max(old[2], dg))
                worst[name] = [max(worst[name][0], a), max(worst[name][1], b)]
                maxdeg[name] = max(maxdeg[name], dg)
            mixed = (k1[0] != 'rot' and k2[0] == 'rot')
            if mixed:
                n_vec = const_of_fixed(r1)
                Fq = r1[2]
                W = (r2[0], r2[1])
                G = r2[2]
                JW = (qneg(W[1]), W[0])
                nW = qadd(qsm(W[0], n_vec[0]), qsm(W[1], n_vec[1]))
                nJW = qadd(qsm(JW[0], n_vec[0]), qsm(JW[1], n_vec[1]))
            for k3 in KINDS:
                t = rows[(k3, 3)]
                num = qsub(qsub(qmul(t[2], det), qmul(t[0], nx)), qmul(t[1], ny))
                P4 = qdiv_D(num)
                n_tri += 1
                a, b, dg = size_bound(P4)
                need(dg <= 4, 'event polynomial degree > 4')
                key = ('P4', pc + '|' + cls(k3))
                old = stats.get(key, (0, 0, -1))
                stats[key] = (max(old[0], a), max(old[1], b), max(old[2], dg))
                worst['P4'] = [max(worst['P4'][0], a), max(worst['P4'][1], b)]
                maxdeg['P4'] = max(maxdeg['P4'], dg)
                if mixed:
                    Cc = t[2]
                    if k3[0] != 'rot':
                        h = const_of_fixed(t)
                        det_hn = madd(mmul(h[0], n_vec[1]), mneg(mmul(h[1], n_vec[0])))
                        hJW = qadd(qsm(JW[0], h[0]), qsm(JW[1], h[1]))
                        form3 = qsub(qadd(qsm(qmul(G, D), det_hn), qmul(Fq, hJW)), qmul(Cc, nJW))
                        need(form3 == P4, 'paper form (3) differs from Cramer numerator')
                        n_id3 += 1
                    else:
                        Nt = (t[0], t[1])
                        if Nt == W or Nt == (qneg(W[0]), qneg(W[1])):
                            sg = 1 if Nt == W else -1
                            aff = qsub(Cc, qsm(G, mconst(sg)))
                            need(qmul(det, aff) == num, 'affine case of (4) differs')
                            n_id4a += 1
                        else:
                            need(Nt == JW or Nt == (qneg(JW[0]), qneg(JW[1])), 'rotating test not +-W, +-JW')
                            sg = 1 if Nt == JW else -1
                            form4 = qsub(qsm(qsub(qmul(Fq, D), qmul(G, nW)), mconst(sg)), qmul(Cc, nJW))
                            need(form4 == P4, 'paper form (4) differs from Cramer numerator')
                            n_id4b += 1
    # sector endpoint s/(1+c): numerator n_s*d_c, denominator d_s*(d_c+n_c)
    # |n_s d_c| <= (2^B-1)^2 < 2^(2B); |d_s (d_c+n_c)| <= (2^B-1)(2^(B+1)-2) < 2^(2B+1)
    endpoint = {'alpha': 2, 'beta': 1, 'note': 'q_split=s/(1+c) after quarter-turn reduction, c,s>=0'}
    aP, bP = worst['P4']
    # Lemma constant, made explicit (W2 context only; the algorithm never uses it):
    # two event polys, heights < 2^h, h = aP*B+bP; product height < 5*2^(2h);
    # squarefree part degree d<=8; |z|<=1+H; sep >= H^-(d-1) (2(1+H))^-(d(d-1)/2-1)
    # log2(1/sep) <= 7*(2h+3) + 27*(2h+4) = 68h+129.
    sep = {'log2_inv_sep_le': '68*(alpha*B+beta)+129', 'alpha': aP, 'beta': bP,
           'C_for_B_ge_1': 68 * aP + 68 * bP + 129,
           'endpoint_case': 'event (h bits) x linear (2B+1 bits), d<=5: log2(1/sep) <= 4*log2 H + 9*(1+log2(1+H)), H < 2^(h+2B+2)'}
    out = {
        'object': 'FREE-SQUARE-Q4 event polynomials (ROTATION_ARCS.tex bcaef021; reduction hypothesis of BIT_COMPLEXITY.tex 493b301e)',
        'row_kinds': len(KINDS), 'ordered_line_pairs_nonparallel': n_pairs,
        'ordered_line_pairs_identically_parallel': n_par, 'triples': n_tri,
        'identity_checks': {'form3_fixed_test': n_id3, 'form4_affine_case': n_id4a, 'form4_other_axis': n_id4b},
        'max_q_degree': maxdeg,
        'worst_alpha_beta': worst,
        'by_class': {f'{k[0]}:{k[1]}': {'alpha': v[0], 'beta': v[1], 'max_qdeg': v[2]} for k, v in sorted(stats.items())},
        'sector_endpoint': endpoint,
        'separation': sep,
        'seconds': round(time.time() - t0, 1),
    }
    need(maxdeg['P4'] <= 4, 'degree')
    need(n_id3 > 0 and n_id4a > 0 and n_id4b > 0, 'identity checks not exercised')
    with open(HERE / 'bitsize_symbolic_out.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write('\n')
    print(json.dumps({'worst': worst, 'max_q_degree': maxdeg, 'triples': n_tri,
                      'identities': out['identity_checks'], 'C_for_B_ge_1': sep['C_for_B_ge_1']}))
    print('BITSIZE_SYMBOLIC PASS')


if __name__ == '__main__':
    main()
