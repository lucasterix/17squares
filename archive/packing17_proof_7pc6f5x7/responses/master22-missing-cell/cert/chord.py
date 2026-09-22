from mc import *
from fractions import Fraction as F

def chordV(sq,x):
    px,py,C,S=sq; X=x-px
    lo=max((-F(1,2)-C*X)/S, (-F(1,2)+S*X)/C)
    hi=min(( F(1,2)-C*X)/S, ( F(1,2)+S*X)/C)
    return hi-lo if hi>lo else F(0)

def breakpoints(sqs):
    B=set()
    for sq in sqs:
        for x,y in verts(sq): B.add(x)
    return sorted(B)

def superlevel(sqs, lev):
    """exact open set {x: sum chordV > lev} as list of (lo,hi) rational intervals.
       chordV is piecewise linear with knots at vertex x-coords."""
    B=breakpoints(sqs)
    pts=[B[0]-1]+B+[B[-1]+1]
    out=[]
    for i in range(len(pts)-1):
        a,b=pts[i],pts[i+1]
        fa=sum(chordV(sq,a) for sq in sqs)-lev
        fb=sum(chordV(sq,b) for sq in sqs)-lev
        if fa>0 and fb>0: out.append((a,b))
        elif fa>0 and fb<=0:
            r=a+(b-a)*fa/(fa-fb); out.append((a,r))
        elif fa<=0 and fb>0:
            r=a+(b-a)*fa/(fa-fb); out.append((r,b))
    # merge
    out.sort(); m=[]
    for iv in out:
        if m and m[-1][1]>=iv[0]: m[-1]=(m[-1][0],max(m[-1][1],iv[1]))
        else: m.append(list(iv)) if False else m.append((iv[0],iv[1]))
    m2=[]
    for iv in m:
        if m2 and m2[-1][1]>=iv[0]: m2[-1]=(m2[-1][0],max(m2[-1][1],iv[1]))
        else: m2.append(iv)
    return m2

def pullback(iv_list,k):
    """(E cap C_k) - k s  as subintervals of I"""
    a0,a1=comp(k); out=[]
    for lo,hi in iv_list:
        L=max(lo,a0); H=min(hi,a1)
        if H>L: out.append((L-k*s,H-k*s))
    return out

def Mplus_check(Q1,Q2,verbose=True):
    """returns (ok, data). Checks: for a.e. a in I at most one k with
       c1+c2 > gamma at a+ks, and the resulting kappa is nondecreasing."""
    E=superlevel([Q1,Q2],gam)
    Sk=[pullback(E,k) for k in range(4)]
    if verbose:
        print("  E = {c1+c2 > gamma}:",[(float(a),float(b)) for a,b in E])
        for k in range(4):
            print("   S_%d ="%k,[(float(a),float(b)) for a,b in Sk[k]], "  exact:",Sk[k])
    # pairwise overlap  -> Phi >= 2 on a positive-length set
    bad=[]
    for k in range(4):
        for kk in range(k+1,4):
            for a,b in Sk[k]:
                for c,d in Sk[kk]:
                    lo=max(a,c); hi=min(b,d)
                    if hi>lo: bad.append((k,kk,lo,hi))
    # ordering: k<k' needs sup S_k <= inf S_k'
    ord_bad=[]
    for k in range(4):
        for kk in range(k+1,4):
            if Sk[k] and Sk[kk]:
                if max(b for a,b in Sk[k]) > min(a for a,b in Sk[kk]):
                    ord_bad.append((k,kk,max(b for a,b in Sk[k]),min(a for a,b in Sk[kk])))
    return (not bad and not ord_bad),(E,Sk,bad,ord_bad)
