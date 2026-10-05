"""Gewöhnliche t-Teilungen an analytisch erzwungenen Wandwinkelgrenzen.

Jedes Zählkind mit einem Quadrat im oberen Band ist exakt wand-leer.
Nur das Kind mit allen Quadraten im unteren Band bleibt pending.
Keine neue Teilungs- oder Blattsemantik wird benötigt.
"""
import argparse,json,hashlib,os,sys
from pathlib import Path
from fractions import Fraction as Q
S=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(S/'code'),str(S/'tools')]
from tbnb_certify import T,split_children_tied,replay
from front_empty_profiles import witness

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def generate(index,tag):
    r=json.loads((S/'data/focus_open_nodes_census.json').read_text())[index]
    snapshot=S/'data/focus_sources'/f"{r['source_sha256']}.json"
    if not snapshot.exists():assert sha(r['source'])==r['source_sha256'];snapshot.write_bytes(Path(r['source']).read_bytes())
    assert sha(snapshot)==r['source_sha256']
    classes=json.loads(json.dumps(r['classes']));nodes={};results={};current='r';steps=[]
    while True:
        candidate=None
        for i,c in enumerate(classes):
            if c['n']<=0:continue
            b=list(map(Q,c['box']));H=min(b[1],T-b[0],b[3],T-b[2])
            p=lambda t:1-2*H+2*t-(1+2*H)*t*t
            if p(Q(1,2))<=0:continue
            for k in range(max(1,c['k0']+1),min(3000,c['k1'])):
                if p(Q(k,6000))>0:
                    candidate=(i,k);break
            if candidate:break
        if candidate is None:break
        i,k=candidate;split=[i,'t',k];children=split_children_tied(classes,split)
        node=dict(id=current,classes=classes,status='split',split=split,children=[current+'.'+str(j) for j in range(len(children))])
        nodes[current]=node;results[current]=dict(id=current,status='split',split=split)
        pending=[]
        for j,cl in enumerate(children):
            cl=json.loads(json.dumps(cl,default=str));nid=current+'.'+str(j)
            proof=next((dict(class_index=q,**witness(c)) for q,c in enumerate(cl) if witness(c) is not None),None)
            if proof is None:pending.append((nid,cl))
            else:nodes[nid]=dict(id=nid,classes=cl,status='empty',wall_empty_proof=proof);results[nid]=dict(id=nid,status='empty')
        assert len(pending)==1,'Keine eindeutige nichtleere Restverteilung'
        steps.append(dict(node=current,split=split,closed_children=[n for n in node['children'] if n!=pending[0][0]],remaining=pending[0][0]))
        current,classes=pending[0]
    assert steps
    nodes[current]=dict(id=current,classes=classes,status='pending')
    tree=dict(type='tied_partial_subtree_v1',fam=r['family'],root='r',original_node_id=r['id'],original_source=r['source'],
              original_source_snapshot=str(snapshot.relative_to(S)),original_source_sha256=r['source_sha256'],nodes=nodes,whole_original_node_closed=False)
    closed,opened=replay(dict(classes=r['classes']),nodes,results,partial=True);assert opened==[current]
    path=S/'state'/f'tree_{tag}.json';path.write_text(json.dumps(tree,indent=2)+'\n')
    cp=S/'data'/f'{tag}_classes.json';cp.write_text(json.dumps(classes,indent=2)+'\n')
    rec=dict(type='ordinary_wall_angle_cap_partition_search_record_v1',census_index=index,tree=str(path.relative_to(S)),tree_sha256=sha(path),
             original_node_id=r['id'],source_sha256=r['source_sha256'],steps=steps,closed_empty_leaves=len(closed),
             remaining_node=current,remaining_classes=str(cp.relative_to(S)),remaining_classes_sha256=sha(cp),whole_original_node_closed=False)
    (S/'data'/f'{tag}_record.json').write_text(json.dumps(rec,indent=2)+'\n');return rec

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--index',type=int,required=True);ap.add_argument('--tag',required=True);a=ap.parse_args()
    print(json.dumps(generate(a.index,a.tag)))
