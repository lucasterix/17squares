"""replay_rs.py -- replay of Theorem RS-CERT (rs_T12.json).

(1) Coverage (exact, fast): for every profile, the PASS boxes are closed boxes inside the root
    box B12 with pairwise disjoint interiors whose volumes sum to the root volume; hence their
    union is the whole root (a finite union of closed boxes with disjoint interiors and full volume
    inside a closed box is the box: the complement would be a nonempty open set of positive measure).
(2) Certificates (slow, optional flag --rerun [procs]): every PASS box is re-certified from scratch
    with rslp_cert.RSInstance (same parameters: NL = 48 lines per band, minimal cell width 2^-13,
    leaf limit 400000; wall-clock limit raised to 7200 s per box so that a slow machine does not
    turn a PASS into a spurious FAIL).  Deterministic: a PASS depends only on exact arithmetic.
usage: python3 replay_rs.py rs_T12.json [--rerun PROCS]
"""
from fractions import Fraction as Fr
import sys, json, time
from multiprocessing import Pool

def parse(box):
    return [tuple(Fr(v) for v in p.split(':')) for p in box.split(',')]

def vol(B):
    p = Fr(1)
    for a, b in B: p *= (b - a)
    return p

def interiors_disjoint(A, B):
    return any(a[1] <= b[0] or b[1] <= a[0] for a, b in zip(A, B))

def rerun(task):
    from rslp_cert import RSInstance
    m, box = task
    inst = RSInstance(m, box, 48, 13, 400_000, 7200)
    ok, info = inst.run()
    return m, box, ok, inst.leaves

def main():
    D = json.load(open(sys.argv[1]))
    root = parse(D['root'])
    ok = True
    tasks = []
    for key, rows in D['results'].items():
        boxes = [parse(r['box']) for r in rows if r['status'] == 'PASS']
        opens = [r for r in rows if r['status'] != 'PASS']
        inside = all(all(ra <= a and b <= rb for (a, b), (ra, rb) in zip(B, root)) for B in boxes)
        disj = all(interiors_disjoint(boxes[i], boxes[j]) for i in range(len(boxes)) for j in range(i + 1, len(boxes)))
        full = sum((vol(B) for B in boxes), Fr(0)) == vol(root)
        good = inside and disj and full and not opens
        print('profile', key, 'boxes', len(boxes), 'inside', inside, 'disjoint', disj, 'full volume', full, 'open', len(opens), 'OK' if good else 'BAD')
        ok &= good
        m = tuple(int(c) for c in key)
        tasks += [(m, tuple(B)) for B in boxes]
    if '--rerun' in sys.argv:
        procs = int(sys.argv[sys.argv.index('--rerun') + 1]) if len(sys.argv) > sys.argv.index('--rerun') + 1 else 3
        t = time.time()
        with Pool(procs) as P:
            for m, box, good, leaves in P.imap_unordered(rerun, tasks):
                print('  rerun', ''.join(map(str, m)), ','.join('%s:%s' % ab for ab in box), 'PASS' if good else 'FAIL', leaves, flush=True)
                ok &= good
        print('rerun secs %.0f' % (time.time() - t))
    print('REPLAY_RS', 'PASS' if ok else 'FAIL')

if __name__ == '__main__':
    main()
