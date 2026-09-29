"""g10 chain_certify with PER-SQUARE half-widths (positions rx=ry=r_i, angles +-w_i) around a g10 reference config.
Usage: g10_runs_sq.py NAME TAG r_json w_json   (lists of rationals as strings or floats; 17 entries)"""
import os, sys, json, time, resource
from fractions import Fraction as F
B2 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover'
sys.path.insert(0, B2 + '/g10src')
import configs, assemble, tighten
assemble.Node.PARVER = 2
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
name, tag = sys.argv[1], sys.argv[2]
rl = [F(str(v)).limit_denominator(10**6) for v in json.loads(sys.argv[3])]
wl = [F(str(v)).limit_denominator(10**6) for v in json.loads(sys.argv[4])]
sq, L = configs.get(name)
cfg = assemble.Config(name, sq, L)
c0 = resource.getrusage(resource.RUSAGE_SELF); t0 = time.time()
res = tighten.chain_certify(cfg, rl, wl, U_hi, rounds=10, max_nodes=150, log=False)
c1 = resource.getrusage(resource.RUSAGE_SELF)
out = dict(name=name, tag=tag, ok=res['ok'], rounds=res['rounds'], cpu=round(c1.ru_utime - c0.ru_utime, 1), wall=round(time.time() - t0, 1),
           last_bound=(res['hist'] or [{}])[-1].get('bound') if res.get('hist') else None, rmax=float(max(rl)), wmax=float(max(wl)))
if res['ok']:
    fn = B2 + '/g10work/certs/b2/chain_%s_%s.json' % (name, tag)
    json.dump(res['cert'], open(fn, 'w')); out['cert'] = fn; out['nsteps'] = len(res['cert']['steps'])
with open(B2 + '/g10work/b2_runs.jsonl', 'a') as fh:
    fh.write(json.dumps(out, default=str) + '\n')
print(json.dumps(out, default=str), flush=True)
