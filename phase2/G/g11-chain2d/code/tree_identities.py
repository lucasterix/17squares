"""exact (sympy) check: the E1 pocket conditions W1, W2 of pocket_theorem_v2 and Burns's h-bound are
closures of TREE certificates of the universal support-potential lemma (conic turns + links + walls).
All identities are checked as rational-function identities in (c,s,cp,sp,L) modulo c^2+s^2=1, cp^2+sp^2=1,
using the rational parametrisation c=(1-t^2)/(1+t^2), s=2t/(1+t^2), cp=(1-w^2)/(1+w^2), sp=2w/(1+w^2).
Exit code 0 iff all identities hold; also runs negative controls (perturbed trees must NOT match)."""
import sys
import sympy as sp

t, w, L = sp.symbols('t w L')
c = (1 - t**2) / (1 + t**2); s = 2 * t / (1 + t**2)
cp = (1 - w**2) / (1 + w**2); spp = 2 * w / (1 + w**2)
half = sp.Rational(1, 2)
sig = spp * c - cp * s          # sin(phi - theta)
kap = cp * c + spp * s          # cos(phi - theta)
# ---------------- pocket_theorem_v2 definitions (Section 4, 5) ----------------
P3 = -s * (L - 2) + c + sp.Rational(3, 2)
P8 = -s * (L - 1) + 2 * c + sp.Rational(3, 2)
P0 = -s * L + 2 * c + half * (c + s)**2 + 1
Yq = 1 + (P3 + half + s) / c
Xr = (c * (L - 1) - P0 - half) / s - 1
W1 = (Xr - 1) * cp + (L - 1 - Yq) * spp - 1
alo = (1 * cp + Yq * spp) + half                 # Q.e1' + 1/2, Q=(1,Yq)
bhi = (-spp * 1 + cp * (L - 1)) - half           # P.e2' - 1/2, P=(1,L-1)
W2 = sig * (alo + half) + kap * (bhi - half) - P8 - half


def tree_potentials(eps=0):
    """support potentials pi_i(n) <= n.z_i derived by the tree rules (eps perturbs one link for the neg. control)."""
    om_ax_v = c + s                  # width of an axis square in direction v (and u)
    pi = {}
    # walls / axis chains (frame axis-parallel):  12: L-x>=3/2 (via 11), y>=1/2 ; 16: L-x>=1/2, y>=3/2 (on 11)
    pi['12,-ex'] = sp.Rational(3, 2) - L; pi['12,ey'] = half
    pi['16,-ex'] = half - L;           pi['16,ey'] = sp.Rational(3, 2)
    # conic turn v = s(-ex) + c(ey)
    pi['12,v'] = s * pi['12,-ex'] + c * pi['12,ey']
    pi['16,v'] = s * pi['16,-ex'] + c * pi['16,ey']
    # struts (links along v: half-widths)
    pi['13,v'] = pi['12,v'] + half * (om_ax_v + 1)
    pi['3,v'] = pi['13,v'] + 1
    pi['4,v'] = pi['16,v'] + half * (om_ax_v + 1)
    pi['8,v'] = pi['4,v'] + 1 + eps
    # square 5 in the corner (right wall, top of 16), block angle
    pi['5,-ex'] = half * (c + s) - L
    pi['5,ey'] = pi['16,ey'] + half * (1 + c + s)
    pi['5,v'] = s * pi['5,-ex'] + c * pi['5,ey']
    pi['0,v'] = pi['5,v'] + 1
    # sliders: 15 above 3 along v, x>=1/2 ; 10 above 0 along v, y<=L-1/2
    pi['15,ex'] = half
    pi['15,v'] = pi['3,v'] + half * (1 + om_ax_v)
    pi['10,-ey'] = half - L
    pi['10,v'] = pi['0,v'] + half * (1 + om_ax_v)
    # conic turns to 7's frame: e1' = (sp/c) v + (kap/c) ex ; -e1' = (cp/s) v + (kap/s)(-ey)
    pi['15,e1'] = (spp / c) * pi['15,v'] + (kap / c) * pi['15,ex']
    pi['10,-e1'] = (cp / s) * pi['10,v'] + (kap / s) * pi['10,-ey']
    # links through 7 along e1' (widths: axis square cp+sp, 7 itself 1)
    pi['7,e1'] = pi['15,e1'] + half * (cp + spp + 1)
    pi['7,-e1'] = pi['10,-e1'] + half * (cp + spp + 1)
    # 1 in the top-left corner: x>=1/2, y<=L-1/2 ; -e2' = sp ex + cp (-ey)
    pi['1,-e2'] = spp * half + cp * (half - L)
    pi['7,-e2'] = pi['1,-e2'] + half * (cp + spp + 1)
    # 8 below 7 along v: width of 7 in v is kap - sig (sig<0<kap at E1)
    pi['7,v'] = pi['8,v'] + half * (1 + kap - sig)
    # -v = (-sig) e1' + kap (-e2')
    pi['7,-v'] = (-sig) * pi['7,e1'] + kap * pi['7,-e2']
    return pi


