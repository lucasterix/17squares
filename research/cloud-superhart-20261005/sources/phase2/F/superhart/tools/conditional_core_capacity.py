"""NUMERISCH: vollständige bedingte Zweier-/Dreierverträglichkeit des Kerns.

Keine neue geometrische Kapazitätsannahme: Ein gewählter externer Platz muss
drei paarweise graphverträgliche Kernplätze übriglassen. Ein gewählter
Kernplatz muss zwei weitere übriglassen. Die Suche ist vollständige endliche
Bitmengenrechnung; der Eingangsgraph bleibt FLOAT und nicht exakt geprüft.
"""
import argparse,json,time,hashlib
from pathlib import Path
import numpy as np

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bitmask(v):return int.from_bytes(np.packbits(v,bitorder='little').tobytes(),'little')
def clique(adj,allowed,k):
    if k==0:return []
    if allowed.bit_count()<k:return None
    if k==1:return [(allowed&-allowed).bit_length()-1]
    remain=allowed
    while remain:
        v=(remain&-remain).bit_length()-1;remain^=1<<v
        neigh=adj[v]&remain
        if neigh.bit_count()<k-1:continue
        result=clique(adj,neigh,k-1)
        if result is not None:return [v]+result
    return None

def main():
    ap=argparse.ArgumentParser();ap.add_argument('domains');ap.add_argument('graph');ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();d=json.load(open(a.domains));G=np.load(a.graph)['graph'];poses=np.asarray(d['pose_classes']);K=len(poses);live=np.ones(K,dtype=bool);live[d['empty_indices']]=False
    assert d['class_counts']==[3,1,6,4,3];core=np.flatnonzero(live&(poses[:,0]==4));C=G[np.ix_(core,core)]==0;np.fill_diagonal(C,False)
    order=np.argsort(-C.sum(axis=1));core=core[order];C=C[np.ix_(order,order)];adj=[bitmask(row) for row in C];witnesses={2:[],3:[]};removed=[];checks=[];cache={};hist=[];calls=hits=0
    for j in np.flatnonzero(live):
        k=2 if poses[j,0]==4 else 3;compatible=G[j,core]==0
        compatible[core==j]=False
        match=next((w for w in witnesses[k] if all(compatible[v] for v in w)),None)
        if match is not None:hits+=1;continue
        mask=bitmask(compatible);key=(k,mask)
        if key not in cache:cache[key]=clique(adj,mask,k);calls+=1
        witness=cache[key]
        if witness is None:removed.append(int(j));checks.append(dict(trigger=int(j),required_remaining_core=k,compatible_core_count=int(compatible.sum())))
        else:
            if len(witnesses[k])<512:witnesses[k].append(witness)
        if len(removed) and len(removed)%100==0 and (not hist or hist[-1]['removed']!=len(removed)):
            row=dict(scanned=int(j),removed=len(removed),full_bitset_searches=calls,cpu=time.process_time()-start);hist.append(row);print('PROGRESS '+json.dumps(row),flush=True)
    newempty=sorted(set(d['empty_indices'])|set(removed));out=dict(d,type='conditional_core_graph_capacity_domains_numerical_v1',empty_indices=newempty,conditional_core_capacity=dict(source=a.domains,source_sha256=sha(a.domains),graph=a.graph,graph_sha256=sha(a.graph),removed_indices=removed,evidence='NUMERISCH; Float-Eingangsgraph, vollständige endliche Clique-Suche'))
    path=Path('data',a.tag+'_domains.json');path.write_text(json.dumps(out));report=dict(type='conditional_core_graph_capacity_pilot_v1',evidence='NUMERISCH',source_domains=a.domains,source_domains_sha256=sha(a.domains),source_graph=a.graph,source_graph_sha256=sha(a.graph),core_pose_variables=len(core),core_compatibility_edges=int(C.sum())//2,scanned_variables=int(live.sum()),removed_variables=len(removed),removed_by_class=np.bincount(poses[removed,0],minlength=5).tolist() if removed else [0]*5,failed_complete_searches=checks,full_bitset_searches=calls,witness_hits=hits,distinct_cached_masks=len(cache),domains=str(path),domains_sha256=sha(path),cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(report,indent=2));print('RESULT '+json.dumps({k:v for k,v in report.items() if k!='failed_complete_searches'}),flush=True)
if __name__=='__main__':main()
