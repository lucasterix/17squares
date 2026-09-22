"""Independent high-precision determination of rho_2 and an independent test of the REPORT's
PSLQ quartic   154724420576 x^4 + 186818851683 x^3 + 26800729830 x^2 - 130050390498 x - 121002681550.

Critical family (re-derived here, not taken from the report):
  Q_A = [0,1] x [rho, rho+1]          (axis-parallel, flush with the left wall)  dist(0,Q_A) = rho
  Q_B = wall gaps (a, 0), angle t     left vertex (a, cos t), top vertex (a+cos t, cos t + sin t)
  Q_A and Q_B are interior-disjoint  <=>  rho >= height of Q_B at x = 1 = cos t + (1-a) tan t
  dist(0, Q_B) = sqrt(a^2 + cos^2 t)   (the left vertex is the nearest feature)
  F(a,t) = max( cos t + (1-a) tan t , sqrt(a^2+cos^2 t) )  -> minimise.
"""
import mpmath as mp

mp.mp.dps = 120

def a_of_t(t):
    """the a>0 where the two branches of F are equal"""
    c, s = mp.cos(t), mp.sin(t)
    f = lambda a: (c + (1-a)*s/c) - mp.sqrt(a**2 + c**2)
    return mp.findroot(f, mp.mpf('0.82'))

def r_of_t(t):
    a = a_of_t(t)
    c = mp.cos(t)
    return mp.sqrt(a**2 + c**2)

# minimise r over t
t0 = mp.mpf('1.2731801699421147472')
# stationary point of r_of_t
dr = lambda t: mp.diff(r_of_t, t)
tstar = mp.findroot(dr, t0)
rho2 = r_of_t(tstar)
astar = a_of_t(tstar)

print("t*        =", mp.nstr(tstar, 55))
print("t* (deg)  =", mp.nstr(mp.degrees(tstar), 30))
print("a*        =", mp.nstr(astar, 55))
print("rho_2     =", mp.nstr(rho2, 55))
print("REPORT    =  0.87292460691286502425272702225916467472")
print("REPORT a  =  0.8221961448874341398        diff =", mp.nstr(astar-mp.mpf('0.8221961448874341398'), 5))
print("REPORT t  =  1.2731801699421147472        diff =", mp.nstr(tstar-mp.mpf('1.2731801699421147472'), 5))
print("diff rho2 =", mp.nstr(rho2 - mp.mpf('0.87292460691286502425272702225916467472'), 8))
print()

co = [154724420576, 186818851683, 26800729830, -130050390498, -121002681550]
val = mp.polyval([mp.mpf(k) for k in co], rho2)
print("REPORT quartic evaluated at the 120-digit rho_2 :", mp.nstr(val, 12))
print("   (a genuine root would give ~1e-110 here; coefficient scale ~1e11)")
print()

# my own PSLQ at increasing precision, degree 4 and degree up to 8
for dps, deg in ((90, 4), (120, 4), (120, 6), (160, 8)):
    mp.mp.dps = dps
    tt = mp.findroot(lambda t: mp.diff(r_of_t, t), t0)
    rr = r_of_t(tt)
    rel = mp.pslq([rr**k for k in range(deg+1)], maxcoeff=10**22, maxsteps=200000, tol=mp.mpf(10)**(-(dps-15)))
    print(f"dps={dps} deg={deg}: pslq -> {rel}")
    if rel:
        resid = mp.polyval([mp.mpf(k) for k in reversed(rel)], rr)
        print("     residual", mp.nstr(resid, 8))
mp.mp.dps = 120
