"""One fresh WB95 run. No checkpoint/resume inputs, downloads or old outputs."""
import hashlib, json, os, resource, signal, sys, time, types
from fractions import Fraction as F
from pathlib import Path

BASE = Path(__file__).resolve().parent
BINS = [(F(0),F(6)),(F(6),F(8)),(F(8),F(9)),(F(9),F(19,2))]
THETA = F(447,500)
CPU_LIMIT, WALL_LIMIT = 900, 1080

def check_data(raw,row):
    assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['local']
    return raw

def checked_bytes(row):
    return check_data((BASE/row['local']).read_bytes(),row)

def atomic_json(path,data):
    tmp=path.with_suffix(path.suffix+'.tmp')
    with tmp.open('w') as f:
        json.dump(data,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)

def main():
    resource.setrlimit(resource.RLIMIT_CPU,(CPU_LIMIT,CPU_LIMIT+2))
    start=time.monotonic()
    run=BASE/'run';run.mkdir(exist_ok=False)
    input_rows=json.loads((BASE/'INPUTS.json').read_text())
    data={x['local']:checked_bytes(x) for x in input_rows}
    for row in input_rows:
        raw=data[row['local']]
        try:
            check_data(raw+b' ',row)
        except AssertionError:
            pass
        else:
            raise AssertionError('Changed input was accepted')
    modules={}
    for name in ('xa_kernel','xa_cert'):
        module=types.ModuleType(name);module.__file__=str(BASE/'inputs'/f'{name}.py')
        sys.modules[name]=module
        exec(compile(data[f'inputs/{name}.py'],module.__file__,'exec'),module.__dict__)
        modules[name]=module
    kernel, cert=modules['xa_kernel'],modules['xa_cert']
    X,weight_sha=kernel.load_weight(str(BASE/'inputs/WB.json'))
    assert weight_sha==next(x['sha256'] for x in input_rows if x['local']=='inputs/WB.json')
    for row in input_rows:assert checked_bytes(row)==data[row['local']]
    band=kernel.Band(X)
    expected=[]
    for bi,(a,b) in enumerate(BINS):
        _,_,roots=cert.chunks(a,b)
        assert len(roots)==512 and len({q[-1] for q in roots})==512
        for u1,u2,x,y,r,cid in roots:
            assert F(0)<=u1<u2<F(1,2) and r>0
            expected.append({'bin_index':bi,'bin_degrees':[str(a),str(b)],
                             'id':list(cid),'geometry':list(map(str,(u1,u2,x,y,r)))})
    assert len(expected)==2048 and all(BINS[j][1]==BINS[j+1][0] for j in range(3))
    atomic_json(run/'EXPECTED.json',expected)
    state={'status':'RUNNING','plan_commit':sys.argv[1],
           'source_inputs':input_rows,'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           'theta':str(THETA),'fresh_root_calls':0,'completed_roots':0,'leaves':0,
           'current_root':None,'elapsed_seconds':0,'cpu_seconds':0,
           'CPU_LIMIT':CPU_LIMIT,'WALL_LIMIT':WALL_LIMIT,'resume_used':False,
           'modified_input_rejection':True,'bins':[]}
    def save(status):
        state['status']=status;state['elapsed_seconds']=round(time.monotonic()-start,6)
        state['cpu_seconds']=round(resource.getrusage(resource.RUSAGE_SELF).ru_utime+resource.getrusage(resource.RUSAGE_SELF).ru_stime,6)
        atomic_json(run/'SUMMARY.json',state)
    def stop(signum,frame):
        save('INCOMPLETE_RESOURCE_LIMIT');raise SystemExit(3)
    signal.signal(signal.SIGXCPU,stop);signal.signal(signal.SIGALRM,stop)
    signal.alarm(max(1,WALL_LIMIT-int(time.monotonic()-start)))
    records=[]
    try:
        with (run/'ROOTS.jsonl').open('x') as fo:
            for i,row in enumerate(expected):
                state['current_root']=i
                if time.monotonic()-start>=WALL_LIMIT:stop(None,None)
                state['fresh_root_calls']+=1
                res=cert.certify_chunk(band,THETA,*map(F,row['geometry']))
                record={'root_index':i,**row,'result':res}
                fo.write(json.dumps(record,sort_keys=True)+'\n');fo.flush();records.append(record)
                if res['status']!='PASS' or res['leaves']<=0 or res['fails'] or F(res['worst'])<THETA:
                    save('FAIL_ROOT');raise SystemExit(4)
                state['completed_roots']+=1;state['leaves']+=res['leaves']
                if (i+1)%64==0:
                    save('RUNNING');print(json.dumps({k:state[k] for k in ('completed_roots','leaves','elapsed_seconds','cpu_seconds')}),flush=True)
                if (i+1)%512==0:
                    part=records[-512:]
                    state['bins'].append({'degrees':row['bin_degrees'],'roots':512,
                        'leaves':sum(x['result']['leaves'] for x in part),
                        'minimum':str(min(F(x['result']['worst']) for x in part))})
        # Read back and bind every completed row; no geometric rerun.
        reread=[json.loads(line) for line in (run/'ROOTS.jsonl').read_text().splitlines()]
        assert reread==records and len(reread)==len(expected)==2048
        for i,(row,want) in enumerate(zip(reread,expected)):
            assert row['root_index']==i and {k:row[k] for k in want}==want
            res=row['result'];assert res['status']=='PASS' and res['leaves']>0 and not res['fails'] and F(res['worst'])>=THETA
        for row in input_rows:assert checked_bytes(row)==data[row['local']]
        assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest()==state['runner_sha256']
        assert len(state['bins'])==4
        state['root_records_sha256']=hashlib.sha256((run/'ROOTS.jsonl').read_bytes()).hexdigest()
        state['expected_roots_sha256']=hashlib.sha256((run/'EXPECTED.json').read_bytes()).hexdigest()
        state['conditional_total_deficit']=str(9*(1-THETA))
        assert 9*(1-THETA)==F(477,500)<1
        state['current_root']=None;save('ALL_FOUR_BINS_PASS')
        signal.alarm(0)
        print(json.dumps(state),flush=True)
    except (KeyboardInterrupt,Exception):
        save('INCOMPLETE_EXCEPTION');raise

if __name__=='__main__':main()
