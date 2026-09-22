from mpmath import mp, mpf, cos, sin, tan, sqrt, findroot, mpmathify, pslq, matrix
mp.dps=60
# critical configuration:  Q_A = [0,1]x[r,r+1] (axis aligned, flush left wall, raised by r)
#                          Q_B : flush bottom wall, angle t, left-gap a, leftmost vertex (a,cos t)
# (2) r^2 = a^2 + cos^2 t     (dist(0,Q_B) = |(a,cos t)|)
# (3) r    = cos t + (1-a) tan t      (edge of Q_B through the corner (1,r) of Q_A)
def G(t,r):
    a = 1 - (r-cos(t))*cos(t)/sin(t)
    return a*a + cos(t)**2 - r*r
def dGdt(t,r,h=mpf(10)**-25):
    return (G(t+h,r)-G(t-h,r))/(2*h)
sol=findroot(lambda t,r:[G(t,r),dGdt(t,r)],(mpf('1.3'),mpf('0.87')))
t,r=sol[0],sol[1]
a = 1 - (r-cos(t))*cos(t)/sin(t)
print("t   =",t, " deg =", t*180/mp.pi)
print("a   =",a)
print("rho2=",r)
print("check dist_B =",sqrt(a*a+cos(t)**2), " dist_A =", r)
# minimal polynomial hunt
for deg in range(2,13):
    v=[r**k for k in range(deg+1)]
    rel=pslq(v,maxcoeff=10**12,maxsteps=10**6,tol=mpf(10)**-45)
    if rel:
        print("candidate minimal polynomial degree",deg,":",rel); break
else:
    print("no low-degree minimal polynomial found for rho2 up to degree 12")
# also try algebraic relation for cos t
c=cos(t)
for deg in range(2,13):
    rel=pslq([c**k for k in range(deg+1)],maxcoeff=10**12,maxsteps=10**6,tol=mpf(10)**-45)
    if rel: print("cos t minimal polynomial degree",deg,":",rel); break
