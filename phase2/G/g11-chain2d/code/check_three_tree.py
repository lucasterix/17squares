"""independent checker (mpmath.iv + sympy-derived derivative formulas; no code shared with three_tree_bnb.py) for the
three-tree theorem leaf file.  Checks:
 (1) every leaf lies in the domain box [TH_LO,TH_HI] x [0,TH_HI]; leaves are pairwise interior-disjoint (grid-bucket
     test) and their areas sum exactly (rationals) to the domain area  -> the leaves tile the domain;
 (2) certificate of every leaf re-evaluated with mpmath.iv:  F: f(th) > U_hi ;  W1: W1(box,U_hi) < 0 ;
     W2: phi_hi <= th_lo, sin(phi-th) <= 0 < cos(phi-th), W2(box,U_hi) < 0 ;  N: box inside N ;  X: phi_lo >= th_hi ;
 (3) local lemma on N: dW1/dth > 0, dW1/dphi < 0, dW2/dth > 0, dW2/dphi > 0, sin(phi-th)<0<cos(phi-th),
     1+3(sin th - cos th) > 0 for L in [U_lo,U_hi], on a uniform subdivision of N (derivatives from sympy.diff);
 (4) negative controls: U replaced by U+5e-3 must make some W-leaf fail; a deleted leaf must break the tiling;
     a relabelled leaf (W1 -> W2 on a crossing box) must fail.
exit 0 iff (1)-(3) pass and all controls fire."""
import sys, json, math, random
from fractions import Fraction as Fr
import mpmath
from mpmath import iv
import sympy as sp

iv.prec = 110
d = json.load(open(sys.argv[1]))
TH_LO, TH_HI = Fr(d['TH_LO']), Fr(d['TH_HI'])
N_TH = [Fr(x) for x in d['N_TH']]; N_PH = [Fr(x) for x in d['N_PH']]
ULO, UHI = Fr(d['U_lo']), Fr(d['U_hi'])
leaves = [(Fr(a), Fr(b), Fr(p), Fr(q), k) for a, b, p, q, k in d['leaves']]

# symbolic W1, W2 (independent transcription of pocket_theorem_v2 Section 4-5)
T, P, L = sp.symbols('T P L')
c, s, cp, spp = sp.cos(T), sp.sin(T), sp.cos(P), sp.sin(P)
h = sp.Rational(1, 2)
P3 = -s * (L - 2) + c + 3 * h; P8 = -s * (L - 1) + 2 * c + 3 * h; P0 = -s * L + 2 * c + h * (c + s)**2 + 1
Yq = 1 + (P3 + h + s) / c; Xr = (c * (L - 1) - P0 - h) / s - 1
W1s = (Xr - 1) * cp + (L - 1 - Yq) * spp - 1
W2s = (spp * c - cp * s) * (cp + Yq * spp + 1) + (cp * c + spp * s) * (-spp + cp * (L - 1) - 1) - P8 - h
fs = (3 + 2 * c + 3 * s) / (c + s)
mods = [{'sin': iv.sin, 'cos': iv.cos, 'mpf': iv.mpf}, 'mpmath']
fW1 = sp.lambdify((T, P, L), W1s, modules=mods); fW2 = sp.lambdify((T, P, L), W2s, modules=mods)
ff = sp.lambdify((T,), fs, modules=mods)
dW = {k: sp.lambdify((T, P, L), e, modules=mods) for k, e in
      (('W1t', sp.diff(W1s, T)), ('W1p', sp.diff(W1s, P)), ('W2t', sp.diff(W2s, T)), ('W2p', sp.diff(W2s, P)))}


def I(a, b):
    return iv.mpf([mpmath.mpf(a.numerator) / a.denominator, mpmath.mpf(b.numerator) / b.denominator]) if False else \
        iv.mpf([iv.mpf(a.numerator) / a.denominator, iv.mpf(b.numerator) / b.denominator])


def ivI(a, b):
    lo = iv.mpf(a.numerator) / iv.mpf(a.denominator)
    hi = iv.mpf(b.numerator) / iv.mpf(b.denominator)
    return iv.mpf([lo.a, hi.b])


UH = ivI(UHI, UHI)


