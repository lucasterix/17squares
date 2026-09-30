"""Chart gauge for SEMI-Burns charts with slides and a collective block rotation beta (FLOAT tool).
spec = dict(core, rigid rows, slide rows, block set, beta interval (rad)).
lambda(P) = min_{g in D4, pi injective, beta in I_beta} max over rows of normalised violation;
P is in the chart ball B(rp, ra) iff lambda <= 1."""
import math, numpy as np
from chart import d4, wrap90, bottleneck, burns_ref
LB,REF=burns_ref()
bB=REF[1,2]; UU=np.array([math.cos(bB),math.sin(bB)]); VV=np.array([-math.sin(bB),math.cos(bB)])
EX=np.array([1.0,0]); EY=np.array([0,1.0])
POCKET=[3,14,11,10,16,13,9,4]; WORD=[3,14,1,4,6,8,11,10,9,13,16]
def pocket_spec(slides=True, s14=(-0.15,0.05), s4=(-0.26,0.05), s16=(-0.08,0.05), beta=(0.0,0.0), core=POCKET, block=(14,1,4,11,10)):
    rows={}
    for q in core:
        if slides and q==14: rows[q]=[(UU,)+tuple(s14),(VV,0.0,0.0)]
        elif slides and q==4: rows[q]=[(VV,)+tuple(s4),(UU,0.0,0.0)]
        elif slides and q==16: rows[q]=[(EX,)+tuple(s16),(EY,0.0,0.0)]
        else: rows[q]=[(EX,0.0,0.0),(EY,0.0,0.0)]
    return dict(core=list(core),rows=rows,block=[q for q in block if q in core],beta=beta)
def _pos_viol(d,rows):
    v=0.0
    for (a,lo,hi) in rows:
        t=a@d; v=max(v,lo-t,t-hi)
    return v
def gauge(P,L,spec,rp,ra,gs=range(8)):
    core=spec['core']; best=None
    for g in gs:
        Pg=d4(np.asarray(P,float),L,g)
        # position-only cost for the matching
        C=np.zeros((len(core),len(Pg)))
        for i,q in enumerate(core):
            for j in range(len(Pg)):
                C[i,j]=_pos_viol(Pg[j,:2]-REF[q,:2],spec['rows'][q])/rp
        _,m=bottleneck(C)
        # angles
        dth={q:wrap90(Pg[m[i],2]-REF[q,2]) for i,q in enumerate(core)}
        bl=[dth[q] for q in spec['block']]
        if bl:
            mid=0.5*(max(bl)+min(bl)); beta=min(max(mid,spec['beta'][0]),spec['beta'][1])
        else: beta=0.0
        pv=max(C[i,m[i]] for i in range(len(core)))
        av=max(abs(dth[q]-(beta if q in spec['block'] else 0.0)) for q in core)/ra
        lam=max(pv,av)
        if best is None or lam<best[0]: best=(lam,g,[int(x) for x in m],beta,pv,av)
    return best
