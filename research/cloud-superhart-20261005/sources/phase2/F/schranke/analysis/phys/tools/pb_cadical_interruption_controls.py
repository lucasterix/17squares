"""Unabhängige vollständige Referenz gegen direkte Ressourcenpropagation."""
import json,itertools,random,time
from pathlib import Path
from local_pb_cadical import LocalPBSolver
from conditional_core_capacity import sha
rng=random.Random(1717);start=time.process_time();cases=0;cover_count=0
for case in range(100):
    n=8;rows=[([rng.randrange(0,15) for _ in range(n)],rng.randrange(0,40)) for _ in range(3)]
    src=Path('data/pb_control_rows.txt');lines=[str(n)+' '+str(len(rows))]
    for costs,B in rows:
        ids=[(i+1,v) for i,v in enumerate(costs) if v];lines.append(str(B)+' '+str(len(ids)));lines.extend(str(i)+' '+str(v) for i,v in ids)
    src.write_text('\n'.join(lines)+'\n');clauses=[]
    for _ in range(rng.randrange(2,12)):
        ids=rng.sample(range(1,n+1),rng.randrange(1,4));clauses.append([v if rng.randrange(2) else -v for v in ids])
    cnf=Path('data/pb_control.cnf');cnf.write_text('p cnf '+str(n)+' '+str(len(clauses))+'\n'+'\n'.join(' '.join(map(str,c))+' 0' for c in clauses)+'\n');journal=Path('data/pb_control_cover_journal.txt');s=LocalPBSolver(cnf,src,journal)
    for stage in range(5):
        if stage:
            ids=rng.sample(range(1,n+1),rng.randrange(1,4));new=[v if rng.randrange(2) else -v for v in ids];clauses.append(new);s.add([' '.join(map(str,new))+' 0'])
        solutions=[bits for bits in itertools.product([0,1],repeat=n) if all(any(bool(bits[abs(v)-1])==(v>0) for v in c) for c in clauses) and all(sum(a*b for a,b in zip(costs,bits))<=B for costs,B in rows)]
        early=s.solve(0.000001);assert early in [0,10,20];code=s.solve(1);assert code==(10 if solutions else 20),(case,stage,code,len(solutions))
        if code==10:
            v=tuple(s.values(n));assert v in solutions,(case,stage,v)
        cases+=1
    s.close()
    for line in journal.open():
        r,*ids=map(int,line.split());assert ids[-1]==0;ids=ids[:-1];assert 0<=r<len(rows) and ids==sorted(set(ids)) and all(1<=i<=n for i in ids);costs,B=rows[r];assert sum(costs[i-1] for i in ids)>B;cover_count+=1
out=dict(status='PASS_EXHAUSTIVE_DIRECT_WEIGHT_PROPAGATION_AND_COVERS',cases=cases,interruption_trials=cases,covers=cover_count,cpu=time.process_time()-start,wrapper_sha256=sha('tools/cadical_pb.cpp'),build_report_sha256=sha('data/build_pb_cadical.json'),no_geometric_claim=True);Path('data/pb_cadical_interruption_controls.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
