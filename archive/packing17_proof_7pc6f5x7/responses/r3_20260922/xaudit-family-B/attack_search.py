"""Independent float search for a COUNTEREXAMPLE to the same-cell theorem (discovery only, R5): minimise a penalty over
(theta1,theta2,z1,z2) built from the TRUE individual conditions (containment, fat-interval box, 24 open rectangles via
octagon penetration depth, Lemma-2 no-double-poke in interior cells, regime f1+f2>D) plus 'interior-disjoint' (best SAT
branch >= 0). Random restarts + hand-rolled Nelder-Mead (no numpy/scipy available). Any point with penalty < 1e-7 is
handed to an EXACT Fraction verifier (clipping areas). Prints done/total restarts per cell and the best penalty."""
import math, random, sys, json
from fractions import Fraction as F
V=11689/2500; s=3937/4000; d=V-4*s; g=V-4; D=s+d
C=[(k*s+d,(k+1)*s) for k in range(4)]; B=[(i+g,i+1.0) for i in range(4)]
def rects(k,r):
    out=[]
    for kp in range(4):
        if kp!=k:
            for i in range(4): out.append((C[kp][0],C[kp][1],B[i][0],B[i][1]))
    for i in range(4):
        for l in range(4):
            if l!=r: out.append((B[i][0],B[i][1],C[l][0],C[l][1]))
    return out
def penalty(v,k,r,RC):
    t1,t2,x1,y1,x2,y2=v
    pen=0.0
    if abs(t1)>math.pi/4: pen+=abs(t1)-math.pi/4
    if abs(t2)>math.pi/4: pen+=abs(t2)-math.pi/4
    fr=[]
    for (t,x,y) in ((t1,x1,y1),(t2,x2,y2)):
        c=math.cos(t); sn=math.sin(t); w=abs(c)+abs(sn); f=w-g*(w*w-1); fr.append((c,sn,w,f))
        # containment
        pen+=max(0,w/2-x)+max(0,x+w/2-V)+max(0,w/2-y)+max(0,y+w/2-V)
        # fat box
        pen+=max(0,k*s+f/2-x)+max(0,x-((k+1)*s+d-f/2))+max(0,r*s+f/2-y)+max(0,y-((r+1)*s+d-f/2))
        # rectangles: penetration depth into the open octagon R (+) int Q
        u=(c,sn); vv=(-sn,c)
        for (X1,X2,Y1,Y2) in RC:
            cx=(X1+X2)/2; cy=(Y1+Y2)/2; hx=(X2-X1)/2; hy=(Y2-Y1)/2
            depth=1e9
            for n in ((1,0),(-1,0),(0,1),(0,-1),u,(-u[0],-u[1]),vv,(-vv[0],-vv[1])):
                b=n[0]*cx+n[1]*cy+abs(n[0])*hx+abs(n[1])*hy+(abs(n[0]*u[0]+n[1]*u[1])+abs(n[0]*vv[0]+n[1]*vv[1]))/2
                depth=min(depth,b-(n[0]*x+n[1]*y))
                if depth<=0: break
            if depth>0: pen+=depth
        if k in (1,2) and r in (1,2):
            px=x+w/2-((k+1)*s+d); mx=k*s-(x-w/2); py=y+w/2-((r+1)*s+d); my=r*s-(y-w/2)
            for a,b in ((px,py),(mx,my),(mx,py),(px,my)):
                if a>0 and b>0: pen+=min(a,b)
    # regime
    pen+=max(0,D-(fr[0][3]+fr[1][3])+1e-6)
    # interior-disjoint: best SAT branch must be >= 0
    c1,s1=fr[0][0],fr[0][1]; c2,s2=fr[1][0],fr[1][1]
    Wd=abs(c1*c2+s1*s2)+abs(s1*c2-c1*s2); cn=0.5+Wd/2
    dx=x1-x2; dy=y1-y2; best=-1e9
    for n in ((c1,s1),(-s1,c1),(c2,s2),(-s2,c2)):
        v_=n[0]*dx+n[1]*dy; best=max(best,abs(v_)-cn)
    pen+=max(0,-best)
    return pen
