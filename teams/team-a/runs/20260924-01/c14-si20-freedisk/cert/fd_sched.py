"""fd_sched.py -- round-based scheduler for fd_run (discovery side; results are checked by fd_verify.py).
  init  QUEUE.json side          : initial p-boxes of side `side` covering F' (boxes meeting F')
  work  QUEUE.json k K OUTDIR T  : worker k of K processes queue entries i = k mod K for at most T seconds;
                                   certified records -> OUTDIR/certs_k.jsonl ; failed boxes -> 4 children in
                                   OUTDIR/pending_k.jsonl ; progress -> OUTDIR/done_k.txt (resumable)
  merge QUEUE.json OUTDIR NEWQUEUE : collect pending children into a new queue"""
import json, sys, os, time
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fd_core as C
import fd_run as R

LAM = C.EL + F(1843, 5000)


def meets_F(x0, x1, y0, y1):
    x = max(x0, LAM)
    if x > x1 or x > C.V / 2:
        return False
    return max(y0, x) <= min(y1, C.V - x)


def init(qpath, side):
    side = F(side)
    boxes = []
    x0 = LAM
    while x0 < C.V / 2:
        y0 = LAM
        while y0 < C.V - LAM:
            if meets_F(x0, x0 + side, y0, y0 + side):
                boxes.append([str(x0), str(x0 + side), str(y0), str(y0 + side)])
            y0 += side
        x0 += side
    json.dump(boxes, open(qpath, "w"))
    print(len(boxes), "boxes")


def work(qpath, k, K, outdir, tmax):
    boxes = json.load(open(qpath))
    donef = os.path.join(outdir, "done_%d.txt" % k)
    done = set()
    for fn in os.listdir(outdir):
        if fn.startswith("done_"):
            done |= set(open(os.path.join(outdir, fn)).read().split())
    t0 = time.time()
    for i, b in enumerate(boxes):
        if i % K != k or str(i) in done:
            continue
        if time.time() - t0 > tmax:
            break
        x0, x1, y0, y1 = (F(v) for v in b)
        side = x1 - x0
        ts = time.time()
        if side > F(6, 100):
            # big box: only the cheap tilt-free clusters
            P = ((x0 + x1) / 2, (y0 + y1) / 2); rho = R.rho_for(x0, x1, y0, y1)
            near = R.near_cells(P)
            rec = None
            for cells, ts_, tl in ((near, (), {}), (near, (1, 2), None)):
                cert, st, n = R.run_job(P, rho, cells, ts_, tl, 800 if ts_ == () else 2500)
                if cert:
                    rec = {"pbox": b, "rho": str(rho), "certs": [cert]}; break
            log = []
        elif side > F(1, 64) and ((x0 + x1) / 2 - C.V / 2) ** 2 + ((y0 + y1) / 2 - C.V / 2) ** 2 < F(1, 100):
            rec, log = None, [("skip-tip",)]      # near the tip only boxes of side <= 1/64 are attempted
        else:
            rec, log = R.process4(x0, x1, y0, y1, tmax=(900 if side <= F(1, 64) else 150))
        if rec is not None:
            with open(os.path.join(outdir, "certs_%d.jsonl" % k), "a") as fh:
                fh.write(json.dumps(rec) + "\n")
        else:
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            with open(os.path.join(outdir, "pending_%d.jsonl" % k), "a") as fh:
                for c in ((x0, xm, y0, ym), (xm, x1, y0, ym), (x0, xm, ym, y1), (xm, x1, ym, y1)):
                    if meets_F(*c):
                        fh.write(json.dumps([str(v) for v in c]) + "\n")
        with open(donef, "a") as fh:
            fh.write("%d\n" % i)
        print(i, [round(float(F(v)), 4) for v in b], "OK" if rec else "FAIL", "%.1fs" % (time.time() - ts), len(log), flush=True)


def merge(qpath, outdir, newq):
    boxes = []
    for fn in sorted(os.listdir(outdir)):
        if fn.startswith("pending_"):
            for line in open(os.path.join(outdir, fn)):
                if line.strip():
                    boxes.append(json.loads(line))
    json.dump(boxes, open(newq, "w"))
    print(len(boxes), "boxes in", newq)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "init":
        init(sys.argv[2], sys.argv[3])
    elif cmd == "work":
        work(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], float(sys.argv[6]))
    elif cmd == "merge":
        merge(sys.argv[2], sys.argv[3], sys.argv[4])
