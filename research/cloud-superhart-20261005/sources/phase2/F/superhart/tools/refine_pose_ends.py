"""Rationale Endverengung; neuer Paargraph ausdrücklich NUMERISCH."""
import argparse,hashlib,json,os,sys,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from class_pose_cover import T
from fixed_hug_assignment import conflicts,angular_data,SITE
from pose_resource_pilot import lower

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def radius(lo,hi,tables):
    if lo==hi:return max(F(t['radius']) for t in tables if F(t['lo'])<=lo<=F(t['hi']))
    cuts=sorted({lo,hi}|{F(t[k]) for t in tables for k in ['lo','hi'] if lo<F(t[k])<hi})
    return min(max(F(t['radius']) for t in tables if F(t['lo'])<=a and b<=F(t['hi']))
               for a,b in zip(cuts,cuts[1:]))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--tag',required=True);ap.add_argument('--replay',action='store_true');a=ap.parse_args();start=time.process_time()
    source='data/charge_grid_0_fixed_hug_domains.json';d=json.load(open(source));grid=json.load(open('data/charge_grid_0_exact_full.json'))
    names=['all']+[str(i) for i in range(1,8)];tables=[];dependencies=[]
    for name in names:
        cp=f'data/corner_band_{name}.json';cert=json.load(open(cp));digest=sha(cp)
        for kind in ['python','js']:
            rep=json.load(open(f'data/corner_band_{name}_{kind}_verify.json'))
            assert rep['status']=='PASS_EXACT_FULL_CORNER_BAND' and rep['sha256']==digest
            assert all(rep[k]==cert[k] for k in ['lo','hi','radius'])
        tables.append(cert);dependencies.append(dict(certificate=cp,sha256=digest))
    assert d['class_counts']==[3,1,6,4,3]
    assert [c['name'] for c in grid['classes']]==['corner','hugL','mid','int.ring','int.core.ring']
    pieces=[];outer=[];empty=[];changes=[]
    for i,(pose,oldparts) in enumerate(zip(d['pose_classes'],d['pose_pieces'])):
        ci=pose[0];parts=[]
        for encoded in oldparts:
            b=[[F(x) for x in ax] for ax in encoded]
            if ci==2:
                wall=d['pose_roles'][i];assert wall in range(4)
                axis=wall%2;al,ah=b[2]
                lo=min(abs(al),abs(ah)) if al*ah>0 else F(0);hi=max(abs(al),abs(ah))
                r=radius(lo,hi,tables)
                # At the unoccupied BL corner the saturated marker theorem
                # supplies the inner end. At BR/TR/TL use the occupied
                # corner's angle-dependent separation theorem.
                end=SITE+lower(lo,hi,F(6,5))
                left=end if wall in [0,3] else max(r,end)
                right=max(r,end)
                b[axis]=[max(b[axis][0],left),min(b[axis][1],T-right)]
            if all(x<=y for x,y in b):parts.append(b)
        pieces.append([[[str(x) for x in ax] for ax in b] for b in parts])
        if not parts:
            empty.append(i);outer.append(d['pose_outer_bounds'][i]);continue
        hull=[[min(p[k][0] for p in parts),max(p[k][1] for p in parts)] for k in range(3)]
        encoded=[[str(x) for x in ax] for ax in hull];outer.append(encoded)
        if encoded!=d['pose_outer_bounds'][i]:changes.append(i)
    out=dict(d,type='fixed_hug_pose_assignment_end_refined_numerical_v1',
      pose_pieces=pieces,pose_outer_bounds=outer,empty_indices=empty,
      end_refinement=dict(source=source,source_sha256=sha(source),
          corner_certificates=dependencies,marker_certificate='data/wall_inner_capacity.json',
          marker_certificate_sha256=sha('data/wall_inner_capacity.json'),
          changed_outer_indices=changes,evidence='rational arithmetic; independent composition replay still required'))
    destination=Path('data',a.tag+'_domains.json')
    if a.replay:
        assert json.load(open(destination))==out,'end refinement differs from rational reconstruction'
        report=dict(status='PASS_EXACT_END_REFINEMENT_GIVEN_SOURCE_DOMAINS',
            sha256=sha(destination),empty_pose_variables=len(empty),changed_outer_boxes=len(changes),
            source_domains_validity_replayed=False,source_graph_verified_exact=False,
            cpu=time.process_time()-start,whole_test_node_closed=False)
        destination.with_name(destination.stem+'_end_python_verify.json').write_text(json.dumps(report,indent=2))
        print(json.dumps(report));return
    destination.write_text(json.dumps(out))
    print('DOMAINS '+json.dumps(dict(empty=len(empty),changed=len(changes),cpu=time.process_time()-start)),flush=True)
    oldgraph=np.load('state/charge_grid_0_fixed_hug_graph.npz')['graph']
    active=np.asarray([i for i in range(len(outer)) if i not in set(empty)],dtype=np.int32)
    boxes=np.asarray([[[float(F(x)) for x in ax] for ax in outer[i]] for i in active])
    boxes[:,:,0]-=1e-10;boxes[:,:,1]+=1e-10
    normals,support=angular_data(grid['angle_bounds']);bands=np.asarray([d['pose_classes'][i][1] for i in active])
    new=conflicts(boxes,bands,normals,support)
    before=int(oldgraph.sum())//2;oldgraph[np.ix_(active,active)]|=new;after=int(oldgraph.sum())//2
    gp=Path('state',a.tag+'_graph.npz');np.savez_compressed(gp,graph=oldgraph)
    report=dict(type='angle_dependent_pose_end_refinement_pilot_v1',evidence='NUMERISCH',
      domains=str(destination),domains_sha256=sha(destination),graph=str(gp),graph_sha256=sha(gp),
      empty_pose_variables=len(empty),changed_outer_boxes=len(changes),
      old_pair_edges=before,new_pair_edges=after,additional_pair_edges=after-before,
      cpu=time.process_time()-start,whole_test_node_closed=False)
    Path('data',a.tag+'.json').write_text(json.dumps(report,indent=2));print('RESULT '+json.dumps(report),flush=True)

if __name__=='__main__':main()
