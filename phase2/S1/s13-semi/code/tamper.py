"""p2-s13-semi: tampered copies of the main0 certificate run (negative controls N3); every one must be REJECTED
(exit 1) by both checkers.  Output: ../data/neg/T*/ (full copies of the shard set with one modification).
  TA  one entry of one closure lambda halved (breaks the multiplier balance)
  TB  one lambda numerator made negative
  TC  one leaf deleted (tiling gap)
  TE  header hinf = 1 (Hessian reserve removed)
  TF  header D = 1/50
  TG  one leaf path replaced by its parent (enlarged box, overlaps its sibling)
  TI  records of a 'cls' system and an 'alt' system swapped in one leaf
  TJ  sweep index of one target record changed (step order)
Run separately (checker argument tamper): main0 checked at DL = 1/1000 instead of 0.
"""
import os, sys, json, shutil
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np

SRC = os.path.join(HERE, "..", "data", "main0")
OUT = os.path.join(HERE, "..", "data", "neg")


def copy(name):
    d = os.path.join(OUT, name)
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(d)
    for f in os.listdir(SRC):
        if f.startswith("shard_"):
            shutil.copy(os.path.join(SRC, f), d)
    return d


def load(d, k):
    b = os.path.join(d, "shard_%04d" % k)
    z = np.load(b + ".npz")
    return b, json.load(open(b + ".json")), z["rec"].copy(), z["idx"].copy(), z["num"].copy()


def save(b, meta, rec, idx, num):
    np.savez_compressed(b + ".npz", rec=rec, idx=idx, num=num)
    json.dump(meta, open(b + ".json", "w"))


log = {}
# TA: halve the largest entry of the first closure lambda with >= 2 entries in shard 1
d = copy("TA"); b, m, rec, idx, num = load(d, 1)
r = [i for i in range(len(rec)) if rec[i, 2] == 1 and rec[i, 7] >= 2][0]
off, nnz = rec[r, 6], rec[r, 7]
j = off + int(np.argmax(num[off:off + nnz]))
num[j] = num[j] // 2
save(b, m, rec, idx, num); log["TA"] = dict(shard=1, record=int(r), leaf=m["leaves"][rec[r, 0]]["path"], system=int(rec[r, 1]))
# TB: negative numerator
d = copy("TB"); b, m, rec, idx, num = load(d, 0)
num[int(rec[5, 6])] = -num[int(rec[5, 6])]
save(b, m, rec, idx, num); log["TB"] = dict(shard=0, record=5)
# TC: delete the last leaf of shard 2
d = copy("TC"); b, m, rec, idx, num = load(d, 2)
li = len(m["leaves"]) - 1
gone = m["leaves"].pop()
rec = rec[rec[:, 0] != li]
save(b, m, rec, idx, num); log["TC"] = dict(deleted=gone["path"])
# TE: hinf header
d = copy("TE"); b, m, rec, idx, num = load(d, 0)
m["hinf"] = "1"; save(b, m, rec, idx, num); log["TE"] = "hinf=1"
# TF: D header
d = copy("TF"); b, m, rec, idx, num = load(d, 0)
m["D"] = "1/50"; save(b, m, rec, idx, num); log["TF"] = "D=1/50"
# TG: path of a split leaf replaced by its parent
d = copy("TG")
done = False
for k in range(4):
    b, m, rec, idx, num = load(d, k)
    for lf in m["leaves"]:
        if "/" in lf["path"]:
            old = lf["path"]
            lf["path"] = old.rsplit("/", 1)[0]
            # keep lo/hi consistent with the new path (so only the geometry/tiling can catch it)
            import importlib.util
            spec = importlib.util.spec_from_file_location("bbm", os.path.join(HERE, "bb.py"))
            sys.path.insert(0, HERE)
            from bb import box_of
            lo, hi = box_of(lf["path"])
            lf["lo"], lf["hi"] = [str(x) for x in lo], [str(x) for x in hi]
            save(b, m, rec, idx, num); log["TG"] = dict(old=old, new=lf["path"]); done = True
            break
    if done:
        break
# TI: swap records of system 0 ('cls') and system 40 ('alt') in leaf 0 of shard 0
d = copy("TI"); b, m, rec, idx, num = load(d, 0)
s0 = (rec[:, 0] == 0) & (rec[:, 1] == 0)
s1 = (rec[:, 0] == 0) & (rec[:, 1] == 40)
rec[s0, 1] = 40; rec[s1, 1] = 0
save(b, m, rec, idx, num); log["TI"] = dict(leaf=m["leaves"][0]["path"])
# TJ: sweep index tamper
d = copy("TJ"); b, m, rec, idx, num = load(d, 0)
r = [i for i in range(len(rec)) if rec[i, 2] == 0 and rec[i, 3] == 0][0]
rec[r, 3] = 7
save(b, m, rec, idx, num); log["TJ"] = dict(record=int(r), leaf=m["leaves"][rec[r, 0]]["path"])
json.dump(log, open(os.path.join(OUT, "tamper_log.json"), "w"), indent=1)
print(json.dumps(log))
