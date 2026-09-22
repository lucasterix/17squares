"""EXACT classification of every branch of every pair among the 17 squares.
branch (o,m) of pair {o,q}: g_k = n_m(o).(v_k(q)-a_o) - 1/2 >= 0 for k=0..3.
Branch VALID at z* iff min_k sign >= 0.  Pair true-gap-zero (contact) iff
all branches have min <= 0 and some branch has min = 0.
All signs via exact interval Horner at the degree-18 root (exactsign.RootSigner).
"""
import sys, json, time, pickle
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths')
import root_stress_exact as R
from root_stress_exact import (SQ, N, kzero, ksub, kadd, kmul, vert, nrm, half, ksign)

t0=time.time()
out = {}
nsign=0
for i in range(N):
    for j in range(i+1,N):
        pinfo = {}
        for (o,q) in ((i,j),(j,i)):
            for m in range(4):
                nx,ny = nrm(o,m)
                sgs=[]; zer=[]
                for k in range(4):
                    px,py = vert(q,k)
                    g = ksub(kadd(kmul(nx,ksub(px,SQ[o][0])), kmul(ny,ksub(py,SQ[o][1]))), half)
                    if kzero(g): s=0
                    else:
                        s=ksign(g); nsign+=1
                    sgs.append(s)
                    if s==0: zer.append(k)
                mn = min(sgs)
                pinfo[(o,m)] = (mn, sgs, zer)
        out[(i,j)] = pinfo
    print(f"  row {i} done t={time.time()-t0:.1f}s signs={nsign}", flush=True)

pickle.dump({str(k):{str(kk):vv for kk,vv in v.items()} for k,v in out.items()},
            open('/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/el2/classify.pkl','wb'))

contacts_exact=[]; slack=[]
for (i,j),pinfo in out.items():
    mins=[v[0] for v in pinfo.values()]
    truegap_sign = max(mins)   # sign of max_b min_k g  (sign of max of signs == max of signs)
    valid=[om for om,v in pinfo.items() if v[0]>=0]
    if truegap_sign==0:
        contacts_exact.append(((i,j), valid, {om:pinfo[om][2] for om in valid}))
    elif truegap_sign>0:
        slack.append(((i,j), valid))
    else:
        print("!!! OVERLAP: pair",(i,j),"has all branches negative -> squares overlap"); raise SystemExit(1)
print(f"\nEXACT contact pairs (true gap = 0): {len(contacts_exact)}")
for (p,valid,z) in sorted(contacts_exact):
    print(f"  {p}: valid branches {sorted(valid)}  vanishing verts {[(om,z[om]) for om in sorted(valid)]}")
print(f"\nEXACT slack pairs (true gap > 0): {len(slack)}")
nv=[(p,sorted(v)) for p,v in slack if v]
print(f"  of which with a VALID (min>=0) branch: {len(nv)}")
for p,v in sorted(nv): print(f"    {p} valid {v}")
print(f"\ntotal exact sign evaluations {nsign}, time {time.time()-t0:.1f}s")
