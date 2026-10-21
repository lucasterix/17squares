"""c14x_symm.py -- shard const-0 helper (NEW file, not producer code): derive the certificate
of a decoupled pair/triple job from the certificate of its image under a symmetry of the
hole structure.  The output has EXACTLY the producer's certificate format (one JSON record
per tilt box: {"box": [...], "tree": ...}) and a summary record in the driver's format, so the
byte-identical producer verifier c14x_verify.py checks it like any other job.  Nothing here
is evidence by itself: a derived job counts only after c14x_verify.py has checked it.

Symmetries (exact isometries of [0,V]^2 that preserve the hole set of the structure):
  swapxy : (x,y) -> (y,x)            orientation sign flips; frame u <-> v
  flip   : (x,y) -> (V-x, V-y)       orientation sign kept;  frame n -> -n
and a permutation of the T squares ("perm", e.g. [1,0]).
Renaming rules (derivations in SHARD.txt, section "Symmetry transfer"):
  variables  X_i/Y_i -> X_pi(i)/Y_pi(i), swapped by swapxy; z-split value c -> V-c and
             lo<->hi under flip
  tc:i:kl:opt  kl -> lk (swapxy), (3-k)(3-l) (flip); opt xr<->yu, xl<->yd, u<->v (swapxy);
               xr<->xl, yu<->yd, u+<->u-, v+<->v- (flip)
  tt:i:j:o k g i<j re-sorted; o -> pi(o); g -> -g if pi swaps i,j; u<->v (swapxy); g -> -g (flip)
  pk:i:S:...   L<->B, R<->T (swapxy); L<->R, B<->T, m -> 4-m, lo<->hi (flip)
Coupled rows (ch:, lc, hc) are not handled (the tool refuses them).

Usage:
  python3 c14x_symm.py LEVEL SRC_JOB MAP PERM
     MAP in {none, swapxy, flip, swapxy+flip}; PERM like 01, 10 or auto (canonical order)
  reads  certs/LEVEL_summary.json (or certs/<SRC_JOB>.summary.json staged) and
         certs/<SRC_JOB>.jsonl.gz
  writes certs/<DST_JOB>.jsonl.gz and symm_staged/<DST_JOB>.summary.json
"""
import gzip
import itertools
import json
import os
import sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R            # noqa: E402  (job naming only)
import c14x_tile as TT          # noqa: E402  (structure data only)
from c14x_common import V       # noqa: E402

CERT = os.path.join(HERE, "certs")
STAGE = os.path.join(HERE, "symm_staged")
OUTC = os.environ.get("C14X_SYMM_OUTDIR", CERT)          # test runs may redirect output
OUTS = os.environ.get("C14X_SYMM_OUTDIR", STAGE)


