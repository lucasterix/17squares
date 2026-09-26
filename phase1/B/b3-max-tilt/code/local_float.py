"""High-precision (FLOAT, 50 digits) first-order analysis of the wedge at E1 in z=(th,phi,cx,cy), L=f(th)."""
import mpmath as mp
mp.mp.dps = 50
import e1_ref as E
from model import contact_g, f_chain, obstacles
th0 = E.th; x7, y7, phi0 = E.SQ[7]
z0 = [th0, phi0, x7, y7]
def g(z):
    th, phi, cx, cy = z
    c, s = mp.cos(th), mp.sin(th)
    L = f_chain(c, s)
    gg, _ = contact_g(c, s, L, mp.cos(phi), mp.sin(phi), cx, cy)
    return gg
names = ['gP', 'gQ', 'gR', 'g8']
J = mp.matrix(4, 4)
for i in range(4):
    for j in range(4):
        def fi(t, i=i, j=j):
            z = list(z0); z[j] = t
            return g(z)[i]
        J[i, j] = mp.diff(fi, z0[j])
print("J (rows gP,gQ,gR,g8; cols th,phi,cx,cy):")
for i in range(4): print(names[i], [mp.nstr(J[i, j], 12) for j in range(4)])
lam = mp.lu_solve(J.T, mp.matrix([1, 0, 0, 0]))
print("lambda (d th = sum lam_i dg_i):", [mp.nstr(x, 15) for x in lam])
Jinv = J**-1
pass
import numpy as np
Jf = np.array([[float(J[i, j]) for j in range(4)] for i in range(4)])
print("sigma(J)", np.linalg.svd(Jf, compute_uv=False))
# wedge multipliers in pose space (phi,cx,cy): mu with sum mu_i grad_pose g_i = 0
Jp = Jf[:, 1:]
_, _, Vt = np.linalg.svd(Jp.T)
mu = Vt[-1]; mu = mu/mu.sum()
print("pose-balance multipliers mu (normalized sum 1):", mu, " dG/dth =", mu @ Jf[:, 0])
# also w.r.t. L as independent variable: derivative of g wrt L at fixed th (chain not imposed)
def gL(th, phi, cx, cy, L):
    c, s = mp.cos(th), mp.sin(th)
    gg, _ = contact_g(c, s, L, mp.cos(phi), mp.sin(phi), cx, cy)
    return gg
L0 = E.L
dL = [mp.diff(lambda LL, i=i: gL(th0, phi0, x7, y7, LL)[i], L0) for i in range(4)]
dth_fixedL = [mp.diff(lambda tt, i=i: gL(tt, phi0, x7, y7, L0)[i], th0) for i in range(4)]
print("dg/dL (th fixed):", [mp.nstr(x, 10) for x in dL])
print("dg/dth (L fixed):", [mp.nstr(x, 10) for x in dth_fixedL])
muv = mp.matrix(list(mu))
print("mu.dg/dL =", sum(mu[i]*float(dL[i]) for i in range(4)), " mu.dg/dth|L =", sum(mu[i]*float(dth_fixedL[i]) for i in range(4)))
fp = mp.diff(lambda tt: f_chain(mp.cos(tt), mp.sin(tt)), th0)
print("f'(th0) per rad", mp.nstr(fp, 12))
a = sum(mu[i]*float(dth_fixedL[i]) for i in range(4)); b = sum(mu[i]*float(dL[i]) for i in range(4))
print("pocket boundary slope dL/dth = -(mu.g_th)/(mu.g_L) =", -a/b, "per rad")
