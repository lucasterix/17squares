# HEURISTIC float exploration of R2M-X(m): abscissae AND heights on a grid, tilts fixed per run.
import math, sys, json, itertools, time
from flt_typeX import verts, chord, pen, axes, lp_count, colcheck, rowcheck, V, s, d, h, g
def rowcheck_partial(P, m, NL=10):
    return rowcheck(P, m, NL)
if __name__=='__main__':
    m=tuple(int(c) for c in sys.argv[1]); tl=[math.radians(float(v)) for v in sys.argv[2].split(',')]
    step=float(sys.argv[3]); maxfound=int(sys.argv[4]) if len(sys.argv)>4 else 3
    full=[l for l in range(4) if m[l]==0]
    boxes=[[(k*s+d,l*s+d),((k+1)*s,l*s+d),((k+1)*s,(l+1)*s),(k*s+d,(l+1)*s)] for l in full for k in range(4)]
    t0=time.time()
    opts=[]
    for j in range(4):
        w=math.cos(tl[j])+math.sin(tl[j]); lst=[]
        n=int((V-w)/step)+1
        for ix in range(n):
            x=w/2+ix*step
            for iy in range(n):
                y=w/2+iy*step
                for sg in (-1,1):
                    P=verts(x,y,sg*tl[j])
                    if not all(pen(P,B,axes(sg*tl[j])+[(1,0),(0,1)])<=0 for B in boxes): continue
                    if not rowcheck([P],m,6): continue
                    if not colcheck([P],m,NA=12,NB=4): continue
                    lst.append((x,y,sg))
        opts.append(lst)
    print('per-square options',[len(o) for o in opts],'%.1fs'%(time.time()-t0),flush=True)
    found=[0]; tested=[0]; nodes=[0]
    def rec(j,chosen):
        if found[0]>=maxfound: return
        if j==4:
            P=[verts(x,y,sg*tl[i]) for i,(x,y,sg) in enumerate(chosen)]
            tested[0]+=1
            if rowcheck(P,m,16) and colcheck(P,m,NA=40,NB=8):
                found[0]+=1
                print('FEASIBLE',[(round(x,3),round(y,3),sg) for (x,y,sg) in chosen],flush=True)
            return
        for (x,y,sg) in opts[j]:
            nodes[0]+=1
            P=verts(x,y,sg*tl[j]); ok=True
            for i,(xi,yi,si) in enumerate(chosen):
                if abs(xi-x)>1.5 or abs(yi-y)>1.5: continue
                Q=verts(xi,yi,si*tl[i])
                if pen(P,Q,axes(sg*tl[j])+axes(si*tl[i]))>0: ok=False; break
            if not ok: continue
            Pp=[verts(xi,yi,si*tl[i]) for i,(xi,yi,si) in enumerate(chosen)]+[P]
            if j>=1:
                if not rowcheck(Pp,m,6): continue
                if not colcheck(Pp,m,NA=12,NB=4): continue
            rec(j+1,chosen+[(x,y,sg)])
    rec(0,[])
    print('nodes',nodes[0],'tested',tested[0],'found',found[0],'%.1fs'%(time.time()-t0))
