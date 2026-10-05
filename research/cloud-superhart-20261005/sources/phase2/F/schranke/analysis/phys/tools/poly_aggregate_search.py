"""NUMERISCHE Multiplikatorsuche für rationale gemeinsame Monomschranken."""
from fractions import Fraction as F
import numpy as np
import highspy
from poly_core import aggregate_combination

def monomial_range(key,radii):
    lo=hi=F(1)
    for i,n in key:
        rb=radii[i]**n;a=F(0) if n%2==0 else -rb
        products=[lo*a,lo*rb,hi*a,hi*rb];lo=min(products);hi=max(products)
    return lo,hi

def search(jets,radii,target=None,normalization_count=None):
    m=len(jets);extra=target if isinstance(target,dict) else ({target[0]:F(target[1])} if target is not None else {})
    keys=sorted({key for row in jets for key in row.p if key}|{((i,1),) for i in extra})
    ranges=[monomial_range(key,radii) for key in keys]
    selected=[k for k,b in enumerate(ranges) if b!=(0,0)];keys=[keys[k] for k in selected];ranges=[ranges[k] for k in selected]
    nr=len(keys);h=highspy.Highs();h.setOptionValue('threads',1);h.setOptionValue('output_flag',False);h.setOptionValue('solver','simplex')
    h.addCols(m+nr,np.r_[[float(j.c) for j in jets],np.ones(nr)],np.r_[np.zeros(m),np.full(nr,-highspy.kHighsInf)],np.full(m+nr,highspy.kHighsInf),0,np.zeros(m+nr+1,dtype=np.int32),np.zeros(0,dtype=np.int32),np.zeros(0))
    if target is None:
        count=m if normalization_count is None else normalization_count
        assert 0<count<=m
        active=np.array([k for k,j in enumerate(jets[:count]) if any(v and all(radii[i] for i,n in key) for key,v in j.p.items())],dtype=np.int32)
        if not len(active):return [F(0)]*m,dict(status='IDENTICALLY_ZERO_CONTEXT',float_objective=0,exact_upper='0',monomials=nr)
        h.addRow(1,1,len(active),active,np.ones(len(active)))
    rows=[];values=[];starts=[0];lower=[]
    for k,(key,rg) in enumerate(zip(keys,ranges)):
        coef=np.array([float(j.p.get(key,0)) for j in jets]);ids=np.flatnonzero(coef);shift=float(extra.get(key[0][0],0)) if len(key)==1 and key[0][1]==1 else 0.
        for endpoint in rg:
            rows.extend(ids.tolist()+[m+k]);values.extend((-float(endpoint)*coef[ids]).tolist()+[1.]);starts.append(len(rows));lower.append(float(endpoint)*shift)
    h.addRows(len(lower),np.array(lower),np.full(len(lower),highspy.kHighsInf),len(rows),np.array(starts,dtype=np.int32),np.array(rows,dtype=np.int32),np.array(values))
    h.run();status=h.getModelStatus()
    if status!=highspy.HighsModelStatus.kOptimal:return None,dict(status=str(status))
    raw=h.getSolution().col_value[:m];den=2**40;weights=[F(max(0,round(x*den)),den) for x in raw];bound=aggregate_combination(jets,weights,radii,target)
    return weights,dict(status=str(status),float_objective=h.getObjectiveValue(),exact_upper=str(bound),monomials=nr)
