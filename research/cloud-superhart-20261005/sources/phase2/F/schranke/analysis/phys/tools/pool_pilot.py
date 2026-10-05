"""NUMERISCH: vollständige endliche Überdeckungsdiagnose; keine Ausschlussbehauptung ohne exakte Prüfung."""
import argparse, json, math, os, pickle, sys, time
from pathlib import Path
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from count_cover import comps, minima

def main():
    ap=argparse.ArgumentParser();ap.add_argument('index',type=int);ap.add_argument('--cuts',default='11.8,36,41');ap.add_argument('--label',default='initial');ap.add_argument('--states',default='');a=ap.parse_args()
    t0=time.time();cpu=time.process_time();p=json.load(open(S/'data/remote_preflight_snapshot.json'))['pilots'][a.index]
    fam,nid,classes=p['fam'],p['node'],p['classes'];key=f'{fam}_{nid}_{a.label}'
    import tbnb
    tbnb.init_worker(str(S/'data'/('tbnb_'+fam)))
    edges=[0]+[int(math.tan(math.radians(float(x))/2)*6000) for x in a.cuts.split(',')]+[2486]
    per=[list(comps(int(c['n']),len(edges)-1)) for c in classes];V=math.prod(map(len,per));best=np.full(V,-np.inf);pool=[]
    src=S/'state'/Path(p['states']['final_state']).name
    seed=S/'state'/('f9_c4_F1prof_I0.pkl' if fam=='f9_c4' else 'f10_c3_Bprof_I0.pkl')
    for path in [src,seed]+[S/'state'/x for x in a.states.split(',') if x]:
        st=pickle.load(open(path,'rb'));C,m=minima(fam,st,classes,edges)
        tot=np.zeros(1)
        for k,vs in enumerate(per):
            vals=np.array(vs,dtype=np.int16)@np.asarray(m[k],dtype=float)
            tot=(tot[:,None]+vals[None,:]).ravel()
        margin=(tot-C)/max(C,1e-12)-1e-5
        before=int(np.count_nonzero(best>0));best=np.maximum(best,margin)
        rec=dict(state=str(path),cost=C,minima=m,covered=int(np.count_nonzero(margin>0)),added=int(np.count_nonzero(best>0))-before)
        pool.append(rec);print('WEIGHT '+json.dumps({k:v for k,v in rec.items() if k!='minima'}),flush=True)
    def vector(idx):
        out=[]
        for vs in reversed(per):idx,r=divmod(idx,len(vs));out.append(vs[r])
        return list(reversed(out))
    uncovered=np.flatnonzero(best<=0);targets=[]
    for kind,inds in [('hard',uncovered[np.argsort(best[uncovered])[:3]]),('near',uncovered[np.argsort(best[uncovered])[-3:]])]:
        for j,idx in enumerate(inds):
            vec=vector(int(idx));child=[]
            for c,v in zip(classes,vec):
                for b,n in enumerate(v):
                    if n:
                        cc=dict(c,n=int(n),k0=max(c['k0'],edges[b]),k1=min(c['k1'],edges[b+1]),name=c['name']+'.b'+str(b));child.append(cc)
            path=S/'data'/f'{key}_{kind}{j}.json';path.write_text(json.dumps(child,indent=2))
            targets.append(dict(kind=kind,index=int(idx),pool_margin=float(best[idx]),counts=vec,classes=str(path)))
    report=dict(evidence='NUMERISCH',fam=fam,node=nid,edges=edges,V=V,covered=int(np.count_nonzero(best>0)),remaining=len(uncovered),pool=pool,targets=targets,cpu=time.process_time()-cpu,wall=time.time()-t0)
    (S/'data'/f'{key}_cover.json').write_text(json.dumps(report,indent=2));print('RESULT '+json.dumps({k:v for k,v in report.items() if k not in ('pool','targets')}),flush=True)
if __name__=='__main__':main()
