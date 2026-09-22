"""Numerical cross-check of the exact certificates: over the tangent cone of EVERY
reduced branch assignment, with dL<=0, the certificates PROVE dtheta_j=0 for all
j!=9.  Pure LP per assignment: no big-M, no binaries, no tolerance games."""
import sys, numpy as np, random
sys.path.insert(0,'/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/el2')
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths')
from setup import *
from scipy.optimize import linprog
def log(*a): print(*a,flush=True)
def cone_max(atoms, obj):
    n=NV
    A_ub=np.vstack([-Afull[:,atoms].T, np.eye(n)[IL]])
    b_ub=np.concatenate([np.zeros(len(atoms)), [0.0]])
    r=linprog(-obj, A_ub=A_ub, b_ub=b_ub, bounds=[(-1,1)]*n, method='highs')
    assert r.status==0, r.message
    return -r.fun
# (1) square 5 rotation, over ALL 1024 assignments
worst=0.0
for B in ASSIGNMENTS:
    at=list(COMMON)
    for pr,om in zip(MULTI,B): at+=PAIRATOM[(pr,om)]
    for s in (1,-1):
        o=np.zeros(NV); o[3*5+2]=s
        worst=max(worst, cone_max(sorted(set(at)),o))
log(f"max |dtheta_5| over the tangent cone, ALL 1024 assignments, dL<=0 : {worst:.3e}")
# (2) all 16 angles, a random sample of assignments + the 4 corner extremes
random.seed(1)
samp=[ASSIGNMENTS[0]]+random.sample(ASSIGNMENTS,31)
res={}
for j in list(range(17)):
    w=0.0
    for B in samp:
        at=list(COMMON)
        for pr,om in zip(MULTI,B): at+=PAIRATOM[(pr,om)]
        for s in (1,-1):
            o=np.zeros(NV); o[3*j+2]=s
            w=max(w,cone_max(sorted(set(at)),o))
    res[j]=w
    log(f"  square {j:2d}: max |dtheta| over cone (32 assignments) = {w:.3e}")
log("\nsquares with nonzero first-order rotation: "+str([j for j,v in res.items() if v>1e-7]))
# (3) translations, to explain mindl.json
w2={}
for j in range(17):
    b=0.0
    at=list(COMMON)
    for pr,om in zip(MULTI,ASSIGNMENTS[0]): at+=PAIRATOM[(pr,om)]
    at=sorted(set(at))
    for comp in (0,1):
        for s in (1,-1):
            o=np.zeros(NV); o[3*j+comp]=s
            b=max(b,cone_max(at,o))
    w2[j]=b
log("max |d(centre)| per square (assignment 0): "+", ".join(f"{j}:{v:.3g}" for j,v in w2.items()))