def nelder_mead(f,x0,step,iters=600):
    n=len(x0); pts=[list(x0)]
    for i in range(n):
        p=list(x0); p[i]+=step[i]; pts.append(p)
    vals=[f(p) for p in pts]
    for it in range(iters):
        order=sorted(range(n+1),key=lambda i:vals[i]); pts=[pts[i] for i in order]; vals=[vals[i] for i in order]
        if vals[0]<1e-9: break
        cen=[sum(p[i] for p in pts[:-1])/n for i in range(n)]
        xr=[cen[i]+(cen[i]-pts[-1][i]) for i in range(n)]; fr_=f(xr)
        if fr_<vals[0]:
            xe=[cen[i]+2*(cen[i]-pts[-1][i]) for i in range(n)]; fe=f(xe)
            if fe<fr_: pts[-1]=xe; vals[-1]=fe
            else: pts[-1]=xr; vals[-1]=fr_
        elif fr_<vals[-2]: pts[-1]=xr; vals[-1]=fr_
        else:
            xc=[cen[i]+0.5*(pts[-1][i]-cen[i]) for i in range(n)]; fc=f(xc)
            if fc<vals[-1]: pts[-1]=xc; vals[-1]=fc
            else:
                for j in range(1,n+1):
                    pts[j]=[pts[0][i]+0.5*(pts[j][i]-pts[0][i]) for i in range(n)]; vals[j]=f(pts[j])
    i=min(range(n+1),key=lambda i:vals[i]); return pts[i],vals[i]
def run_cell(k,r,nrest,seed):
    random.seed(seed); RC=rects(k,r); best=(1e9,None); hits=[]
    f=lambda v: penalty(v,k,r,RC)
    for it in range(nrest):
        # bias: one angle near 0..20 deg, other 13..45 deg (the TA1-surviving region), random signs
        t1=random.uniform(-math.pi/4,math.pi/4); t2=random.uniform(-math.pi/4,math.pi/4)
        if random.random()<0.6:
            t1=random.choice((-1,1))*math.radians(random.uniform(0,20)); t2=random.choice((-1,1))*math.radians(random.uniform(13,45))
            if random.random()<0.5: t1,t2=t2,t1
        x0=[t1,t2,k*s+random.uniform(0.4,D-0.4),r*s+random.uniform(0.4,D-0.4),k*s+random.uniform(0.4,D-0.4),r*s+random.uniform(0.4,D-0.4)]
        p,val=nelder_mead(f,x0,[0.05,0.05,0.1,0.1,0.1,0.1])
        p,val=nelder_mead(f,p,[0.01,0.01,0.02,0.02,0.02,0.02])
        if val<best[0]: best=(val,p)
        if val<1e-7: hits.append(p)
        if (it+1)%100==0: print(f"cell ({k},{r}) restarts {it+1}/{nrest} best penalty {best[0]:.3e} at {[round(x,5) for x in best[1]]}",flush=True)
    return best,hits
if __name__=="__main__":
    cells=[(int(a[0]),int(a[1])) for a in sys.argv[1:-1]]; nrest=int(sys.argv[-1])
    for (k,r) in cells:
        best,hits=run_cell(k,r,nrest,1000*k+r)
        print(f"CELL ({k},{r}) DONE {nrest}/{nrest} restarts: best penalty {best[0]:.6e} at (deg) t1={math.degrees(best[1][0]):.3f} t2={math.degrees(best[1][1]):.3f} z1=({best[1][2]:.5f},{best[1][3]:.5f}) z2=({best[1][4]:.5f},{best[1][5]:.5f}); float hits (<1e-7): {len(hits)}",flush=True)
        for p in hits: print("  HIT (needs exact verification):",json.dumps(p))
