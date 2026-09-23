"""xa_rs_batch.py -- adaptive tilt-box driver for xa_rs.py (adversary replay of RS-CERT; own code).

For each profile m: start with the root tilt box; run xa_rs.run (joint height branch-and-bound,
no tilt splitting inside); on FAIL split the widest tilt interval (degrees) into exact halves and
recurse, down to a minimal width.  The PASS boxes of a profile are then checked exactly to tile the
root (inside, pairwise disjoint interiors, volumes summing to the root volume: a finite union of
closed boxes with disjoint interiors and full volume inside a closed box is the whole box).
Output: JSON with the PASS/OPEN boxes per profile and one summary line per profile.
usage: python3 xa_rs_batch.py OUT.json a1:b1,a2:b2,a3:b3,a4:b4 m[,m...] [procs=4] [maxnodes=4000000]
"""
from fractions import Fraction as Fr
import sys, json, time
from multiprocessing import Pool
import xa_rs

MINW = Fr(1, 8)

def work(task):
    m, box, mx = task
    t = time.time()
    ok, info, nodes, leaves, vac, R = xa_rs.run(m, box, 64, 1.0 / 40, 16, 0, mx, 3000)
    return (m, box, ok, nodes, leaves, round(time.time() - t, 1), None if ok else str(info)[:200])

def fmt(box):
    return ','.join('%s:%s' % (a, b) for a, b in box)

def vol(B):
    p = Fr(1)
    for a, b in B:
        p *= (b - a)
    return p

def tiles(root, boxes):
    inside = all(all(ra <= a and b <= rb for (a, b), (ra, rb) in zip(B, root)) for B in boxes)
    disj = all(any(a[1] <= b[0] or b[1] <= a[0] for a, b in zip(boxes[i], boxes[j]))
               for i in range(len(boxes)) for j in range(i + 1, len(boxes)))
    full = sum((vol(B) for B in boxes), Fr(0)) == vol(root)
    return inside and disj and full

def main():
    out = sys.argv[1]
    root = tuple(tuple(Fr(v) for v in p.split(':')) for p in sys.argv[2].split(','))
    profs = [tuple(int(c) for c in p) for p in sys.argv[3].split(',')]
    procs = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    mx = int(sys.argv[5]) if len(sys.argv) > 5 else 4_000_000
    res = {''.join(map(str, m)): [] for m in profs}
    pending = [(m, root, mx) for m in profs]
    t0 = time.time()
    with Pool(procs) as P:
        while pending:
            batch = pending; pending = []
            for (m, box, ok, nodes, leaves, secs, info) in P.imap_unordered(work, batch):
                key = ''.join(map(str, m))
                if ok:
                    res[key].append({'box': fmt(box), 'status': 'PASS', 'nodes': nodes, 'leaves': leaves, 'secs': secs})
                    print('PASS', key, fmt(box), nodes, secs, flush=True)
                    continue
                w = [b - a for a, b in box]
                i = max(range(4), key=lambda k: w[k])
                if w[i] <= MINW:
                    res[key].append({'box': fmt(box), 'status': 'OPEN', 'nodes': nodes, 'secs': secs, 'hint': info})
                    print('OPEN', key, fmt(box), info, flush=True)
                    continue
                a, b = box[i]; mid = (a + b) / 2
                for hv in ((a, mid), (mid, b)):
                    nb = list(box); nb[i] = hv
                    pending.append((m, tuple(nb), mx))
            json.dump({'root': fmt(root), 'results': res}, open(out, 'w'), indent=0)
    allok = True
    for key, rows in res.items():
        boxes = [tuple(tuple(Fr(v) for v in p.split(':')) for p in r['box'].split(',')) for r in rows if r['status'] == 'PASS']
        nopen = sum(1 for r in rows if r['status'] != 'PASS')
        good = nopen == 0 and tiles(root, boxes)
        allok &= good
        print('XA_RS_BATCH', key, 'boxes', len(boxes), 'open', nopen, 'nodes', sum(r['nodes'] for r in rows),
              'tiling', 'OK' if good else 'BAD', flush=True)
    print('XA_RS_BATCH', 'PASS' if allok else 'FAIL', 'secs %.0f' % (time.time() - t0))
    json.dump({'root': fmt(root), 'results': res, 'verdict': 'PASS' if allok else 'FAIL'}, open(out, 'w'), indent=0)

if __name__ == '__main__':
    main()
