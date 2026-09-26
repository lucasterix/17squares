import json, math, numpy as np
from engine_g3 import Ctx, minimize_E, container_feasible, tilts_deg
from run_g3 import in_class
N=17
recs=[json.loads(l) for l in open('../runs/camp1.jsonl')]
r=min([x for x in recs if x.get('L') and x.get('spec','').startswith('band:10:30')], key=lambda x:x['L'])
X=np.array(r['X']); L=r['L']; tau=tilts_deg(X)
print('witness L=%.7f pick'%L, r.get('pick'), 'tilts of picked', [round(tau[i],3) for i in r['pick']])
for i in r['pick']: print(' square',i,'centre (%.3f,%.3f)'%(X[i],X[N+i]))
# max tilt of each picked square at L+1e-6 with the other picked square kept in [10,30] band? just alone
Lt=L+1e-6
for i in r['pick']:
    lo,hi=tau[i],45.0
    for it in range(14):
        tt=0.5*(lo+hi)
        c=Ctx(N); c.tge[i]=math.radians(tt)
        ok=False
        for sgn in (1,-1):
            for rep in range(4):
                Y=X.copy(); Y[2*N+i]+=sgn*math.radians(tt-tau[i]+0.3)
                if rep: Y[:2*N]+=np.random.default_rng(rep).normal(0,0.003,2*N)
                if minimize_E(Y,c,Lt,maxiter=20000)<=1e-20 and container_feasible(Y,Lt,tol=1e-10) and tilts_deg(Y)[i]>=tt-1e-7:
                    ok=True; break
            if ok: break
        if ok: lo=tt
        else: hi=tt
    print('square %d: max tilt at L+1e-6 in [%.3f, %.3f] (local)'%(i,lo,hi))
