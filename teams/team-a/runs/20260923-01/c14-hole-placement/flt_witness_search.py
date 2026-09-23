"""HEURISTIC discovery only (floats): search three T squares for a constant hole pattern that
satisfy (level B) container, disjointness, tilt bounds, R3 (avoid occupied band boxes), R1/R2
windows+sums on sampled band lines, and optionally (level C) line packing (LP).
Never evidence: candidates are rationalised and verified by witness_check.py.
usage: python3 flt_witness_search.py k1 l1 k2 l2 LEVEL(B|C) restarts seed [tmin_deg]"""
import math, random, sys, json
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; gam=V-4
BANDS=[(k*s+d,(k+1)*s) for k in range(4)]
M_LINES=14
def square(x,y,t):
    c,sn=math.cos(t),math.sin(t)
    return [(x+u*c-v*sn,y+u*sn+v*c) for (u,v) in ((.5,.5),(-.5,.5),(-.5,-.5),(.5,-.5))]
def clip(poly,axis,val,ge):
    out=[];n=len(poly)
    for i in range(n):
        P=poly[i];Q=poly[(i+1)%n]
        pi=(P[axis]>=val) if ge else (P[axis]<=val); qi=(Q[axis]>=val) if ge else (Q[axis]<=val)
        if pi: out.append(P)
        if pi!=qi:
            t=(val-P[axis])/(Q[axis]-P[axis]); out.append((P[0]+t*(Q[0]-P[0]),P[1]+t*(Q[1]-P[1])))
    return out
def area(p):
    return abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2 if len(p)>=3 else 0
def chord(P,x):
    ys=[]
    for i in range(4):
        (x1,y1),(x2,y2)=P[i],P[(i+1)%4]
        if x1!=x2 and min(x1,x2)<=x<=max(x1,x2):
            ys.append(y1+(y2-y1)*(x-x1)/(x2-x1))
    if len(ys)<2 or max(ys)-min(ys)<1e-12: return None
    return (min(ys),max(ys))
def pen_depth(P,Q):
    best=9
    for A in (P,Q):
        for i in range(4):
            ax,ay=A[i];bx,by=A[(i+1)%4]; nx,ny=by-ay,ax-bx; L=math.hypot(nx,ny); nx/=L; ny/=L
            pp=[nx*x+ny*y for x,y in P]; qq=[nx*x+ny*y for x,y in Q]
            ov=min(max(pp)-min(qq),max(qq)-min(pp))
            best=min(best,ov)
    return max(0,best)
