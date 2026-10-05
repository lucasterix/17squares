"""NUMERISCH: bepreist einzelne gültige Bahnbilder im physischen Rahmen-LP."""
import argparse,json,os,pickle,sys,time,hashlib
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np
import tbnb,sysbuild
from kopt import OrbitSystem

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();p=Path(a.state);st=pickle.load(open(p,'rb'));original=pickle.load(open(st['source'],'rb'));tbnb.init_worker(str(S/'data'/('tbnb_'+original['meta']['fam'])));pts=list(original['cg_orbits'])+list(original.get('new_points',[]));base,_,_=sysbuild.build_system(tbnb.G['S'],pts,original['rules']);parents=[];orbits=[]
    for oi,ob in enumerate(base.orbits):
        for j,im in enumerate(ob['images']):orbits.append(dict(ob,images=[im]));parents.append((oi,j))
    system=OrbitSystem(base.xy,orbits);acc=np.zeros(len(orbits));mu=np.asarray(st['vertex']['mu']);solved=min(len(mu),len(st['placements']));positive=0
    for m,(ci,pb,b) in zip(mu,st['placements']):
        if m<=1e-8:continue
        ids,vs=system.row_sparse(pb,b);acc[ids]+=m*vs;positive+=1
    lam=float(st['report'].get('cap_dual',0));threshold=system.cost*(1+lam);excess=acc-threshold;existing={tuple(x) for x in st['parents']};records=[]
    for k in np.argsort(-excess):
        if excess[k]<=1e-5:break
        if parents[k] in existing:continue
        records.append(dict(parent=list(parents[k]),budget=float(system.cost[k]),dual_mass=float(acc[k]),pricing_excess=float(excess[k]),normalized_price=float(acc[k]/threshold[k])))
    out=dict(type='physical_image_pricing_v1',evidence='NUMERISCH',state=a.state,state_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),source=st['source'],source_gap=float(st['vertex']['M']-st['classes'][0]['n']),cap_dual=lam,solved_rows=solved,positive_rows=positive,priced_images=len(orbits),positive_missing_images=len(records),candidates=records[:150],cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='candidates'}));print(json.dumps(records[:10]))
if __name__=='__main__':main()
