"""Unabhängige Ablehnungen falscher Enthaltenheits- und Abschlussbehauptungen."""
import copy,json,os,subprocess,time
from pathlib import Path
from profile_monotone_cover import sha
start=time.process_time();source='data/focus_f11c3_generic33_profile33.json';base=json.loads(Path(source).read_text());cases=[]
for kind in ['duplicate_copy','out_of_range','negative_copy','boolean_copy','reversed_map','source_sha','outer_sha','source_classes','source_id','open_outer']:
 d=copy.deepcopy(base)
 if kind=='duplicate_copy':d['copy_map'][1]=d['copy_map'][0]
 elif kind=='out_of_range':d['copy_map'][0]=17
 elif kind=='negative_copy':d['copy_map'][0]=-1
 elif kind=='boolean_copy':d['copy_map'][0]=True
 elif kind=='reversed_map':d['copy_map']=list(reversed(d['copy_map']))
 elif kind=='source_sha':d['original_source_sha256']='0'*64
 elif kind=='outer_sha':d['outer_cover_sha256']='0'*64
 elif kind=='source_classes':d['classes'][0]['k1']=2485
 elif kind=='source_id':d['original_node_id']='nonexistent'
 elif kind=='open_outer':d['outer_cover']='data/focus_f11c3_generic33_base.json';d['outer_cover_sha256']=sha(d['outer_cover'])
 p=Path('data','control_profile_monotone_'+kind+'.json');p.write_text(json.dumps(d,indent=2)+'\n');rec=dict(kind=kind,path=str(p),sha256=sha(p),rejections={})
 for name,argv in [('python',[os.environ['PY'],'tools/profile_monotone_cover.py','--verify',str(p)]),('js',['/opt/homebrew/bin/node','tools/verify_profile_monotone_cover.js',str(p)])]:
  log=Path('logs','control_profile_monotone_'+kind+'_'+name+'.log');r=subprocess.run(argv,stdout=log.open('w'),stderr=subprocess.STDOUT);assert r.returncode!=0,(kind,name,'unzulässig akzeptiert');rec['rejections'][name]=dict(exit_code=r.returncode,log=str(log))
 cases.append(rec)
out=dict(status='PASS_PROFILE_MONOTONE_NEGATIVE_CONTROLS',source=source,source_sha256=sha(source),cases=cases,cpu_parent=time.process_time()-start,scope='Fehlbehauptungen müssen abgelehnt werden; kein neuer Ganzknotenabschluss');Path('data/profile_monotone_negative_controls.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
