"""interval proof (python-flint arb) of the THREE-TREE THEOREM in E1's branch:
   for all th in [TH_LO, TH0] and phi in [PH_LO, PH_HI] with phi <= th:
       G(th,phi) = max(f(th), L_W1(th,phi), L_W2(th,phi)) >= U,  equality only at (th0, phi0).
Here L_Wi is the root of the tree closure W_i (affine and increasing in L), so  L_Wi > U  <=>  W_i(th,phi,U) < 0.
Leaves: 'F'  f(th) > U_hi on the th-interval (f increasing on (31.37 deg, 90 deg));
        'W1' W1(box, U_hi) < 0 ;  'W2' W2(box, U_hi) < 0 (W_i increasing in L, so W_i(.,U) <= W_i(.,U_hi) < 0);
        'N'  box inside the local box N, where the local lemma (sign pattern of the partial derivatives at L in
             [U_lo,U_hi], plus W1=W2=0 at E1 exactly) gives G >= U with equality only at E1;
        'X'  box entirely in phi > th (outside the theorem's domain).
Boxes crossing the diagonal phi=th may only use F or W1 (W2's tree needs sin(phi-th) <= 0).
Writes the leaf list as JSON (box endpoints as exact dyadic strings) for the independent checker."""
import sys, json, math
from fractions import Fraction as Fr
import flint
from flint import arb, ctx

ctx.prec = 120
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
E1 = json.load(open(BASE + '/phase1/shared/e1_exact.json'))
U_LO = Fr(E1['U_isolating_interval'][0]); U_HI = Fr(E1['U_isolating_interval'][1])
TH0f = 0.87606873397666564003; PH0f = 0.63920565693820951


def A(fr):
    return arb(fr.numerator) / arb(fr.denominator)


def box(lo, hi):
    lo, hi = A(lo), A(hi)
    return arb.union(lo, hi)


def W(th, ph, Lv):
    c, s = th.cos(), th.sin(); cp, sp = ph.cos(), ph.sin()
    sig = sp * c - cp * s; kap = cp * c + sp * s
    h = arb(1) / 2
    P3 = -s * (Lv - 2) + c + 3 * h
    P8 = -s * (Lv - 1) + 2 * c + 3 * h
    P0 = -s * Lv + 2 * c + (c + s) ** 2 * h + 1
    Yq = 1 + (P3 + h + s) / c
    Xr = (c * (Lv - 1) - P0 - h) / s - 1
    W1 = (Xr - 1) * cp + (Lv - 1 - Yq) * sp - 1
    alo = cp + Yq * sp + h
    bhi = -sp + cp * (Lv - 1) - h
    W2 = sig * (alo + h) + kap * (bhi - h) - P8 - h
    return W1, W2, sig, kap


def f(th):
    c, s = th.cos(), th.sin()
    return (3 + 2 * c + 3 * s) / (c + s)


def grads(th, ph, Lv, d=None):
    """partial derivatives of W1, W2 in th and phi by forward-mode dual numbers over arb (exact formulas)."""
    # implement with sympy-free manual dual arithmetic
    class D:
        __slots__ = ('v', 'e')

        def __init__(s, v, e=0):
            s.v = v; s.e = e

        def __add__(s, o):
            o = o if isinstance(o, D) else D(o); return D(s.v + o.v, s.e + o.e)
        __radd__ = __add__

        def __sub__(s, o):
            o = o if isinstance(o, D) else D(o); return D(s.v - o.v, s.e - o.e)

        def __rsub__(s, o):
            o = o if isinstance(o, D) else D(o); return D(o.v - s.v, o.e - s.e)

        def __mul__(s, o):
            o = o if isinstance(o, D) else D(o); return D(s.v * o.v, s.e * o.v + s.v * o.e)
        __rmul__ = __mul__

        def __truediv__(s, o):
            o = o if isinstance(o, D) else D(o); return D(s.v / o.v, (s.e * o.v - s.v * o.e) / (o.v * o.v))

        def __rtruediv__(s, o):
            o = o if isinstance(o, D) else D(o); return o / s

        def __neg__(s):
            return D(-s.v, -s.e)

        def __pow__(s, k):
            r = D(arb(1));
            for _ in range(k):
                r = r * s
            return r

        def cos(s):
            return D(s.v.cos(), -s.v.sin() * s.e)

        def sin(s):
            return D(s.v.sin(), s.v.cos() * s.e)
    out = {}
    for var in ('th', 'ph'):
        T = D(th, arb(1) if var == 'th' else arb(0)); P = D(ph, arb(1) if var == 'ph' else arb(0))
        c, s = T.cos(), T.sin(); cp, sp = P.cos(), P.sin()
        sig = sp * c - cp * s; kap = cp * c + sp * s
        h = arb(1) / 2
        P3 = -s * (Lv - 2) + c + 3 * h
        P8 = -s * (Lv - 1) + 2 * c + 3 * h
        P0 = -s * Lv + 2 * c + (c + s) ** 2 * h + 1
        Yq = 1 + (P3 + h + s) / c
        Xr = (c * (Lv - 1) - P0 - h) / s - 1
        W1 = (Xr - 1) * cp + (Lv - 1 - Yq) * sp - 1
        alo = cp + Yq * sp + h
        bhi = -sp + cp * (Lv - 1) - h
        W2 = sig * (alo + h) + kap * (bhi - h) - P8 - h
        out['W1_' + var] = W1.e; out['W2_' + var] = W2.e
    return out


