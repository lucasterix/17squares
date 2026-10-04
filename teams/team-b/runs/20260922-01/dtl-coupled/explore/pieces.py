# DISCOVERY ONLY (floats): sign-aware certified regions for crossing probes among the four
# fixed directions.  For a pair of line families with unit normals n_k, n_l, the certified
# region of a square (centre c, signed tilt theta) is
#   K_kl = { q : for m in {n_theta, n_theta_perp}:  |mu_k| Y_k + |mu_l| Y_l < 1/2 },
#   Y_k = max(|<q-c,n_k>|, p_k),  m = mu_k n_k + mu_l n_l,  p_k = plateau half-width.
import math
from geomf import clip, proj
S2=math.sqrt(2)
NS=[(0.0,1.0),(1.0,0.0),(1/S2,1/S2),(1/S2,-1/S2)]
PAIRS=[(0,1),(2,3),(0,2),(0,3),(1,2),(1,3)]
def fold(t):
    t=t%(math.pi/2); return min(t,math.pi/2-t)
def plateau(c,s,n):
    th=math.atan2(s,c); ph=math.atan2(n[1],n[0]); a=fold(th-ph)
    return (math.cos(a)-math.sin(a))/2, a
def solve2(m,nk,nl):
    det=nk[0]*nl[1]-nk[1]*nl[0]
    mk=(m[0]*nl[1]-m[1]*nl[0])/det; ml=(nk[0]*m[1]-nk[1]*m[0])/det
    return mk,ml
def piece(sq,k,l):
    x,y,c,s=sq; nk=NS[k]; nl=NS[l]
    pk,ak=plateau(c,s,nk); pl,al=plateau(c,s,nl)
    poly=[(x-2,y-2),(x+2,y-2),(x+2,y+2),(x-2,y+2)]
    for m in ((c,s),(-s,c)):
        mk,ml=solve2(m,nk,nl); A=abs(mk); B=abs(ml)
        if A*pk+B*pl>=0.5-1e-12: return None
        # |eta_k| A + |eta_l| B < 1/2  (4 half-planes)
        for sk in (1,-1):
            for sl in (1,-1):
                n=(sk*A*nk[0]+sl*B*nl[0], sk*A*nk[1]+sl*B*nl[1])
                poly=clip(poly,n,0.5+n[0]*x+n[1]*y)
                if not poly: return None
        if B>1e-12:
            for sl in (1,-1):
                n=(sl*nl[0],sl*nl[1]); poly=clip(poly,n,(0.5-A*pk)/B+n[0]*x+n[1]*y)
        if A>1e-12:
            for sk in (1,-1):
                n=(sk*nk[0],sk*nk[1]); poly=clip(poly,n,(0.5-B*pl)/A+n[0]*x+n[1]*y)
        if not poly: return None
    return poly
def pieces(sq):
    x,y,c,s=sq
    if abs(s)<1e-12 or abs(c)<1e-12:
        from geomf import sq_vertices
        return [sq_vertices(*sq)]
    out=[]
    for (k,l) in PAIRS:
        P=piece(sq,k,l)
        if P and len(P)>=3: out.append(P)
    return out
def edge_normals(P):
    out=[]
    for i in range(len(P)):
        a=P[i]; b=P[(i+1)%len(P)]
        out.append((b[1]-a[1],a[0]-b[0]))
    return out
def depth(P,Q):
    best=1e9
    for n in edge_normals(P)+edge_normals(Q):
        nn=math.hypot(*n)
        if nn<1e-15: continue
        n=(n[0]/nn,n[1]/nn)
        a0,a1=proj(P,n); b0,b1=proj(Q,n)
        ov=min(a1,b1)-max(a0,b0)
        if ov<best: best=ov
    return best
def pair_depth(PI,PJ):
    worst=-1e9
    for P in PI:
        for Q in PJ:
            d=depth(P,Q)
            if d>worst: worst=d
    return worst
if __name__=='__main__':
    import json, sys
    from fractions import Fraction as F
    d=json.load(open(sys.argv[1])); sq=[(float(F(q['x'])),float(F(q['y'])),float(F(q['cos'])),float(F(q['sin']))) for q in d['squares']]
    pcs=[pieces(q) for q in sq]
    for i,q in enumerate(sq): 
        if len(pcs[i])>1: print(i,[len(P) for P in pcs[i]]); break
    bad=[]
    for i in range(len(sq)):
        for j in range(i+1,len(sq)):
            dd=pair_depth(pcs[i],pcs[j])
            if dd>1e-12: bad.append((i,j,round(dd,5)))
    print('pairs with overlapping certified regions:',bad)
