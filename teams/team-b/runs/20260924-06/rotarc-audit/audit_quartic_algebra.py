"""rotarc-audit, part C: GENERIC symbolic verification of the FF/RR/FR algebra in
the proof of Theorem 8 (FREE-SQUARE-Q4) of ROTATION_ARCS.tex (master 5b7ff746).

Unlike check_quartic.py (598 random integer instances), every coefficient here is
an independent symbol, so an identity verified below holds for all real inputs.
Polynomials: dict {exponent tuple: Fraction} over variables VARS; the relation
C^2+S^2=1 is applied by the normal form S^2 -> 1-C^2 (a Groebner basis of the
principal ideal, so the normal form is unique and never raises the degree).

Standard library, exact, explicit raises. Replay: python audit_quartic_algebra.py
Expected last line: PART C PASS
"""
from fractions import Fraction as F
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARS = ['C', 'S', 'n1', 'n2', 'm1', 'm2', 'h1', 'h2',
        'f0', 'f1', 'f2', 'g0', 'g1', 'g2', 'c0', 'c1', 'c2', 'q']
IDX = {v: i for i, v in enumerate(VARS)}
NV = len(VARS)


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


def const(c):
    return {(0,)*NV: F(c)} if c else {}


def var(name):
    e = [0]*NV; e[IDX[name]] = 1
    return {tuple(e): F(1)}


def add(p, q):
    r = dict(p)
    for k, v in q.items():
        r[k] = r.get(k, 0) + v
        if r[k] == 0:
            del r[k]
    return r


def neg(p):
    return {k: -v for k, v in p.items()}


def sub(p, q):
    return add(p, neg(q))


def mul(p, q):
    r = {}
    for k1, v1 in p.items():
        for k2, v2 in q.items():
            k = tuple(a + b for a, b in zip(k1, k2))
            r[k] = r.get(k, 0) + v1*v2
            if r[k] == 0:
                del r[k]
    return r


def nf(p):
    """Normal form modulo C^2+S^2-1: rewrite S^2 = 1 - C^2 until deg_S <= 1."""
    iC, iS = IDX['C'], IDX['S']
    out = {}
    work = list(p.items())
    while work:
        k, v = work.pop()
        if k[iS] >= 2:
            k1 = list(k); k1[iS] -= 2
            k2 = list(k1); k2[iC] += 2
            work.append((tuple(k1), v)); work.append((tuple(k2), -v))
        else:
            out[k] = out.get(k, 0) + v
            if out[k] == 0:
                del out[k]
    return out


def degCS(p):
    iC, iS = IDX['C'], IDX['S']
    return max((k[iC] + k[iS] for k in p), default=-1)


def dot(a, b):
    return add(mul(a[0], b[0]), mul(a[1], b[1]))


def det2(a, b):
    return sub(mul(a[0], b[1]), mul(a[1], b[0]))


def smul(s, a):
    return (mul(s, a[0]), mul(s, a[1]))


def vadd(a, b):
    return (add(a[0], b[0]), add(a[1], b[1]))


Cc, Ss = var('C'), var('S')
u = (Cc, Ss)
v = (neg(Ss), Cc)
Ju = v
Jv = (neg(Cc), neg(Ss))
n = (var('n1'), var('n2'))
m = (var('m1'), var('m2'))
h = (var('h1'), var('h2'))
aff = lambda p: add(add(var(p + '0'), mul(var(p + '1'), Cc)), mul(var(p + '2'), Ss))
f, g, c = aff('f'), aff('g'), aff('c')
one = const(1)
res = {}