def lp_over(chs,n):
    chs=sorted(chs); pts=[0]+[v for c in chs for v in c]+[V]
    gaps=[pts[2*i+1]-pts[2*i] for i in range(len(pts)//2)]
    if any(g<0 for g in gaps): return sum(-g for g in gaps if g<0)+1
    fl=sum(int(math.floor(g)) for g in gaps)
    need=n-fl
    if need<=0: return 0.0
    fr=sorted((1-(g-math.floor(g)) for g in gaps))
    return sum(fr[:need])+max(0,need-len(fr))
def line_pen(polys,mult,level):
    p=0.0
    for k,(b0,b1) in enumerate(BANDS):
        n=4-mult[k]; cap=V-n
        for i in range(M_LINES):
            x=b0+(i+0.5)/M_LINES*(b1-b0)
            chs=[c for c in (chord(P,x) for P in polys) if c]
            tot=sum(c[1]-c[0] for c in chs); p+=max(0,tot-cap)
            for (lo,hi) in chs:
                p+=min(max(0,j-lo)+max(0,hi-j-cap) for j in range(n+1))
            if level=='C': p+=lp_over(chs,n)
    return p
def penalty(v,holes,level,tmin_deg):
    sq=[square(v[3*i],v[3*i+1],v[3*i+2]) for i in range(3)]
    p=0.0
    for P in sq:
        for (x,y) in P: p+=max(0,-x)+max(0,x-V)+max(0,-y)+max(0,y-V)
    for i in range(3):
        for j in range(i+1,3): p+=pen_depth(sq[i],sq[j])
    occ=[(k,l) for k in range(4) for l in range(4) if (k,l) not in holes]
    for P in sq:
        for (k,l) in occ:
            Q=clip(clip(P,0,BANDS[k][0],True),0,BANDS[k][1],False)
            if len(Q)>=3:
                R=clip(clip(Q,1,BANDS[l][0],True),1,BANDS[l][1],False); p+=3*area(R)
    tl=sorted(abs(math.degrees((v[3*i+2]+math.pi/4)%(math.pi/2)-math.pi/4)) for i in range(3))
    p+=max(0,8.1-tl[2])*0.05+max(0,1.35-tl[1])*0.05+max(0,tmin_deg-tl[0])*0.05
    multK=[sum(1 for hh in holes if hh[0]==k) for k in range(4)]
    multL=[sum(1 for hh in holes if hh[1]==l) for l in range(4)]
    p+=line_pen(sq,multK,level)
    p+=line_pen([[(y,x) for (x,y) in P] for P in sq],multL,level)
    return p
def nm(f,x0,step,iters):
    n=len(x0); pts=[x0[:]]
    for i in range(n):
        y=x0[:]; y[i]+=step[i]; pts.append(y)
    vals=[f(p) for p in pts]
    for _ in range(iters):
        o=sorted(range(n+1),key=lambda i:vals[i]); pts=[pts[i] for i in o]; vals=[vals[i] for i in o]
        if vals[0]<1e-12: break
        c=[sum(p[i] for p in pts[:-1])/n for i in range(n)]
        xr=[c[i]+(c[i]-pts[-1][i]) for i in range(n)]; fr=f(xr)
        if fr<vals[0]:
            xe=[c[i]+2*(c[i]-pts[-1][i]) for i in range(n)]; fe=f(xe)
            pts[-1],vals[-1]=(xe,fe) if fe<fr else (xr,fr)
        elif fr<vals[-2]: pts[-1],vals[-1]=xr,fr
        else:
            xc=[c[i]+0.5*(pts[-1][i]-c[i]) for i in range(n)]; fc=f(xc)
            if fc<vals[-1]: pts[-1],vals[-1]=xc,fc
            else:
                for j in range(1,n+1):
                    pts[j]=[pts[0][i]+0.5*(pts[j][i]-pts[0][i]) for i in range(n)]; vals[j]=f(pts[j])
    i=min(range(n+1),key=lambda i:vals[i]); return pts[i],vals[i]
def spots(holes):
    # candidate centres: hole-box centres, wall corners, gap-intersection centres
    c=[]
    for (k,l) in holes: c.append((k*s+d+h/2,l*s+d+h/2))
    for i in range(1,4):
        for j in range(1,4): c.append((i*s+d/2,j*s+d/2))
    return c
if __name__=='__main__':
    k1,l1,k2,l2=map(int,sys.argv[1:5]); level=sys.argv[5]; R=int(sys.argv[6]); random.seed(int(sys.argv[7]))
    tmin=float(sys.argv[8]) if len(sys.argv)>8 else 0.9
    holes=[(k1,l1),(k2,l2)]
    f=lambda v: penalty(v,holes,level,tmin)
    best=(9e9,None); sp=spots(holes)
    for r in range(R):
        v=[]
        for i in range(3):
            cx,cy=random.choice(sp); v+=[cx+random.uniform(-.15,.15),cy+random.uniform(-.15,.15),math.radians(random.choice([random.uniform(1,45),random.uniform(28,45)]))]
        x,val=nm(f,v,[0.1,0.1,0.15]*3,700)
        x,val=nm(f,x,[0.02,0.02,0.03]*3,700)
        x,val=nm(f,x,[0.004,0.004,0.005]*3,500)
        if val<best[0]: best=(val,x)
    print(json.dumps(dict(holes=holes,level=level,best_pen=best[0],x=best[1],
        tilts=sorted(round(abs(math.degrees((best[1][3*i+2]+math.pi/4)%(math.pi/2)-math.pi/4)),3) for i in range(3)))))
