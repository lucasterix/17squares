"""FLOAT DISCOVERY ONLY (R5/R9: no proof weight). Numerical feasibility search for the same-cell
pair problem with individual pinned conditions, pair disjointness (SAT), and JOINT chord budgets.
Parameters: th1, th2 (signed orientations), centres (x1,y1),(x2,y2); fixed (k,r)."""
import math, random, sys
V = 11689/2500; s = 3937/4000; d = V-4*s; gam = V-4; D = s+d
C = [(kk*s+d, (kk+1)*s) for kk in range(4)]
Bw = [(i+gam, i+1) for i in range(4)]
def w_of(th): return abs(math.cos(th))+abs(math.sin(th))
def f_of(th):
    ww = w_of(th); return ww - gam*(ww*ww-1)
def frame(th): return (math.cos(th), math.sin(th)), (-math.sin(th), math.cos(th))
def verts(z, th):
    u,v = frame(th); out=[]
    for a in (-.5,.5):
        for b in (-.5,.5):
            out.append((z[0]+a*u[0]+b*v[0], z[1]+a*u[1]+b*v[1]))
    return out
def chord_line(z, th, coord, val):
    """chord of square (centre z, angle th) on line coord=val (coord 0: x=val -> returns y-range)."""
    u,v = frame(th); lo=-1e9; hi=1e9
    o = 1-coord
    for n in (u,v):
        nc = n[coord]; no = n[o]
        c0 = nc*(val - z[coord])   # n.(p-z) = nc*(val-zc) + no*(t - zo)
        if abs(no) < 1e-15:
            if abs(c0) > .5: return None
            continue
        t1 = z[o] + (-.5 - c0)/no; t2 = z[o] + (.5 - c0)/no
        if t1>t2: t1,t2=t2,t1
        lo=max(lo,t1); hi=min(hi,t2)
    if hi<=lo: return None
    return (lo,hi)
def sat_rect(z, th, rect):
    """separation margin between closed square and closed rectangle: >=0 iff interiors disjoint (SAT)."""
    (x1,x2,y1,y2)=rect; cR=((x1+x2)/2,(y1+y2)/2); hx=(x2-x1)/2; hy=(y2-y1)/2
    u,v=frame(th); best=-1e9
    for n in (u,v,(1,0),(0,1)):
        dist = abs(n[0]*(z[0]-cR[0])+n[1]*(z[1]-cR[1]))
        hQ = (abs(n[0]*u[0]+n[1]*u[1])+abs(n[0]*v[0]+n[1]*v[1]))/2
        hR = abs(n[0])*hx+abs(n[1])*hy
        best=max(best, dist-hQ-hR)
    return best
def sat_pair(z1,th1,z2,th2):
    u1,v1=frame(th1); u2,v2=frame(th2); best=-1e9
    dz=(z1[0]-z2[0],z1[1]-z2[1])
    for n in (u1,v1,u2,v2):
        dist=abs(n[0]*dz[0]+n[1]*dz[1])
        h1=(abs(n[0]*u1[0]+n[1]*u1[1])+abs(n[0]*v1[0]+n[1]*v1[1]))/2
        h2=(abs(n[0]*u2[0]+n[1]*u2[1])+abs(n[0]*v2[0]+n[1]*v2[1]))/2
        best=max(best,dist-h1-h2)
    return best
def chord_len(z,th,coord,val):
    c=chord_line(z,th,coord,val); return 0.0 if c is None else c[1]-c[0]
def meets_B(c):
    if c is None: return False
    lo,hi=c
    for (b1,b2) in Bw:
        if lo<b2 and hi>b1: return True
    return False

