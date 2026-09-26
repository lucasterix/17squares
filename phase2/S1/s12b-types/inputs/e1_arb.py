"""a4-lemmas: RIGOROUS arb enclosures of E1 (python-flint). t = unique root of P_t in [3/8,1/2]
(sign change + derivative sign on the interval checked in interval arithmetic), refined by bisection
to width < 2^-190; then all coordinates from the SOLUTION_20260922_2045.tex formulas (as in e1.py)."""
from flint import arb, ctx, fmpq
ctx.prec = 256
PT = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
PL = [4775, -190430, 3501307, -39318012, 300416928, -1640654808, 6502333062, -18310153596,
      32970034584, -18522084588, -93528282146, 350268230564, -662986732745, 808819596154,
      -660388959899, 358189195800, -126167814419, 26662976550, -2631254953]
W_NUM = [-600151, -4615129, -14153279, -21798257, -47351642, -123731249, -115522594,
         14421191, -89151527, 138987791, 209111141, 188406773, -23764236, -94078031,
         -52665380, -8098075, 14926500, 3689786]
def hor(c, x):
    r = arb(0)
    for a in c: r = r * x + a
    return r
def dhor(c, x):
    n = len(c) - 1; d = [a*(n - i) for i, a in enumerate(c[:-1])]
    return hor(d, x)
lo, hi = fmpq(3, 8), fmpq(1, 2)
flo, fhi = hor(PT, arb(lo)), hor(PT, arb(hi))
assert (flo * fhi) < 0, "no sign change"
# monotonicity on [3/8,1/2]: derivative enclosure over the whole interval must exclude 0 -> unique root
I = arb((lo + hi)/2) + arb(0, 1) * arb((hi - lo)/2)
dI = dhor(PT, I)
UNIQUE = bool(dI > 0) or bool(dI < 0)
for _ in range(200):
    mid = (lo + hi)/2
    fm = hor(PT, arb(mid))
    if (fm * flo) > 0: lo, flo = mid, fm
    elif (fm * flo) < 0: hi = mid
    else: raise RuntimeError("undecided sign")
t = arb((lo + hi)/2) + arb(0, 1) * arb((hi - lo)/2)
w = hor(W_NUM, t) / 4958176
T = t*t + 1; D = t*t - 2*t - 1
L = (t + 1)*(t + 5)/(1 + 2*t - t*t)
c = (1 - t*t)/T; s = 2*t/T
c7 = (1 - w*w)/(1 + w*w); s7 = 2*w/(1 + w*w)
P = lambda desc: hor(desc, t)
x3 = P([1,-12,-9,0,-13,-4,-3])/(2*T**2*D); y3 = -P([1,12,-9,16,11,4,5])/(2*T**2*D)
x8 = -P([1,4,7,24,11,4,5])/(2*T**2*D); y8 = P([1,-8,-13,-16,-5,-8,-7])/(2*T**2*D)
x0 = -P([3,0,-8,56,30,32,16,8,7])/(2*T**3*D); y0 = P([1,4,-36,-36,-18,-20,-20,-12,-7])/(2*T**3*D)
x5 = -P([1,16,10,8,9])/(2*T*D); y5 = P([3,2,5])/(2*T)
x13 = P([151,-1052,-2151,0,-2651,-948,-349])/(250*T**2*D); y13 = P([125,-2052,979,-2000,-1521,52,-375])/(250*T**2*D)
x4 = -P([21,8,379,600,479,192,121])/(50*T**2*D); y4 = P([75,-308,-359,-400,-159,-92,-125])/(50*T**2*D)
y15 = -P([1,14,6,-6,-7])/(2*(t-1)*(t+1)*D); x10 = P([2,7,2,3])/(2*T)
W2 = w*w + 1
x7 = (t**2*w**4 - 6*t**2*w**3 + 4*t**2*w**2 + 10*t**2*w + 3*t**2 - w**4 - 2*w**3 - 4*w**2 - 2*w - 3) / (2*(t-1)*(t+1)*W2**2)
y7 = -(3*t**4*w**4 - 2*t**4*w**3 - 8*t**4*w**2 - 2*t**4*w + 5*t**4 + 10*t**3*w**4 + 4*t**3*w**3 + 48*t**3*w**2 + 4*t**3*w + 6*t**3
       + 6*t**2*w**4 + 4*t**2*w**3 + 24*t**2*w**2 + 4*t**2*w + 2*t**2 - 10*t*w**4 - 4*t*w**3 - 16*t*w**2 - 4*t*w - 6*t
       - 9*w**4 - 2*w**3 - 16*w**2 - 2*w - 7) / (2*(t-1)*(t+1)*W2**2*D)
h = arb(1)/2; h3 = arb(3)/2
th = arb.atan2(s, c); th7 = arb.atan2(s7, c7)
SQ = [(x0,y0,th), (h,L-h,arb(0)), (h,h,arb(0)), (x3,y3,th), (x4,y4,th), (x5,y5,th),
      (h,h3,arb(0)), (x7,y7,th7), (x8,y8,th), (h3,h,arb(0)), (x10,L-h,arb(0)),
      (L-h,h,arb(0)), (L-h3,h,arb(0)), (x13,y13,th), (L-h,L-h,arb(0)), (h,y15,arb(0)), (L-h,h3,arb(0))]
if __name__ == "__main__":
    print("unique root of P_t in [3/8,1/2]:", UNIQUE, " t =", t.str(40), " rad", float(t.rad()))
    print("U =", L.str(45), " P_L(U) encl:", hor(PL, L).str(5))
    print("max coordinate radius:", max(float(v.rad()) for sq in SQ for v in sq))
