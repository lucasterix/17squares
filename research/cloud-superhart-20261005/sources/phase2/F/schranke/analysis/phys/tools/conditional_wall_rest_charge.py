"""NUMERISCH: ganze Mid-Wandbesetzungen plus Ladung aller Restklassen.
Je Zweierwand nur graphverträgliche Paare; vollständige Vier-Wand-DP.
Keine konstante Paarladung wird neu getestet.
"""
import argparse,json,time
from pathlib import Path
import numpy as np
from conditional_core_capacity import sha

def main():
    ap=argparse.ArgumentParser();ap.add_argument('domains');ap.add_argument('graph');ap.add_argument('--charge',action='append',required=True);ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();d=json.load(open(a.domains));G=np.load(a.graph)['graph'];poses=np.asarray(d['pose_classes']);roles=np.asarray(d['pose_roles']);K=len(poses);counts=d['class_counts'];assert counts==[3,1,6,4,3]
    cover=json.load(open('data/charge_grid_0_buckets_full.json'));tiles={tuple(t[:4]) for t in cover['tiles']};live=np.asarray([tuple(p) in tiles for p in poses]);live[d['empty_indices']]=False
    fields=[];budgets=[];sources=[]
    for path in a.charge:
        f=json.load(open(path));assert not f.get('domain_pieces');gamma=f['original_class_minima'];lookup={tuple(r['pose']):r['minimum'] for r in f['pose_minima']};fields.append(np.asarray([max(0.,lookup[tuple(p)]-gamma[p[0]]) for p in poses]));budget=f['cost']-sum(n*g for n,g in zip(counts,gamma))+f['cost']*1e-5;assert budget>0;budgets.append(budget);sources.append(dict(path=path,sha256=sha(path),budget=budget))
    if len(fields)>1:fields.append(sum(p/b for p,b in zip(fields,budgets)));budgets.append(float(len(budgets)))
    walls=[np.flatnonzero(live&(poses[:,0]==2)&(roles==w)) for w in range(4)];pairs=[]
    for ids in walls:
        x,y=np.nonzero(np.triu(G[np.ix_(ids,ids)]==0,1));pairs.append(np.stack([ids[x],ids[y]],axis=1))
    groups=[(np.flatnonzero(live&(poses[:,0]==0)&(roles==r)),1) for r in [1,2,3]]+[(np.flatnonzero(live&(poses[:,0]==c)),counts[c]) for c in [1,3,4]]
    history=[];rejected=set();unconditional=[]
    for fieldno,(price,budget) in enumerate(zip(fields,budgets)):
        order=[np.argsort(price[p].sum(axis=1)) for p in pairs];pair_ordered=[p[o] for p,o in zip(pairs,order)];cost_ordered=[price[p].sum(axis=1) for p in pair_ordered]
        def bound(trigger):
            compat=live.copy() if trigger is None else live&(G[trigger]==0)
            if trigger is not None:compat[trigger]=False
            selected_mid=trigger is not None and poses[trigger,0]==2;occupied_wall=int(roles[trigger]) if selected_mid else -1;target=counts[2]-int(selected_mid);dp=np.full(target+1,np.inf);dp[0]=0.
            for w,ids in enumerate(walls):
                allowed=ids[compat[ids]];one=float(np.min(price[allowed])) if len(allowed) else np.inf;two=np.inf
                if w!=occupied_wall:
                    p=pair_ordered[w];ok=compat[p[:,0]]&compat[p[:,1]];where=np.flatnonzero(ok)
                    if len(where):two=float(cost_ordered[w][where[0]])
                choices=[0.,one] if w==occupied_wall else [0.,one,two];new=np.full_like(dp,np.inf)
                for n in range(target+1):
                    for k,cost in enumerate(choices):
                        if n+k<=target:new[n+k]=min(new[n+k],dp[n]+cost)
                dp=new
            result=float(dp[target])+(0. if trigger is None else float(price[trigger]))
            for ids,n in groups:
                used=trigger is not None and bool(np.any(ids==trigger));need=n-int(used);allowed=ids[compat[ids]]
                if len(allowed)<need:return float('inf')
                if need:result+=float(np.partition(price[allowed],need-1)[:need].sum())
            return result
        ub=bound(None);unconditional.append(dict(field=fieldno,lower_bound=ub,budget=budget));new=[]
        for trigger in np.flatnonzero(live):
            if int(trigger) in rejected:continue
            lb=bound(int(trigger))
            if lb>budget+1e-8:new.append(dict(trigger=int(trigger),lower_bound=lb,budget=budget));rejected.add(int(trigger))
        row=dict(field=fieldno,unconditional=ub,budget=budget,new_removed=len(new),removed=new,cpu=time.process_time()-start);history.append(row);print('FIELD '+json.dumps({k:v for k,v in row.items() if k!='removed'}),flush=True)
    newempty=sorted(set(d['empty_indices'])|set(np.flatnonzero(~live).tolist())|rejected);out=dict(d,type='conditional_wall_rest_charge_domains_numerical_v1',empty_indices=newempty,conditional_wall_rest_charge=dict(source=a.domains,source_sha256=sha(a.domains),graph=a.graph,graph_sha256=sha(a.graph),sources=sources,removed_indices=sorted(rejected)))
    path=Path('data',a.tag+'_domains.json');path.write_text(json.dumps(out));report=dict(type='conditional_wall_rest_charge_pilot_v1',evidence='NUMERISCH',domains=str(path),domains_sha256=sha(path),source_domains_sha256=sha(a.domains),source_graph_sha256=sha(a.graph),sources=sources,mid_pair_counts=list(map(len,pairs)),history=history,unconditional=unconditional,removed_variables=len(rejected),removed_by_class=np.bincount(poses[sorted(rejected),0],minlength=5).tolist() if rejected else [0]*5,cpu=time.process_time()-start,whole_test_node_numerically_excluded=any(q['lower_bound']>q['budget']+1e-8 for q in unconditional),whole_test_node_verified_exact=False);Path('data',a.tag+'.json').write_text(json.dumps(report,indent=2));print('RESULT '+json.dumps({k:v for k,v in report.items() if k!='history'}),flush=True)
if __name__=='__main__':main()
