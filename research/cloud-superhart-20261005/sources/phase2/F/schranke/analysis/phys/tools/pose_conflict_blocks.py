"""Vollständige symmetrische Graphüberdeckung durch disjunkte Baumrechtecke.
Die links/rechts getrennten Blöcke werden nach beiden Seiten verfeinert;
alle vollständigen Crossblöcke werden als einzelne notwendige Zeile bewahrt.
"""
import argparse,json,time
from pathlib import Path
import numpy as np
from conditional_core_capacity import sha,bitmask

def main():
    p=argparse.ArgumentParser();p.add_argument('cover');p.add_argument('--tag',required=True);a=p.parse_args();start=time.process_time();r=json.load(open(a.cover));assert r['complete_edge_cover'];q=np.load(r['bicliques_file']);assert sha(r['bicliques_file'])==r['bicliques_sha256'];G=np.load(r['source_graph'])['graph'];assert sha(r['source_graph'])==r['source_graph_sha256'];live=q['live_variables'];tree=q['tree'];N=len(live);A=G[np.ix_(live,live)]!=0;adj=[bitmask(row) for row in A];common=[0]*len(tree);union=[0]*len(tree);masks=[((1<<int(hi-lo))-1)<<int(lo) for lo,hi,l,r in tree]
    for idx in range(len(tree)-1,-1,-1):
        lo,hi,l,rr=map(int,tree[idx])
        if l<0:common[idx]=union[idx]=adj[lo]
        else:common[idx]=common[l]&common[rr];union[idx]=union[l]|union[rr]
    pairs=[];stats=dict(mixed=0,zeros=0,ones=0);edgecount=0
    def kind(i,j):
        m=masks[j]
        if not union[i]&m:return 0
        if common[i]&m==m:return 1
        return 2
    def cross(i,j):
        nonlocal edgecount
        ilo,ihi,il,ir=map(int,tree[i]);jlo,jhi,jl,jr=map(int,tree[j]);assert ihi<=jlo
        k=kind(i,j)
        if k==0:stats['zeros']+=1;return
        if k==1:pairs.append((i,j));edgecount+=(ihi-ilo)*(jhi-jlo);stats['ones']+=1;return
        stats['mixed']+=1;assert il>=0 or jl>=0
        if il<0:side=1
        elif jl<0:side=0
        else:
            leftscore=sum(kind(c,j)!=2 for c in [il,ir]);rightscore=sum(kind(i,c)!=2 for c in [jl,jr]);side=int((rightscore,leftscore==rightscore and jhi-jlo)> (leftscore,leftscore==rightscore and ihi-ilo))
        if side:cross(i,jl);cross(i,jr)
        else:cross(il,j);cross(ir,j)
    def diagonal(i):
        lo,hi,l,rr=map(int,tree[i])
        if l>=0:diagonal(l);cross(l,rr);diagonal(rr)
    diagonal(0);assert edgecount==int(A.sum())//2
    # Disjoint directed reconstruction, independent of recursive classification.
    recovered=[0]*N
    for i,j in pairs:
        lo,hi,*_=map(int,tree[i]);mask=masks[j]
        for v in range(lo,hi):assert not recovered[v]&mask;recovered[v]|=mask
    for i in range(N):assert recovered[i]==(adj[i]&~((1<<(i+1))-1))
    f=Path('state',a.tag+'_blocks.npz');np.savez_compressed(f,tree=tree,live_variables=live,block_pairs=np.asarray(pairs,np.int32))
    out=dict(type='finite_pose_graph_hierarchical_blocks_v1',evidence='NUMERISCH: Geometriegraph FLOAT; vollständige endliche Kantenüberdeckung geprüft',source_cover=a.cover,source_cover_sha256=sha(a.cover),source_graph=r['source_graph'],source_graph_sha256=r['source_graph_sha256'],source_model=r['source_model'],source_model_sha256=r['source_model_sha256'],source_domains=r['source_domains'],source_domains_sha256=r['source_domains_sha256'],live_variables=N,total_edges=edgecount,covered_edges=edgecount,remaining_edges=0,complete_edge_cover=True,block_pairs=len(pairs),auxiliary_columns=N-1,extended_rows=len(pairs)+2*(N-1),extended_nonzeros=2*len(pairs)+4*(N-1),recursion=stats,blocks_file=str(f),blocks_sha256=sha(f),all_blocks_checked=True,all_oriented_edges_replayed=True,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)

if __name__=='__main__':main()
