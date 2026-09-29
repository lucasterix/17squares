"""Run g10's chain_certify (copied engine, all paths redirected to b2-crossover/g10work) on handover-size boxes:
all/stressed squares, centres +-r around the U-scaled reference, angles +-w.  Certificates -> g10work/certs/b2.
Usage: g10_runs.py NAME:r:w [NAME:r:w ...]"""
import os, sys, json, time, resource
from fractions import Fraction as F
B2 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover'
os.environ['CERTDIR'] = B2 + '/g10work/certs/b2'
os.makedirs(os.environ['CERTDIR'], exist_ok=True)
sys.path.insert(0, B2 + '/g10src')
import run_chain


def cpu():
    r = resource.getrusage(resource.RUSAGE_SELF); return r.ru_utime + r.ru_stime


for spec in sys.argv[1:]:
    name, r, w = spec.rsplit(':', 2)
    c0 = cpu(); t0 = time.time()
    try:
        rec = run_chain.run(name, F(r), F(w), rounds=10, max_nodes=150, outjsonl=None, save=True, log=False)
        out = dict(name=name, r=r, w=w, ok=rec.get('ok'), rounds=rec.get('rounds'), cert=rec.get('cert'), nsteps=rec.get('nsteps'),
                   last_bound=(rec.get('hist') or [{}])[-1].get('bound') if rec.get('hist') else None)
    except Exception as e:
        out = dict(name=name, r=r, w=w, ok=False, error=repr(e)[:300])
    out.update(cpu=round(cpu() - c0, 1), wall=round(time.time() - t0, 1))
    with open(B2 + '/g10work/b2_runs.jsonl', 'a') as fh:
        fh.write(json.dumps(out, default=str) + '\n')
    print(json.dumps(out, default=str), flush=True)
