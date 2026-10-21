# HEURISTIC float exploration: type-X relaxation via pair-compatibility bitsets and 4-clique search.
import math, sys, itertools, time
from flt_fold import Sq, sep, row_ok, fold_ok, csp_ok, V, s, d, h, g
if __name__=='__main__':
    m=tuple(int(c) for c in sys.argv[1]); tl=[math.radians(float(v)) for v in sys.argv[2].split(',')]
    step=float(sys.argv[3]); maxfound=int(sys.argv[4]) if len(sys.argv)>4 else 5
    sym=len(set(tl))==1
    t0=time.time(); opts=[]
    tset=sorted(set(tl))
    optsby={}
    for t in tset:
        w=math.cos(t)+math.sin(t); n=int((V-w)/step)+1; lst=[]
        for ix in range(n):
            for iy in range(n):
                for sg in (-1,1):
                    q=Sq(w/2+ix*step,w/2+iy*step,sg,t)
                    if row_ok([q],m) and fold_ok([q],m) and csp_ok([q],m): lst.append(q)
        optsby[t]=lst
    lists=[optsby[t] for t in tl]
    print('options',[len(o) for o in lists],'%.1fs'%(time.time()-t0),flush=True)
    # global index
    allq=[]; idx=[]
    for j in range(4):
        if sym and j>0: idx.append(idx[0]); continue
        base=len(allq); allq+=lists[j]; idx.append(list(range(base,base+len(lists[j]))))
    N=len(allq)
    comp=[0]*N
    npairs=0
    for i in range(N):
        qi=allq[i]
        for j in range(i+1,N):
            qj=allq[j]
            if abs(qi.x-qj.x)<1.25 and abs(qi.y-qj.y)<1.25 and not sep(qi.P,qj.P): continue
            if not row_ok([qi,qj],m) or not fold_ok([qi,qj],m): continue
            comp[i]|=1<<j; comp[j]|=1<<i; npairs+=1
    print('pairs',npairs,'%.1fs'%(time.time()-t0),flush=True)
    found=0; tested=0; triples=0
    def bits(b):
        while b:
            lb=b&-b; yield lb.bit_length()-1; b^=lb
    if sym:
        for i in range(N):
            c1=comp[i]>>(i+1)<<(i+1)
            for j in bits(c1):
                c2=c1&comp[j]; c2=c2>>(j+1)<<(j+1)
                if not c2: continue
                tri=[allq[i],allq[j]]
                if not csp_ok(tri,m): continue
                for k in bits(c2):
                    tri3=tri+[allq[k]]
                    if not row_ok(tri3,m) or not fold_ok(tri3,m): continue
                    triples+=1
                    if not csp_ok(tri3,m): continue
                    c3=c2&comp[k]; c3=c3>>(k+1)<<(k+1)
                    for l in bits(c3):
                        four=tri3+[allq[l]]; tested+=1
                        if row_ok(four,m) and fold_ok(four,m) and csp_ok(four,m):
                            found+=1
                            print('FEASIBLE',[(round(q.x,3),round(q.y,3),q.sg) for q in four],flush=True)
                            if found>=maxfound: break
                    if found>=maxfound: break
                if found>=maxfound: break
            if found>=maxfound: break
    print('triples',triples,'tested4',tested,'found',found,'%.1fs'%(time.time()-t0),flush=True)
