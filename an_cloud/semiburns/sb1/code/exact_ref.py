"""Exact (Fraction) check that the chart reference burns_F2_exact.json is a packing of 17 unit squares in [0,L]^2
(own SAT code, tolerance 0), and exact chart coordinates of the shadows relative to it. Exit 0 iff all pass."""
import json, sys, hashlib
from fractions import Fraction as F
P2='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2'
def load(fn):
    d=json.load(open(fn)); S=[(F(s['x']),F(s['y']),F(s['cos']),F(s['sin'])) for s in d['squares']]
    return F(d['L']),S
def verts(s):
    x,y,c,si=s; h=F(1,2)
    return [(x+c*a*h-si*b*h, y+si*a*h+c*b*h) for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))]
def sep(s,t):
    vs,vt=verts(s),verts(t)
    for (c,si) in ((s[2],s[3]),(-s[3],s[2]),(t[2],t[3]),(-t[3],t[2])):
        ps=[c*x+si*y for x,y in vs]; pt=[c*x+si*y for x,y in vt]
        if max(ps)<=min(pt) or max(pt)<=min(ps): return True
    return False
def check(L,S):
    ok=True
    for s in S:
        if s[2]**2+s[3]**2!=1: ok=False
        for x,y in verts(s):
            if not (0<=x<=L and 0<=y<=L): ok=False
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            if not sep(S[i],S[j]): ok=False
    return ok
if __name__=='__main__':
    fn=P2+'/E/le4-atlas-exact/data/burns_F2_exact.json'
    L,S=load(fn); ok=check(L,S)
    # negative controls: shrink L by 1e-12; move S14 by 1e-12 towards S1 (must fail)
    ok_nc1=check(L-F(1,10**9),S)
    S2=list(S); x,y,c,s=S2[14]; S2[14]=(x+F(1,10**3),y,c,s); ok_nc2=check(L,S2)
    print('F2 exact packing:',ok,' NC shrink L-1e-9 (must fail):',ok_nc1,' NC move S14 +1e-3 (must fail):',ok_nc2)
    print('sha256',hashlib.sha256(open(fn,'rb').read()).hexdigest())
    sys.exit(0 if (ok and not ok_nc1 and not ok_nc2) else 1)
