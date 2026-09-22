"""Hostile cross-check #2: NEAR-TANGENT pairs, where a wrong 'always_overlap' verdict is most
likely.  Build pairs that touch exactly, then perturb by +/- eps and compare the C verdict with an
independent exact-ish float SAT test."""
import numpy as np, subprocess, sys
exec(open('xcheck.py').read().split('rng=')[0])   # reuse sq/dist_poly/disjoint_sat
rng=np.random.default_rng(99); bad=0; tested=0
for it in range(4000):
    a1,b1,m1=rng.uniform(0,1.0),rng.uniform(0,1.0),rng.uniform(0,1)
    m2=rng.uniform(0,1); b2=rng.uniform(0,1.0)
    c1,V1,C1,S1=sq(a1,b1,m1)
    # slide square 2 in x until it just touches square 1 (bisection on a2)
    lo,hi=0.0,6.0
    def dj(a2):
        c2,V2,_,_=sq(a2,b2,m2); return disjoint_sat(V1,V2)
    if not dj(hi): continue
    for _ in range(60):
        mid=(lo+hi)/2
        if dj(mid): hi=mid
        else: lo=mid
    for eps in (-1e-9,-1e-12,0.0,1e-12,1e-9,1e-6):
        a2=hi+eps
        if a2<0: continue
        out=subprocess.run(['./corner_bnb','eval',repr(a1),repr(b1),repr(m1),repr(a2),repr(b2),repr(m2)],
                           capture_output=True,text=True).stdout
        ov=int(out.split('always_overlap=')[1].split()[0])
        c2,V2,_,_=sq(a2,b2,m2); d=disjoint_sat(V1,V2); tested+=1
        if ov==1 and d: print("FALSE OVERLAP CLAIM",a1,b1,m1,a2,b2,m2,eps); bad+=1
    if tested>600: break
print(f"near-tangent cross-check: {tested} evaluations, false 'always_overlap' claims = {bad}")
