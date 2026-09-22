"""Theorem 5: L >= 5 / max_i (|cos t_i| + |sin t_i|)  for 17 unit squares.
   Exact constant eta_0 and adversarial tests of the grid lemma."""
import sys, numpy as np
from mpmath import mp, mpf, cos, sin, acos, sqrt, pi, findroot
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/neighborhood/code')
from atoms import *
mp.dps = 60

# ---- U as the root of P_L in [4.6755,4.6756] (given in the task) -----------
C = [4775,-190430,3501307,-39318012,300416928,-1640654808,6502333062,-18310153596,
     32970034584,-18522084588,-93528282146,350268230564,-662986732745,808819596154,
     -660388959899,358189195800,-126167814419,26662976550,-2631254953]
def P(L):
    r = mpf(0)
    for c in C: r = r*L + mpf(c)
    return r
U = findroot(P, mpf('4.6755300936'))
print('U  =', mp.nstr(U, 40))
print('P(U) =', mp.nstr(P(U), 10))
five_over_U = 5/U
print('5/U =', mp.nstr(five_over_U, 40))
eta0 = pi/4 - acos(five_over_U/sqrt(2))
print('eta_0 = pi/4 - arccos(5/(U*sqrt2)) =', mp.nstr(eta0,40), 'rad =', mp.nstr(eta0*180/pi,20),'deg')
print('check cos(eta0)+sin(eta0) =', mp.nstr(cos(eta0)+sin(eta0),30), '  5/U =', mp.nstr(five_over_U,30))
print('check 5/(cos+sin) at eta0 =', mp.nstr(5/(cos(eta0)+sin(eta0)),40))
# rigorous enclosure with interval arithmetic (arb)
from flint import arb, ctx
ctx.prec = 300
def Parb(L):
    r = arb(0)
    for c in C: r = r*L + arb(c)
    return r
lo, hi = arb('4.67553009360455095163411127048'), arb('4.67553009360455095163411127049')
print('sign P(lo) =', Parb(lo), ' sign P(hi) =', Parb(hi))
Uarb = arb('4.675530093604550951634111270483146648767')
Uarb = arb(Uarb.mid(), arb('1e-33'))
e0 = arb.pi()/4 - (arb(5)/(Uarb*arb(2).sqrt())).acos()
print('eta_0 (arb enclosure) =', e0)
print('eta_0 deg (arb)      =', e0*180/arb.pi())

# ---- adversarial test of the grid lemma + inscribed-square bound ----------
rng = np.random.default_rng(3)
def gridlemma_bruteforce(n_sq, M, trials=4000):
    """try to place n_sq axis-parallel unit squares with disjoint interiors in [0,M]^2."""
    best = 0
    for _ in range(trials):
        pts=[]
        for _ in range(n_sq*40):
            x=rng.uniform(0,M-1); y=rng.uniform(0,M-1)
            if all(abs(x-a)>=1-1e-12 or abs(y-b)>=1-1e-12 for a,b in pts):
                pts.append((x,y))
                if len(pts)==n_sq: break
        best=max(best,len(pts))
        if best==n_sq: break
    return best
for M in [4.99, 5.0, 4.0]:
    print('grid lemma test: max axis-parallel unit squares packed in [0,%.2f]^2 (random) = %d ; floor(M)^2 = %d'
          %(M, gridlemma_bruteforce(26,M), int(np.floor(M))**2))

# ---- test the inequality L >= 5/max_i w(t_i) on random ADMISSIBLE packings --
def test_on_random_packings(n=17, trials=300):
    from scipy.optimize import minimize
    worst=np.inf
    for _ in range(trials):
        L0=5.6
        z=np.zeros(3*n+1)
        for i in range(n):
            z[3*i]=rng.uniform(0.8,L0-0.8); z[3*i+1]=rng.uniform(0.8,L0-0.8); z[3*i+2]=rng.uniform(0,np.pi/2)
        z[idx_L(n)]=L0
        cons=[{'type':'ineq','fun':lambda w: admissible_margin(w,n)}]
        r=minimize(lambda w: w[idx_L(n)], z, constraints=cons, method='SLSQP',
                   options={'maxiter':120,'ftol':1e-12})
        w_=r.x
        if admissible_margin(w_,n) > -1e-9:
            L=w_[idx_L(n)]
            wmax=max(abs(np.cos(w_[3*i+2]))+abs(np.sin(w_[3*i+2])) for i in range(n))
            worst=min(worst, L - 5/wmax)
    return worst
print('min over random compressed 17-square packings of (L - 5/max_i w) = %.6f  (must be >= 0)'
      % test_on_random_packings())