def penalty(p, k, r, detail=False):
    th1,th2,x1,y1,x2,y2 = p
    z1=(x1,y1); z2=(x2,y2)
    f1=f_of(th1); f2=f_of(th2)
    pen={}
    # C1 containment
    c=0
    for z,th in ((z1,th1),(z2,th2)):
        for (px,py) in verts(z,th):
            c+=max(0,-px,px-V,-py,py-V)
    pen['contain']=c
    # C2 boxes (A_j in cell)
    c=0
    for (x,y,f) in ((x1,y1,f1),(x2,y2,f2)):
        c+=max(0, k*s+f/2-x, x-((k+1)*s+d-f/2), r*s+f/2-y, y-((r+1)*s+d-f/2))
    pen['box']=c
    # C3 pair disjoint
    pen['pair']=max(0,-sat_pair(z1,th1,z2,th2))
    # C4 row pinned: avoid B_i x C_l, l != r
    c=0
    for l in range(4):
        if l==r: continue
        for (b1,b2) in Bw:
            for z,th in ((z1,th1),(z2,th2)):
                c+=max(0,-sat_rect(z,th,(b1,b2,C[l][0],C[l][1])))
    pen['rowpin']=c
    # T = (A1 u A2) cap C_k - ks
    A1=(x1-f1/2,x1+f1/2); A2=(x2-f2/2,x2+f2/2)
    lo=min(A1[0],A2[0]); hi=max(A1[1],A2[1])   # union is an interval (they overlap since F>D) -- assume
    Tlo=max(lo,C[k][0])-k*s; Thi=min(hi,C[k][1])-k*s
    c=0
    if Thi>Tlo:
        for kk in range(4):
            if kk==k: continue
            for (b1,b2) in Bw:
                for z,th in ((z1,th1),(z2,th2)):
                    c+=max(0,-sat_rect(z,th,(Tlo+kk*s,Thi+kk*s,b1,b2)))
        # a<inf T: columns > k full ; a>sup T: columns < k full
        if Tlo>d:
            for kk in range(k+1,4):
                for (b1,b2) in Bw:
                    for z,th in ((z1,th1),(z2,th2)):
                        c+=max(0,-sat_rect(z,th,(d+kk*s,Tlo+kk*s,b1,b2)))
        if Thi<s:
            for kk in range(0,k):
                for (b1,b2) in Bw:
                    for z,th in ((z1,th1),(z2,th2)):
                        c+=max(0,-sat_rect(z,th,(Thi+kk*s,s+kk*s,b1,b2)))
    pen['colpin']=c
    # C6 row budgets: piecewise linear in y; check at breakpoints
    c=0
    ys=set()
    for z,th in ((z1,th1),(z2,th2)):
        for (px,py) in verts(z,th): ys.add(py)
    for l in range(4):
        bud = gam+1 if l==r else gam
        cand=[C[l][0]+1e-9, C[l][1]-1e-9]+[y for y in ys if C[l][0]<y<C[l][1]]
        for y in cand:
            tot=chord_len(z1,th1,1,y)+chord_len(z2,th2,1,y)
            c+=max(0,tot-bud)
    pen['rowbud']=c
    # C7 column budgets + at most one deficient column + monotone
    c=0
    xs=set()
    for z,th in ((z1,th1),(z2,th2)):
        for (px,py) in verts(z,th): xs.add(px)
    avals=set([d+1e-9, s-1e-9])
    for x in xs:
        for kk in range(4):
            a=x-kk*s
            if d<a<s: avals.add(a)
    if Thi>Tlo: avals.update([Tlo+1e-9,Thi-1e-9])
    avals=sorted(avals)
    # add midpoints for meets_B checks
    mids=[(avals[i]+avals[i+1])/2 for i in range(len(avals)-1)]
    prevk=-1
    for a in sorted(avals+mids):
        K=[]
        for kk in range(4):
            x=a+kk*s
            c1=chord_line(z1,th1,0,x); c2=chord_line(z2,th2,0,x)
            tot=(0 if c1 is None else c1[1]-c1[0])+(0 if c2 is None else c2[1]-c2[0])
            inT = Tlo<a<Thi
            if inT:
                bud = gam+1 if kk==k else gam
                c+=max(0,tot-bud)
                if kk!=k and (meets_B(c1) or meets_B(c2)): c+=1e-3  # should be caught by colpin
            else:
                if tot>gam+1: c+=tot-gam-1
                if tot>gam or meets_B(c1) or meets_B(c2): K.append(kk)
        if not (Tlo<a<Thi):
            if len(K)>1: c+=0.01*(len(K)-1)
            if K:
                kk=K[0]
                if a<Tlo and kk>k: c+=0.01
                if a>Thi and kk<k: c+=0.01
                if kk<prevk: c+=0.01
                prevk=max(prevk,kk)
        else:
            prevk=max(prevk,k)
    pen['colbud']=c
    # F>D regime
    pen['FD']=max(0, D-(f1+f2))
    tot=sum(pen.values())
    if detail: return tot,pen
    return tot

def nelder_mead(fn, x0, step, iters=4000, tol=1e-13):
    n=len(x0); pts=[list(x0)]
    for i in range(n):
        p=list(x0); p[i]+=step[i]; pts.append(p)
    vals=[fn(p) for p in pts]
    for it in range(iters):
        order=sorted(range(n+1), key=lambda i: vals[i]); pts=[pts[i] for i in order]; vals=[vals[i] for i in order]
        if vals[0]<tol: break
        cen=[sum(pts[i][j] for i in range(n))/n for j in range(n)]
        xr=[cen[j]+(cen[j]-pts[-1][j]) for j in range(n)]; fr=fn(xr)
        if fr<vals[0]:
            xe=[cen[j]+2*(cen[j]-pts[-1][j]) for j in range(n)]; fe=fn(xe)
            if fe<fr: pts[-1],vals[-1]=xe,fe
            else: pts[-1],vals[-1]=xr,fr
        elif fr<vals[-2]: pts[-1],vals[-1]=xr,fr
        else:
            xc=[cen[j]+0.5*(pts[-1][j]-cen[j]) for j in range(n)]; fc=fn(xc)
            if fc<vals[-1]: pts[-1],vals[-1]=xc,fc
            else:
                for i in range(1,n+1):
                    pts[i]=[pts[0][j]+0.5*(pts[i][j]-pts[0][j]) for j in range(n)]; vals[i]=fn(pts[i])
    i=min(range(n+1), key=lambda i: vals[i]); return pts[i], vals[i]

if __name__=="__main__":
    k=int(sys.argv[1]); r=int(sys.argv[2]); seed=int(sys.argv[3]); nstart=int(sys.argv[4])
    random.seed(seed)
    best=(1e9,None)
    fn=lambda p: penalty(p,k,r)
    for it in range(nstart):
        th1=random.uniform(-math.pi/4,math.pi/4); th2=random.uniform(-math.pi/4,math.pi/4)
        x0=[th1,th2,k*s+random.uniform(0.4,1.3),r*s+random.uniform(0.4,1.3),k*s+random.uniform(0.4,1.3),r*s+random.uniform(0.4,1.3)]
        p,v=nelder_mead(fn,x0,[0.1,0.1,0.1,0.1,0.1,0.1],iters=3000)
        p,v=nelder_mead(fn,p,[0.01]*6,iters=3000)
        if v<best[0]:
            best=(v,p)
            tot,pen=penalty(p,k,r,True)
            print(f"[k={k} r={r}] start {it}: pen={v:.3e} th=({math.degrees(p[0]):.3f},{math.degrees(p[1]):.3f}) z1=({p[2]:.4f},{p[3]:.4f}) z2=({p[4]:.4f},{p[5]:.4f}) {[(kk,round(vv,5)) for kk,vv in pen.items() if vv>0]}", flush=True)
    print("FINAL", k, r, best)
