"""NUMERISCH: bedingte Wandkapazität aus vollständigen Posekonflikten."""
import json,os,time,hashlib,argparse
from pathlib import Path
import numpy as np
import numba as nb

@nb.njit(cache=False)
def capacities(G,wall,live):
    out=np.full(len(G),2,np.int8)
    for j in live:
        belongs=False
        for v in wall:
            if v==j:belongs=True;break
        if belongs:continue
        compatible=[]
        for v in wall:
            if G[j,v]==0:compatible.append(v)
        if not len(compatible):out[j]=0;continue
        clique=True
        for i in range(len(compatible)):
            if not clique:break
            for k in range(i):
                if G[compatible[i],compatible[k]]==0:clique=False;break
        if clique:out[j]=1
    return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time()
    dp=Path('data/charge_grid_0_angle_ends_domains.json');gp=Path('state/charge_grid_0_angle_ends_graph.npz')
    d=json.loads(dp.read_text());g=np.load(gp)['graph'];poses=d['pose_classes'];roles=d['pose_roles']
    cover=json.load(open('data/charge_grid_0_buckets_full.json'));allowed={tuple(t[:4]) for t in cover['tiles']}
    active=np.asarray([i for i,p in enumerate(poses) if tuple(p) in allowed and i not in set(d['empty_indices'])],np.int32)
    active_set=set(active.tolist());mid=next(i for i,c in enumerate(cover['classes']) if c['name']=='mid')
    rows=[];stats=[]
    for role in range(4):
        wall=np.asarray([i for i,p in enumerate(poses) if p[0]==mid and roles[i]==role and i in active_set],np.int32)
        caps=capacities(g,wall,active);conditions=np.flatnonzero(caps<2).tolist()
        for j in conditions:
            assert j not in set(wall.tolist())
            rows.append(dict(wall=role,indices=wall.tolist()+[j],values=[1]*len(wall)+[2-int(caps[j])],upper=2,trigger=j,conditional_capacity=int(caps[j])))
        stats.append(dict(wall=role,wall_variables=len(wall),capacity_zero=int(np.count_nonzero(caps==0)),capacity_one=int(np.count_nonzero(caps==1))))
        print('WALL '+json.dumps(dict(stats[-1],cpu=time.process_time()-start)),flush=True)
    out=dict(type='conditional_wall_capacity_rows_numerical_v1',evidence='NUMERISCH',source_domains=str(dp),source_domains_sha256=hashlib.sha256(dp.read_bytes()).hexdigest(),source_graph=str(gp),source_graph_sha256=hashlib.sha256(gp.read_bytes()).hexdigest(),stats=stats,rows=rows,cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k!='rows'}),flush=True)

if __name__=='__main__':main()
