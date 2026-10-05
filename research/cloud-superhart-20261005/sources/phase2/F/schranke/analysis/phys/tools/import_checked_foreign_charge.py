"""Read-only Übernahme vorhandener exakter Ladungsblätter, keine LP-Rechnung.

Die ursprünglichen vollständigen Minima-Replays werden hashgebunden übernommen.
Klassenbindung, Berichtsübereinstimmung und gewöhnlicher Baum werden frisch
geprüft. Diese Blätter sind frühere Abschlüsse der anderen Sitzung.
"""
import json,hashlib,os,sys,subprocess
from pathlib import Path
sys.path[:0]=[str(Path(os.environ['S'])/'tools'),str(Path(os.environ['S'])/'code')]
from charge_profile_subtree import verify
import tbnb_certify as tc
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    audit=json.loads(Path('data/foreign_charge_cert_readonly_audit.json').read_text());front=json.loads(Path('data/focus_front_snapshot_pre_empty.json').read_text());records=[];skipped=[]
    for item in audit['records']:
        if item['ok'] is not True:continue
        stem=item['stem'];cp=stem+'_cert.json';jp=stem+'_cert_js.json';pp=stem+'_verify.json';op=stem+'_js_out.json'
        c=json.loads(Path(cp).read_text());p=json.loads(Path(pp).read_text());j=json.loads(Path(op).read_text());ji=json.loads(Path(jp).read_text())
        if p.get('certificate_sha256')!=sha(cp):skipped.append(dict(id=item['id'],reason='Python-Eingabehash fehlt oder weicht ab'));continue
        assert p['status']==j['status']=='PASS' and j['certificate_sha256']==sha(jp)
        assert ji.pop('normalized_target')==c['target'] and ji==c
        source=Path(item['source']);data=json.loads(source.read_text());classes=data['nodes'][item['id']]['classes'];r=front[item['index']];assert tc.norm(classes)==tc.norm(r['classes'])
        digest=sha(cp);own='certs/imported_charge_'+digest[:20]
        copies={}
        for name,original in [('file',cp),('js_input',jp),('python_report',pp),('js_report',op)]:
            suffix={'file':'_cert.json','js_input':'_cert_js.json','python_report':'_verify.json','js_report':'_js_out.json'}[name];path=Path(own+suffix)
            if path.exists():assert sha(path)==sha(original)
            else:path.write_bytes(Path(original).read_bytes())
            copies[name]=str(path)
        snapshot=Path('data/focus_sources',sha(source)+'.json')
        if not snapshot.exists():snapshot.write_bytes(source.read_bytes())
        tree=dict(type='tied_partial_subtree_v1',fam=item['family'],root='r',original_node_id=item['id'],original_source=str(source),original_source_sha256=sha(source),original_source_snapshot=str(snapshot),nodes={'r':dict(id='r',classes=classes,status='excluded_lp',certificate=dict(**copies,sha256=digest))},whole_original_node_closed=True,verification_origin='historische exakte Python-/JS-Minima-Replays der anderen Sitzung; Bindung frisch geprüft')
        path=Path('state','tree_imported_charge_'+digest[:20]+'.json');path.write_text(json.dumps(tree,indent=2)+'\n');report=verify(str(path))
        run=subprocess.run(['/opt/homebrew/bin/node','tools/verify_charge_profile_subtree.js',str(path)],capture_output=True,text=True);assert run.returncode==0,run.stderr
        js=json.loads(run.stdout);assert int(js['surplus'])==report['surplus'] and js['tree_sha256']==report['tree_sha256']
        records.append(dict(family=item['family'],original_node_id=item['id'],tree=str(path),tree_sha256=sha(path),certificate=copies['file'],certificate_sha256=digest,python_report=copies['python_report'],js_report=copies['js_report'],python_replay=str(path.with_name(path.stem+'_python_replay.json')),js_replay=str(path.with_name(path.stem+'_js_replay.json')),source_certificate=cp,source_certificate_sha256=digest,surplus=report['surplus'],counted_as_new_result=False))
    out=dict(type='checked_imported_charge_subtrees_v1',verification='historische Minima-Replays hashgebunden; frische unabhängige Klassen-/Baumbindung',records=records,skipped=skipped,whole_roots_closed=False);Path('data/imported_charge_subtrees.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(imported=len(records),skipped=len(skipped))))
if __name__=='__main__':main()
