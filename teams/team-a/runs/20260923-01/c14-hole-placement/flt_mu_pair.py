"""HEURISTIC discovery only (floats): minimal area(T cap G_per) when the set of band boxes met
(positive area) is contained in an allowed set up to translation:
 mode 'orth': {(0,0),(1,0)} ; 'diag': {(0,0),(1,1)} ; 'anti': {(0,1),(1,0)} ; 'col2': {(0,0),(0,1)}
 (a T meeting a single box is also allowed; that case is >= mu_box).  Reports also the min over
 configurations that meet BOTH boxes."""
import math, sys
from flt_mu_local import square, pieces
s=3937/4000
ALLOWED={'orth':{(0,0),(1,0)},'diag':{(0,0),(1,1)},'anti':{(0,1),(1,0)}}
def val(P,mode,both):
    pc=pieces(P)
    if not pc: return 9.0
    ks=[k for k,l in pc]; ls=[l for k,l in pc]
    k0,l0=min(ks),min(ls)
    rel={(k-k0,l-l0) for (k,l) in pc}
    A=ALLOWED[mode]
    if mode=='anti':
        # anti-diagonal: shift so that pieces fit {(0,1),(1,0)}
        rel={(k-k0,l-l0) for (k,l) in pc}
    if not rel<=A: return 9.0
    if both and len(rel)<2: return 9.0
    return sum(pc.values())
def mu(t,mode,both,N=70):
    best=(9,None)
    for i in range(N):
        for j in range(N):
            a=val(square(s*i/N,s*j/N,t),mode,both)
            if a<best[0]: best=(a,(s*i/N,s*j/N))
    if best[1] is None: return 9.0,(0,0)
    a,(cx,cy)=best; st=s/N
    while st>1e-6:
        imp=False
        for dx,dy in ((st,0),(-st,0),(0,st),(0,-st),(st,st),(-st,-st),(st,-st),(-st,st)):
            b=val(square(cx+dx,cy+dy,t),mode,both)
            if b<a: a,cx,cy,imp=b,cx+dx,cy+dy,True
        if not imp: st/=2
    return a,(cx%s,cy%s)
if __name__=='__main__':
    mode=sys.argv[1]
    for deg in [float(x) for x in sys.argv[2:]]:
        a,c=mu(math.radians(deg),mode,True)
        print(f"{mode} {deg:6.2f} both {a:.6f} at ({c[0]:.4f},{c[1]:.4f})",flush=True)
