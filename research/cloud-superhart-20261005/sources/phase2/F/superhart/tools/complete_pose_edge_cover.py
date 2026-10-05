"""Vollständige oder budgetbegrenzte Clique-Überdeckung eines Float-Graphen.
Erweiterung verwendet den ganzen Graph, nicht nur bislang ungedeckte Kanten.
Jede Clique und die Restkantenbuchhaltung werden als endliche Rechnung geprüft.
"""
import argparse,json,time,heapq
from pathlib import Path
import numpy as np,highspy
from conditional_core_capacity import sha,bitmask

def bits(mask):
    while mask:
        v=(mask&-mask).bit_length()-1;mask^=1<<v;yield v

def main():
    ap=argparse.ArgumentParser();ap.add_argument('graph');ap.add_argument('model');ap.add_argument('--tag',required=True);ap.add_argument('--max-cliques',type=int,default=20000);ap.add_argument('--cpu-budget',type=float,default=300);a=ap.parse_args();start=time.process_time();G=np.load(a.graph)['graph'];h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.readModel(a.model);lp=h.getLp();K=len(G);assert lp.num_col_==K and lp.col_names_==['p'+str(i) for i in range(K)];live=np.flatnonzero(np.asarray(lp.col_upper_)>.5);A=G[np.ix_(live,live)]!=0;np.fill_diagonal(A,False);order=np.argsort(-A.sum(axis=1));live=live[order];A=A[np.ix_(order,order)];N=len(live);adj=[bitmask(row) for row in A];rem=adj.copy();degree=[x.bit_count() for x in rem];total=sum(degree)//2;original_to_local={int(v):i for i,v in enumerate(live)};covered=0;starts=[0];members=[]
    def take(clique):
        nonlocal covered
        mask=sum(1<<v for v in clique)
        assert all((mask^(1<<v))&~adj[v]==0 for v in clique),'not a graph clique'
        count=0
        for v in clique:
            count+=(rem[v]&mask).bit_count();rem[v]&=~mask;degree[v]=rem[v].bit_count()
        assert count%2==0;covered+=count//2;return count//2
    old=np.load('state/charge_grid_0_fixed_hug_graph.npz');os,om=old['clique_starts'],old['clique_members'];baseline_cliques=0
    for i in range(len(os)-1):
        cl=[original_to_local[int(v)] for v in om[os[i]:os[i+1]] if int(v) in original_to_local]
        if len(cl)>1:take(cl);baseline_cliques+=1
    baseline=covered;heap=[(-v,i) for i,v in enumerate(degree) if v];heapq.heapify(heap);history=[]
    while covered<total and len(starts)-1<a.max_cliques and time.process_time()-start<a.cpu_budget:
        while heap:
            neg,v=heapq.heappop(heap)
            if -neg==degree[v] and degree[v]>0:break
        else:break
        u=(rem[v]&-rem[v]).bit_length()-1;cl=[v,u];available=adj[v]&adj[u]
        while available:
            j=(available&-available).bit_length()-1;cl.append(j);available&=adj[j]
        gain=take(cl);assert gain>0
        members.extend(int(live[v]) for v in cl);starts.append(len(members))
        for v in cl:
            if degree[v]:heapq.heappush(heap,(-degree[v],v))
        if (len(starts)-1)%500==0:
            row=dict(cliques=len(starts)-1,covered_edges=covered,total_edges=total,last_gain=gain,last_size=len(cl),entries=len(members),cpu=time.process_time()-start);history.append(row);print('COVER '+json.dumps(row),flush=True)
    assert sum(x.bit_count() for x in rem)//2==total-covered
    path=Path('state',a.tag+'_cliques.npz');np.savez_compressed(path,clique_starts=np.asarray(starts,np.int64),clique_members=np.asarray(members,np.int32),live_variables=live)
    out=dict(type='finite_pose_graph_edge_clique_cover_v1',evidence='NUMERISCH: Eingangsgraph Float; Clique-/Kantenüberdeckung endliche Ganzzahlrechnung',source_graph=a.graph,source_graph_sha256=sha(a.graph),source_model=a.model,source_model_sha256=sha(a.model),variables=N,total_edges=total,baseline_cliques=baseline_cliques,baseline_covered_edges=baseline,new_cliques=len(starts)-1,entries=len(members),covered_edges=covered,remaining_edges=total-covered,complete_edge_cover=covered==total,cliques=str(path),cliques_sha256=sha(path),history=history,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps({k:v for k,v in out.items() if k!='history'}),flush=True)
if __name__=='__main__':main()