class Map:
    def __init__(self, st, swapxy, flip, perm):
        self.st, self.swapxy, self.flip, self.perm = st, swapxy, flip, perm
        self.N = len(perm)

    # ---- structure-level maps
    def band(self, b):
        return 3 - b if self.flip else b

    def comp_index(self, axis, idx):
        """index of the image of component idx of axis (0=x,1=y) on the image axis."""
        comps = self.st["cx"] if axis == 0 else self.st["cy"]
        lo, hi, bands = comps[idx]
        if self.flip:
            lo, hi, bands = V - hi, V - lo, sorted(3 - b for b in bands)
        tax = 1 - axis if self.swapxy else axis
        tcomps = self.st["cx"] if tax == 0 else self.st["cy"]
        for k, (a, b, bb) in enumerate(tcomps):
            if a == lo and b == hi and list(bb) == list(bands):
                return k
        raise AssertionError("component has no image")

    def label(self, lab):
        if lab in ("*", "B"):
            return lab
        return str(self.band(int(lab)))

    def region(self, reg):
        if len(reg) == 2:
            ix, lx, iy, ly = reg[0], "*", reg[1], "*"
        else:
            ix, lx, iy, ly = reg
        nx, nlx = self.comp_index(0, ix), self.label(lx)
        ny, nly = self.comp_index(1, iy), self.label(ly)
        if self.swapxy:
            nx, nlx, ny, nly = ny, nly, nx, nlx
        if lx == "*" and ly == "*":
            return (nx, ny)
        return (nx, nlx, ny, nly)

    def core(self, key):
        k, l = int(key[0]), int(key[1])
        if self.flip:
            k, l = 3 - k, 3 - l
        if self.swapxy:
            k, l = l, k
        return f"{k}{l}"

    # ---- variables
    def var(self, j):
        assert j < 2 * self.N, "core-centre variable (coupled mode) not supported"
        i, ax = divmod(j, 2)
        if self.swapxy:
            ax = 1 - ax
        return 2 * self.perm[i] + ax

    # ---- names
    def tc_opt(self, o):
        if self.swapxy:
            o = {"xr": "yu", "yu": "xr", "xl": "yd", "yd": "xl", "u+": "v+", "v+": "u+",
                 "u-": "v-", "v-": "u-"}[o]
        if self.flip:
            o = {"xr": "xl", "xl": "xr", "yu": "yd", "yd": "yu", "u+": "u-", "u-": "u+",
                 "v+": "v-", "v-": "v+"}[o]
        return o

    def side(self, sd):
        if self.swapxy:
            sd = {"L": "B", "B": "L", "R": "T", "T": "R"}[sd]
        if self.flip:
            sd = {"L": "R", "R": "L", "B": "T", "T": "B"}[sd]
        return sd

    def tt(self, i, j, o, k, g):
        ni, nj = self.perm[i], self.perm[j]
        no = self.perm[o]
        if ni > nj:
            ni, nj = nj, ni
            g = -g
        if self.swapxy:
            k = {"u": "v", "v": "u"}[k]
        if self.flip:
            g = -g
        return ni, nj, no, k, g

    def disj(self, name):
        p = name.split(":")
        if p[0] == "tc":
            return f"tc:{self.perm[int(p[1])]}:{self.core(p[2])}"
        if p[0] == "pk":
            return f"pk:{self.perm[int(p[1])]}:{self.side(p[2])}"
        if p[0] == "tt":
            i, j = int(p[1]), int(p[2])
            ni, nj = sorted((self.perm[i], self.perm[j]))
            return f"tt:{ni}:{nj}"
        raise AssertionError(("unsupported disjunction", name))

    def option(self, dname, on):
        p = dname.split(":")
        if p[0] == "tc":
            return self.tc_opt(on)
        if p[0] == "pk":
            if on == "np":
                return on
            m = int(on[1:])
            return f"m{4 - m if self.flip else m}"
        if p[0] == "tt":
            i, j = int(p[1]), int(p[2])
            o, k, g = int(on[0]), on[1], (1 if on[2] == "+" else -1)
            ni, nj, no, nk, ng = self.tt(i, j, o, k, g)
            return f"{no}{nk}{'+' if ng > 0 else '-'}"
        raise AssertionError(dname)

    def row(self, name):
        p = name.split(":")
        if p[0] == "tc":
            return f"tc:{self.perm[int(p[1])]}:{self.core(p[2])}:{self.tc_opt(p[3])}"
        if p[0] == "tt":
            i, j = int(p[1]), int(p[2])
            code = p[3]
            o, k, g = int(code[0]), code[1], int(code[2:])
            ni, nj, no, nk, ng = self.tt(i, j, o, k, g)
            return f"tt:{ni}:{nj}:{no}{nk}{ng:+d}"
        if p[0] == "pk":
            i, sd, opt = int(p[1]), p[2], p[3]
            head = f"pk:{self.perm[i]}:{self.side(sd)}"
            if opt == "np":
                assert len(p) == 4
                return head + ":np"
            m = int(opt[1:])
            part = p[4]
            assert part in ("p", "lo", "hi"), ("coupled linked row not supported", name)
            if self.flip:
                m = 4 - m
                part = {"p": "p", "lo": "hi", "hi": "lo"}[part]
            return f"{head}:m{m}:{part}"
        raise AssertionError(("unsupported row", name))

    def tree(self, t):
        if "e" in t:
            return {"e": 1}
        if "f" in t:
            return {"f": [[self.row(n), y] for n, y in t["f"]]}
        if "z" in t:
            j, c = int(t["z"][0]), Q(t["z"][1])
            nj = self.var(j)
            # the flipped coordinate of variable j: z' = V - z
            if self.flip:
                return {"z": [nj, str(V - c)], "lo": self.tree(t["hi"]), "hi": self.tree(t["lo"])}
            return {"z": [nj, str(c)], "lo": self.tree(t["lo"]), "hi": self.tree(t["hi"])}
        d = t["b"]
        return {"b": self.disj(d), "c": {self.option(d, on): self.tree(sub) for on, sub in t["c"].items()}}

    def box(self, b):
        out = [None] * self.N
        for i in range(self.N):
            out[self.perm[i]] = b[i]
        return out


