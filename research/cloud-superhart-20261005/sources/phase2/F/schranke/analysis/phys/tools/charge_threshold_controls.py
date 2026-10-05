"""Die existentiell vollständige sequentielle Zählsemantik exhaustiv prüfen."""
import itertools,json,time
from pathlib import Path
from pose_sat_encode import Encoder
from extend_charge_thresholds import sequential
from local_cadical import LocalSolver
from conditional_core_capacity import sha
start=time.process_time();cases=0
body=Path('data/threshold_control.body');cnf=Path('data/threshold_control.cnf')
for n in range(1,8):
    for k in range(n+1):
        e=Encoder(body,n);sequential(e,list(range(1,n+1)),k);e.f.close();text=body.read_text()
        for bits in itertools.product([0,1],repeat=n):
            units='\n'.join(str(i+1 if bits[i] else -i-1)+' 0' for i in range(n))
            cnf.write_text('p cnf '+str(e.variables)+' '+str(e.clauses+n)+'\n'+text+units+'\n');s=LocalSolver(cnf);code=s.solve(1);assert code==(10 if sum(bits)<=k else 20),(n,k,bits,code)
            if code==10:
                values=s.values(e.variables);assert all(any(bool(values[abs(int(v))-1])==(int(v)>0) for v in line.split()[:-1]) for line in (text+units+'\n').splitlines())
            s.close();cases+=1
out=dict(status='PASS_EXHAUSTIVE_SEQUENTIAL_THRESHOLD_CNF',cases=cases,cpu=time.process_time()-start,encoder_sha256=sha('tools/extend_charge_thresholds.py'),no_geometric_claim=True);Path('data/charge_threshold_controls.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
