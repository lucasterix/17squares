"""Teil-Überdeckung durch ein exakt geprüftes Mehrprofil-Gewicht.

Ausgegeben werden alle strikt ausgeschlossenen Zählindizes dieser Bandpartition.
Außerhalb dieser Liste bleibt der Elternknoten OFFEN. Vollständige Überdeckung
wird nur bei tatsächlich leerer Restmenge ausgewiesen.
"""
import argparse,hashlib,json,math,os,pickle,sys,time
from fractions import Fraction as F
from pathlib import Path
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from count_cover import comps
import tbnb_certify as tc
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('index',type=int);ap.add_argument('state');a=ap.parse_args();cpu=time.process_time();pilot=json.load(open(S/'data/remote_preflight_snapshot.json'))['pilots'][a.index];st=pickle.load(open(a.state,'rb'));base=Path(a.state).stem;cert=S/'certs'/f'{base}_cert.json';py=S/'certs'/f'{base}_verify.json';jin=S/'certs'/f'{base}_cert_js.json';js=S/'certs'/f'{base}_js_out.json';c=json.load(open(cert));v=json.load(open(py));j=json.load(open(js));assert v['status']==j['status']=='PASS';assert v['certificate_sha256']==sha(cert);assert j['certificate_sha256']==sha(jin);gamma=[x['gamma'] for x in v['classes']];assert gamma==[int(x) for x in j['class_minima']] and v['surplus']==int(j['surplus']);assert json.load(open(jin))==dict(c,normalized_target=c['target']);chain=tc.full_chain();groups=[]
for orig in pilot['classes']:
 g=[i for i,cl in enumerate(st['classes']) if cl['name'].split('.b')[0].split('.p')[0]==orig['name']];g.sort(key=lambda i:st['classes'][i]['k0']);assert g;cursor=orig['k0']
 for i in g:
  cl=st['classes'][i];cc=c['classes'][i];assert cl['k0']==cursor and tuple(map(F,cl['box']))==tuple(map(F,orig['box']));assert tuple(map(F,cc['box']))==tuple(map(F,orig['box']));assert F(cc['chain_start'])==chain[cl['k0']][0] and F(cc['chain_end'])==chain[cl['k1']-1][1];cursor=cl['k1']
 assert cursor==orig['k1'];groups.append(g)
assert sorted(i for g in groups for i in g)==list(range(len(st['classes'])));M=c['budget_units'];assert M==v['budget_units'] and all(type(g) is int and 0<=g<=M for g in gamma);assert 17*M<2**63
per=[np.array(list(comps(cl['n'],len(g))),dtype=np.int64) for cl,g in zip(pilot['classes'],groups)];V=math.prod(map(len,per));tot=np.zeros(1,dtype=np.int64)
for cp,g in zip(per,groups):tot=(tot[:,None]+(cp@np.array(gamma,dtype=np.int64)[g])[None,:]).ravel()
indices=np.flatnonzero(tot>M).tolist();doc=dict(type='partial_multi_profile_cover_v1',evidence='VERIFIZIERT-EXAKT',fam=pilot['fam'],source_node=pilot['node'],parent_classes=pilot['classes'],band_classes=st['classes'],groups=groups,enumeration='compositions_lex_first_coordinate_ascending; parent groups in recorded order; last group fastest',V=V,covered_indices=indices,covered=len(indices),remaining=V-len(indices),full_node_closed=len(indices)==V,certificate=str(cert.relative_to(S)),certificate_sha256=sha(cert),python=str(py.relative_to(S)),js_input=str(jin.relative_to(S)),js_input_sha256=sha(jin),js=str(js.relative_to(S)),gamma=gamma,budget_units=M,min_claimed_surplus=int((tot[np.array(indices,dtype=int)]-M).min()) if indices else None,cpu=time.process_time()-cpu)
doc.update(pilot_index=a.index,source_snapshot='data/remote_preflight_snapshot.json',source_snapshot_sha256=sha(S/'data/remote_preflight_snapshot.json'),source_tree_sha256=pilot['tree_sha256'])
out=S/'data'/f'{base}_multi_profile.json';out.write_text(json.dumps(doc,indent=2));print(json.dumps({k:x for k,x in doc.items() if k not in ('covered_indices','parent_classes','band_classes','groups','gamma')}))