def main():
    level, src, mapname, perm = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    assert level in ("pairs", "triples"), "decoupled levels only"
    swapxy = "swapxy" in mapname
    flip = "flip" in mapname
    sp = os.path.join(CERT, f"{level}_summary.json")
    recs = {}
    if os.path.exists(sp):
        recs = {r["job"]: r for r in json.load(open(sp))}
    for stp in (os.path.join(STAGE, src + ".summary.json"), os.path.join(CERT, src + ".summary.json")):
        if src not in recs and os.path.exists(stp):
            recs[src] = json.load(open(stp))
    js = recs[src]
    assert not js["open"], "source job is not complete"
    st = TT.load_structures()[js["si"]]
    N = len(js["regions"])
    if perm == "auto":
        # order the image squares as c14x_run.labeled_regions orders cells (the order the
        # verifier's closure uses to look jobs up); ties keep the source order
        order = [R.reg_code(r) for r in R.labeled_regions(st)]
        M0 = Map(st, swapxy, flip, list(range(N)))
        imgc = [order.index(R.reg_code(M0.region(tuple(r)))) for r in js["regions"]]
        srt = sorted(range(N), key=lambda i: (imgc[i], i))
        perm = [0] * N
        for newpos, i in enumerate(srt):
            perm[i] = newpos
    else:
        perm = [int(c) for c in perm]
    M = Map(st, swapxy, flip, perm)
    assert sorted(perm) == list(range(N))
    regs = [None] * N
    signs = [None] * N
    for i in range(N):
        regs[perm[i]] = M.region(tuple(js["regions"][i]))
        signs[perm[i]] = -js["signs"][i] if swapxy else js["signs"][i]
    # the image hole set must be the same structure
    holes = sorted(tuple(h) for h in st["holes"])
    img = []
    for h in holes:
        k, l = h
        if flip:
            k, l = 3 - k, 3 - l
        if swapxy:
            k, l = l, k
        img.append((k, l))
    assert sorted(img) == holes, "map does not preserve the hole set"
    dst = R.job_name(level, js["si"], regs, signs)
    ib = [M.box(b) for b in js["init_boxes"]]
    # the image job's F-domain initial boxes must be the product of its singles' open leaves
    fl = [R.fleaves("", js["si"], regs[q], signs[q]) for q in range(N)]
    expect = set(tuple(tuple(x) for x in p) for p in itertools.product(*fl))
    got = set(tuple(tuple(x) for x in b) for b in ib)
    assert expect == got, "image F-domain differs; transfer not applicable"
    out = os.path.join(OUTC, dst + ".jsonl.gz")
    assert not os.path.exists(out), ("refusing to overwrite", out)
    nb = 0
    with gzip.open(os.path.join(CERT, src + ".jsonl.gz"), "rt") as fi, gzip.open(out, "wt") as fo:
        for line in fi:
            rec = json.loads(line)
            fo.write(json.dumps({"box": M.box(rec["box"]), "tree": M.tree(rec["tree"])},
                                separators=(",", ":")) + "\n")
            nb += 1
    assert nb == js["boxes"]
    summ = {"job": dst, "si": js["si"], "regions": [list(r) for r in regs], "signs": signs,
            "init": js["init"], "depth": js["depth"], "boxes": nb,
            "farkas_leaves": js["farkas_leaves"], "open": [], "secs": 0.0, "init_boxes": ib,
            "labels": True, "derived": {"from": src, "map": mapname, "perm": perm}}
    os.makedirs(OUTS, exist_ok=True)
    with open(os.path.join(OUTS, dst + ".summary.json"), "w") as fh:
        json.dump(summ, fh)
    print("derived", dst, "from", src, mapname, perm, "boxes", nb)


if __name__ == "__main__":
    main()
