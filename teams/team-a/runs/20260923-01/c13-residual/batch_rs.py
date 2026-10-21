"""batch_rs.py -- adaptive covering of a tilt region by boxes on which RS(m; B) is certified empty.

For each row profile m and a root box R = prod [lo_i, hi_i] (degrees), run rslp_cert.RSInstance;
on FAIL split the widest tilt interval (exact halves) and recurse, down to a minimal tilt width.
Output JSON: for every profile, the list of leaf boxes with status PASS (certified: RS(m;B) empty)
or OPEN (not certified at the minimal width; the unrefuted y-cell is recorded as a float hint).
The union of the leaf boxes of one profile is exactly the root box (binary splitting).
Parallel: multiprocessing over (profile, box) tasks.
usage: python3 batch_rs.py OUT.json lo1:hi1,lo2:hi2,lo3:hi3,lo4:hi4 m0m1m2m3[,...] [procs] [minwidth_deg]
"""
from fractions import Fraction as Fr
import sys, json, time
from multiprocessing import Pool
from rslp_cert import RSInstance

LEAVES = 400_000
TLIM = 900

def work(task):
    m, box, NL, mw = task
    t = time.time()
    inst = RSInstance(m, box, NL, mw, LEAVES, TLIM)
    ok, info = inst.run()
    return (m, box, ok, inst.leaves, round(time.time() - t, 1), None if ok else str(info)[:160])

def fmt(box):
    return ','.join('%s:%s' % (a, b) for a, b in box)

def main():
    out = sys.argv[1]
    root = []
    for part in sys.argv[2].split(','):
        a, b = part.split(':'); root.append((Fr(a), Fr(b)))
    profiles = [tuple(int(c) for c in p) for p in sys.argv[3].split(',')]
    procs = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    minw = Fr(sys.argv[5]) if len(sys.argv) > 5 else Fr(1, 4)
    NL, mw = 48, 13
    pending = [(m, tuple(root), NL, mw) for m in profiles]
    results = {''.join(map(str, m)): [] for m in profiles}
    with Pool(procs) as pool:
        while pending:
            batch = pending; pending = []
            for (m, box, ok, leaves, secs, info) in pool.imap_unordered(work, batch):
                key = ''.join(map(str, m))
                if ok:
                    results[key].append({'box': fmt(box), 'status': 'PASS', 'leaves': leaves, 'secs': secs})
                    print('PASS', key, fmt(box), leaves, secs, flush=True)
                    continue
                widths = [b - a for (a, b) in box]
                i = max(range(4), key=lambda k: widths[k])
                if widths[i] <= minw:
                    results[key].append({'box': fmt(box), 'status': 'OPEN', 'leaves': leaves, 'secs': secs, 'hint': info})
                    print('OPEN', key, fmt(box), info[:100] if info else '', flush=True)
                    continue
                a, b = box[i]; mid = (a + b) / 2
                for half in ((a, mid), (mid, b)):
                    nb = list(box); nb[i] = half
                    pending.append((m, tuple(nb), NL, mw))
            json.dump({'root': fmt(root), 'NL': NL, 'minwidth_exp': mw, 'results': results},
                      open(out, 'w'), indent=0)
    json.dump({'root': fmt(root), 'NL': NL, 'minwidth_exp': mw, 'results': results}, open(out, 'w'), indent=0)
    for k, v in results.items():
        print(k, 'PASS', sum(1 for r in v if r['status'] == 'PASS'), 'OPEN', sum(1 for r in v if r['status'] == 'OPEN'))

if __name__ == '__main__':
    main()
