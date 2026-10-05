"""NUMERISCH: eine gemeinsame Restclique muss mehrere Ladungsbudgets erfüllen."""
import argparse,json,time
from pathlib import Path
import numpy as np
from conditional_core_capacity import sha,bitmask

def search(adj,weights,scores,normalizers,allowed,k,budget):
    if k==0:return [] if np.all(budget>=-1e-8) else None
    if np.any(budget<-1e-8) or allowed.bit_count()<k:return None
    scalar=float(budget@normalizers);remain=allowed
    while remain:
        v=(remain&-remain).bit_length()-1;remain^=1<<v
        if k*scores[v]>scalar+1e-8:return None
        if np.any(weights[v]>budget+1e-8):continue
        if k==1:return [v]
        mask=adj[v]&remain
        if mask.bit_count()<k-1:continue
        result=search(adj,weights,scores,normalizers,mask,k-1,budget-weights[v])
        if result is not None:return [v]+result
    return None

def main():
    ap=argparse.ArgumentParser();ap.add_argument('domains');ap.add_argument('graph');ap.add_argument('--charge',action='append',default=[]);ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();d=json.load(open(a.domains));G=np.load(a.graph)['graph'];poses=np.asarray(d['pose_classes']);K=len(poses);grid=json.load(open('data/charge_grid_0_buckets_full.json'));assert grid['profile']==d['class_counts']==[3,1,6,4,3]
    tiles={tuple(t[:4]):int(t[4]) for t in grid['tiles']};prices=[np.asarray([max(0,tiles[tuple(p)]-grid['gamma_units'][p[0]])/1e9 if tuple(p) in tiles else 1e9 for p in poses])];budgets=[grid['gap_units']/1e9];records=[]
    for path in a.charge:
        f=json.load(open(path));assert not f.get('domain_pieces');lookup={tuple(r['pose']):r['minimum'] for r in f['pose_minima']};gam=f['original_class_minima'];b=f['cost']-sum(n*g for n,g in zip(grid['profile'],gam))+f['cost']*1e-5;assert b>0
        prices.append(np.asarray([max(0.,lookup[tuple(p)]-gam[p[0]]) for p in poses]));budgets.append(b);records.append(dict(file=path,sha256=sha(path),budget=b))
    prices=np.stack(prices,axis=1);budgets=np.asarray(budgets);norm=1/budgets;live=np.all(prices<=budgets+1e-8,axis=1);live[d['empty_indices']]=False;core=np.flatnonzero(live&(poses[:,0]==4));C=G[np.ix_(core,core)]==0;np.fill_diagonal(C,False);score=prices[core]@norm;order=np.lexsort((-C.sum(axis=1),score));core=core[order];C=C[np.ix_(order,order)];adj=[bitmask(row) for row in C];weights=prices[core];score=weights@norm;witnesses={2:[],3:[]};removed=[];failed=[];hits=calls=0
    for j in np.flatnonzero(live):
        k=2 if poses[j,0]==4 else 3;budget=budgets-prices[j];compatible=G[j,core]==0;compatible[core==j]=False
        if any(np.all(total<=budget+1e-8) and all(compatible[v] for v in w) for w,total in witnesses[k]):hits+=1;continue
        calls+=1;w=search(adj,weights,score,norm,bitmask(compatible),k,budget)
        if w is None:removed.append(int(j));failed.append(dict(trigger=int(j),required_remaining_core=k,budgets=budget.tolist(),compatible_core_count=int(compatible.sum())))
        elif len(witnesses[k])<1024:witnesses[k].append((w,weights[w].sum(axis=0)))
        if calls%100==0:print('PROGRESS '+json.dumps(dict(index=int(j),full_searches=calls,removed=len(removed),cpu=time.process_time()-start)),flush=True)
    empty=sorted(set(d['empty_indices'])|set(np.flatnonzero(~live).tolist())|set(removed));new=dict(d,type='conditional_core_multicharge_domains_numerical_v1',empty_indices=empty,conditional_core_multicharge=dict(source=a.domains,source_sha256=sha(a.domains),graph=a.graph,graph_sha256=sha(a.graph),charges=records,removed_indices=removed))
    path=Path('data',a.tag+'_domains.json');path.write_text(json.dumps(new));report=dict(type='conditional_core_multicharge_pilot_v1',evidence='NUMERISCH',source_domains_sha256=sha(a.domains),source_graph_sha256=sha(a.graph),charges=records,budgets=budgets.tolist(),core_pose_variables=len(core),scanned_variables=int(live.sum()),removed_variables=len(removed),removed_by_class=np.bincount(poses[removed,0],minlength=5).tolist() if removed else [0]*5,full_searches=calls,witness_hits=hits,failed_complete_searches=failed,domains=str(path),domains_sha256=sha(path),cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(report,indent=2));print('RESULT '+json.dumps({k:v for k,v in report.items() if k!='failed_complete_searches'}),flush=True)
if __name__=='__main__':main()