# ---------------- FR case, rotating axis u (and, by symmetry, v) -------------
for label, (U, V) in {'rot_u': (u, v), 'rot_v': (v, Jv)}.items():
    D = dot(n, V)
    # D*x = g*D*U + (f - g (n.U)) V   (x itself has denominator D)
    Dx = vadd(smul(mul(g, D), U), smul(sub(f, mul(g, dot(n, U))), V))
    # x lies on both lines: n.(Dx) = f D and U.(Dx) = g D  modulo C^2+S^2=1
    need(nf(sub(dot(n, Dx), mul(f, D))) == {}, f'{label}: n.x = f')
    need(nf(sub(dot(U, Dx), mul(g, D))) == {}, f'{label}: U.x = g')
    # identity (3): D (h.x - c) == g det(h,n) + f (h.V) - c (n.V)
    lhs = sub(dot(h, Dx), mul(c, D))
    rhs3 = add(add(mul(g, det2(h, n)), mul(f, dot(h, V))), neg(mul(c, dot(n, V))))
    need(nf(sub(lhs, rhs3)) == {}, f'{label}: identity (3)')
    need(degCS(nf(rhs3)) <= 2, f'{label}: (3) has trig degree <= 2')
    # the determinant identity used in the proof
    need(nf(sub(sub(mul(dot(h, U), dot(n, V)), mul(dot(n, U), dot(h, V))), det2(h, n))) == {},
         f'{label}: (h.U)(n.V)-(n.U)(h.V) = det(h,n)')
    # naive (uncancelled) numerator g*D*(h.U) has degree 3: the cancellation is real
    need(degCS(nf(mul(mul(g, D), dot(h, U)))) == 3, f'{label}: naive term has degree 3')
    # rotating tests: +-U.x - c -> +-g - c (degree 1); +-V.x - c -> (4)
    for s in (1, -1):
        sg = const(s)
        need(nf(sub(sub(mul(sg, dot(U, Dx)), mul(c, D)), mul(D, sub(mul(sg, g), c)))) == {},
             f'{label}: U-test is affine comparison')
        lhs4 = sub(mul(sg, dot(V, Dx)), mul(c, D))
        rhs4 = sub(sub(mul(sg, f), mul(sg, mul(g, dot(n, U)))), mul(c, dot(n, V)))
        need(nf(sub(lhs4, rhs4)) == {}, f'{label}: identity (4) sign {s}')
        need(degCS(nf(rhs4)) <= 2, f'{label}: (4) has degree <= 2')
    res['FR_' + label] = 'identities (3),(4), line membership, degree<=2 verified generically'

# ---------------- FF case --------------------------------------------------
Delta = det2(n, m)
DxFF = (sub(mul(f, m[1]), mul(g, n[1])), sub(mul(n[0], g), mul(m[0], f)))  # Delta * x
need(sub(dot(n, DxFF), mul(f, Delta)) == {} and sub(dot(m, DxFF), mul(g, Delta)) == {}, 'FF: Cramer')
need(degCS(nf(sub(dot(h, DxFF), mul(c, Delta)))) <= 1, 'FF: fixed test degree <= 1')
for R in (u, v, (neg(u[0]), neg(u[1])), (neg(v[0]), neg(v[1]))):
    need(degCS(nf(sub(dot(R, DxFF), mul(c, Delta)))) <= 2, 'FF: rotating test degree <= 2')
res['FF'] = 'Cramer numerators affine; tests degree <= 2 (Delta constant)'

# ---------------- RR case --------------------------------------------------
xRR = vadd(smul(f, u), smul(g, v))
need(nf(sub(dot(u, xRR), f)) == {} and nf(sub(dot(v, xRR), g)) == {}, 'RR: x = f u + g v')
need(degCS(nf(sub(dot(h, xRR), c))) <= 2, 'RR: fixed test degree <= 2')
for R, val in ((u, f), (v, g)):
    need(nf(sub(sub(dot(R, xRR), c), sub(val, c))) == {}, 'RR: rotating test affine')
res['RR'] = 'x = f u + g v; fixed test degree <= 2; rotating tests affine'

# ------------- Weierstrass: trig degree <= 2 gives q-degree <= 4 -------------
# generic degree-2 trig polynomial with symbolic coefficients (reuse parameter symbols)
coef = [var(x) for x in ('f0', 'f1', 'f2', 'g0', 'g1', 'g2')]
mons = [one, Cc, Ss, mul(Cc, Cc), mul(Cc, Ss), mul(Ss, Ss)]
T = {}
for a_, mo in zip(coef, mons):
    T = add(T, mul(a_, mo))
qv = var('q'); q2 = mul(qv, qv)
cosN, sinN, den = sub(one, q2), mul(const(2), qv), add(one, q2)   # C = cosN/den, S = sinN/den
iC, iS, iq = IDX['C'], IDX['S'], IDX['q']
P = {}
for k, val in T.items():
    i, j = k[iC], k[iS]
    need(i + j <= 2, 'degree <= 2 input')
    term = {tuple(0 if t in (iC, iS) else k[t] for t in range(NV)): val}
    for _ in range(i):
        term = mul(term, cosN)
    for _ in range(j):
        term = mul(term, sinN)
    for _ in range(2 - i - j):
        term = mul(term, den)
    P = add(P, term)
need(max(k[iq] for k in P) == 4, 'q-degree exactly 4 generically, never more')
res['weierstrass'] = 'total trig degree <= 2 times (1+q^2)^2 gives degree <= 4 in q'

with (HERE/'audit_quartic_algebra_out.json').open('w', encoding='utf-8', newline='\n') as fh:
    fh.write(json.dumps(res, indent=1) + '\n')
print(json.dumps(res, indent=1))
print('PART C PASS')
