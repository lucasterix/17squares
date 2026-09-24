"""c14x_msymm.py (mov-d shard, run 20260923-04; NEW helper, disclosed; not evidence by itself).
Derive the certificate of a decoupled MOVING pair/triple job from the complete certificate of
the job obtained by permuting T squares that lie in the SAME region cell.  Only the relabelling
perm of the T squares is used (no geometric map): it reuses the renaming code Map (tree, row,
disjunction, option, box, z-variable) of the round-1 helper c14x_symm.py (byte-identical copy
of teams/team-a/runs/20260923-01/c14-shards/const-0/c14x_symm.py) with swapxy = flip = False.

Why the image is a certificate of the image job (the verifier re-checks it anyway): the
relaxation R14 ^ X14 of a job is determined by the list of (region, sign, tilt box) of its T
squares; its rows are per square (tc:i, pk:i) and per unordered pair (tt:i:j).  Relabelling the
squares by perm maps the rows of the source instance onto the rows of the image instance with
identical coefficients (tt pair names are re-sorted and the orientation g flips when the pair
order flips -- c14x_symm.Map.tt), so every Farkas leaf maps to a Farkas leaf and every branch
over all options of a disjunction to a branch over all options of the image disjunction.  The
image box of a leaf is the permuted box, so the image leaves tile the permuted F-domain, which
equals the image job's F-domain because the permuted squares have the same region cell.

API: derive(cert_dir, src_record, perm) -> summary record of the image job (writes its gz).
"""
import gzip
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R          # noqa: E402  (job naming, F-domain leaves)
import c14x_tile as TT        # noqa: E402  (pattern data only)
from c14x_symm import Map as _Map     # noqa: E402


class Map(_Map):
    """perm-only relabelling: core keys (hole-pattern cores of the moving structure) are fixed,
    since no geometric map is applied; everything else is c14x_symm.Map with swapxy=flip=False."""
    def core(self, key):
        return key


def image_signs(signs, perm):
    out = [None] * len(signs)
    for i in range(len(signs)):
        out[perm[i]] = signs[i]
    return out


def derive(cdir, js, perm):
    level = js["job"].split("_")[0]
    assert level in ("mpairs", "mtriples"), "decoupled moving levels only"
    assert not js["open"], "source job is not complete"
    N = len(js["regions"])
    assert sorted(perm) == list(range(N))
    regs = [tuple(r) for r in js["regions"]]
    for i in range(N):
        assert regs[perm[i]] == regs[i], "perm must only exchange squares of the same cell"
    st = TT.load_patterns()[js["si"]]
    M = Map(st, False, False, list(perm))
    signs = image_signs(js["signs"], perm)
    dst = R.job_name(level, js["si"], regs, signs)
    ib = [M.box(b) for b in js["init_boxes"]]
    fl = [R.fleaves("m", js["si"], regs[q], signs[q]) for q in range(N)]
    expect = set(tuple(tuple(x) for x in p) for p in itertools.product(*fl))
    got = set(tuple(tuple(x) for x in b) for b in ib)
    assert expect == got, "image F-domain differs"
    out = os.path.join(cdir, dst + ".jsonl.gz")
    assert not os.path.exists(out), ("refusing to overwrite", out)
    nb = 0
    with gzip.open(os.path.join(cdir, js["job"] + ".jsonl.gz"), "rt") as fi, gzip.open(out + ".tmp", "wt") as fo:
        for line in fi:
            rec = json.loads(line)
            fo.write(json.dumps({"box": M.box(rec["box"]), "tree": M.tree(rec["tree"])},
                                separators=(",", ":")) + "\n")
            nb += 1
    assert nb == js["boxes"]
    os.replace(out + ".tmp", out)
    return {"job": dst, "si": js["si"], "regions": [list(r) for r in regs], "signs": signs,
            "init": js["init"], "depth": js["depth"], "boxes": nb,
            "farkas_leaves": js["farkas_leaves"], "open": [], "secs": 0.0, "init_boxes": ib,
            "labels": True, "derived": {"from": js["job"], "map": "none", "perm": list(perm)}}


if __name__ == "__main__":
    # test usage: c14x_msymm.py CERTDIR LEVEL SRCJOB PERM  -> prints the image record summary
    cdir, level, src, perm = sys.argv[1], sys.argv[2], sys.argv[3], [int(c) for c in sys.argv[4]]
    recs = {r["job"]: r for r in json.load(open(os.path.join(cdir, level + "_summary.json")))}
    r = derive(cdir, recs[src], perm)
    print("derived", r["job"], "from", src, perm, "boxes", r["boxes"])
