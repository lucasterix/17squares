"""Strikt innere rationale Unterpackung als Gegenkontrolle eines freien Kastens.

Eine Unterpackung ist ausdrücklich kein Gegenbeispiel mit 17 Quadraten.
"""
import argparse,hashlib,json,time
from pathlib import Path
from fractions import Fraction as Q
import numpy as np
from scipy.optimize import minimize

T=Q('4675530093604551/1000000000000000')

def verify(path):
    d=json.loads(Path(path).read_text())
    assert d['type']=='free_rational_subpacking_witness_v1' and Q(d['T'])==T
    p=Path(d['input']);assert hashlib.sha256(p.read_bytes()).hexdigest()==d['input_sha256']
    inp=json.loads(p.read_text());n=len(inp['labels']);assert 0<n<17 and len(d['poses'])==n
    boxes=[[Q(c)-Q(r),Q(c)+Q(r)] for c,r in zip(inp['center'],inp['radii'])]
    poses=[[Q(x) for x in p] for p in d['poses']];axes=[];margins=[]
    for i,(x,y,t) in enumerate(poses):
        assert all(a<=v<=b for v,(a,b) in zip([x,y,t],boxes[3*i:3*i+3]))
        co=(1-t*t)/(1+t*t);si=2*t/(1+t*t);h=(abs(co)+abs(si))/2
        margins.extend([x-h,T-x-h,y-h,T-y-h]);axes.append([(co,si),(-si,co)])
    for j in range(n):
        for i in range(j):
            dx=poses[j][0]-poses[i][0];dy=poses[j][1]-poses[i][1]
            sep=[]
            for own,other in [(i,j),(j,i)]:
                for u,v in axes[own]:
                    support=Q(1,2)+sum((abs(u*a+v*b) for a,b in axes[other]),Q(0))/2
                    sep.append(abs(u*dx+v*dy)-support)
            margins.append(max(sep))
    assert min(margins)>=0
    out=dict(status='PASS_EXACT_SUBPACKING_WITNESS',certificate_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),n=n,min_margin=str(min(margins)),full_17_counterexample=False,scope='Nur positive Gegenkontrolle des angegebenen freien Unterpackungskastens')
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n')
    return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--numeric',required=True);ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time()
    d=json.loads(Path(a.input).read_text());prior=json.loads(Path(a.numeric).read_text());assert prior['best'] is not None
    n=len(d['labels']);c=np.array([float(Q(x)) for x in d['center']]);r=np.array([float(Q(x)) for x in d['radii']]);lo=c-r;hi=c+r;I,J=np.triu_indices(n,1)
    def constraints(z):
        q=z[:-1].reshape(n,3);margin=z[-1];t=q[:,2];den=1+t*t;co=(1-t*t)/den;si=2*t/den;h=(abs(co)+abs(si))/2
        axes=np.stack([np.c_[co,si],np.c_[-si,co]],axis=1);delta=q[J,:2]-q[I,:2]
        dot1=np.einsum('pkd,pd->pk',axes[I],delta);dot2=np.einsum('pkd,pd->pk',axes[J],delta)
        s1=np.abs(np.einsum('pkd,pqd->pkq',axes[I],axes[J])).sum(axis=2)/2
        s2=np.abs(np.einsum('pkd,pqd->pkq',axes[J],axes[I])).sum(axis=2)/2
        pair=np.max(np.c_[abs(dot1)-.5-s1,abs(dot2)-.5-s2],axis=1)
        return np.r_[q[:,0]-h,float(T)-q[:,0]-h,q[:,1]-h,float(T)-q[:,1]-h,pair,q.ravel()-lo,hi-q.ravel()]-margin
    initial=np.r_[np.array(prior['best']['poses']).ravel(),0.]
    fit=minimize(lambda z:-z[-1],initial,method='SLSQP',bounds=list(zip(lo,hi))+[(-.001,.01)],constraints=[dict(type='ineq',fun=constraints)],options=dict(maxiter=600,ftol=1e-12))
    den=10**12;poses=[[str(Q(round(x*den),den)) for x in row] for row in fit.x[:-1].reshape(n,3)]
    out=dict(type='free_rational_subpacking_witness_v1',T=str(T),input=a.input,input_sha256=hashlib.sha256(Path(a.input).read_bytes()).hexdigest(),poses=poses,scope='Unterpackung, kein 17-Quadrate-Gegenbeispiel')
    path=Path('data',a.tag+'.json');path.write_text(json.dumps(out,indent=2)+'\n')
    report=verify(path);print(json.dumps(dict(**report,cpu=time.process_time()-start,numerical_margin=float(fit.x[-1]))))

if __name__=='__main__':main()
