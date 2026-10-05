"""Gewöhnliches Ladungsblatt: exakte Berichte binden und Baum nachspielen.

Die Klassenminima berechnen verify_classprofile_rules.py und verify_box.js.
Dieser Adapter ersetzt diese Prüfer nicht; er bindet ihre übereinstimmenden,
hashgeprüften Berichte an die ursprünglichen Klassen und den Einblattbaum.
"""
import argparse,hashlib,json,os,sys
from pathlib import Path
from fractions import Fraction as Q
sys.path[:0]=[str(Path(os.environ['S'])/'code')]
from tbnb_certify import replay,T,THI
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify(path):
    tree=json.loads(Path(path).read_text());node=tree['nodes']['r'];binding=node['certificate']
    assert tree['type']=='tied_partial_subtree_v1' and node['status']=='excluded_lp'
    assert sha(tree['original_source_snapshot'])==tree['original_source_sha256']
    assert json.loads(Path(tree['original_source_snapshot']).read_text())['nodes'][tree['original_node_id']]['classes']==node['classes']
    assert sha(binding['file'])==binding['sha256']
    cert=json.loads(Path(binding['file']).read_text());p=json.loads(Path(binding['python_report']).read_text());j=json.loads(Path(binding['js_report']).read_text());ji=json.loads(Path(binding['js_input']).read_text())
    if any(key+'_sha256' in binding for key in ['python_report','js_report','js_input']):
        for key in ['python_report','js_report','js_input']:
            assert sha(binding[key])==binding[key+'_sha256'],'native report/input SHA binding'
    assert p['status']==j['status']=='PASS' and p['certificate_sha256']==binding['sha256'] and j['certificate_sha256']==sha(binding['js_input'])
    assert ji['normalized_target']==cert['target']
    del ji['normalized_target'];assert ji==cert
    assert Q(cert['target'])==T
    assert p['surplus']==int(j['surplus'])>0 and [r['gamma'] for r in p['classes']]==[int(v) for v in j['class_minima']]
    want=sorted((tuple(str(Q(v)) for v in c['box']),str(Q(c['k0'],6000)),str(min(Q(c['k1'],6000),THI)),c['n']) for c in node['classes'])
    got=sorted((tuple(str(Q(v)) for v in c['box']),str(Q(c['chain_start'])),str(Q(c['chain_end'])),n) for c,n in zip(cert['classes'],cert['profile']))
    assert want==got and sum(cert['profile'])==17
    total=sum(n*c['gamma'] for n,c in zip(cert['profile'],p['classes']))
    assert total==p['sum_n_gamma']==int(j['sum_n_gamma'])
    assert cert['budget_units']==p['budget_units']==int(j['budget_units'])
    assert total-cert['budget_units']==p['surplus']==int(j['surplus'])>0
    assert len(tree['nodes'])==1 and node['id']=='r'
    leaves,opened=replay(dict(classes=node['classes']),tree['nodes'],{'r':dict(id='r',status='excluded_lp')},partial=True)
    assert leaves==['r'] and not opened and tree['whole_original_node_closed']
    out=dict(status='PASS_BOUND_ORDINARY_EXACT_CHARGE_SUBTREE',tree_sha256=sha(path),original_node_id=tree['original_node_id'],whole_original_node_closed=True,whole_root_closed=False,certificate_sha256=binding['sha256'],python_report_sha256=sha(binding['python_report']),js_report_sha256=sha(binding['js_report']),surplus=p['surplus'],structure_replay='tbnb_certify.replay PASS',verification_mode='Bindung zuvor unabhängig exakt berechneter Klassenminima; keine erneute Minima-Berechnung')
    Path(path).with_name(Path(path).stem+'_python_replay.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--index',type=int);ap.add_argument('--verify');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.verify)));return
    r=json.loads(Path('data/focus_open_nodes_census.json').read_text())[a.index]
    snapshot=Path('data/focus_sources',r['source_sha256']+'.json')
    if not snapshot.exists():assert sha(r['source'])==r['source_sha256'];snapshot.write_bytes(Path(r['source']).read_bytes())
    stem='certs/reuse_weight_'+str(a.index)
    cert=dict(file=stem+'_cert.json',sha256=sha(stem+'_cert.json'),python_report=stem+'_verify.json',js_input=stem+'_cert_js.json',js_report=stem+'_js_out.json')
    for key in ['python_report','js_report','js_input']:cert[key+'_sha256']=sha(cert[key])
    tree=dict(type='tied_partial_subtree_v1',fam=r['family'],root='r',original_node_id=r['id'],original_source=r['source'],original_source_sha256=r['source_sha256'],original_source_snapshot=str(snapshot),nodes={'r':dict(id='r',classes=r['classes'],status='excluded_lp',certificate=cert)},whole_original_node_closed=True)
    path=Path('state','tree_reuse_weight_'+str(a.index)+'.json');path.write_text(json.dumps(tree,indent=2)+'\n');print(json.dumps(verify(path)))
if __name__=='__main__':main()
