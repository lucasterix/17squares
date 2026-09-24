#!/usr/bin/env python3
"""Optional full replay in a NEW output directory. No network or dependencies.
This does not run during metadata verification. Never use python -O.
"""
import argparse, concurrent.futures, hashlib, json, os, pathlib, subprocess, sys, time

def main():
    if not __debug__: raise RuntimeError('Assertions must be enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output_directory',type=pathlib.Path)
    parser.add_argument('--wall-seconds',type=int,default=4500)
    args=parser.parse_args()
    args.output_directory.mkdir(parents=True,exist_ok=False)
    out=args.output_directory.resolve(); base=pathlib.Path(__file__).resolve().parent
    expected=[152355,58563,56595,152171,71793,182513,715513,76813]
    hashes={f:hashlib.sha256((base/f).read_bytes()).hexdigest() for f in ['xc_cert.py','xc_trig.py']}
    spec='9/10:27/2,9/10:27/2,9/10:27/2,9/10:27/2'
    env=os.environ.copy();env.pop('PYTHONOPTIMIZE',None)
    env['XC_MINEXP']='9';env['XC_TMIN']='1/16000'
    deadline=time.monotonic()+args.wall_seconds
    def root(r):
        dest=out/f'root-{r}.json';assert not dest.exists()
        while time.monotonic()<deadline:
            cp=subprocess.run([sys.executable,str(base/'xc_cert.py'),spec,str(r),str(dest),'45','fold','A'],
                              env=env,capture_output=True,text=True,timeout=180,check=True)
            with (out/f'root-{r}.log').open('a') as f:f.write(cp.stdout+cp.stderr)
            j=json.loads(dest.read_text())
            assert j['code']==hashes and j['root']==r and j['box']==spec and j['n_roots']==8
            assert j['mode']=='fold' and j['grid']=='A' and j['minexp']==9 and j['tmin']=='1/16000'
            assert not j['leaves'] and j['n_leaves']==0
            assert len(j.get('stack',[]))==1+j['nodes']-2*sum(j['stat'].values())
            if j['status']=='CLOSED':
                assert not j.get('stack') and j['nodes']==expected[r]
                print('CLOSED',r,j['nodes'],flush=True);return r
            assert j['status']=='CHECKPOINT'
        raise RuntimeError('Wall cap reached: checkpoints retained, no admission')
    def lane(rs):return [root(r) for r in rs]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        fs=[pool.submit(lane,[6]),pool.submit(lane,[2,5,0,3,7,4,1])]
        done=[r for f in fs for r in f.result()]
    assert sorted(done)==list(range(8))
    print('ALL_EIGHT_ROOTS_CLOSED',sum(expected))

if __name__=='__main__':main()