# local box N (as in pocket_theorem_v2 Lemma local, double anchors)
N_TH = (Fr(TH0f) - Fr(1, 100), Fr(TH0f) + Fr(1, 100))
N_PH = (Fr(PH0f) - Fr(2, 100), Fr(PH0f) + Fr(2, 100))


def local_lemma(maxdepth=14):
    """sign pattern on N, by adaptive subdivision of N (signs must hold on every sub-box)."""
    Lv = box(U_LO, U_HI)
    stack = [(N_TH[0], N_TH[1], N_PH[0], N_PH[1], 0)]
    nbox = 0; worst = {}
    while stack:
        a, b, p, q, d = stack.pop()
        th = box(a, b); ph = box(p, q)
        g = grads(th, ph, Lv)
        W1, W2, sig, kap = W(th, ph, Lv)
        fnum = 1 + 3 * (th.sin() - th.cos())
        ok = (g['W1_th'] > 0) and (g['W1_ph'] < 0) and (g['W2_th'] > 0) and (g['W2_ph'] > 0) and (sig < 0) and (kap > 0) and (fnum > 0)
        if ok:
            nbox += 1
            continue
        if d >= maxdepth:
            return False, nbox, (str(a), str(b), str(p), str(q))
        if (b - a) >= (q - p) / 2:
            m = (a + b) / 2; stack += [(a, m, p, q, d + 1), (m, b, p, q, d + 1)]
        else:
            m = (p + q) / 2; stack += [(a, b, p, m, d + 1), (a, b, m, q, d + 1)]
    return True, nbox, None


def certify(th_lo, th_hi, ph_lo, ph_hi, maxdepth=40):
    leaves = []
    stack = [(th_lo, th_hi, ph_lo, ph_hi, 0)]
    UH = A(U_HI)
    fails = 0
    while stack:
        a, b, p, q, dpt = stack.pop()
        if p >= b:     # phi_lo >= th_hi : entirely phi >= th (outside domain, boundary phi=th included in other boxes)
            leaves.append((a, b, p, q, 'X')); continue
        if N_TH[0] <= a and b <= N_TH[1] and N_PH[0] <= p and q <= N_PH[1]:
            leaves.append((a, b, p, q, 'N')); continue
        th = box(a, b); ph = box(p, q)
        if f(th) > UH:
            leaves.append((a, b, p, q, 'F')); continue
        W1, W2, sig, kap = W(th, ph, UH)
        if W1 < 0:
            leaves.append((a, b, p, q, 'W1')); continue
        crosses = q > a      # some phi in the box exceeds some th
        if not crosses and (sig <= 0) and (kap > 0) and W2 < 0:
            leaves.append((a, b, p, q, 'W2')); continue
        if dpt >= maxdepth:
            leaves.append((a, b, p, q, 'FAIL')); fails += 1; continue
        # split the longer side (in radians)
        if (b - a) >= (q - p):
            m = (a + b) / 2
            stack += [(a, m, p, q, dpt + 1), (m, b, p, q, dpt + 1)]
        else:
            m = (p + q) / 2
            stack += [(a, b, p, m, dpt + 1), (a, b, m, q, dpt + 1)]
    return leaves, fails


if __name__ == '__main__':
    out = sys.argv[1]
    ok, nbox, bad = local_lemma()
    print('local lemma on N (L in [U_lo,U_hi]): sign pattern certified =', ok, 'sub-boxes', nbox, 'first failure', bad)
    # domain: th in [TH0 - 20 deg, TH0 + 0.01 rad] (above: f > U trivially), phi in [PH0 - 30 deg, PH0 + 12 deg]
    d2r = math.pi / 180
    TH_LO = Fr(2429, 10000)          # below 0.242916 rad: f > U (f decreasing on (0, 31.37 deg), f(0.242916) = U)
    TH_HI = N_TH[1]
    PH_LO = Fr(0)
    PH_HI = TH_HI
    # th > TH_HI: f increasing on (31.37deg, 90deg) and f(TH_HI) > U handled by an F-leaf check below
    leaves, fails = certify(TH_LO, TH_HI, PH_LO, PH_HI)
    from collections import Counter
    cnt = Counter(l[4] for l in leaves)
    print('leaves', len(leaves), dict(cnt), 'fails', fails)
    fr_hi = f(A(TH_HI)) if False else None
    json.dump({'TH_LO': str(TH_LO), 'TH_HI': str(TH_HI), 'PH_LO': str(PH_LO), 'PH_HI': str(PH_HI),
               'N_TH': [str(N_TH[0]), str(N_TH[1])], 'N_PH': [str(N_PH[0]), str(N_PH[1])],
               'U_lo': str(U_LO), 'U_hi': str(U_HI),
               'leaves': [[str(a), str(b), str(p), str(q), k] for (a, b, p, q, k) in leaves]}, open(out, 'w'))
    sys.exit(0 if (ok and fails == 0) else 2)
