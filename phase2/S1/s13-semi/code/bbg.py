"""p2-s13-semi: GROWTH-level branch and bound (PRODUCER; leaves trusted only after checkA/checkB).

Level (delta_k, G): claim  "no packing with L <= U + G and chart distance in [delta_k, 3/100]".
Tree: the 81 level-1 boxes INCLUDING the central box 40, then bisection (same paths as bb.py).
A leaf is accepted iff every node system (128) is
   CLOSED at DL = G   (no z in the node with side U + G), or
   INNER: the box lies in the open cube (-delta_k, delta_k)^4 and the bootstrap at DL = G ends with
          max_{fibre j} beta_j D < delta_k   (then every z in the node with L <= U + G has |z|_inf < delta_k).
Usage: bbg.py <run> <G fraction> <delta_k fraction> [maxnodes]
"""
import os, sys, json, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from fractions import Fraction
import producer as P
import common as C
from bb import box_of, split_dim, Shard, D_EXACT


def inner(lo, hi, dk):
    return all(max(abs(a), abs(b)) < dk for a, b in zip(lo, hi))


def main():
    run, G, dk = sys.argv[1], Fraction(sys.argv[2]), Fraction(sys.argv[3])
    maxnodes = int(sys.argv[4]) if len(sys.argv) > 4 else 100000
    outdir = os.path.join(HERE, "..", "data", run)
    os.makedirs(outdir, exist_ok=True)
    jfn = os.path.join(outdir, "journal.jsonl")
    done = {}
    if os.path.exists(jfn):
        for line in open(jfn):
            r = json.loads(line)
            done[r["path"]] = r
    inshard = set()
    for f in os.listdir(outdir):
        if f.startswith("shard_") and f.endswith(".json"):
            for lf in json.load(open(os.path.join(outdir, f)))["leaves"]:
                inshard.add(lf["path"])
    for p in list(done):
        if done[p]["closed"] and p not in inshard:
            del done[p]
    nshard = len([f for f in os.listdir(outdir) if f.startswith("shard_") and f.endswith(".json")])
    P.IMPROVE = 0.01
    ctx = P.Ctx(os.path.join(HERE, "..", "data", "hess_bounds_3_100.json"))
    shard = Shard(outdir, nshard)
    jf = open(jfn, "a")
    stack = [str(t) for t in range(81)][::-1]
    t0 = time.process_time()
    nodes = leaves = ninner = 0
    Dm, Gf, dkf = float(D_EXACT), float(G), float(dk)
    while stack:
        path = stack.pop()
        lo, hi = box_of(path)
        nodes += 1
        if path in done:
            r = done[path]
            if r["closed"]:
                leaves += 1
            else:
                stack += [path + "/%d+" % r["split"], path + "/%d-" % r["split"]]
            continue
        if nodes > maxnodes:
            print("ABORT maxnodes", flush=True)
            break
        tp = time.process_time()
        lof, hif = np.array([float(x) for x in lo]), np.array([float(x) for x in hi])
        isin = inner(lo, hi, dk)
        ok = True
        out = {}
        # closure pass (cheap, stops at first failure unless the box is inner)
        for si in list(ctx.order):
            r = P.node_system(si, lof, hif, Dm, Gf, ctx.Ms[si])
            if not r["closed"] and isin:
                P.IMPROVE = 1e-3
                r = P.node_system(si, lof, hif, Dm, Gf, ctx.Ms[si], maxsweeps=80)
                P.IMPROVE = 0.01
                if not r["closed"]:
                    fb = float(r["beta"][C.FIB].max()) * Dm
                    r["fibre_bound"] = fb
                    if fb < dkf * (1 - 1e-6):
                        r["closed"] = True      # accepted as INNER (checkers re-derive the fibre bound)
                        r["inner"] = True
            out[si] = r
            if not r["closed"]:
                ctx.order = [si] + [x for x in ctx.order if x != si]
                ok = False
                break
        rec = dict(path=path, closed=ok, inner_box=isin, cpu=round(time.process_time() - tp, 3))
        if ok:
            leaves += 1
            ni = sum(1 for r in out.values() if r.get("inner"))
            ninner += ni > 0
            rec["inner_systems"] = ni
            rec["max_fibre_bound"] = max([r.get("fibre_bound", 0.0) for r in out.values()])
            shard.add_leaf(path, G, out)
            if len(shard.leaves) >= 25:
                shard.flush(); nshard += 1; shard = Shard(outdir, nshard)
        else:
            d = split_dim(lo, hi)
            rec["split"] = d
            rec["fail"] = C.sysname(C.SYSTEMS[[s for s, r in out.items() if not r["closed"]][0]])
            stack += [path + "/%d+" % d, path + "/%d-" % d]
        jf.write(json.dumps(rec) + "\n"); jf.flush()
        if nodes % 20 == 0:
            print("nodes %d leaves %d (inner %d) stack %d cpu %.0fs last %s" % (nodes, leaves, ninner, len(stack),
                  time.process_time() - t0, path), flush=True)
    shard.flush()
    print("DONE run=%s G=%s delta_k=%s nodes=%d leaves=%d inner_leaves=%d stack=%d cpu=%.0fs" % (
        run, G, dk, nodes, leaves, ninner, len(stack), time.process_time() - t0), flush=True)


if __name__ == "__main__":
    main()
