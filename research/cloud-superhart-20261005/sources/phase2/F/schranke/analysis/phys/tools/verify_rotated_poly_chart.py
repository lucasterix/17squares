"""Exakter Python-Replay; keine LP-Suche, keine vorgefertigten Zeilen."""
import hashlib,json,sys,time
from fractions import Fraction as F
from pathlib import Path
from poly_core import walls,pair_rows,Jet,local_jets,combination as taylor_combination,aggregate_combination,affine_jet,order_jets,box_product_jet,wall_contact_jets
import adjacent_wall_tilt_caps as wall_caps
from contact_substitution import substitute
from class_pose_cover import outer_bounds as class_outer_bounds

def verify(path,on_open=None):
    started=time.process_time();path=Path(path);d=json.loads(path.read_text())
    contacts=d.get('wall_contacts',[])
    assert type(contacts) is list
    assert d['type']=='geometric_rotated_poly_farkas_v1' and not contacts and not d.get('orders') and not d.get('class_pose_cover') and not d.get('adjacent_wall_caps')
    from rotation_chart_math import reconstruct,context as rotated_context
    cc,rr=reconstruct(d['coordinate_rotation'],d['n'],F(d['T']));assert list(map(F,d['center']))==cc and list(map(F,d['radii']))==rr
    method=d.get('bound_method','separate_taylor_v1');assert method in ['separate_taylor_v1','aggregate_monomials_v1']
    combination=aggregate_combination if method=='aggregate_monomials_v1' else taylor_combination
    assert F(d['T'])==F('4675530093604551/1000000000000000')
    n=d['n'];c=list(map(F,d['center']));r=list(map(F,d['radii']))
    assert n>0 and len(c)==len(r)==3*n and min(r)>=0
    assert len(d['labels'])==len(set(d['labels']))==n
    classbounds=None
    if 'class_pose_cover' in d:
        cover=d['class_pose_cover'];classbounds=class_outer_bounds(cover);assert n==17 and d['labels']==list(range(17))
        tiles=[[F(x) for x in axis] for rec in cover['slots'] for axis in rec['tile_bounds']]
        assert tiles==[[x-y,x+y] for x,y in zip(c,r)]
    contactjets=wall_contact_jets(contacts,n,c,r,F(d['T']))
    substitution=d.get('contact_substitution',False);assert type(substitution) is bool and (not substitution or contacts)
    transform=lambda p:substitute(p,contacts) if substitution else p
    for group in d.get('orders',[]):
        signatures=[next(({k:v for k,v in rec.items() if k!='square'} for rec in contacts if rec['square']==i),None) for i in group['indices']]
        assert all(sig==signatures[0] for sig in signatures),'ordered copies must have identical contact hypotheses'
    wall=[Jet(p,c,r) for i in range(n) for p in rotated_context(i,d['coordinate_rotation'],F(d['T']))]
    pairs={}
    for record in d['selected_pairs']:
        i,j=record['pair'];assert 0<=i<j<n and (i,j) not in pairs
        jets=[[Jet(transform(p),c,r) for p in pair_rows(i,j,o)] for o in range(8)]
        allowed=[];excluded=[]
        for o,rows in enumerate(jets):
            v=next((k for k,row in enumerate(rows) if row.upper(r)<0),None)
            if v is None:allowed.append(o)
            else:excluded.append(dict(option=o,vertex=v,upper=str(rows[v].upper(r))))
        assert allowed==record['allowed'] and excluded==record['excluded']
        pairs[i,j]=(jets,allowed)
    cap_records=d.get('adjacent_wall_caps',[])
    if cap_records:assert cap_records==wall_caps.derive(c,r,n,F(d['T']))
    initial=wall_caps.jets(cap_records,c,r)+list(wall)+[Jet(transform(j.original),c,r) for j in order_jets(d.get('orders',[]),n,c,r)]+([] if substitution else contactjets);context=list(initial);forced=set()
    def forced_extra(record):
        rows=[];seen=set()
        for ref in record.get('context_forced_pairs',[]):
            key=tuple(ref['pair']);assert key in pairs and key not in seen;seen.add(key)
            jets,opts=pairs[key];assert opts==[ref['option']]
            rows+=jets[ref['option']]
        return rows
    for rejection in d.get('context_rejections',[]):
        jets,allowed=pairs[tuple(rejection['pair'])];option=rejection['option']
        assert option in allowed
        b=combination(context+forced_extra(rejection)+jets[option],list(map(F,rejection['weights'])),r)
        assert b<0 and str(b)==rejection['upper'];allowed.remove(option)
    for cut in d.get('union_cuts',[]):
        key=tuple(cut['pair']);jets,allowed=pairs[key]
        target={i:F(v) for i,v in cut['target']}
        assert len(target)==len(cut['target']) and all(0<=i<3*n for i in target)
        assert [p['option'] for p in cut['options']]==allowed and allowed
        bs=[]
        for p in cut['options']:
            assert not cut.get('context_forced_pairs') or cut.get('context',False)
            rows=(context+forced_extra(cut) if cut.get('context',False) else [])+jets[p['option']]
            assert len(p['weights'])==len(rows)
            b=combination(rows,list(map(F,p['weights'])),r,target)
            assert str(b)==p['upper'];bs.append(b)
        assert str(max(bs))==cut['upper']
        initial.append(affine_jet(max(bs),target,c,r))
    for p in d['forced_pairs']:
        key=tuple(p['pair']);jets,opts=pairs[key]
        assert opts==[p['option']] and key not in forced
        forced.add(key);initial+=jets[p['option']]
    assert {key for key,(jets,opts) in pairs.items() if len(opts)==1}==forced
    visited=set();closed=opened=0
    def walk(name,rows,used,bc=None,br=None):
        nonlocal closed,opened
        bc=c if bc is None else bc;br=r if br is None else br
        assert name not in visited;visited.add(name);node=d['nodes'][name]
        kind=node['kind']
        if kind=='option_split':
            key=tuple(node['pair']);jets,opts=pairs[key]
            assert key not in used and len(opts)>1 and node['options']==opts
            assert len(node['children'])==len(set(node['children']))==len(opts)
            for option,child in zip(opts,node['children']):walk(child,rows+jets[option],used|{key},bc,br)
            return
        if kind=='additional_pair_split':
            i,j=node['pair'];key=(i,j);assert isinstance(i,int) and isinstance(j,int) and 0<=i<j<n and key not in pairs and key not in used
            assert node['options']==list(range(8)) and len(node['children'])==len(set(node['children']))==8
            for option,child in zip(node['options'],node['children']):
                extra=[Jet(transform(p),c,r) for p in pair_rows(i,j,option)];walk(child,rows+extra,used|{key},bc,br)
            return
        if kind in ['open','open_budget']:
            opened+=1
            if on_open:on_open(name,rows,used,bc,br,pairs)
            return
        if kind in ['class_pose_restrict','class_pose_empty']:
            assert classbounds is not None
            intervals=[[max(x-y,a),min(x+y,b)] for x,y,(a,b) in zip(bc,br,classbounds)]
            empty=any(a>b for a,b in intervals)
            if kind=='class_pose_empty':assert empty;closed+=1;return
            assert not empty
            nc=[(a+b)/2 for a,b in intervals];nr=[(b-a)/2 for a,b in intervals]
            walk(node['child'],rows,used,nc,nr);return
        if kind=='pose_box_split':
            axis=node['axis'];cut=F(node['cut']);assert isinstance(axis,int) and 0<=axis<len(bc)
            lo,hi=bc[axis]-br[axis],bc[axis]+br[axis];assert lo<cut<hi
            assert len(node['children'])==len(set(node['children']))==2
            for (low,high),child in zip([(lo,cut),(cut,hi)],node['children']):
                nc=list(bc);nr=list(br);nc[axis]=(low+high)/2;nr[axis]=(high-low)/2;walk(child,rows,used,nc,nr)
            return
        if kind=='local_product_closed':
            assert node['bound_method'] in ['aggregate_monomials_v1','young_quadratic_v1']
            local=local_jets(rows,bc,br)
            extra=[box_product_jet(recipe,local,bc,br) for recipe in node['products']]
            assert len(node['weights'])==len(local)+len(extra)
            if node['bound_method']=='young_quadratic_v1':
                from concave_quadratic_bound import upper as young_upper
                b=young_upper(local+extra,list(map(F,node['weights'])),br,True)
            else:b=aggregate_combination(local+extra,list(map(F,node['weights'])),br)
            assert b<0 and str(b)==node['upper'];closed+=1;return
        if kind in ['coordinate_contract','coordinate_empty','local_closed']:
            method=node['bound_method'];assert method in ['separate_taylor_v1','aggregate_monomials_v1','young_quadratic_v1']
            if method=='young_quadratic_v1':
                assert kind=='local_closed'
                from concave_quadratic_bound import upper as young_upper
                cb=lambda jets,weights,radii:young_upper(jets,weights,radii,True)
            else:cb=aggregate_combination if method=='aggregate_monomials_v1' else taylor_combination
            local=local_jets(rows,bc,br)
            if kind=='local_closed':
                assert len(node['weights'])==len(local)
                b=cb(local,list(map(F,node['weights'])),br);assert b<0 and str(b)==node['upper'];closed+=1;return
            axis=node['axis'];assert isinstance(axis,int) and 0<=axis<len(bc)
            assert len(node['weights'])==len(node['upper'])==2
            assert all(len(w)==len(local) for w in node['weights'])
            bounds=[cb(local,list(map(F,node['weights'][j])),br,(axis,sign)) for j,sign in enumerate([-1,1])]
            assert list(map(str,bounds))==node['upper']
            lo=max(bc[axis]-br[axis],bc[axis]-bounds[0]);hi=min(bc[axis]+br[axis],bc[axis]+bounds[1])
            if kind=='coordinate_empty':assert lo>hi;closed+=1;return
            nl,nh=map(F,node['new_bounds']);assert bc[axis]-br[axis]<=nl<=lo<=hi<=nh<=bc[axis]+br[axis] and nh-nl<2*br[axis]
            lo,hi=nl,nh
            nc=list(bc);nr=list(br);nc[axis]=(lo+hi)/2;nr[axis]=(hi-lo)/2
            walk(node['child'],rows,used,nc,nr);return
        if kind=='empty_pair':assert not pairs[tuple(node['pair'])][1];closed+=1;return
        rr=list(r)
        def bound(weights,target=None):
            assert len(weights)==len(rows);return combination(rows,list(map(F,weights)),rr,target)
        for step in node['steps']:
            target=step['target'];assert 0<=target<len(rr)
            assert len(step['weights'])==len(step['upper'])==2
            bs=[bound(step['weights'][j],(target,s)) for j,s in enumerate([-1,1])]
            assert list(map(str,bs))==step['upper']
            new=F(step['new_radius']);assert 0<=new<=rr[target] and new>=max(bs)
            rr[target]=new
        if kind=='closed':
            b=bound(node['weights']);assert b<0 and str(b)==node['upper'];closed+=1;return
        if kind=='bootstrap_empty':
            target=node['target'];assert 0<=target<len(rr)
            assert len(node['weights'])==len(node['upper'])==2
            bs=[bound(node['weights'][j],(target,s)) for j,s in enumerate([-1,1])]
            assert max(bs)<0 and list(map(str,bs))==node['upper'];closed+=1;return
        raise AssertionError('unknown leaf type')
    walk('r',initial,forced)
    assert set(d['nodes'])==visited
    assert closed==d['closed_leaves'] and opened==d['open_leaves']
    assert d['chart_closed']==(opened==0) and d['full_test_node_closed'] is False
    out=dict(status=('PASS_EXACT_CLOSED_CLASS_RESTRICTED_LOCAL_CHART' if not opened else 'PASS_EXACT_PARTIAL_CLASS_RESTRICTED_LOCAL_CHART') if classbounds is not None else ('PASS_EXACT_CLOSED_LOCAL_CHART' if not opened else 'PASS_EXACT_PARTIAL_LOCAL_CHART'),contact_restricted=bool(contacts),certificate_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),n=n,closed_leaves=closed,open_leaves=opened,chart_closed=not opened,class_restricted=classbounds is not None,full_test_node_closed=False,cpu=time.process_time()-started)
    if contacts:out['status']='PASS_EXACT_'+('PARTIAL' if opened else 'CLOSED')+'_CONTACT_RESTRICTED_LOCAL_CHART'
    path.with_name(path.stem+'_python_verify.json').write_text(json.dumps(out,indent=2));return out
if __name__=='__main__':print(json.dumps(verify(sys.argv[1])))
