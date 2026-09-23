# HEURISTIC: P3 alone on the pinned domain.  T_j anchored at corner kappa_j (bijection), offset e_j = u n1 + v n2
# (|u|,|v| <= r(t_j)), sign.  Lattice counts depend only on e_j (mod s).  Count P3-feasible tuples on a grid.
import math, sys, itertools, time
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d
NP=int(sys.argv[3]) if len(sys.argv)>3 else 16
PH=[d+h*(i+0.5)/NP for i in range(NP)]
CORNERS=[(d,d),(d,s),(s,d),(s,s)]
def counts(cx,cy,t,sg):
    n1=(math.cos(t),sg*math.sin(t)); n2=(-sg*math.sin(t),math.cos(t)); out=[]
    for a in PH:
        for b in PH:
            n=0
            for i in range(-1,5):
                for j in range(-1,5):
                    px=a+i*s-cx; py=b+j*s-cy
                    if abs(px*n1[0]+py*n1[1])<0.5 and abs(px*n2[0]+py*n2[1])<0.5: n+=1
            out.append(n)
    return out
if __name__=='__main__':
    tl=[math.radians(float(v)) for v in sys.argv[1].split(',')]; nsub=int(sys.argv[2])
    t0=time.time(); C=[]
    for t in tl:
        w=math.cos(t)+math.sin(t); r=(s*w-1)/2; lst=[]
        if r>=0:
            grid=[-r+2*r*i/(nsub-1) for i in range(nsub)]
            for ci,kap in enumerate(CORNERS):
                for sg in (-1,1):
                    n1=(math.cos(t),sg*math.sin(t)); n2=(-sg*math.sin(t),math.cos(t))
                    for u in grid:
                        for v in grid:
                            cx=kap[0]+s/2+s+u*n1[0]+v*n2[0]; cy=kap[1]+s/2+s+u*n1[1]+v*n2[1]
                            lst.append((ci,sg,u,v,counts(cx,cy,t,sg)))
        C.append(lst)
    print('cands',[len(c) for c in C],'%.1fs'%(time.time()-t0),flush=True)
    feas=0; ex=None
    def rec(j,used,acc,ch):
        global feas,ex
        if j==4:
            feas+=1
            if ex is None: ex=ch
            return
        for (ci,sg,u,v,cn) in C[j]:
            if used>>ci&1: continue
            na=[a+b for a,b in zip(acc,cn)]
            if max(na)>3: continue
            rec(j+1,used|1<<ci,na,ch+[(ci,sg,round(u,4),round(v,4))])
    rec(0,0,[0]*(NP*NP),[])
    print('P3-feasible tuples',feas,'example',ex,'%.1fs'%(time.time()-t0))
