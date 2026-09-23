# flt_mu_curve.py -- FLOAT DISCOVERY (HEURISTIC) of mu(t) = min_c |Q_t(c) n J_per^2| / h^2.

# FLOAT DISCOVERY: m(t) = min over translations of |Q_t cap J^2_per| / h^2 via polygon clipping
import math
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d
def clip(poly, x0,x1,y0,y1):
    def cl(P, inside, inter):
        out=[]
        n=len(P)
        for i in range(n):
            A=P[i]; B=P[(i+1)%n]
            ia,ib=inside(A),inside(B)
            if ia:
                out.append(A)
                if not ib: out.append(inter(A,B))
            elif ib: out.append(inter(A,B))
        return out
    def ix(c):
        return lambda A,B: (c, A[1]+(B[1]-A[1])*(c-A[0])/(B[0]-A[0]))
    def iy(c):
        return lambda A,B: (A[0]+(B[0]-A[0])*(c-A[1])/(B[1]-A[1]), c)
    P=poly
    P=cl(P,lambda p:p[0]>=x0,ix(x0));  
    if not P: return []
    P=cl(P,lambda p:p[0]<=x1,ix(x1))
    if not P: return []
    P=cl(P,lambda p:p[1]>=y0,iy(y0))
    if not P: return []
    P=cl(P,lambda p:p[1]<=y1,iy(y1))
    return P
def area(P):
    return abs(sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P))))/2
def A(t,cx,cy):
    c,sn=math.cos(t),math.sin(t)
    Q=[(cx+c*u-sn*v, cy+sn*u+c*v) for (u,v) in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
    tot=0
    for k in range(-2,3):
        for l in range(-2,3):
            x0=k*s+d; y0=l*s+d
            P=clip(Q,x0,x0+h,y0,y0+h)
            if len(P)>=3: tot+=area(P)
    return tot/(h*h)
def m(tdeg,n=40):
    t=math.radians(tdeg); best=(9,None)
    for i in range(n):
        for j in range(n):
            v=A(t,i/n*s,j/n*s)
            if v<best[0]: best=(v,(i/n*s,j/n*s))
    # local refine
    v,(x,y)=best; step=s/n
    while step>1e-5:
        imp=False
        for dx,dy in [(step,0),(-step,0),(0,step),(0,-step),(step,step),(-step,-step),(step,-step),(-step,step)]:
            w=A(t,x+dx,y+dy)
            if w<v: v,x,y=w,x+dx,y+dy; imp=True
        if not imp: step/=2
    return v,(x,y)
# ---- FLOAT DISCOVERY ONLY (labelled HEURISTIC): mu(t) on a 0.1-degree grid from 0.9 to 20.0,
# min over centres on a 50x50 grid of the period square followed by a local pattern search.
# Used only to CHOOSE targets for area_cert.py; no statement rests on these floats.
if __name__ == "__main__":
    import json
    out = {}
    for i in range(192):
        deg = round(0.9 + 0.1 * i, 1)
        v, pos = m(deg, n=50)
        out[str(deg)] = v
        print(deg, round(v, 4), flush=True)
    json.dump(out, open('flt_mu_curve.json', 'w'), indent=0)
