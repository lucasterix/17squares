"""Allgemeine Dreibox-Kopplung; feste Normalen einmal vorsichten.

Andere Boxen ersetzen die beiden Wandbedingungen. Die Nichtnegativität
dieser Boxfaktoren ist exakt, die vollständige Sichtung NUMERISCH.
"""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np,numba as nb
from conditional_core_capacity import sha
from wall_triangle_pose import transformed,numeric_allowed,numeric_bern4,numeric_triangle,exact_forced,exact_triangle

@nb.njit(cache=True)
def forced_edges(boxes,live,G):
    edges=[];tested=0
    for ii in range(len(live)):
        i=live[ii]
        for jj in range(ii+1,len(live)):
            j=live[jj]
            if G[i,j]:continue
            dx=max(0.,boxes[j,0,0]-boxes[i,0,1],boxes[i,0,0]-boxes[j,0,1]);dy=max(0.,boxes[j,1,0]-boxes[i,1,1],boxes[i,1,0]-boxes[j,1,1])
            if dx*dx+dy*dy>2.000000001:continue
            mask=numeric_allowed(boxes[i],boxes[j]);tested+=1
            if mask==0 or mask&(mask-1):continue
            o=0
            while (1<<o)!=mask:o+=1
            r,other=(i,j) if o<4 else (j,i)
            edges.append((r,other,o%4))
    return edges,tested

@nb.njit(cache=True)
def triples(boxes,live,G,starts,arcs,edge_map,limit,owner_limit):
    found=[];tested=0;truncated=False
    for r in live:
        if boxes[r,2,0]<-1e-12:continue
        aa=[];bb=[]
        for z in range(starts[r],starts[r+1]):
            other,edge=arcs[z];e=edge_map[edge]
            if e==1:aa.append(other)
            elif e==3:bb.append(other)
        if not aa or not bb:continue
        p=numeric_bern4(boxes[r,2,0],boxes[r,2,1])
        owner_found=0
        for a in aa:
            for b in bb:
                if a==b or G[a,b]:continue
                tested+=1;up,va,vb=numeric_triangle(boxes[a],boxes[b],boxes[r],p,True)
                if up< -1e-9:
                    found.append((a,b,r,va,vb,up))
                    owner_found+=1
                    if len(found)>=limit:return found,tested,True
                    if owner_found>=owner_limit:truncated=True;break
            if owner_found>=owner_limit:break
    return found,tested,truncated

def main():
    p=argparse.ArgumentParser();p.add_argument('domains');p.add_argument('graph');p.add_argument('--active-report',required=True);p.add_argument('--tag',required=True);p.add_argument('--exact',type=int,default=50);p.add_argument('--limit-per-stage',type=int,default=1000000);p.add_argument('--limit-per-owner',type=int,default=64);p.add_argument('--witness-only');a=p.parse_args();start=time.process_time();d=json.load(open(a.domains));raw=[[[F(v) for v in axis] for axis in b] for b in d['pose_outer_bounds']];G=np.load(a.graph)['graph'];inactive=set(json.load(open(a.active_report))['inactive_indices']);live=np.asarray([i for i in range(len(raw)) if i not in inactive],np.int32)
    if a.witness_only:live=np.asarray(json.load(open(a.witness_only))['selected'],np.int32)
    edges,tested=forced_edges(np.asarray(raw,float),live,G);edges=np.asarray(edges,np.int32).reshape(-1,3);edges=edges[np.argsort(edges[:,0],kind='stable')];starts=np.r_[0,np.cumsum(np.bincount(edges[:,0],minlength=len(raw)))];arcs=edges[:,1:].copy();print('FORCED '+json.dumps(dict(pairs_tested=tested,forced_edges=len(edges),cpu=time.process_time()-start)),flush=True)
    rotations=[[0,1,2,3],[3,2,0,1],[1,0,3,2],[2,3,1,0]];reflection=[1,0,2,3];records=[];stats=[];seen=set()
    for wall in range(4):
        for reflect in [False,True]:
            boxes=np.asarray([transformed(b,wall,reflect) for b in raw],float);mapping=np.asarray([reflection[e] if reflect else e for e in rotations[wall]],np.int32)
            found,tests,truncated=triples(boxes,live,G,starts,arcs,mapping,a.limit_per_stage,a.limit_per_owner)
            for aa,bb,rr,va,vb,up in found:
                key=tuple(sorted((aa,bb,rr)))
                if key in seen:continue
                seen.add(key);records.append(dict(poses=[int(aa),int(bb),int(rr)],wall=wall,reflect=reflect,vertices=[int(va),int(vb)],numeric_upper=float(up),box_lower=True))
            stats.append(dict(rotation=wall,reflect=reflect,triple_tests=tests,raw_conflicts=len(found),truncated=truncated,cpu=time.process_time()-start));print('SCREEN '+json.dumps(stats[-1]),flush=True)
    arrayfile=Path('state',a.tag+'_triples.npz');np.savez_compressed(arrayfile,poses=np.asarray([r['poses'] for r in records],np.int32).reshape(-1,3),transforms=np.asarray([[r['wall'],r['reflect']] for r in records],np.int8).reshape(-1,2),vertices=np.asarray([r['vertices'] for r in records],np.int8).reshape(-1,2))
    result=dict(type='corner_triangle_pose_conflicts_numerical_v1',evidence='NUMERISCH; rationale Gesamtnachprüfung zurückgestellt; ausgewählte Teilfamilie',domains=a.domains,domains_sha256=sha(a.domains),source_graph=a.graph,source_graph_sha256=sha(a.graph),active_report=a.active_report,witness_only=a.witness_only,pairs_tested=tested,forced_edges=len(edges),triple_array_file=str(arrayfile),triple_array_sha256=sha(arrayfile),new_conflicts=len(records),limit_per_owner=a.limit_per_owner,screen_stats=stats,cpu=time.process_time()-start,whole_test_node_closed=False)
    out=Path('data',a.tag+'_num.json');out.write_text(json.dumps(result,indent=2));print('RESULT '+json.dumps(result),flush=True)
    exact=[];failed=[]
    for rec in records[:a.exact]:
        aa,bb,rr=[transformed(raw[i],rec['wall'],rec['reflect']) for i in rec['poses']];fa=exact_forced(aa,rr,5);fb=exact_forced(bb,rr,7);up=exact_triangle(aa,bb,rr,*rec['vertices'],box_lower=True)
        if fa is None or fb is None or up>=0:failed.append(rec);continue
        exact.append(dict(poses=rec['poses'],wall=rec['wall'],reflect=rec['reflect'],vertices=rec['vertices'],box_lower=True,forced_A=fa,forced_B=fb,upper=str(up)))
    cert=dict(type='wall_triangle_pose_conflicts_exact_v1',variant='general_box_factors',evidence='RATIONAL_ERZEUGT; unabhängiger Replay erforderlich',domains=a.domains,domains_sha256=sha(a.domains),numerical_candidates=str(out),numerical_candidates_sha256=sha(out),triples=exact,failed_exact_checks=failed,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'_exact.json').write_text(json.dumps(cert,indent=2));print('EXACT '+json.dumps(dict(confirmed=len(exact),failed=len(failed),cpu=time.process_time()-start)),flush=True)

if __name__=='__main__':main()
