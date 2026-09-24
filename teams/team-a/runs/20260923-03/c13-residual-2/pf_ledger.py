"""pf_ledger.py -- checks the certificate ledger of Theorem T12-RC (and extensions).
usage: python3 pf_ledger.py LEDGER.json
LEDGER: {"tmax": "12", "p3cert2": [{"box": ..., "json": path}], "p3fold": {"boxes": [...], "minexp": 7,
         "tmin": "1/4000", "adaptive": true}}
Checks: (1) each p3cert2 result file records its box and 0 leaves (that program always runs all roots);
(2) for every p3fold box and every root, the root is CLOSED: a PASS shard file for the root, or a
FRONTIER-OK file whose every frontier path is closed recursively (pf_run.py naming); every file used
records the box, the root, the path, the search parameters of the ledger and the sha256 of the current
p3fold.py, pf_fast.py, p3cert2.py, c13r2_kernel.py; (3) the union of all boxes covers the rank-labelled
region S(tmax) (pf_cover.py, exact).  Prints LEDGER PASS or the reasons for failure.  It does not re-run
the searches (pf_run.py does; every shard is deterministic)."""
import json, sys, os, hashlib
from fractions import Fraction as Fr
from pf_cover import covers, parse_box
from pf_run import nroots, shard_file, frontier_file, load
HERE = os.path.dirname(os.path.abspath(__file__))
def sha(f):
    return hashlib.sha256(open(os.path.join(HERE, f), 'rb').read()).hexdigest()
if __name__ == '__main__':
    L = json.load(open(sys.argv[1])); bad = []; boxes = []
    for e in L.get('p3cert2', []):
        J = json.load(open(os.path.join(HERE, e['json'])))
        if J.get('box') != e['box'] or J.get('n_leaves') != 0:
            bad.append(('p3cert2', e['box']))
        boxes.append(parse_box(e['box']))
    cur = {f: sha(f) for f in ('p3fold.py', 'p3cert2.py', 'c13r2_kernel.py', 'pf_fast.py')}
    P = L['p3fold']; stats = {'shards': 0, 'frontiers': 0, 'nodes': 0}
    def good(J, box, r, p, kind):
        return (J is not None and J.get('box') == box and J.get('roots') == [r] and J.get('sha256') == cur
                and J.get('minexp') == P['minexp'] and J.get('tmin') == P['tmin']
                and J.get('adaptive') == P['adaptive'] and J.get('n_leaves') == 0
                and str(J.get('status', '')).startswith(kind)
                and (J.get('path', []) == list(p) if kind == 'PASS' else J.get('frontier_prefix') == list(p)))
    def closed(box, r, p):
        J = load(shard_file(box, r, p))
        if good(J, box, r, p, 'PASS'):
            stats['shards'] += 1; stats['nodes'] += J['nodes']; return True
        F = load(frontier_file(box, r, p))
        if not good(F, box, r, p, 'FRONTIER-OK'):
            return False
        stats['frontiers'] += 1; stats['nodes'] += F['nodes']
        return all(closed(box, r, tuple(q)) for q in F['frontier'])
    for box in P['boxes']:
        for r in range(nroots(box)):
            if not closed(box, r, ()):
                bad.append(('root not closed', box, r))
        boxes.append(parse_box(box))
    ok, n, cell = covers(boxes, Fr(L['tmax']))
    if not ok:
        bad.append(('cover', [(str(a), str(b)) for a, b in cell] if cell else None))
    print('p3fold', stats, 'cover cells', n)
    if bad:
        print('LEDGER FAIL', bad[:20]); sys.exit(1)
    print('LEDGER PASS')
