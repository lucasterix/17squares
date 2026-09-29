"""run chain_certify (tightening + node certificate) on a named configuration box; writes cert + JSONL summary.
usage: run_chain.py NAME r w [rounds] [max_nodes] [outjsonl]"""
import sys
import os
import json
import time
from fractions import Fraction as F
import configs
import assemble
import tighten
assemble.Node.PARVER = int(os.environ.get('PARVER', '2'))

BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
U = 4.675530093604551
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)


def run(name, r, w, rounds=10, max_nodes=200, outjsonl=None, save=True, log=True):
    sq, L = configs.get(name)
    cfg = assemble.Config(name, sq, L)
    t = time.time()
    res = tighten.chain_certify(cfg, r, w, U_hi, rounds=rounds, max_nodes=max_nodes, log=log)
    rec = {'name': name, 'Lref': L, 'r': str(r), 'w': str(w), 'ok': res['ok'], 'rounds': res['rounds'],
           'time': time.time() - t, 'hist': res['hist']}
    if res['ok'] and save:
        cdir = os.environ.get('CERTDIR', BASE + '/certs/chain2')
        fn = cdir + '/chain_%s_r%s_w%s.json' % (name, str(r).replace('/', '_'), str(w).replace('/', '_'))
        json.dump(res['cert'], open(fn, 'w'))
        rec['cert'] = fn
        rec['nsteps'] = len(res['cert']['steps'])
    if outjsonl:
        with open(outjsonl, 'a') as f:
            f.write(json.dumps(rec) + '\n')
    return rec


if __name__ == '__main__':
    name, r, w = sys.argv[1], F(sys.argv[2]), F(sys.argv[3])
    rounds = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    mn = int(sys.argv[5]) if len(sys.argv) > 5 else 200
    out = sys.argv[6] if len(sys.argv) > 6 else None
    rec = run(name, r, w, rounds, mn, out)
    print(json.dumps({k: v for k, v in rec.items() if k != 'hist'}))