def check(expr):
    num = sp.numer(sp.together(sp.expand(expr)))
    return sp.expand(num) == 0


ok = True
pi = tree_potentials()
# struts reproduce P3, P8, P0
for name, a, b in (('P3', pi['3,v'], P3), ('P8', pi['8,v'], P8), ('P0', pi['0,v'], P0)):
    r = check(a - b); print(name, 'tree == pocket_theorem', r); ok &= r
# sliders: 15's lowest position gives Q; 10's rightmost gives R
r = check(pi['15,e1'] + half * (cp + spp) - (cp * 1 + spp * Yq)); print('slider Q (15 corner)', r); ok &= r
r = check(-pi['10,-e1'] - half * (cp + spp) - (cp * Xr + spp * (L - 1))); print('slider R (10 corner)', r); ok &= r
# closures: W1_tree = -(pi7(e1') + pi7(-e1')), W2_tree = -(pi7(v) + pi7(-v))
W1t = -(pi['7,e1'] + pi['7,-e1'])
W2t = -(pi['7,v'] + pi['7,-v'])
r1 = check(W1t - W1); print('W1 closure (15|7|10 sandwich along e1\') == W1', r1); ok &= r1
r2 = check(W2t - W2); print('W2 closure (8|7 along v, 7|1 along e2\', 15|7) == W2', r2); ok &= r2
# chain (E1): L(c+s) >= 3+2c+3s as a path: 2/6 stack corner -> 3 -> 8 -> 0 -> 14
chain = (c * half + s * sp.Rational(3, 2)) + half * (c + s) + half + 1 + 1 + half + half * (c + s) + (c + s) * half
r = check(chain - (3 + 2 * c + 3 * s)); print('E1 chain identity', r); ok &= r
# Burns h-tree (Burns frame, block angle b): u-chain corner(1,1)->14->11->10 : u.z10 >= u.(1,1)+5/2 ;
# v-chain strut 9=[L-1,L]x[1,2] -> 4 -> 10 : v.z10 >= v.(L-1,2)+3/2 ; conic ey = s u + c v ; 10 below top row: y_top <= L-1
u10 = (c + s) + sp.Rational(5, 2)
v10 = (-s * (L - 1) + c * 2) + sp.Rational(3, 2)
ytop = s * u10 + c * v10 + half * (c + s)
hB = 1 + (s * c + s**2 + 3 * s + 2 * c**2 + 2 * c) / (1 + c * s)
# claim: ytop <= L-1  <=>  L >= h ; check (L-1 - ytop) == (1+cs)(L - h)
r = check((L - 1 - ytop) - (1 + c * s) * (L - hB)); print('Burns h-tree closure == (1+cs)(L-h)', r); ok &= r
# negative controls: a perturbed strut link must break the W2 identity; dropping the conic coefficient breaks W1
pin = tree_potentials(eps=sp.Rational(1, 1000))
nc1 = not check(-(pin['7,v'] + pin['7,-v']) - W2); print('NC1 perturbed link breaks W2 identity', nc1); ok &= nc1
W1bad = -((spp / c) * pi['15,v'] + half * (cp + spp + 1) + pi['7,-e1'])   # conic turn without the wall term
nc2 = not check(W1bad - W1); print('NC2 conic turn without wall term breaks W1 identity', nc2); ok &= nc2
nc3 = not check((L - 1 - ytop) - (1 + c * s) * (L - hB - sp.Rational(1, 100))); print('NC3 shifted h rejected', nc3); ok &= nc3
print('ALL_OK', ok)
sys.exit(0 if ok else 1)
