"""p2-s13-semi: branch and bound driver over the P13 pose box (PRODUCER; leaves are only trusted after checkA/checkB).

PROFILE D05 (node side only, FLOAT context for the type side): pose box [-1/20, 1/20]^4; fibre radius D = 1/20.
Level 1: each axis cut at -9/1000 and 9/1000 -> 81 boxes; index t = sum_i d_i 3^i (d_i in {0,1,2}); box 40 is the
central cube [-9/1000, 9/1000]^4 (handled by central.py) and is excluded here.  Deeper levels: bisection of the
longest side (ties: lowest dimension); path = "<t>" + "/<d><+|->" per split.
Usage: bb.py <run> <DL as fraction> [maxnodes] [inner cube half-width for an extra excluded cube, fraction]
Output: ../data/<run>/journal.jsonl, shard_<k>.npz + shard_<k>.json (certificates of closed leaves).
"""
import os, sys, json, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from fractions import Fraction
import producer as P
import common as C

D_EXACT = Fraction(1, 20)
HC = Fraction(9, 1000)
CUTS = [(-D_EXACT, -HC), (-HC, HC), (HC, D_EXACT)]


def box_of(path):
    parts = path.split("/")
    t = int(parts[0])
    lo, hi = [], []
    for i in range(4):
        d = (t // 3 ** i) % 3
        lo.append(CUTS[d][0]); hi.append(CUTS[d][1])
    for s in parts[1:]:
        d, side = int(s[:-1]), s[-1]
        mid = (lo[d] + hi[d]) / 2
        if side == "-":
            hi[d] = mid
        else:
            lo[d] = mid
    return lo, hi


def split_dim(lo, hi):
    w = [hi[i] - lo[i] for i in range(4)]
    m = max(w)
    return min(i for i in range(4) if w[i] == m)


def lam_sparse(L):
    nz = np.nonzero(L)[0]
    return nz.astype(np.uint8), L[nz].astype(np.int64)


class Shard:
    def __init__(self, outdir, k):
        self.outdir, self.k = outdir, k
        self.recs, self.idx, self.num, self.leaves = [], [], [], []
        self.off = 0

    def add_leaf(self, path, DL, out):
        li = len(self.leaves)
        lo, hi = box_of(path)
        meta = dict(path=path, lo=[str(x) for x in lo], hi=[str(x) for x in hi], DL=str(DL), systems={})
        for si, r in out.items():
            assert r["closed"]
            sw = 0
            for kind, data in r["steps"]:
                if kind == "sweep":
                    for j, lp_, lm_ in data:
                        for s, L in ((1, lp_), (-1, lm_)):
                            ii, nn = lam_sparse(L)
                            self.recs.append([li, si, 0, sw, j, s, self.off, len(ii)])
                            self.idx.append(ii); self.num.append(nn); self.off += len(ii)
                    sw += 1
                else:
                    ii, nn = lam_sparse(data)
                    self.recs.append([li, si, 1, sw, -1, 0, self.off, len(ii)])
                    self.idx.append(ii); self.num.append(nn); self.off += len(ii)
            meta["systems"][str(si)] = dict(sweeps=sw, value=r["value"])
        self.leaves.append(meta)

    def flush(self):
        if not self.leaves:
            return None
        fn = os.path.join(self.outdir, "shard_%04d" % self.k)
        np.savez_compressed(fn + ".npz", rec=np.array(self.recs, dtype=np.int64),
                            idx=np.concatenate(self.idx) if self.idx else np.zeros(0, np.uint8),
                            num=np.concatenate(self.num) if self.num else np.zeros(0, np.int64))
        json.dump(dict(shard=self.k, leaves=self.leaves, lgrid_log2=48, bgrid_log2=40, hinf="21/20",
                       D="1/20"), open(fn + ".json", "w"))
        return fn


def main():
    run, DL = sys.argv[1], Fraction(sys.argv[2])
    maxnodes = int(sys.argv[3]) if len(sys.argv) > 3 else 200000
    outdir = os.path.join(HERE, "..", "data", run)
    os.makedirs(outdir, exist_ok=True)
    jfn = os.path.join(outdir, "journal.jsonl")
    done = {}
    if os.path.exists(jfn):
        for line in open(jfn):
            r = json.loads(line)
            done[r["path"]] = r
    nshard = len([f for f in os.listdir(outdir) if f.startswith("shard_") and f.endswith(".json")])
    # shards must match the journal: leaves in journal but not in a shard are redone
    inshard = set()
    for f in os.listdir(outdir):
        if f.startswith("shard_") and f.endswith(".json"):
            for lf in json.load(open(os.path.join(outdir, f)))["leaves"]:
                inshard.add(lf["path"])
    for p in list(done):
        if done[p]["closed"] and p not in inshard:
            del done[p]
    stack = [str(t) for t in range(81) if t != 40][::-1]
    P.IMPROVE = 0.01
    ctx = P.Ctx(os.path.join(HERE, "..", "data", "hess_bounds_1_20.json"))
    shard = Shard(outdir, nshard)
    jf = open(jfn, "a")
    t0 = time.process_time()
    nodes = leaves = 0
    Dm = float(D_EXACT)
    while stack:
        path = stack.pop()
        lo, hi = box_of(path)
        if path in done:
            r = done[path]
            nodes += 1
            if r["closed"]:
                leaves += 1
            else:
                d = r["split"]
                stack += [path + "/%d+" % d, path + "/%d-" % d]
            continue
        nodes += 1
        if nodes > maxnodes:
            print("ABORT maxnodes", flush=True)
            break
        tp = time.process_time()
        ok, out = ctx.node(np.array([float(x) for x in lo]), np.array([float(x) for x in hi]), Dm, float(DL))
        rec = dict(path=path, closed=ok, cpu=round(time.process_time() - tp, 3), ntried=len(out))
        if ok:
            leaves += 1
            shard.add_leaf(path, DL, out)
            rec["records"] = sum(sum(len(d) if k == "sweep" else 1 for k, d in r["steps"]) for r in out.values())
            if len(shard.leaves) >= 25:
                shard.flush(); nshard += 1; shard = Shard(outdir, nshard)
        else:
            d = split_dim(lo, hi)
            rec["split"] = d
            rec["fail"] = C.sysname(C.SYSTEMS[[s for s, r in out.items() if not r["closed"]][0]])
            stack += [path + "/%d+" % d, path + "/%d-" % d]
        jf.write(json.dumps(rec) + "\n"); jf.flush()
        if nodes % 20 == 0:
            print("nodes %d leaves %d stack %d cpu %.0fs last %s" % (nodes, leaves, len(stack),
                  time.process_time() - t0, path), flush=True)
    shard.flush()
    print("DONE run=%s DL=%s nodes=%d leaves=%d stack=%d cpu=%.0fs" % (run, DL, nodes, leaves, len(stack),
          time.process_time() - t0), flush=True)


if __name__ == "__main__":
    main()
