"""export node certificates for selected (name, r, w) and run the independent checker on each"""
import sys
import json
import subprocess
import hashlib
import time
from fractions import Fraction as F
import os
import configs
import assemble
assemble.Node.PARVER = int(os.environ.get('PARVER', '1'))

PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
U_hi = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def run(specs, tag, max_nodes=400):
    out = []
    for (name, r, w) in specs:
        sq, L = configs.get(name)
        cfg = assemble.Config(name, sq, L)
        t = time.time()
        cert, cb = assemble.node_bound_tree(cfg, F(r), F(w), target=U_hi, max_nodes=max_nodes)
        fn = '%s/certs/node_%s_r%s_w%s.json' % (BASE, name, str(r).replace('/', '_'), str(w).replace('/', '_'))
        json.dump(cert, open(fn, 'w'))
        p = subprocess.run([PY, BASE + '/check2/check_node.py', fn], capture_output=True, text=True)
        rec = {'name': name, 'r': str(r), 'w': str(w), 'file': fn, 'sha256': sha(fn),
               'claimed_bound': cert['claimed_bound'],
               'claimed_minus_U': (float(F(cert['claimed_bound'])) - 4.675530093604551) if cert['claimed_bound'] != 'inf' else None,
               'primary_gt_U': (cert['claimed_bound'] != 'inf' and F(cert['claimed_bound']) > U_hi),
               'checker_exit': p.returncode, 'checker_out': p.stdout.strip()[-400:], 'time': time.time() - t,
               'stats': cert.get('stats')}
        out.append(rec)
        print(json.dumps(rec)[:600], flush=True)
    json.dump(out, open('%s/certs/export_%s.json' % (BASE, tag), 'w'), indent=1)
    return out


if __name__ == '__main__':
    specs = [tuple(s.split(':')) for s in sys.argv[2].split(',')]
    run(specs, sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 400)
