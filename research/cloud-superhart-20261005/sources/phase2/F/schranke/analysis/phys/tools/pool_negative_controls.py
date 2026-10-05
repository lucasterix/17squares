"""Negativkontrollen des neuen Vertrauenspfads; nur eigene Testdateien ändern."""
import copy,json,os,subprocess,time
from pathlib import Path
S=Path(os.environ['S']);src=S/'data/f10_c3_AP0_robust_multi_profile.json';base=json.load(open(src));out=S/'data/negative_controls';out.mkdir(exist_ok=True);cases={}
d=copy.deepcopy(base);d['covered_indices'].pop(0);cases['missing_vector']=d
d=copy.deepcopy(base);existing=set(d['covered_indices']);d['covered_indices'].append(next(i for i in range(d['V']) if i not in existing));d['covered_indices'].sort();cases['false_exclusion']=d
d=copy.deepcopy(base);d['gamma'][0]+=1;cases['modified_minimum']=d
d=copy.deepcopy(base);d['band_classes'][d['groups'][0][0]]['k1']-=1;cases['modified_band_boundary']=d
d=copy.deepcopy(base);d['certificate_sha256']='0'*64;cases['modified_hash']=d
d=copy.deepcopy(base);d['full_node_closed']=True;cases['false_parent_closure']=d
d=copy.deepcopy(base);d['parent_classes'][0]['n']+=1;cases['modified_parent_count']=d
d=copy.deepcopy(base);d['parent_classes'][0]['n']+=1;d['parent_classes'][1]['n']-=1;cases['modified_count_with_total_17']=d
reports=[]
for name,d in cases.items():
 p=out/(name+'.json');p.write_text(json.dumps(d));r=subprocess.run(['node',str(S/'tools/verify_pool_leaf.js'),str(p)],capture_output=True,text=True,cwd=S);assert r.returncode!=0,name;reports.append(dict(case=name,status='REJECTED_AS_REQUIRED',exit=r.returncode,reason=next((x for x in r.stderr.splitlines() if x.startswith('Error:')),r.stderr[-200:])))
# Zusätzlich testet der JS-Prüfer bei jedem Start die echte strenge Bedingung an Marge 0.
(S/'data/pool_negative_controls.json').write_text(json.dumps(reports,indent=2));print(json.dumps(reports))
