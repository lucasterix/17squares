# HEURISTIC: take P3-feasible pinned tuples (offsets) at given tilts and test all site assignments
# (gap crosses) for PW rows/columns and disjointness.
import math, sys, itertools
sys.path.insert(0,'.')
from flt_p3pin import counts, CORNERS, s, d, h, V
g=V-4
def chlen(t,u):
    c=math.cos(t); sn=math.sin(t); w=c+sn
    if abs(u)>=w/2: return 0.0
    return min(1/c,(w/2-abs(u))/(sn*c))
def verts(x,y,th):
    c=math.cos(th)/2; sn=math.sin(th)/2
    return [(x-c+sn, y-sn-c),(x+c+sn, y+sn-c),(x+c-sn, y+sn+c),(x-c-sn, y-sn+c)]
def sepf(P,Q):
    for R in (P,Q):
        for i in range(4):
            (x1,y1),(x2,y2)=R[i],R[(i+1)%4]
            nx,ny=y2-y1,x1-x2
            a=[nx*x+ny*y for x,y in P]; b=[nx*x+ny*y for x,y in Q]
            if max(a)<=min(b)+1e-12 or max(b)<=min(a)+1e-12: return True
    return False
NP=24; PH=[d+h*(i+0.5)/NP for i in range(NP)]
def pw(cs,ts):
    for a in PH:
        tot=0
        for k in range(4):
            sm=sum(chlen(t,a+k*s-c) for c,t in zip(cs,ts))
            if sm>g: tot+=math.ceil(sm-g-1e-12)
        if tot>3: return False
    return True
if __name__=='__main__':
    tl=[math.radians(float(v)) for v in sys.argv[1].split(',')]; nsub=int(sys.argv[2])
    # enumerate P3-feasible tuples (as in flt_p3pin)
    NPh=12; PHs=[d+h*(i+0.5)/NPh for i in range(NPh)]
    C=[]
    for t in tl:
        w=math.cos(t)+math.sin(t); r=(s*w-1)/2; lst=[]
        grid=[-r+2*r*i/(nsub-1) for i in range(nsub)]
        for ci,kap in enumerate(CORNERS):
            for sg in (-1,1):
                n1=(math.cos(t),sg*math.sin(t)); n2=(-sg*math.sin(t),math.cos(t))
                for u in grid:
                    for v in grid:
                        ex=u*n1[0]+v*n2[0]; ey=u*n1[1]+v*n2[1]
                        cx=kap[0]+s/2+s+ex; cy=kap[1]+s/2+s+ey
                        cn=[]
                        for a in PHs:
                            for b in PHs:
                                n=0
                                for i in range(-1,5):
                                    for j in range(-1,5):
                                        px=a+i*s-cx; py=b+j*s-cy
                                        if abs(px*n1[0]+py*n1[1])<0.5 and abs(px*n2[0]+py*n2[1])<0.5: n+=1
                                cn.append(n)
                        lst.append((ci,sg,ex,ey,cn))
        C.append(lst)
    tuples=[]
    def rec(j,used,acc,ch):
        if j==4: tuples.append(ch); return
        for o in C[j]:
            if used>>o[0]&1: continue
            na=[a+b for a,b in zip(acc,o[4])]
            if max(na)>3: continue
            rec(j+1,used|1<<o[0],na,ch+[o])
    rec(0,0,[0]*(NPh*NPh),[])
    print('P3 tuples',len(tuples),flush=True)
    ok=0
    for tp in tuples:
        # x positions: kappa_x + s/2 + i s + ex, i in 0..2
        for sites in itertools.permutations([(i,l) for i in range(3) for l in range(3)],4):
            xs=[CORNERS[o[0]][0]+s/2+sites[j][0]*s+o[2] for j,o in enumerate(tp)]
            ys=[CORNERS[o[0]][1]+s/2+sites[j][1]*s+o[3] for j,o in enumerate(tp)]
            if not pw(xs,tl) or not pw(ys,tl): continue
            P=[verts(x,y,o[1]*t) for x,y,o,t in zip(xs,ys,tp,tl)]
            if all(sepf(P[i],P[j]) for i in range(4) for j in range(i+1,4)):
                ok+=1
                if ok<=3: print('FEASIBLE',[(round(x,4),round(y,4),o[1]) for x,y,o in zip(xs,ys,tp)],flush=True)
    print('P3+PW+disjoint feasible',ok)
