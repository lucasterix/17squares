"""NUMERISCH: Paargraph auf nachweislich kleineren rationalen Domänen."""
import argparse,json,time,hashlib,os,sys
from pathlib import Path
from fractions import Fraction as F
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from fixed_hug_assignment import conflicts,angular_data

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('domains');p.add_argument('--tag',required=True);p.add_argument('--source-domains',default='data/charge_grid_0_angle_ends_domains.json');p.add_argument('--source-graph',default='state/charge_grid_0_angle_ends_graph.npz');p.add_argument('--actual-angle-hulls',action='store_true');a=p.parse_args();start=time.process_time()
    oldpath=a.source_domains;gpath=a.source_graph;old=json.load(open(oldpath));new=json.load(open(a.domains));assert old['pose_classes']==new['pose_classes'] and old['class_counts']==new['class_counts'] and old['pose_roles']==new['pose_roles']
    for op,npieces in zip(old['pose_pieces'],new['pose_pieces']):
        for piece in npieces:
            assert any(all(F(u)<=F(x)<=F(y)<=F(v) for (u,v),(x,y) in zip(parent,piece)) for parent in op),'not a valid descendant domain'
    G=np.load(gpath)['graph'];before=int(G.sum())//2;empty=set(new.get('empty_indices',[]));live=np.asarray([i for i in range(len(G)) if i not in empty],np.int32)
    boxes=np.asarray([[[float(F(x)) for x in axis] for axis in new['pose_outer_bounds'][i]] for i in live]);boxes[:,:,0]-=1e-10;boxes[:,:,1]+=1e-10
    cover=json.load(open('data/charge_grid_0_exact_full.json'))
    if a.actual_angle_hulls:
        angle_bounds=sorted({tuple(new['pose_outer_bounds'][i][2]) for i in live},key=lambda p:(F(p[0]),F(p[1])));lookup={b:i for i,b in enumerate(angle_bounds)};bands=np.asarray([lookup[tuple(new['pose_outer_bounds'][i][2])] for i in live])
    else:angle_bounds=cover['angle_bounds'];bands=np.asarray([new['pose_classes'][i][1] for i in live])
    normals,support=angular_data(angle_bounds)
    newG=conflicts(boxes,bands,normals,support);G[np.ix_(live,live)]|=newG;after=int(G.sum())//2
    destination='state/'+a.tag+'_graph.npz';np.savez_compressed(destination,graph=G)
    report=dict(type='descendant_pose_graph_numerical_v1',evidence='NUMERISCH',domains=a.domains,domains_sha256=sha(a.domains),source_domains_sha256=sha(oldpath),source_graph_sha256=sha(gpath),graph=destination,graph_sha256=sha(destination),old_edges=before,new_edges=after,added_edges=after-before,empty_variables=len(empty),actual_angle_hulls=a.actual_angle_hulls,angle_hulls=angle_bounds,cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'_graph_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))

if __name__=='__main__':main()
