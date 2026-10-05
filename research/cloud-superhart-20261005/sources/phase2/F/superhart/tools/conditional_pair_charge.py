"""NUMERISCH: Unterladungen anderer Klassen unter derselben Wandpaarwahl."""
import argparse,json,time,hashlib
from pathlib import Path
import numpy as np,numba as nb,highspy

@nb.njit(cache=False)
def minima(G,pairs,ids,starts,costs):
    out=np.full((len(pairs),len(starts)-1),np.inf)
    for e in range(len(pairs)):
        u,v=pairs[e]
        for g in range(len(starts)-1):
            for k in range(starts[g],starts[g+1]):
                j=ids[k]
                if G[u,j]==0 and G[v,j]==0:out[e,g]=costs[j];break
    return out

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('model');p.add_argument('pairs');p.add_argument('charge');p.add_argument('--tag',required=True);a=p.parse_args();start=time.process_time()
    dp='data/charge_grid_0_angle_ends_domains.json';gp='state/charge_grid_0_angle_ends_graph.npz'
    dom=json.load(open(dp));G=np.load(gp)['graph'];poses=dom['pose_classes'];K=len(poses)
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.readModel(a.model);lp=h.getLp();assert lp.num_col_==K and lp.col_names_==['p'+str(i) for i in range(K)]
    upper=np.asarray(lp.col_upper_);z=np.load(a.pairs);pairs=z['pairs'];charge=json.load(open(a.charge))
    assert charge['original_class_profile']==dom['class_counts']==[3,1,6,4,3]
    if charge.get('domain_pieces'):assert charge['domains_sha256']==sha(dp)
    lookup={tuple(v):i for i,v in enumerate(poses)};costs=np.full(K,np.inf)
    for record in charge['pose_minima']:
        j=lookup[tuple(record['pose'])];costs[j]=max(record['minimum'],charge['original_class_minima'][poses[j][0]])
    assert all(np.isfinite(costs[i]) for i in range(K) if upper[i]>.5)
    groups=[dict(name='hug',ci=1,count=1),*[dict(name='corner'+str(r),ci=0,role=r,count=1) for r in [1,2,3]],dict(name='ring',ci=3,count=4),dict(name='core',ci=4,count=3)]
    flat=[];starts=[0]
    for g in groups:
        ids=[i for i,pv in enumerate(poses) if pv[0]==g['ci'] and upper[i]>.5 and ('role' not in g or dom['pose_roles'][i]==g['role'])]
        ids.sort(key=lambda j:costs[j]);assert ids
        flat.extend(ids);starts.append(len(flat))
    gamma=minima(G,pairs,np.asarray(flat,np.int32),np.asarray(starts,np.int32),costs)
    impossible=np.flatnonzero(np.any(~np.isfinite(gamma),axis=1)).tolist()
    rows=[]
    selections={'hug':[0],'anchors':[0,1,2,3],'interior':[4,5],'anchors_and_interior':list(range(6))}
    for gi,wall in enumerate(z['walls']):
        lo,hi=map(int,z['wall_starts'][gi:gi+2])
        for name,B in selections.items():
            selected_classes={groups[g]['ci'] for g in B}
            xids=[i for i,pv in enumerate(poses) if upper[i]>.5 and pv[0] not in selected_classes]
            phi=np.zeros(hi-lo)
            for g in B:phi+=groups[g]['count']*gamma[lo:hi,g]
            phi[~np.isfinite(phi)]=0 # these pair variables are explicitly fixed to zero
            rows.append(dict(wall=int(wall),partition=name,pair_start=lo,pair_end=hi,x_indices=xids,x_values=costs[xids].tolist(),pair_values=phi.tolist(),upper=charge['cost']))
    report=dict(type='conditional_wall_pair_charge_numerical_v1',evidence='NUMERISCH',source_model=a.model,source_model_sha256=sha(a.model),source_pairs=a.pairs,source_pairs_sha256=sha(a.pairs),source_charge=a.charge,source_charge_sha256=sha(a.charge),source_domains_sha256=sha(dp),source_graph_sha256=sha(gp),pairs=len(pairs),groups=groups,impossible_pairs=impossible,rows=rows,cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(report,indent=2));np.savez_compressed(Path('state',a.tag+'_minima.npz'),gamma=gamma)
    print('RESULT '+json.dumps({k:v for k,v in report.items() if k not in ['rows','impossible_pairs']}),flush=True)

if __name__=='__main__':main()
