"""Bindet exakt geschlossene Bildprofile an gewöhnliche Neigungsteilungen.

tbnb_certify.replay prüft nur die Baumstruktur. Dieser Adapter prüft zusätzlich
jede neue geometrische Blattsemantik, Quellklassen und ihre SHA-Bindung.
"""
import argparse,hashlib,json,sys
from pathlib import Path
from fractions import Fraction as Q
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'code'))
from tbnb_certify import replay,corner_zone_cases,norm,split_children_tied
from verify_tied_projection_cover import verify as verify_cover

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sig(classes):
    return sorted(json.dumps([list(map(lambda x:str(Q(x)),c['box'])),c['k0'],c['k1'],c['n'],c.get('signs',[1])]) for c in classes)

def verify(path,outer_cache=None):
    # Jeder unterschiedliche Deck wird innerhalb dieses frischen Wurzel-Replays
    # einmal vollständig geprüft; weitere Blätter prüfen ihre eigene Bindung.
    if outer_cache is None:outer_cache={}
    raw=Path(path).read_bytes();d=json.loads(raw);assert d['type']=='tied_partial_subtree_v1'
    source=d['original_source_snapshot'];assert sha(source)==d['original_source_sha256']
    source_doc=json.loads(Path(source).read_text())
    if d.get('original_source_kind')=='root_case':
        index=d['original_root_case_index'];assert type(index) is int and 0<=index<len(source_doc['cases'])
        assert sorted(norm(c) for c in corner_zone_cases(source_doc['case_rule']))==sorted(norm(c) for c in source_doc['cases'])
        assert source_doc['cases'][index]==d['nodes']['r']['classes']
    else:assert source_doc['nodes'][d['original_node_id']]['classes']==d['nodes']['r']['classes']
    nodes=d['nodes'];results={};leaf_reports={}
    for name,node in nodes.items():
        assert node['id']==name and sum(c['n'] for c in node['classes'])==17
        if node['status']=='split':
            children=split_children_tied(node['classes'],node['split'])
            assert node['children']==[name+'.'+str(j) for j in range(len(children))],'complete declared children'
            results[name]=dict(id=name,status='split',split=node['split']);continue
        if node['status']=='empty':
            from front_empty_profiles import witness
            proof=next((dict(class_index=k,**witness(c)) for k,c in enumerate(node['classes']) if witness(c) is not None),None)
            assert proof is not None,'geometrisches Leerblatt nicht bestätigt'
            leaf_reports[name]=dict(status='PASS_EXACT_WALL_EMPTY_CLASS',whole_node_closed=True,proof=proof)
            results[name]=dict(id=name,status='empty');continue
        if node['status']=='excluded_lp':
            from charge_profile_subtree import verify as verify_charge
            leaf_tree=node['verified_subtree'];assert sha(leaf_tree['file'])==leaf_tree['sha256']
            small=json.loads(Path(leaf_tree['file']).read_text());assert sig(small['nodes']['r']['classes'])==sig(node['classes'])
            result=verify_charge(leaf_tree['file']);assert result['whole_original_node_closed']
            leaf_reports[name]=result;results[name]=dict(id=name,status='excluded_lp');continue
        if node['status']=='closed_exact_geom':
            cert=node['certificate'];assert sha(cert['file'])==cert['sha256'];cover=json.loads(Path(cert['file']).read_text())
            if cover['type']=='profile_monotone_cover_v1':
                from profile_monotone_cover import verify as verify_monotone
                assert sig(cover['classes'])==sig(node['classes'])
                result=verify_monotone(cert['file'],outer_cache)
            else:
                src=json.loads(Path(cover['domains']).read_text())
                assert sig(src.get('original_classes',src['classes']))==sig(node['classes'])
                result=verify_cover(cert['file'])
            assert result['whole_node_closed'];leaf_reports[name]=result;results[name]=dict(id=name,status='excluded_geom')
        else:assert node['status']=='pending'
    if nodes['r']['status']=='pending':
        assert len(nodes)==1
        leaves,opened=[],['r']
        structure='root source binding PASS; wholly pending root'
    else:
        leaves,opened=replay(dict(classes=nodes['r']['classes']),nodes,results,partial=True)
        structure='tbnb_certify.replay PASS'
    assert set(leaves)==set(leaf_reports) and d['whole_original_node_closed']==(not opened)
    out=dict(status='PASS_EXACT_'+('CLOSED' if not opened else 'PARTIAL')+'_GEOMETRIC_SUBTREE',certificate_sha256=hashlib.sha256(raw).hexdigest(),original_node_id=d['original_node_id'],closed_leaves=leaves,open_nodes=opened,whole_original_node_closed=not opened,leaf_reports=leaf_reports,structure_replay=structure);Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2));return out

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('tree');a=ap.parse_args();print(json.dumps(verify(a.tree)))