def leaf_ok(a, b, p, q, k, Uc=UH):
    th = ivI(a, b); ph = ivI(p, q)
    if k == 'X':
        return p >= b
    if k == 'N':
        return N_TH[0] <= a and b <= N_TH[1] and N_PH[0] <= p and q <= N_PH[1]
    if k == 'F':
        return ff(th) > Uc
    if k == 'W1':
        return fW1(th, ph, Uc) < 0
    if k == 'W2':
        if not (q <= a):
            return False
        sig = iv.sin(ph - th); kap = iv.cos(ph - th)
        return (sig <= 0) and (kap > 0) and (fW2(th, ph, Uc) < 0)
    return False


def tiling_ok(lv):
    area = sum((b - a) * (q - p) for a, b, p, q, k in lv)
    if area != (TH_HI - TH_LO) * (TH_HI - 0):
        return False, 'area mismatch'
    for a, b, p, q, k in lv:
        if not (TH_LO <= a < b <= TH_HI and 0 <= p < q <= TH_HI):
            return False, 'leaf outside domain'
    # pairwise interior-disjointness via buckets
    G = 64; W_ = (TH_HI - TH_LO) / G; H_ = TH_HI / G
    buckets = {}
    for idx, (a, b, p, q, k) in enumerate(lv):
        i0 = int((a - TH_LO) / W_); i1 = min(G - 1, int((b - TH_LO) / W_))
        j0 = int(p / H_); j1 = min(G - 1, int(q / H_))
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                buckets.setdefault((i, j), []).append(idx)
    for key, ids in buckets.items():
        for x in range(len(ids)):
            a, b, p, q, _ = lv[ids[x]]
            for y in range(x + 1, len(ids)):
                a2, b2, p2, q2, _ = lv[ids[y]]
                if max(a, a2) < min(b, b2) and max(p, p2) < min(q, q2):
                    return False, 'overlap'
    return True, 'tiles'


ok = True
tl = tiling_ok(leaves); print('(1) tiling:', tl); ok &= tl[0]
bad = [l for l in leaves if not leaf_ok(*l)]
print('(2) leaf certificates re-verified:', len(leaves) - len(bad), 'of', len(leaves), 'failed', len(bad))
ok &= (len(bad) == 0)
# (3) local lemma on N, uniform subdivision
Lr = ivI(ULO, UHI)
nt, npq = 16, 32
loc_ok = True
for i in range(nt):
    for j in range(npq):
        a = N_TH[0] + (N_TH[1] - N_TH[0]) * i / nt; b = N_TH[0] + (N_TH[1] - N_TH[0]) * (i + 1) / nt
        p = N_PH[0] + (N_PH[1] - N_PH[0]) * j / npq; q = N_PH[0] + (N_PH[1] - N_PH[0]) * (j + 1) / npq
        th = ivI(a, b); ph = ivI(p, q)
        conds = [dW['W1t'](th, ph, Lr) > 0, dW['W1p'](th, ph, Lr) < 0, dW['W2t'](th, ph, Lr) > 0,
                 dW['W2p'](th, ph, Lr) > 0, iv.sin(ph - th) < 0, iv.cos(ph - th) > 0,
                 1 + 3 * (iv.sin(th) - iv.cos(th)) > 0]
        if not all(conds):
            loc_ok = False
print('(3) local lemma sign pattern on N (16x32 grid):', loc_ok); ok &= loc_ok
# (4) negative controls
Ubig = ivI(UHI + Fr(5, 1000), UHI + Fr(5, 1000))
nfail = sum(1 for l in leaves if l[4] in ('W1', 'W2', 'F') and not leaf_ok(*l, Uc=Ubig))
nc1 = nfail > 0; print('NC1 U+5e-3 makes', nfail, 'leaves fail:', nc1)
random.seed(3)
drop = leaves[:]; drop.pop(random.randrange(len(drop)))
nc2 = not tiling_ok(drop)[0]; print('NC2 deleted leaf breaks tiling:', nc2)
cross = [l for l in leaves if l[4] == 'W1' and l[3] > l[0]]
nc3 = (not leaf_ok(*cross[0][:4], 'W2')) if cross else False
print('NC3 W1->W2 relabel on a crossing box rejected:', nc3)
ok &= nc1 and nc2 and nc3
print('ALL_OK', ok)
sys.exit(0 if ok else 1)
