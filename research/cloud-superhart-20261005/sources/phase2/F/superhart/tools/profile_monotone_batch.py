"""Erzeugung und frischer Replay mehrerer gewöhnlicher Einblatt-Teilbäume."""
import argparse,hashlib,json,time
from pathlib import Path
from profile_monotone_cover import mapping,sha,T
from verify_geometric_subtree import verify as verify_tree

def produce(outer,tag,census_file='data/focus_open_nodes_census.json'):
    census=json.loads(Path(census_file).read_text());d=json.loads(Path(outer).read_text());src=json.loads(Path(d['domains']).read_text());big=src.get('original_classes',src['classes']);paths=[];records=[]
    for i,rec in enumerate(census):
        try:m=mapping(rec['classes'],big)
        except AssertionError:continue
        snapshot='data/focus_sources/'+rec['source_sha256']+'.json';p=Path(snapshot)
        if not p.exists():assert sha(rec['source'])==rec['source_sha256'];p.write_bytes(Path(rec['source']).read_bytes())
        assert sha(snapshot)==rec['source_sha256']
        cert=dict(type='profile_monotone_cover_v1',T=str(T),classes=rec['classes'],original_node_id=rec['id'],original_source_snapshot=snapshot,original_source_sha256=rec['source_sha256'],outer_cover=outer,outer_cover_sha256=sha(outer),copy_map=m,whole_root_closed=False);cp=Path('data',tag+'_profile'+str(i)+'.json');cp.write_text(json.dumps(cert,indent=2)+'\n')
        tree=dict(type='tied_partial_subtree_v1',fam=rec['family'],root='r',original_node_id=rec['id'],original_source=rec['source'],original_source_sha256=rec['source_sha256'],original_source_snapshot=snapshot,nodes={'r':dict(id='r',classes=rec['classes'],status='closed_exact_geom',certificate=dict(file=str(cp),sha256=sha(cp)))},whole_original_node_closed=True);tp=Path('state','tree_'+tag+'_profile'+str(i)+'.json');tp.write_text(json.dumps(tree,indent=2)+'\n');paths.append(str(tp));records.append(dict(census_index=i,family=rec['family'],original_node_id=rec['id'],tree=str(tp),tree_sha256=sha(tp),certificate=str(cp),certificate_sha256=sha(cp)))
    out=dict(status='UNVERIFIED_PROFILE_CONTAINMENT_BATCH',source_census=census_file,source_census_sha256=sha(census_file),outer_cover=outer,outer_cover_sha256=sha(outer),trees=paths,records=records);p=Path('data',tag+'_batch.json');p.write_text(json.dumps(out,indent=2)+'\n');return str(p)

def verify(path):
    start=time.process_time();d=json.loads(Path(path).read_text());cache={};reports=[]
    assert len(d['records'])==len(d['trees'])
    for p,rec in zip(d['trees'],d['records']):
        assert rec['tree']==p and sha(p)==rec['tree_sha256'] and sha(rec['certificate'])==rec['certificate_sha256']
        reports.append(verify_tree(p,cache));assert reports[-1]['whole_original_node_closed'] and reports[-1]['original_node_id']==rec['original_node_id']
        tree=json.loads(Path(p).read_text());assert tree['fam']==rec['family'] and tree['nodes']['r']['certificate']['file']==rec['certificate']
    out=dict(status='PASS_EXACT_CLOSED_PROFILE_SUBTREE_BATCH',batch_sha256=sha(path),closed_original_nodes=len(reports),whole_root_closed=False,trees=d['trees'],reports=reports,distinct_fresh_outer_decks=len(cache),cpu=time.process_time()-start);Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--outer-cover');ap.add_argument('--tag');ap.add_argument('--verify');ap.add_argument('--produce-only',action='store_true');ap.add_argument('--census-file',default='data/focus_open_nodes_census.json');a=ap.parse_args();p=a.verify or produce(a.outer_cover,a.tag,a.census_file);print(json.dumps(dict(batch=p,status='UNVERIFIED_PROFILE_CONTAINMENT_BATCH') if a.produce_only else verify(p)))
