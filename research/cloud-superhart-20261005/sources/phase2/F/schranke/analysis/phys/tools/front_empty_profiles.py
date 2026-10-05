"""Gewöhnliche Leerblätter mit bewiesener rationaler Wandhülle.

h(t)-m hat nach positivem Nennerausgleich den konkaven Zähler
1-2m+2t-(1+2m)t². Nichtnegative Bandendwerte liefern h(t)>=m.
"""
import json,hashlib,os,sys
from fractions import Fraction as Q
from pathlib import Path
sys.path[:0]=[str(Path(os.environ['S'])/'code')]
from tbnb_certify import replay,T,THI
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def witness(c):
    assert c['n']>0 and 0<=c['k0']<c['k1']<=2486 and c.get('signs',[1])==[1]
    lo=Q(c['k0'],6000);hi=min(Q(c['k1'],6000),THI)
    h=lambda t:(1-t*t+2*t)/(2*(1+t*t));m=min(h(lo),h(hi));b=list(map(Q,c['box']))
    assert 0<=m and all(1-2*m+2*t-(1+2*m)*t*t>=0 for t in [lo,hi])
    if max(m,b[0])>min(T-m,b[1]) or max(m,b[2])>min(T-m,b[3]):return dict(lo=str(lo),hi=str(hi),minimum_height=str(m))
def main():
    source=Path('data/focus_complete_rest_front_census.json');snapshot=Path('data/focus_front_snapshot_pre_empty.json');snapshot.write_bytes(source.read_bytes());front=json.loads(snapshot.read_text());records=[]
    for i,r in enumerate(front):
        assert sum(c['n'] for c in r['classes'])==17
        for k,c in enumerate(r['classes']):
            w=witness(c)
            if w is None:continue
            cert=dict(type='wall_box_empty_profile_v1',T=str(T),classes=r['classes'],class_index=k,witness=w,source_census=str(snapshot),source_census_sha256=sha(snapshot),source_index=i,family=r['family'],original_node_id=r['id'])
            path=Path('certs','front_empty_'+str(i)+'.json');path.write_text(json.dumps(cert,indent=2)+'\n')
            tree=dict(type='tied_partial_subtree_v1',fam=r['family'],root='r',original_node_id=r['id'],original_source_census=str(snapshot),original_source_sha256=sha(snapshot),original_source_index=i,nodes={'r':dict(id='r',classes=r['classes'],status='empty',certificate=dict(file=str(path),sha256=sha(path)))},whole_original_node_closed=True)
            tp=Path('state','tree_front_empty_'+str(i)+'.json');tp.write_text(json.dumps(tree,indent=2)+'\n')
            leaves,op=replay(dict(classes=r['classes']),tree['nodes'],{'r':dict(id='r',status='empty')},partial=True);assert leaves==['r'] and not op
            records.append(dict(index=i,family=r['family'],original_node_id=r['id'],certificate=str(path),certificate_sha256=sha(path),tree=str(tp),tree_sha256=sha(tp),source_statuses=r['source_statuses']))
            break
    batch=dict(type='exact_wall_empty_front_batch_v1',T=str(T),source_census=str(snapshot),source_census_sha256=sha(snapshot),records=records,whole_roots_closed=False)
    path=Path('data/front_empty_batch.json');path.write_text(json.dumps(batch,indent=2)+'\n');out=dict(status='PASS_EXACT_EMPTY_PROFILE_BATCH',batch_sha256=sha(path),profiles=len(records),structure_replay='tbnb_certify.replay PASS',whole_roots_closed=False)
    Path('data/front_empty_batch_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
