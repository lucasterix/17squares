"""rev-b3: (1) own sympy check of the Burns-word algebra (h, f-h, resultant); (2) own FLOAT multipliers of min th at E1."""
import sympy as sp, numpy as np, math, sys
t, L = sp.symbols('t L')
c = (1 - t**2)/(1 + t**2); s = 2*t/(1 + t**2)
f = (3 + 2*c + 3*s)/(c + s)
h = 1 + (s*c + s**2 + 3*s + 2*c**2 + 2*c)/(1 + c*s)
Q = t**5 + 2*t**4 - 4*t**3 + 4*t**2 + 3*t - 2
fh = sp.factor(sp.simplify(f - h)); print("f-h =", fh)
print("f-h == -2t Q/((t^2-2t-1)(t^4-2t^3+2t^2+2t+1)):", sp.simplify(f - h - (-2*t*Q/((t**2 - 2*t - 1)*(t**4 - 2*t**3 + 2*t**2 + 2*t + 1)))) == 0)
R = sp.factor(sp.resultant(sp.expand(L*(1 + 2*t - t**2) - (t + 1)*(t + 5)), Q, t)); print("Res_t =", R)
roots = [r for r in sp.Poly(Q, t).real_roots() if 0 < float(r) < 1]
for r in roots:
    tv = float(r); print("t_B =", tv, " beta_B deg =", math.degrees(2*math.atan(tv)), " f =", float(f.subs(t, sp.N(r, 30))))
# h' numerator sign on (0, 0.50323)
dh = sp.factor(sp.together(sp.diff(h, t))); print("dh/dt =", dh)
# (2) multipliers at E1, FLOAT (own code): gradients of gP,gQ,gR,g8 in (th,phi,cx,cy) with L=f(th)
def g(z):
    th, ph, cx, cy = z
    c, s = math.cos(th), math.sin(th); Lv = (3 + 2*c + 3*s)/(c + s)
    P3 = -s*(Lv - 2) + c + 1.5; P8 = -s*(Lv - 1) + 2*c + 1.5; P0 = 1 + (-s*(Lv - (c + s)/2) + c*(2 + (c + s)/2))
    Yq = (P3 + .5 + s)/c + 1; Xr = (c*(Lv - 1) - P0 - .5)/s - 1
    e1 = np.array([math.cos(ph), math.sin(ph)]); e2 = np.array([-math.sin(ph), math.cos(ph)]); C = np.array([cx, cy])
    P = np.array([1, Lv - 1]); Qp = np.array([1, Yq]); Rp = np.array([Xr, Lv - 1])
    V3 = C + (e1 - e2)/2; v = np.array([-s, c])
    return np.array([e2 @ (P - C) - .5, -e1 @ (Qp - C) - .5, e1 @ (Rp - C) - .5, v @ V3 - P8 - .5])
z0 = np.array([0.87606873397666564, 0.63920565693820949, 1.430456380947585, 3.372493861493854])
print("g at E1:", g(z0))
Jm = np.zeros((4, 4)); eps = 1e-7
for k in range(4):
    dz = np.zeros(4); dz[k] = eps; Jm[:, k] = (g(z0 + dz) - g(z0 - dz))/(2*eps)
lam = np.linalg.solve(Jm.T, np.array([1.0, 0, 0, 0]))
print("multipliers (P,Q,R,8) FLOAT:", lam, " sum", lam.sum(), " slider share", (lam[1] + lam[2])/lam.sum())
