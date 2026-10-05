"""NUMERISCH: identische ganzzahlige Triggerzeilen vor HiGHS zusammenfassen."""
import argparse,json,os,pickle,sys,time
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np
import tbnb,sysbuild
from kopt import OrbitSystem

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();st=pickle.load(open(a.state,'rb'));original=pickle.load(open(st['source'],'rb'));tbnb.init_worker(str(S/'data'/('tbnb_'+original['meta']['fam'])));base,_,_=sysbuild.build_system(tbnb.G['S'],list(original['cg_orbits'])+list(original.get('new_points',[])),original['rules']);orbits=[]
    for oi,j in st['parents']:
        ob=base.orbits[oi];orbits.append(ob if j==-1 else dict(ob,images=[ob['images'][j]]))
    system=OrbitSystem(base.xy,orbits);seen=set();counts=[0]*len(st['classes']);old=[0]*len(counts)
    for ci,p,b in st['placements']:
        old[ci]+=1;ids,vs=system.row_sparse(p,b);assert np.all(vs==np.rint(vs));key=(ci,tuple(ids.tolist()),tuple(vs.astype(int).tolist()))
        if key not in seen:seen.add(key);counts[ci]+=1
    out=dict(evidence='NUMERISCH',source=a.state,rows=len(st['placements']),distinct_rows=len(seen),retained_fraction=len(seen)/len(st['placements']),classes=[dict(name=cl['name'],rows=before,distinct=after) for cl,before,after in zip(st['classes'],old,counts)],cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
