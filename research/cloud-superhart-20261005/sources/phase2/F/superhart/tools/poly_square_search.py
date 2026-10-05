"""NUMERISCHE Wahl rationaler, überall nichtnegativer Quadratpolynome.

Eigenwerte steuern ausschließlich die Suche. Jeder vorgeschlagene Ausdruck
ist das Quadrat einer rationalen affinen Form; sein Vorzeichen ist exakt.
"""
from fractions import Fraction as F
import numpy as np
from poly_core import Jet,add,scale,mul,constant,variable,aggregate_combination
from poly_aggregate_search import search as aggregate_search

def square_jet(form,center,radii):
    assert len(form)==2
    offset,entries=form
    ids=[i for i,v in entries]
    assert len(ids)==len(set(ids)) and all(isinstance(i,int) and 0<=i<len(center) for i in ids)
    p=constant(F(offset))
    for i,v in entries:
        v=F(v);p=add(p,scale(add(variable(i),constant(-center[i])),v))
    return Jet(mul(p,p),center,radii)

def propose(jets,weights,radii,max_vectors=16):
    active=[i for i,r in enumerate(radii) if r]
    p=add(*[scale(j.p,w) for j,w in zip(jets,weights) if w])
    index={i:k for k,i in enumerate(active)};n=len(active);Q=np.zeros((n,n));g=np.zeros(n)
    for key,v in p.items():
        degree=sum(k for i,k in key)
        if degree==1:
            i=key[0][0]
            if i in index:g[index[i]]=float(v*radii[i])
        if degree!=2:continue
        if len(key)==1:
            i=key[0][0]
            if i in index:Q[index[i],index[i]]+=float(v*radii[i]**2)
        else:
            (i,_),(j,_)=key
            if i in index and j in index:
                x=float(v*radii[i]*radii[j])/2;Q[index[i],index[j]]+=x;Q[index[j],index[i]]+=x
    ev,vec=np.linalg.eigh(Q);forms=[];den=2**20
    for k in [k for k in range(n) if ev[k]<-1e-12][:max_vectors]:
        v=vec[:,k];v[np.abs(v)<1e-5]=0
        entries=[[i,str(F(round(v[l]*den),den)/radii[i])] for l,i in enumerate(active) if abs(v[l])>0]
        if not entries:continue
        forms.append(['0',entries])
        offset=float(v@g)/(2*ev[k])
        if abs(offset)<32:forms.append([str(F(round(offset*den),den)),entries])
    return forms,dict(negative_quadratic_directions=int(sum(ev<-1e-12)),minimum_scaled_eigenvalue=float(ev.min()) if n else 0)

def search(jets,center,radii,rounds=2):
    base,meta=aggregate_search(jets,radii)
    if base is None:return None,[],meta
    if F(meta['exact_upper'])<0:return base,[],meta
    m=len(jets);forms=[];seen=set();alljets=list(jets);weights=base;stats=[]
    for _ in range(rounds):
        candidates,info=propose(jets,weights[:m],radii)
        for form in candidates:
            key=str(form)
            if key in seen:continue
            seen.add(key);forms.append(form);alljets.append(square_jet(form,center,radii))
        weights,mt=aggregate_search(alljets,radii,normalization_count=m)
        if weights is None:break
        stats.append(dict(info,upper=mt['exact_upper'],forms=len(forms)))
        if F(mt['exact_upper'])<0:break
    if weights is None:return None,forms,dict(status='no_square_solution',rounds=stats)
    b=aggregate_combination(alljets,weights,radii)
    return weights,forms,dict(status='candidate_rationally_checked',exact_upper=str(b),base_exact_upper=meta['exact_upper'],rounds=stats)
