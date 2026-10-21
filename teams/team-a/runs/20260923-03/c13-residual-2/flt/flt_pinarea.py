# HEURISTIC: minimal band-grid area mu = |T cap J_per^2|/h^2 of a pinned square (centre kappa+(s/2,s/2)+e,
# e in F_t), as a function of the tilt.  Compare with 3/4 (four squares, budget 3).
import math, sys
s=3937/4000; V=11689/2500; d=V-4*s; h=s-d
def verts(x,y,th):
    c=math.cos(th)/2; sn=math.sin(th)/2
    return [(x-c+sn, y-sn-c),(x+c+sn, y+sn-c),(x+c-sn, y+sn+c),(x-c-sn, y-sn+c)]
def clip(P,x0,x1,y0,y1):
    def cl(P,f,inside):
        out=[]; n=len(P)
        for i in range(n):
            A=P[i]; B=P[(i+1)%n]; ia=inside(A); ib=inside(B)
            if ia: out.append(A)
            if ia!=ib: out.append(f(A,B))
        return out
    ix=lambda v:(lambda A,B:(v, A[1]+(B[1]-A[1])*(v-A[0])/(B[0]-A[0])))
    iy=lambda v:(lambda A,B:(A[0]+(B[0]-A[0])*(v-A[1])/(B[1]-A[1]), v))
    for f,ins in ((ix(x0),lambda p:p[0]>=x0),(ix(x1),lambda p:p[0]<=x1),(iy(y0),lambda p:p[1]>=y0),(iy(y1),lambda p:p[1]<=y1)):
        P=cl(P,f,ins)
        if not P: return []
    return P
def area(P):
    n=len(P); return abs(sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n)))/2
def bga(P):
    tot=0.0
    for k in range(-1,4):
        for l in range(-1,4):
            Q=clip(P,k*s+d,(k+1)*s,l*s+d,(l+1)*s)
            if Q: tot+=area(Q)
    return tot/(h*h)
for tdeg in [float(x) for x in sys.argv[1].split(',')]:
    t=math.radians(tdeg); w=math.cos(t)+math.sin(t); r=(s*w-1)/2
    best=9; ng=15
    for sg in (1,-1):
        n1=(math.cos(t),sg*math.sin(t)); n2=(-sg*math.sin(t),math.cos(t))
        for i in range(ng):
            for j in range(ng):
                u=-r+2*r*i/(ng-1); v=-r+2*r*j/(ng-1)
                cx=d+s/2+s+u*n1[0]+v*n2[0]; cy=d+s/2+s+u*n1[1]+v*n2[1]
                best=min(best,bga(verts(cx,cy,sg*t)))
    print('t=%.2f  r=%.4f  min pinned mu=%.4f'%(tdeg,r,best))
