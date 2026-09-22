"""FLOAT EXPLORATION: at fixed signed orientations (th1, th2) and cell (k,r), compute the allowed centre regions
R_j = Box_j \ union(open octagons) via arrangement vertices, then the SAT support-function test on all 8 branches.
margin = min over branches of [c_n - (max_{R_1} n.z - min_{R_2} n.z)]; >0 means every placement pair overlaps."""
import math, sys, itertools
V = 11689/2500; s = 3937/4000; d = V-4*s; gam = V-4; D = s+d
C = [(kk*s+d, (kk+1)*s) for kk in range(4)]
Bw = [(i+gam, i+1) for i in range(4)]
EPS=1e-9
def frame(th): return (math.cos(th), math.sin(th)), (-math.sin(th), math.cos(th))
def wf(th): return abs(math.cos(th))+abs(math.sin(th))
def ff(th): w=wf(th); return w-gam*(w*w-1)
def class_rects(k,r):
    rects=[]
    for i in range(4):
        if i==k: continue
        for j in range(4): rects.append((C[i][0],C[i][1],Bw[j][0],Bw[j][1]))
    for i in range(4):
        for j in range(4):
            if j==r: continue
            rects.append((Bw[i][0],Bw[i][1],C[j][0],C[j][1]))
    return rects
def octagon_hp(rect, th, shrink=1.0):
    """open octagon R (+) int(shrink*Q_th) as list of (n,b): n.z < b. Normals: rect axes and square normals."""
    (x1,x2,y1,y2)=rect; cx=(x1+x2)/2; cy=(y1+y2)/2; hx=(x2-x1)/2; hy=(y2-y1)/2
    u,v=frame(th); hp=[]
    for n in ((1,0),(-1,0),(0,1),(0,-1),u,(-u[0],-u[1]),v,(-v[0],-v[1])):
        hR=abs(n[0])*hx+abs(n[1])*hy
        hQ=shrink*(abs(n[0]*u[0]+n[1]*u[1])+abs(n[0]*v[0]+n[1]*v[1]))/2
        hp.append((n, n[0]*cx+n[1]*cy+hR+hQ))
    return hp
def box_hp(lo_x,hi_x,lo_y,hi_y):
    return [((1,0),hi_x),((-1,0),-lo_x),((0,1),hi_y),((0,-1),-lo_y)]
def inter(l1,l2):
    (a1,b1),c1=l1; (a2,b2),c2=l2; det=a1*b2-a2*b1
    if abs(det)<1e-14: return None
    return ((c1*b2-c2*b1)/det,(a1*c2-a2*c1)/det)
def region_vertices(th, k, r, shrink=1.0, fshift=0.0):
    w=wf(th); f=ff(th)-fshift
    lo_x=max(w/2, k*s+f/2); hi_x=min(V-w/2,(k+1)*s+d-f/2)
    lo_y=max(w/2, r*s+f/2); hi_y=min(V-w/2,(r+1)*s+d-f/2)
    if lo_x>hi_x or lo_y>hi_y: return [], None
    W=box_hp(lo_x,hi_x,lo_y,hi_y)
    octs=[]
    for rect in class_rects(k,r):
        # relevance: rect must be within reach w/2 of the box
        (x1,x2,y1,y2)=rect
        if x2<lo_x-w/2-1e-9 or x1>hi_x+w/2+1e-9 or y2<lo_y-w/2-1e-9 or y1>hi_y+w/2+1e-9: continue
        octs.append(octagon_hp(rect,th,shrink))
    lines=list(W)
    for o in octs: lines.extend(o)
    verts=[]
    for i in range(len(lines)):
        for j in range(i+1,len(lines)):
            p=inter(lines[i],lines[j])
            if p is None: continue
            if any(n[0]*p[0]+n[1]*p[1]>b+EPS for (n,b) in W): continue
            covered=False
            for o in octs:
                if all(n[0]*p[0]+n[1]*p[1]<b-EPS for (n,b) in o): covered=True; break
            if not covered: verts.append(p)
    return verts, (lo_x,hi_x,lo_y,hi_y,len(octs))
def sat_margin(th1,th2,V1,V2):
    """min over 8 branches of c_n - (max_{V1} n.z - min_{V2} n.z) (and sign-flipped)."""
    u1,v1=frame(th1); u2,v2=frame(th2); best=1e9; arg=None
    for name,n,other in (("u1",u1,(u2,v2)),("v1",v1,(u2,v2)),("u2",u2,(u1,v1)),("v2",v2,(u1,v1))):
        c=0.5+(abs(n[0]*other[0][0]+n[1]*other[0][1])+abs(n[0]*other[1][0]+n[1]*other[1][1]))/2
        for sgn in (1,-1):
            nn=(sgn*n[0],sgn*n[1])
            mx=max(nn[0]*p[0]+nn[1]*p[1] for p in V1); mn=min(nn[0]*p[0]+nn[1]*p[1] for p in V2)
            m=c-(mx-mn)
            if m<best: best=m; arg=(name,sgn)
    return best,arg
if __name__=="__main__":
    k=int(sys.argv[1]); r=int(sys.argv[2]); N=int(sys.argv[3]) if len(sys.argv)>3 else 40
    worst=(1e9,None); cnt=0; fail=0
    # signed orientations: th1 in (-pi/4,pi/4], th2 likewise; restrict to TA1-surviving (unsigned) region
    for i in range(-N,N+1):
        th1=(math.pi/4)*i/N
        if abs(th1)<1/64: continue
        for j in range(-N,N+1):
            th2=(math.pi/4)*j/N
            if abs(th2)<1/64: continue
            F=ff(th1)+ff(th2)
            if F<=D: continue
            # TA1 pair term (signed): p12 = (1+W(th1-th2))/(2 max w)
            dl=th1-th2; p12=(1+abs(math.cos(dl))+abs(math.sin(dl)))/(2*max(wf(th1),wf(th2)))
            if p12> D-F/2: continue   # TA1-excluded
            cnt+=1
            V1,_=region_vertices(th1,k,r); V2,_=region_vertices(th2,k,r)
            if not V1 or not V2:
                m=9.0; arg="emptyregion"
            else:
                m,arg=sat_margin(th1,th2,V1,V2)
            if m<=0: fail+=1
            if m<worst[0]: worst=(m,(math.degrees(th1),math.degrees(th2),arg))
    print(f"k={k} r={r}: surviving angle grid pts {cnt}, SAT-test failures {fail}, worst margin {worst}")
