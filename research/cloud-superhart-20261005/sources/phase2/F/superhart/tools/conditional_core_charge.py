"""NUMERISCH: gewichtete vollständige Rest-Kernsuche mit exakten Ladungseinheiten.
Float-Eingangsgraph; keine exakte Gesamtzertifizierung behauptet.
"""
import argparse,json,time,hashlib
from pathlib import Path
import numpy as np
from conditional_core_capacity import sha,bitmask

def weighted_clique(adj,weights,allowed,k,budget):
    if k==0:return [] if budget>=0 else None
    if budget<0 or allowed.bit_count()<k:return None
    remain=allowed
    while remain:
        v=(remain&-remain).bit_length()-1;remain^=1<<v;w=weights[v]
        # Labels are sorted by increasing nonnegative weight.
        if k*w>budget:return None
        if k==1:return [v]
        neigh=adj[v]&remain
        if neigh.bit_count()<k-1:continue
        result=weighted_clique(adj,weights,neigh,k-1,budget-w)
        if result is not None:return [v]+result
    return None

def main():
    ap=argparse.ArgumentParser();ap.add_argument('domains');ap.add_argument('graph');ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();d=json.load(open(a.domains));G=np.load(a.graph)['graph'];coverpath='data/charge_grid_0_buckets_full.json';grid=json.load(open(coverpath));assert grid['profile']==d['class_counts']==[3,1,6,4,3]
    poses=np.asarray(d['pose_classes']);K=len(poses);tiles={tuple(t[:4]):int(t[4]) for t in grid['tiles']};gamma=grid['gamma_units'];gap=grid['gap_units'];price=np.asarray([max(0,tiles[tuple(p)]-gamma[p[0]]) if tuple(p) in tiles else gap+1 for p in poses],dtype=np.int64)
    charge_absent=np.flatnonzero(price>gap).tolist();live=price<=gap;live[d['empty_indices']]=False;core=np.flatnonzero(live&(poses[:,0]==4));C=G[np.ix_(core,core)]==0;np.fill_diagonal(C,False);degree=C.sum(axis=1);order=np.lexsort((-degree,price[core]));core=core[order];C=C[np.ix_(order,order)];adj=[bitmask(row) for row in C];weights=price[core].tolist();witnesses={2:[],3:[]};removed=[];checks=[];cache={};calls=hits=0
    for j in np.flatnonzero(live):
        k=2 if poses[j,0]==4 else 3;budget=int(gap-price[j]);compatible=G[j,core]==0;compatible[core==j]=False
        if any(total<=budget and all(compatible[v] for v in w) for w,total in witnesses[k]):hits+=1;continue
        mask=bitmask(compatible);key=(k,mask,budget)
        if key not in cache:cache[key]=weighted_clique(adj,weights,mask,k,budget);calls+=1
        witness=cache[key]
        if witness is None:removed.append(int(j));checks.append(dict(trigger=int(j),required_remaining_core=k,remaining_budget_units=budget,compatible_core_count=int(compatible.sum())))
        elif len(witnesses[k])<1024:witnesses[k].append((witness,sum(weights[v] for v in witness)))
    missing=np.flatnonzero(~live).tolist();empty=sorted(set(d['empty_indices'])|set(missing)|set(removed));out=dict(d,type='conditional_core_charge_domains_numerical_v1',empty_indices=empty,conditional_core_charge=dict(source=a.domains,source_sha256=sha(a.domains),graph=a.graph,graph_sha256=sha(a.graph),charge_cover=coverpath,charge_cover_sha256=sha(coverpath),removed_indices=removed,evidence='NUMERISCH; Float-Konflikte, rationale Ladungseinheiten, vollständige gewichtete Suche'))
    path=Path('data',a.tag+'_domains.json');path.write_text(json.dumps(out));report=dict(type='conditional_core_charge_pilot_v1',evidence='NUMERISCH',source_domains=a.domains,source_domains_sha256=sha(a.domains),source_graph=a.graph,source_graph_sha256=sha(a.graph),charge_cover=coverpath,charge_cover_sha256=sha(coverpath),core_pose_variables=len(core),core_minimum_excess_units=min(weights),gap_units=gap,scanned_variables=int(live.sum()),charge_cover_missing_or_over_budget=len(charge_absent),inactive_including_geometric_empty=len(missing),removed_variables=len(removed),removed_by_class=np.bincount(poses[removed,0],minlength=5).tolist() if removed else [0]*5,failed_complete_searches=checks,full_weighted_bitset_searches=calls,witness_hits=hits,distinct_cached_masks=len(cache),domains=str(path),domains_sha256=sha(path),cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(report,indent=2));print('RESULT '+json.dumps({k:v for k,v in report.items() if k!='failed_complete_searches'}),flush=True)
if __name__=='__main__':main()
