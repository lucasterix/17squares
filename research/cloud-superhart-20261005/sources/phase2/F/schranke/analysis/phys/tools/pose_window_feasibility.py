"""NUMERISCHE Machbarkeitsdiagnose einer freien Unterpackung; kein Ausschluss."""
import argparse,hashlib,json,time
from pathlib import Path
from fractions import Fraction
import numpy as np
from scipy.optimize import minimize

def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--tag',required=True);ap.add_argument('--starts',type=int,default=12);a=ap.parse_args();start=time.process_time();d=json.loads(Path(a.input).read_text());n=len(d['labels']);assert n<=17
    c=np.array([float(Fraction(x)) for x in d['center']]);r=np.array([float(Fraction(x)) for x in d['radii']]);T=4.675530093604551;lo=c-r;hi=c+r
    I,J=np.triu_indices(n,1)
    def constraints(z):
        q=z[:-1].reshape(n,3);L=z[-1];t=q[:,2];den=1+t*t;co=(1-t*t)/den;si=2*t/den;h=(abs(co)+abs(si))/2
        axes=np.stack([np.c_[co,si],np.c_[-si,co]],axis=1);delta=q[J,:2]-q[I,:2]
        dots1=np.einsum('pkd,pd->pk',axes[I],delta);dots2=np.einsum('pkd,pd->pk',axes[J],delta)
        support1=np.abs(np.einsum('pkd,pqd->pkq',axes[I],axes[J])).sum(axis=2)/2
        support2=np.abs(np.einsum('pkd,pqd->pkq',axes[J],axes[I])).sum(axis=2)/2
        pair=np.max(np.c_[abs(dots1)-.5-support1,abs(dots2)-.5-support2],axis=1)
        return np.r_[q[:,0]-h,L-q[:,0]-h,q[:,1]-h,L-q[:,1]-h,pair]
    rng=np.random.default_rng(17004);bounds=list(zip(lo,hi))+[(T-.08,T+.08)];results=[];best=None
    for k in range(a.starts):
        z=np.r_[c if k==0 else rng.uniform(lo,hi),T+.005]
        fit=minimize(lambda v:v[-1],z,method='SLSQP',bounds=bounds,constraints=[dict(type='ineq',fun=constraints)],options=dict(maxiter=700,ftol=1e-11))
        margin=float(constraints(fit.x).min());record=dict(start=k,solver_success=bool(fit.success),side=float(fit.x[-1]),min_margin=margin,iterations=int(fit.nit));results.append(record)
        if margin>=-1e-8 and (best is None or fit.x[-1]<best['side']):best=dict(**record,poses=fit.x[:-1].reshape(n,3).tolist())
        print(json.dumps(record),flush=True)
    out=dict(evidence='NUMERISCH',source=a.input,source_sha256=hashlib.sha256(Path(a.input).read_bytes()).hexdigest(),n=n,results=results,best=best,cpu=time.process_time()-start,full_test_node_closed=False,scope='NUMERISCHE Posefenster-Diagnose; bei n=17 wäre eine zulässige Stellung unter T zusätzlich exakt und gegen das ursprüngliche Profil zu prüfen')
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k not in ['results','best']}))
if __name__=='__main__':main()
