# DISCOVERY (floats): frame-axis unit squares in diamond |u|+|v|<=r, r=V/sqrt2.
# Opening region R = {|u|<r-1/2, |v|<r-1/2, |u|+|v|<r} (centres in |u|+|v|<=r-1, plus open half-box).
import math
V=4.6756; r=V/math.sqrt(2)
def count(c1,c2,rho=1.0):
    n=0
    for i in range(-10,11):
        u=c1+i*rho
        if abs(u)>=r-0.5: continue
        for j in range(-10,11):
            v=c2+j*rho
            if abs(v)>=r-0.5: continue
            if abs(u)+abs(v)<r: n+=1
    return n
best=99
N=200
for a in range(N):
    for b in range(N):
        c=count(a/N,b/N)
        if c<best: best=c; arg=(a/N,b/N)
print('min lattice count',best,arg, 'r',r)
