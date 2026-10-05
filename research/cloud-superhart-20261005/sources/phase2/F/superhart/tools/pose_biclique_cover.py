r"""Vollständige endliche Konfliktüberdeckung durch eine binäre Mengenhierarchie.

Für jeden Baumknoten U wird der gemeinsame Nachbarbereich C(U) gebildet.
Die Biklique U x (C(U) \ C(parent(U))) repräsentiert die dort erstmals
gemeinsamen gerichteten Kanten. Nur eine Orientierung je Graphkante wird
verwendet. Somit ist jede Kante exakt einmal enthalten. Geometriegraph FLOAT.
"""
import argparse,json,time
from pathlib import Path
import numpy as np,highspy
from conditional_core_capacity import sha,bitmask

def bits(mask):
    while mask:
        low=mask&-mask;yield low.bit_length()-1;mask^=low

def morton(x,y,a,angle_first=False):
    value=0
    for b in range(6):
        vals=(a,x,y) if angle_first else (x,y,a)
        for k,v in enumerate(vals):value|=((int(v)>>b)&1)<<(3*b+2-k)
    return value

def morton_xy(x,y):
    return sum(((int(x)>>b)&1)<<(2*b+1)|((int(y)>>b)&1)<<(2*b) for b in range(6))

def main():
    p=argparse.ArgumentParser();p.add_argument('domains');p.add_argument('graph');p.add_argument('model');p.add_argument('--tag',required=True);p.add_argument('--order',choices=['spatial','angle','xy','lex','degree'],default='spatial');a=p.parse_args();start=time.process_time()
    d=json.load(open(a.domains));poses=np.asarray(d['pose_classes']);G=np.load(a.graph)['graph'];K=len(G)
    assert G.shape==(K,K) and np.array_equal(G,G.T) and not np.any(np.diag(G))
    h=highspy.Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.readModel(a.model);lp=h.getLp();assert lp.num_col_==K and lp.col_names_==['p'+str(i) for i in range(K)]
    live=np.flatnonzero(np.asarray(lp.col_upper_)>.5)
    if a.order in ['spatial','angle']:
        ix=sorted(live.tolist(),key=lambda j:(morton(*poses[j,[2,3,1]],angle_first=a.order=='angle'),int(poses[j,0]),j));live=np.asarray(ix,np.int32)
    elif a.order=='xy':live=np.asarray(sorted(live.tolist(),key=lambda j:(morton_xy(*poses[j,[2,3]]),int(poses[j,1]),int(poses[j,0]),j)),np.int32)
    elif a.order=='lex':live=live[np.lexsort((poses[live,0],poses[live,1],poses[live,3],poses[live,2]))]
    else:live=live[np.argsort(-G[live].sum(axis=1))]
    A=G[np.ix_(live,live)]!=0;N=len(live);adj=[]
    for i,row in enumerate(A):row[:i+1]=False;adj.append(bitmask(row))
    total=sum(x.bit_count() for x in adj);nodes=[]
    def tree(lo,hi):
        idx=len(nodes);nodes.append(None)
        if hi-lo==1:common=adj[lo];left=right=-1
        else:
            mid=(lo+hi)//2;left=tree(lo,mid);right=tree(mid,hi);common=nodes[left][2]&nodes[right][2]
        nodes[idx]=(lo,hi,common,left,right);return idx
    root=tree(0,N);ustarts=[0];vstarts=[0];umembers=[];vmembers=[];edgecount=0;hist={};blocks=[];represented=0
    def partition_right(idx,mask,leftidx):
        nonlocal represented
        lo,hi,common,left,right=nodes[idx];segment=((1<<(hi-lo))-1)<<lo;inside=mask&segment
        if not inside:return
        if inside==segment:
            ulo,uhi,*_=nodes[leftidx];assert hi<=ulo or uhi<=lo,'tree sides intersect';blocks.append((leftidx,idx));represented+=(uhi-ulo)*(hi-lo);return
        assert left>=0;partition_right(left,inside,leftidx);partition_right(right,inside,leftidx)
    def emit(idx,parent):
        nonlocal edgecount
        lo,hi,common,left,right=nodes[idx];new=common&~parent
        if new:
            vs=list(bits(new));assert all(new&~adj[j]==0 for j in range(lo,hi))
            assert not new&(((1<<(hi-lo))-1)<<lo),'overlapping sides'
            us=live[lo:hi];vv=live[vs];umembers.extend(us.tolist());vmembers.extend(vv.tolist());ustarts.append(len(umembers));vstarts.append(len(vmembers));edgecount+=(hi-lo)*len(vs);hist[hi-lo]=hist.get(hi-lo,0)+1
            partition_right(root,new,idx)
        if left>=0:emit(left,common);emit(right,common)
    emit(root,0);assert edgecount==total==represented
    # Independently reconstruct each oriented adjacency row, including uniqueness.
    recovered=[0]*N
    local={int(v):i for i,v in enumerate(live)}
    for b in range(len(ustarts)-1):
        vs=vmembers[vstarts[b]:vstarts[b+1]];mask=sum(1<<local[v] for v in vs)
        for u in umembers[ustarts[b]:ustarts[b+1]]:
            j=local[u];assert not recovered[j]&mask;recovered[j]|=mask
    assert recovered==adj
    f=Path('state',a.tag+'_bicliques.npz');np.savez_compressed(f,u_starts=np.asarray(ustarts,np.int64),v_starts=np.asarray(vstarts,np.int64),u_members=np.asarray(umembers,np.int32),v_members=np.asarray(vmembers,np.int32),live_variables=live,tree=np.asarray([(lo,hi,left,right) for lo,hi,common,left,right in nodes],np.int32),block_pairs=np.asarray(blocks,np.int32))
    out=dict(type='finite_pose_graph_biclique_cover_v1',evidence='NUMERISCH: Geometriegraph FLOAT; vollständige endliche Kantenüberdeckung geprüft',source_domains=a.domains,source_domains_sha256=sha(a.domains),source_graph=a.graph,source_graph_sha256=sha(a.graph),source_model=a.model,source_model_sha256=sha(a.model),order=a.order,live_variables=N,total_edges=total,covered_edges=edgecount,remaining_edges=0,complete_edge_cover=True,bicliques=len(ustarts)-1,u_entries=len(umembers),v_entries=len(vmembers),extended_rows=len(umembers)+len(vmembers),extended_nonzeros=2*(len(umembers)+len(vmembers)),hierarchical_blocks=len(blocks),hierarchical_auxiliary_columns=N-1,hierarchical_rows=len(blocks)+2*(N-1),hierarchical_nonzeros=2*len(blocks)+4*(N-1),side_size_histogram=hist,bicliques_file=str(f),bicliques_sha256=sha(f),all_bicliques_checked=True,all_oriented_edges_replayed=True,cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)

if __name__=='__main__':main()
