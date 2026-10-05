"""HiGHS-Vorschläge für die rationale Young-/Parabelobergrenze.

Die LPs approximieren nur die Multiplikatorsuche. Jeder Vorschlag wird durch
die vollständige rationale Obergrenze kontrolliert; kein LP-Toleranzbeweis.
"""
import numpy as np
import highspy
from fractions import Fraction as Q
from concave_quadratic_bound import upper

def search(jets,radii,max_iterations=24):
    m=len(jets);active=[k for k,j in enumerate(jets) if any(v and all(radii[i] for i,n in key) for key,v in j.p.items())]
    if not active:return None,dict(status='ZERO_CONTEXT')
    keys=sorted({key for j in jets for key,v in j.p.items() if key and v and all(radii[i] for i,n in key)})
    C=np.array([float(j.p.get((),0)) for j in jets]);coef={}
    for key in keys:
        multiplier=Q(1)
        for i,n in key:multiplier*=radii[i]**n
        coef[key]=np.array([float(j.p.get(key,0)*multiplier) for j in jets])
    axes=sorted({i for key in keys if sum(n for _,n in key)<=2 for i,n in key})
    crosses=[key for key in keys if len(key)==2 and all(n==1 for i,n in key)]
    rest=[key for key in keys if sum(n for i,n in key)>2]
    nc=len(crosses);na=len(axes);total=m+nc+na+len(rest)
    costs=np.r_[C,np.zeros(nc),np.ones(na+len(rest))]
    lows=np.r_[np.zeros(m+nc),np.full(na+len(rest),-highspy.kHighsInf)]
    highs=np.full(total,highspy.kHighsInf)
    for k in set(range(m))-set(active):highs[k]=0
    h=highspy.Highs();h.setOptionValue('threads',1);h.setOptionValue('output_flag',False);h.setOptionValue('solver','simplex')
    h.addCols(total,costs,lows,highs,0,np.zeros(total+1,dtype=np.int32),np.zeros(0,dtype=np.int32),np.zeros(0))
    def row(wc,extra):
        ids=np.flatnonzero(wc);ii=list(ids)+list(extra);vv=list(wc[ids])+list(extra.values())
        h.addRow(0,highspy.kHighsInf,len(ii),np.array(ii,dtype=np.int32),np.array(vv))
    h.addRow(1,1,len(active),np.array(active,dtype=np.int32),np.ones(len(active)))
    for k,key in enumerate(crosses):
        for sign in [-1,1]:row(sign*coef[key],{m+k:1.})
    linear={i:coef.get(((i,1),),np.zeros(m)) for i in axes}
    square={i:coef.get(((i,2),),np.zeros(m)) for i in axes}
    incident={i:[k for k,key in enumerate(crosses) if any(j==i for j,n in key)] for i in axes}
    cuts={i:set() for i in axes}
    def cut(i,x):
        if x in cuts[i]:return
        cuts[i].add(x);extra={m+nc+axes.index(i):1.}
        for k in incident[i]:extra[m+k]=-x*x/2
        row(-x*linear[i]-x*x*square[i],extra)
    for i in axes:
        for x in [-1.,0.,1.]:cut(i,x)
    for k,key in enumerate(rest):
        for endpoint in ([0.,1.] if all(n%2==0 for i,n in key) else [-1.,1.]):row(-endpoint*coef[key],{m+nc+na+k:1.})
    best=None;bound=None;iterations=0
    for iteration in range(max_iterations):
        h.run()
        if h.getModelStatus()!=highspy.HighsModelStatus.kOptimal:break
        values=np.array(h.getSolution().col_value);den=2**40
        weights=[Q(max(0,round(x*den)),den) for x in values[:m]]
        exact=upper(jets,weights,radii,True);iterations+=1
        if bound is None or exact<bound:best=weights;bound=exact
        if exact<0:break
        changed=False
        for ii,i in enumerate(axes):
            a=float(linear[i]@values[:m]);b=float(square[i]@values[:m])+sum(values[m+k] for k in incident[i])/2
            x=max(-1.,min(1.,-a/(2*b))) if b<0 else (1. if a>=0 else -1.)
            actual=a*x+b*x*x
            if actual>values[m+nc+ii]+1e-10 and x not in cuts[i]:cut(i,x);changed=True
        if not changed:break
    return best,dict(status=str(h.getModelStatus()),iterations=iterations,exact_upper=str(bound) if bound is not None else None)
