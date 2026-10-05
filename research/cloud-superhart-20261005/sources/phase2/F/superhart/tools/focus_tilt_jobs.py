"""Erzeugt eigene, quellgebundene Neigungsjobs; fremde Bäume bleiben unverändert."""
import argparse, copy, hashlib, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'code'))
from tbnb_certify import split_children_tied

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,d): Path(p).write_text(json.dumps(d,indent=2)+'\n')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--index',type=int,required=True)
    ap.add_argument('--class-index',type=int,required=True)
    ap.add_argument('--cut',type=int,required=True)
    ap.add_argument('--tag',required=True)
    ap.add_argument('--high-certificate')
    ap.add_argument('--low-certificate')
    a=ap.parse_args()
    rec=json.load(open('data/focus_open_nodes_census.json'))[a.index]
    snapshot='data/focus_sources/'+rec['source_sha256']+'.json'
    assert sha(snapshot)==rec['source_sha256']
    original=json.load(open(snapshot))['nodes'][rec['id']]['classes']
    assert original==rec['classes']
    split=[a.class_index,'t',a.cut]
    children=split_children_tied(original,split)
    assert len(children)==2
    nodes={'r':dict(id='r',classes=original,status='split',split=split,children=['r.0','r.1'])}
    for j,classes in enumerate(children):
        nid='r.'+str(j)
        cert=a.high_certificate if j==0 else a.low_certificate
        node=dict(id=nid,classes=classes,status='pending')
        if cert:
            node.update(status='closed_exact_geom',certificate=dict(file=cert,sha256=sha(cert)))
        nodes[nid]=node
        # A separate immutable snapshot for each numerical/exact child job.
        source='state/'+a.tag+('_high' if j==0 else '_low')+'_source.json'
        write(source,dict(fam=rec['family'],root='r',nodes={'r':dict(id='r',classes=classes,status='pending')}))
        census=copy.deepcopy(rec)
        census.update(id='r',source=source,source_sha256=sha(source),classes=classes,status='pending')
        write('data/'+a.tag+('_high' if j==0 else '_low')+'_census.json',[census])
    tree=dict(type='tied_partial_subtree_v1',fam=rec['family'],root='r',original_node_id=rec['id'],
              original_source=rec['source'],original_source_sha256=rec['source_sha256'],
              original_source_snapshot=snapshot,nodes=nodes,
              whole_original_node_closed=bool(a.high_certificate and a.low_certificate))
    path='state/tree_'+a.tag+'.json'; write(path,tree)
    print(json.dumps(dict(tree=path,sha256=sha(path),whole_original_node_closed=tree['whole_original_node_closed'])))

if __name__=='__main__': main()
