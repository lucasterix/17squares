"""NUMERISCH: teure ganze Geometriekörper aus einem UNSAT-Suchdeck entfernen.

Nur die beiden frischen vollständigen Prüfer dürfen den Abschluss bestätigen.
"""
import argparse,json,time
from pathlib import Path
from verify_tied_projection_cover import reconstruct
from local_cadical import LocalSolver
from axis_pair_normalform import sha

def main():
 ap=argparse.ArgumentParser();ap.add_argument('cover');ap.add_argument('--tag',required=True);ap.add_argument('--budget',type=float,default=120);a=ap.parse_args();start=time.process_time();d=json.loads(Path(a.cover).read_text());src=json.loads(Path(d['domains']).read_text());raw,slots,origin,_=reconstruct(src,d);rank=[src['copy_order'].index(g) for g in range(8)];same={p:s for s,ps in enumerate(slots) for p in ps};base=[]
 for ids in slots:
  base.append([i+1 for i in ids]);base.extend([-i-1,-j-1] for i in ids for j in ids if i<j)
 base.append([slots[0][0]+1])
 for s in range(1,len(slots)):
  if origin[slots[s][0]][0]==origin[slots[s-1][0]][0]:base.extend([-p-1,-q-1] for p in slots[s-1] for q in slots[s] if rank[origin[p][2]]>rank[origin[q][2]])
 base.extend([-i-1,-j-1] for i,j in [p['pair'] for p in json.loads(Path(d['pairs']).read_text())['pairs']]+d['disk_pairs'])
 def clause(c):
  if c['kind'] in ['poly_box_product','poly_d4_box_product']:return [p+1 for group in c['groups'] for p in slots[same[group[0]]] if p not in group]
  return [-p-1 for p in (c['proof']['poses'] if c['kind'] in ['chain','joint'] else c['poses'])]
 rows=[clause(c) for c in d['cards']];groups={}
 for k,c in enumerate(d['cards']):
  if 'path' in c:groups.setdefault(c['path'],[]).append(k)
 costs={}
 for path in groups:
  g=json.loads(Path(path).read_text());b=json.loads(Path(g.get('polynomial_certificate',path)).read_text());costs[path]=b.get('closed_leaves',1)*len(groups[path])**0.1
 active=set(range(len(rows)));steps=[];cnf=Path('state',a.tag+'_current.cnf')
 def test(indices):
  clauses=base+[rows[k] for k in sorted(indices)];cnf.write_text(f'p cnf {len(raw)} {len(clauses)}\n'+'\n'.join(' '.join(map(str,c))+' 0' for c in clauses)+'\n');s=LocalSolver(cnf);code=s.solve(5);s.close();return code
 assert test(active)==20,'Ausgangsdeck nicht vollständig UNSAT'
 for path in sorted(groups,key=lambda p:(-costs[p],p)):
  if time.process_time()-start>a.budget:break
  trial=active-set(groups[path]);code=test(trial);deleted=code==20
  if deleted:active=trial
  rec=dict(path=path,cards=len(groups[path]),deleted=deleted,solver_code=code,cost=costs[path]);steps.append(rec);print(json.dumps(rec),flush=True)
 assert test(active)==20
 out=dict(d,cards=[d['cards'][k] for k in sorted(active)],status='UNVERIFIED_FINITE_UNSAT',whole_node_closed_python=False,whole_node_verified_exact=False,unclosed=None,compression=dict(source=a.cover,source_sha256=sha(a.cover),steps=steps),cpu=time.process_time()-start);p=Path('data',a.tag+'.json');p.write_text(json.dumps(out,indent=2)+'\n');print('RESULT '+json.dumps(dict(path=str(p),cards=len(out['cards']),geometry_files=len({c['path'] for c in out['cards'] if 'path' in c}),cpu=out['cpu'])))
if __name__=='__main__':main()
