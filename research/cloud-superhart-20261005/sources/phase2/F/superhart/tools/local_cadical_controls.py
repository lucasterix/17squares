"""Exhaustiver Referenzcheck für Lesen, Solve und inkrementelles Add."""
import itertools,json,random,time
from pathlib import Path
from local_cadical import LocalSolver
from conditional_core_capacity import sha
rng=random.Random(17);start=time.process_time();cases=0;history=[]
for case in range(40):
    n=8;clauses=[]
    for _ in range(rng.randrange(6,25)):
        ids=rng.sample(range(1,n+1),rng.randrange(1,5));clauses.append([v if rng.randrange(2) else -v for v in ids])
    p=Path('data/local_cadical_control.cnf');p.write_text('p cnf '+str(n)+' '+str(len(clauses))+'\n'+'\n'.join(' '.join(map(str,c))+' 0' for c in clauses)+'\n');s=LocalSolver(p)
    for stage in range(6):
        # Erst nach einem Solveraufruf neue Variablen einführen, einschließlich
        # einer vorzeichenbehafteten binären Verknüpfung zur alten Formel.
        if stage==3:
            n+=1;new=[[n,1],[-n,-1]]
        elif stage:
            ids=rng.sample(range(1,n+1),rng.randrange(1,4));new=[[v if rng.randrange(2) else -v for v in ids]]
        else:new=[]
        if new:
            clauses.extend(new);s.add([' '.join(map(str,c))+' 0' for c in new])
        sat=any(all(any(bool(bits[abs(v)-1])==(v>0) for v in c) for c in clauses) for bits in itertools.product([0,1],repeat=n))
        code=s.solve(1);assert code==(10 if sat else 20),(case,stage,code,sat)
        if code==10:
            vals=s.values(n);assert all(any(bool(vals[abs(v)-1])==(v>0) for v in c) for c in clauses)
        history.append(dict(case=case,stage=stage,n=n,status=code));cases+=1
    s.close()
out=dict(status='PASS_EXHAUSTIVE_LOCAL_INCREMENTAL_SOLVER_CONTROLS',cases=cases,source='tools/local_cadical.py',source_sha256=sha('tools/local_cadical.py'),wrapper_sha256=sha('tools/cadical_local.cpp'),build_report_sha256=sha('data/build_local_cadical.json'),cpu=time.process_time()-start,history=history,whole_test_node_closed=False)
Path('data/local_cadical_controls.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='history'}))
