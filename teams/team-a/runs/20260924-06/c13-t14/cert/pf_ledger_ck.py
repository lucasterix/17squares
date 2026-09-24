"""pf_ledger_ck.py -- ledger checker for p3fold_ck.py certificates (Theorem T17-RC).
usage: python3 pf_ledger_ck.py LEDGER.json
LEDGER: {"tmax": "17", "p3fold_ck": {"boxes": [...], "minexp": 9, "tmin": "1/16000", "adaptive": true}}
A subtree (box, root, path) is CLOSED if its shard file records the box, root, path, the ledger's
parameters, the sha256 of the current p3fold_ck.py / pf_fast.py / p3cert2.py / c13r2_kernel.py and
0 leaves, and either status PASS, or status CHECKPOINT with every listed path a strict extension of the
shard's path and CLOSED (recursively).  Every root of every box must be CLOSED and the boxes must cover
S(tmax) (pf_cover.py).  Prints LEDGER PASS or the reasons for failure."""
import json, sys, os, hashlib
from fractions import Fraction as Fr
from pf_cover import covers, parse_box
from pf_run_ck import nroots, shard_file, load
HERE = os.path.dirname(os.path.abspath(__file__))
def sha(f):
    return hashlib.sha256(open(os.path.join(HERE, f), 'rb').read()).hexdigest()
if __name__ == '__main__':
    L = json.load(open(sys.argv[1])); bad = []; boxes = []
    cur = {f: sha(f) for f in ('p3fold_ck.py', 'p3cert2.py', 'c13r2_kernel.py', 'pf_fast.py')}
    P = L['p3fold_ck']; stats = {'files': 0, 'checkpoints': 0, 'nodes': 0}
    sys.setrecursionlimit(100000)
    def closed(box, r, p):
        J = load(shard_file(box, r, p))
        if not (J is not None and J.get('box') == box and J.get('roots') == [r] and J.get('sha256') == cur
                and J.get('minexp') == P['minexp'] and J.get('tmin') == P['tmin']
                and J.get('adaptive') == P['adaptive'] and J.get('n_leaves') == 0
                and J.get('path', []) == list(p)):
            return False
        stats['files'] += 1; stats['nodes'] += J['nodes']
        st = str(J.get('status', ''))
        if st.startswith('PASS'):
            return True
        if st.startswith('CHECKPOINT'):
            stats['checkpoints'] += 1
            return all(len(q) > len(p) and tuple(q[:len(p)]) == tuple(p) and closed(box, r, tuple(q))
                       for q in J['checkpoint'])
        return False
    for box in P['boxes']:
        for r in range(nroots(box)):
            if not closed(box, r, ()):
                bad.append(('root not closed', box, r))
        boxes.append(parse_box(box))
    ok, n, cell = covers(boxes, Fr(L['tmax']))
    if not ok:
        bad.append(('cover', [(str(a), str(b)) for a, b in cell] if cell else None))
    print('p3fold_ck', stats, 'cover cells', n)
    if bad:
        print('LEDGER FAIL', bad[:20]); sys.exit(1)
    print('LEDGER PASS')
