"""Gewöhnlicher t-Teilbaum für ein geschlossenes Profil; Geschwister bleiben OFFEN.

--build INDEX STATE erzeugt den Teilbaum. Prüfung bindet die Blattklassen an
die exakt geprüften Zertifikate, prüft Hashes und benutzt tbnb_certify.replay.
Ein partieller Baum wird ausdrücklich niemals als vollständiger Abschluss gemeldet.
"""
import argparse,hashlib,json,os,pickle,sys
from fractions import Fraction as F
from pathlib import Path
S=Path(os.environ['S']);sys.path.insert(0,str(S/'code'))
import tbnb_certify as tc
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def geom(c):return tuple(F(v) for v in c['box']),c['k0'],c['k1'],c['n']
def build(index,state):
 state=Path(state).resolve();p=json.load(open(S/'data/remote_preflight_snapshot.json'))['pilots'][index];st=pickle.load(open(state,'rb'));target=st['classes'];nodes={'r':dict(id='r',classes=p['classes'],status='pending')};current='r'
 for orig in p['classes']:
  ts=[c for c in target if c['name'].split('.b')[0].split('.p')[0]==orig['name']]
  assert sum(c['n'] for c in ts)==orig['n'],orig['name']
  cuts=sorted({k for c in ts for k in (c['k0'],c['k1']) if orig['k0']<k<orig['k1']});lo=orig['k0']
  for cut in cuts:
   cls=nodes[current]['classes'];found=[i for i,c in enumerate(cls) if c['name']==orig['name'] and c['k0']==lo and c['k1']==orig['k1']]
   if not found:assert not any(c['n'] and c['k0']>=lo for c in ts);break
   i=found[0];left=sum(c['n'] for c in ts if lo<=c['k0'] and c['k1']<=cut);spl=[i,'t',cut];children=tc.split_children_tied(cls,spl);nodes[current].update(status='split',split=spl,children=[current+'.'+str(j) for j in range(len(children))])
   for j,ch in enumerate(children):
    cid=current+'.'+str(j);nodes[cid]=dict(id=cid,classes=ch,status='pending')
   current=current+'.'+str(left);lo=cut
 assert sorted(map(geom,nodes[current]['classes']))==sorted(geom(c) for c in target if c['n'])
 base=Path(state).stem;cert=S/'certs'/f'{base}_cert.json';py=S/'certs'/f'{base}_verify.json';js=S/'certs'/f'{base}_js_out.json';jin=S/'certs'/f'{base}_cert_js.json'
 nodes[current].update(status='excluded',cert=str(cert.relative_to(S)),cert_sha256=sha(cert),python=str(py.relative_to(S)),js=str(js.relative_to(S)),js_input=str(jin.relative_to(S)))
 doc=dict(evidence='PARTIELLER_EXAKTER_TEILBAUM',fam=p['fam'],source_node=p['node'],source_tree=p['tree'],source_tree_sha256=p['tree_sha256'],root_classes=p['classes'],nodes=nodes,closed_profile=current,state=str(Path(state).relative_to(S)))
 out=S/'data'/f'partial_{base}.json';out.write_text(json.dumps(doc,indent=2,default=str));return out
def verify(path):
 d=json.load(open(path));nodes=d['nodes'];assert tc.norm(nodes['r']['classes'])==tc.norm(d['root_classes']);results={nid:dict(id=nid,status=n['status'],**({'split':n['split']} if n['status']=='split' else {})) for nid,n in nodes.items() if n['status']!='pending'};leaves,opened=tc.replay({},nodes,results,partial=True);chain=tc.full_chain();verified=[]
 for nid in leaves:
  n=nodes[nid];assert n['status']=='excluded';cert=S/n['cert'];assert sha(cert)==n['cert_sha256'];c=json.load(open(cert));v=json.load(open(S/n['python']));j=json.load(open(S/n['js']));jin=S/n['js_input']
  assert v['status']==j['status']=='PASS';assert v['certificate_sha256']==sha(cert);assert j['certificate_sha256']==sha(jin);assert int(j['surplus'])==v['surplus'] and [int(x) for x in j['class_minima']]==[x['gamma'] for x in v['classes']]
  cjs=json.load(open(jin));assert cjs==dict(c,normalized_target=c['target'])
  left=sorted((tuple(F(v) for v in cl['box']),F(chain[cl['k0']][0]),F(chain[cl['k1']-1][1]),cl['n']) for cl in n['classes'])
  right=sorted((tuple(F(v) for v in cl['box']),F(cl['chain_start']),F(cl['chain_end']),num) for cl,num in zip(c['classes'],c['profile']) if num)
  assert left==right,'certificate classes differ from replayed leaf';verified.append(dict(id=nid,cert=n['cert'],sha256=n['cert_sha256'],surplus=v['surplus']))
 rep=dict(status='PASS_PARTIAL_REPLAY_AND_LEAF_BINDING',source_node=d['source_node'],fam=d['fam'],closed_leaves=len(verified),open_front=len(opened),full_node_closed=not opened,verified=verified,open_nodes=opened,tree_sha256=sha(path));out=Path(path).with_name(Path(path).stem+'_replay.json');out.write_text(json.dumps(rep,indent=2));print(json.dumps(rep));return rep
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--build',type=int);ap.add_argument('--state');ap.add_argument('--verify');a=ap.parse_args();path=build(a.build,a.state) if a.build is not None else a.verify;verify(path)
