"""frontier scan with tightening chains: for each config and r, ascending w until the first failure.
usage: grid_chain.py NAMES rlist wlist out.jsonl [rounds] [max_nodes]"""
import sys
import os
import json
import time
from fractions import Fraction as F
import run_chain
import assemble
assemble.Node.PARVER = 2

names = sys.argv[1].split(',')
rs = [F(x) for x in sys.argv[2].split(',')]
ws = [F(x) for x in sys.argv[3].split(',')]
out = sys.argv[4]
rounds = int(sys.argv[5]) if len(sys.argv) > 5 else 10
mn = int(sys.argv[6]) if len(sys.argv) > 6 else 150
for name in names:
    for r in rs:
        for w in ws:
            t = time.time()
            try:
                rec = run_chain.run(name, r, w, rounds=rounds, max_nodes=mn, outjsonl=out, log=False)
            except Exception as ex:  # record and continue
                rec = {'name': name, 'r': str(r), 'w': str(w), 'ok': False, 'error': repr(ex)[:200]}
                with open(out, 'a') as f:
                    f.write(json.dumps(rec) + '\n')
            last = rec.get('hist', [{}])[-1] if rec.get('hist') else {}
            print(name, float(r), float(w), 'ok' if rec.get('ok') else 'FAIL', 'rounds', rec.get('rounds'),
                  'last bound-U', (last.get('bound') - 4.675530093604551) if last.get('bound') is not None else None,
                  round(time.time() - t, 1), flush=True)
            if not rec.get('ok'):
                break
