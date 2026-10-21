# HEURISTIC float discovery only: geometry of four T squares against thirteen fixed cores.
import math, random
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4
def sq_vertices(x,y,th,side=1.0):
    c=math.cos(th); sn=math.sin(th); r=side/2
    return [(x+c*u-sn*v, y+sn*u+c*v) for (u,v) in ((-r,-r),(r,-r),(r,r),(-r,r))]
def axes(poly):
    out=[]
    for i in range(len(poly)):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%len(poly)]
        ex,ey=x2-x1,y2-y1; L=math.hypot(ex,ey); out.append((-ey/L,ex/L))
    return out
def pen(P,Q):
    # penetration depth by separating axis theorem (0 if separated)
    best=1e9
    for (nx,ny) in axes(P)[:2]+axes(Q)[:2]:
        a=[nx*x+ny*y for x,y in P]; b=[nx*x+ny*y for x,y in Q]
        ov=min(max(a),max(b))-max(min(a),min(b))
        if ov<=0: return 0.0
        best=min(best,ov)
    return best
def cores_pushed(holes, free):
    # free: dict cell->(p,q) overrides; default pushed outward / (2,1)-type pushed to corner
    C={}
    for k in range(4):
        for l in range(4):
            if (k,l) in holes: continue
            p=k*s+(d if k>=2 else 0); q=l*s+(d if l>=2 else 0)
            C[(k,l)]=free.get((k,l),(p,q))
    return C
def core_poly(p,q):
    return [(p,q),(p+s,q),(p+s,q+s),(p,q+s)]
def energy(T, C):
    e=0.0
    polys=[sq_vertices(*t) for t in T]
    for i in range(len(polys)):
        for x,y in polys[i]:
            e+=max(0,-x)**2+max(0,x-V)**2+max(0,-y)**2+max(0,y-V)**2
        for j in range(i+1,len(polys)):
            e+=pen(polys[i],polys[j])**2
        for (p,q) in C.values():
            e+=pen(polys[i],core_poly(p,q))**2
    return e
def search(holes, tdeg, starts, iters=20000, seed=0):
    rnd=random.Random(seed)
    C=cores_pushed(holes,{})
    best=(1e9,None)
    for st in starts:
        T=[(x,y,math.radians(a)) for (x,y,a) in st]
        E=energy(T,C); step=0.1
        for it in range(iters):
            i=rnd.randrange(len(T)); x,y,th=T[i]
            nt=(x+rnd.gauss(0,step), y+rnd.gauss(0,step), th)
            if rnd.random()<0.3:
                sgn=1 if th>=0 else -1
                nt=(nt[0],nt[1], sgn*math.radians(min(max(abs(math.degrees(th))+rnd.gauss(0,1),tdeg[0]),tdeg[1])))
            NT=list(T); NT[i]=nt; NE=energy(NT,C)
            if NE<=E: T,E=NT,NE
            if it%4000==3999: step*=0.6
        if E<best[0]: best=(E,T)
    return best
if __name__=='__main__':
    import sys
    holes={(1,1),(1,2),(2,2)}
    rnd=random.Random(1)
    starts=[]
    for r in range(12):
        starts.append([(rnd.uniform(1.2,3.4),rnd.uniform(1.2,3.4),rnd.choice([-1,1])*12) for _ in range(4)])
    E,T=search(holes,(11.18,13),starts,iters=12000)
    print('best energy',E)
    for t in T: print(round(t[0],4),round(t[1],4),round(math.degrees(t[2]),3))
