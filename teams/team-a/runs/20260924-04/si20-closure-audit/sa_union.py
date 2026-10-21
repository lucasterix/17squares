"""sa_union.py -- si20-closure-audit (own code): exact DOMAIN UNION of the SI20 certificate collection.

For the 34 jobs named by the producer's replay (9 computed jobs in certs_tile/, 25 renamed images in
certs_derived/) this script
  1. pins every certificate and header file by sha256 against BOTH the producer's replay summaries
     (out/replay_main.json, out/replay_derived.json, out/replay_derived2.json) and the non-author
     adversary's pin list (xaudit-c14-orbit20-2/out/audited_inputs_sha256.txt);
  2. validates every header STRUCTURALLY (the analogue of the rank-cut repair R1/R2): holes are exactly
     two distinct in-grid int cells equal to {(1,1),(2,2)} (14 occupied cells), si = 20, cells are among
     the 9 cells of the unique live component, signs in {+1,-1}, len(signs) = len(cells) in {1,2},
     strong within {wl, aa, ta}, no rank-cut / reduced-S1 declarations;
  3. validates every record: keys exactly {box, tree}; box has one closed rational interval per T square
     with 0 <= m0 <= m1 <= 41422/100000; the tree uses only the row families pk, tt, tc, ch, aa, ta
     (no rk / rkclip / ad leaves);
  4. binds coordinates to types exactly as the kernel does (box[i] <-> (cells[i], signs[i])), reorders
     them to a canonical type order, and adds the swapped box ONLY for two squares of the same type;
  5. decides exact coverage of the CLOSED domain [1/128, 41422/100000]^N by the union of CLOSED boxes,
     by coordinate compression (every elementary open grid cell lies in some box), with two independent
     cell tests (a 2D difference array and a direct containment search).
It imports nothing from the producer or other auditors.  Kernel validity of each record is a PREMISE
(checked by o20_verify.py [inherited], xk_verify.py [xaudit] and the separate si20-kernel-check).
Usage: python3 sa_union.py   (paths are fixed; writes out/sa_union.json; prints SA UNION PASS)"""
import bisect, gzip, hashlib, itertools, json, os, sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "20260923-04"))
PROD = os.path.join(ROOT, "c14-orbit20-2")
XAUD = os.path.join(ROOT, "xaudit-c14-orbit20-2")
MMIN, MMAX = Q(1, 128), Q(41422, 100000)
CELLS = [f"0{a}0{b}" for a in "12B" for b in "12B"]
FAMS = {"pk", "tt", "tc", "ch", "aa", "ta"}
BRANCH_FAMS = {"pk", "tt", "tc", "aa", "ta"}
MAIN = ["S_0102_p", "S_010B_p", "S_010B_m", "S_0B0B_p", "H1H1_pp", "H1H1_pp_ta", "H1H1_pm", "H1H1_pm_ta", "H1H1_pm_tb"]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def is_int(x):
    return type(x) is int


def check_header(h):
    holes = h["holes"]
    assert isinstance(holes, list) and len(holes) == 2
    for e in holes:
        assert isinstance(e, list) and len(e) == 2 and all(is_int(v) and 0 <= v <= 3 for v in e)
    assert holes[0] != holes[1] and {tuple(e) for e in holes} == {(1, 1), (2, 2)}
    occ = [(k, l) for k in range(4) for l in range(4) if [k, l] not in holes]
    assert len(occ) == 14
    assert h.get("si") == 20
    cells, signs = h["cells"], h["signs"]
    assert isinstance(cells, list) and isinstance(signs, list) and len(cells) == len(signs) and len(cells) in (1, 2)
    assert all(c in CELLS for c in cells), cells
    assert all(is_int(g) and g in (1, -1) for g in signs), signs
    assert set(h["strong"]) <= {"wl", "aa", "ta"}, h["strong"]
    for bad in ("rank_cut", "s1_reduced", "rk"):
        assert bad not in h, bad
    return list(zip(cells, signs))


def scan_tree(t, fams_used):
    """iterative scan: families of leaf rows and of branches; forbids unknown families."""
    stack = [t]
    while stack:
        u = stack.pop()
        if "e" in u:
            fams_used["empty"] = fams_used.get("empty", 0) + 1
            continue
        if "f" in u:
            for name, _y in u["f"]:
                f = name.split(":")[0]
                assert f in FAMS, ("unknown leaf row family", name)
                fams_used[f] = fams_used.get(f, 0) + 1
            continue
        if "z" in u:
            stack.append(u["lo"]); stack.append(u["hi"])
            continue
        f = u["b"].split(":")[0]
        assert f in BRANCH_FAMS, ("unknown branch family", u["b"])
        fams_used["b:" + f] = fams_used.get("b:" + f, 0) + 1
        stack.extend(u["c"].values())


def type_key(t):
    c, g = t
    return (CELLS.index(c), -g)          # canonical order: cell order, then + before -


def covers(boxes, N):
    """exact: does the union of the closed boxes contain [MMIN,MMAX]^N ?  Returns (bool, #cells)."""
    if N == 1:
        xs = sorted(set([MMIN, MMAX] + [p for b in boxes for p in b[0] if MMIN < p < MMAX]))
        for a, c in zip(xs, xs[1:]):
            mid = (a + c) / 2
            if not any(b[0][0] <= a and c <= b[0][1] for b in boxes):
                return False, len(xs) - 1
        return True, len(xs) - 1
    xs = sorted(set([MMIN, MMAX] + [p for b in boxes for p in b[0] if MMIN < p < MMAX]))
    ys = sorted(set([MMIN, MMAX] + [p for b in boxes for p in b[1] if MMIN < p < MMAX]))
    nx, ny = len(xs) - 1, len(ys) - 1
    # method 1: 2D difference array of the elementary cells contained in each box
    diff = [[0] * (ny + 1) for _ in range(nx + 1)]
    for b in boxes:
        i0 = bisect.bisect_left(xs, max(b[0][0], MMIN)); i1 = bisect.bisect_right(xs, min(b[0][1], MMAX)) - 1
        j0 = bisect.bisect_left(ys, max(b[1][0], MMIN)); j1 = bisect.bisect_right(ys, min(b[1][1], MMAX)) - 1
        # cells i in [i0, i1-1] have [xs[i], xs[i+1]] inside [b0, b1]
        if i1 - i0 >= 1 and j1 - j0 >= 1:
            diff[i0][j0] += 1; diff[i1][j0] -= 1; diff[i0][j1] -= 1; diff[i1][j1] += 1
    acc = [[0] * (ny + 1) for _ in range(nx + 1)]
    ok1 = True
    for i in range(nx):
        for j in range(ny):
            acc[i][j] = diff[i][j] + (acc[i - 1][j] if i else 0) + (acc[i][j - 1] if j else 0) - (acc[i - 1][j - 1] if i and j else 0)
            if acc[i][j] <= 0:
                ok1 = False
    # method 2: direct containment of each elementary cell in some box
    ok2 = True
    for i in range(nx):
        for j in range(ny):
            x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
            if not any(b[0][0] <= x0 and x1 <= b[0][1] and b[1][0] <= y0 and y1 <= b[1][1] for b in boxes):
                ok2 = False
                break
        if not ok2:
            break
    assert ok1 == ok2, "cover methods disagree"
    return ok1, nx * ny


def main():
    # 1. pins
    summ = {}
    for f in ("replay_main.json", "replay_derived.json", "replay_derived2.json"):
        d = json.load(open(os.path.join(PROD, "out", f)))
        assert d["_verifier_sha256"] == "72f6a5986e5edd24e6f2cc4ebb140b30c21d511d6042c92e15831608a607b7bd"
        for k, v in d.items():
            if not k.startswith("_"):
                assert k not in summ
                summ[k] = v
    xpins = {}
    for line in open(os.path.join(XAUD, "out", "audited_inputs_sha256.txt")):
        h, p = line.split()
        xpins[p] = h
    derived = sorted(os.path.basename(p)[:-9] for p in os.listdir(os.path.join(PROD, "certs_derived")) if p.endswith(".jsonl.gz"))
    jobs = [("certs_tile", j) for j in MAIN] + [("certs_derived", j) for j in derived]
    assert len(jobs) == 34 and set(summ) == {j for _, j in jobs}, (len(jobs), sorted(set(summ) ^ {j for _, j in jobs}))
    groups, fam_tot, nrec, pinlog = {}, {}, 0, {}
    for sub, j in jobs:
        cp = os.path.join(PROD, sub, j + ".jsonl.gz"); hp = os.path.join(PROD, sub, j + ".header.json")
        cs, hs = sha(cp), sha(hp)
        assert summ[j]["cert_sha256"] == cs and summ[j]["header_sha256"] == hs and summ[j]["ok"], j
        assert xpins.get(f"{sub}/{j}.jsonl.gz") == cs and xpins.get(f"{sub}/{j}.header.json") == hs, ("xaudit pin", j)
        pinlog[j] = {"cert": cs, "header": hs}
        h = json.load(open(hp))
        types = check_header(h)
        assert summ[j]["cells"] == h["cells"] and summ[j]["signs"] == h["signs"] and summ[j]["holes"] == h["holes"]
        N = len(types)
        order = sorted(range(N), key=lambda i: type_key(types[i]))
        key = tuple(types[i] for i in order)
        same = N == 2 and types[0] == types[1]
        boxes, fams = [], {}
        with gzip.open(cp, "rt") as fh:
            for line in fh:
                r = json.loads(line)
                assert set(r.keys()) == {"box", "tree"}
                b = r["box"]
                assert isinstance(b, list) and len(b) == N
                bq = []
                for iv in b:
                    assert isinstance(iv, list) and len(iv) == 2
                    m0, m1 = Q(iv[0]), Q(iv[1])
                    assert 0 <= m0 <= m1 <= MMAX
                    bq.append((m0, m1))
                scan_tree(r["tree"], fams)
                ob = tuple(bq[i] for i in order)
                boxes.append(ob)
                if same:
                    boxes.append((ob[1], ob[0]))
                nrec += 1
        assert len([1 for _ in boxes]) == summ[j]["boxes"] * (2 if same else 1)
        for f, c in fams.items():
            fam_tot[f] = fam_tot.get(f, 0) + c
        g = groups.setdefault(key, {"jobs": [], "boxes": [], "uses_ta": False, "jb": {}})
        g["jobs"].append(j)
        g["jb"][j] = list(boxes)
        g["boxes"] += boxes
        g["uses_ta"] = g["uses_ta"] or ("ta" in h["strong"])
        g.setdefault("fams", {})
        for f, c in fams.items():
            g["fams"][f] = g["fams"].get(f, 0) + c
    assert nrec == 4854, nrec
    # 5. coverage
    res = {"records": nrec, "jobs": len(jobs), "row_families_total": fam_tot, "types": {}, "pins": pinlog}
    closed_single, closed_pair = [], []
    for key, g in sorted(groups.items(), key=lambda kv: [type_key(t) for t in kv[0]]):
        N = len(key)
        ok, ncell = covers(g["boxes"], N)
        name = "|".join(f"{c}{'+' if s > 0 else '-'}" for c, s in key)
        ta_used = g["fams"].get("ta", 0) + g["fams"].get("b:ta", 0)
        res["types"][name] = {"jobs": g["jobs"], "boxes_oriented": len(g["boxes"]), "grid_cells": ncell, "closed": ok,
                              "ta_leaf_rows": g["fams"].get("ta", 0), "ta_branches": g["fams"].get("b:ta", 0)}
        print(f"{name:14s} jobs {len(g['jobs']):2d} boxes {len(g['boxes']):5d} grid {ncell:5d}  {'CLOSED' if ok else 'OPEN'}  ta rows {g['fams'].get('ta',0)}")
        if ok:
            (closed_single if N == 1 else closed_pair).append([list(t) for t in key])
    res["closed_single"] = closed_single
    res["closed_pair"] = closed_pair
    # ablations (information: which ingredients are load-bearing for coverage; soundness does not use them)
    abl = {}
    perjob = {}
    for key, g in groups.items():
        for j in g["jobs"]:
            perjob[j] = key
    for key, g in groups.items():
        name = "|".join(f"{c}{'+' if s > 0 else '-'}" for c, s in key)
        if len(key) == 2 and key[0] == key[1]:
            abl[name + ": without label-exchange copies"] = covers(g["boxes"][0::2], 2)[0]
        elif len(key) == 2:
            src_jobs = [j for j in g["jobs"] if "DS" not in j]
            ds_jobs = [j for j in g["jobs"] if "DS" in j]
            bx_src = [b for j in src_jobs for b in g["jb"][j]]
            bx_ds = [b for j in ds_jobs for b in g["jb"][j]]
            abl[name + ": source jobs only (no DS/HDS images)"] = covers(bx_src, 2)[0]
            abl[name + ": DS/HDS images only"] = covers(bx_ds, 2)[0]
            abl[name + ": DS/HDS boxes mis-oriented (coordinates not swapped)"] = covers(bx_src + [(b[1], b[0]) for b in bx_ds], 2)[0]
        else:
            nec = 0
            for i in range(len(g["boxes"])):
                if not covers(g["boxes"][:i] + g["boxes"][i + 1:], 1)[0]:
                    nec += 1
            abl[name + ": boxes individually necessary"] = f"{nec} of {len(g['boxes'])}"
    # rank-cut independence: the H16-R3 pair cut [1/128, r]^2 is never added; state its coverage explicitly
    r = Q(54310919, 1073741824)
    for key, g in groups.items():
        if len(key) == 2:
            name = "|".join(f"{c}{'+' if s > 0 else '-'}" for c, s in key)
            corner = [b for b in g["boxes"] if b[0][0] <= MMIN and b[1][0] <= MMIN]
            abl[name + ": rank-cut corner covered by certified boxes (no cut used)"] = bool(corner)
    # self-tests of the cover routine (closed boundaries, sensitivity)
    h = (MMIN + MMAX) / 2
    assert covers([((MMIN, h),), ((h, MMAX),)], 1)[0]
    assert not covers([((MMIN, h),), ((h + Q(1, 10 ** 30), MMAX),)], 1)[0]
    assert covers([((MMIN, h), (MMIN, MMAX)), ((h, MMAX), (MMIN, h)), ((h, MMAX), (h, MMAX))], 2)[0]
    assert not covers([((MMIN, h), (MMIN, MMAX)), ((h, MMAX), (MMIN, h))], 2)[0]
    assert not covers([((MMIN, MMAX), (MMIN, MMAX - Q(1, 10 ** 40)))], 2)[0]
    res["ablations"] = abl
    for k in sorted(abl):
        print("  ablation/info:", k, "->", abl[k])
    json.dump(res, open(os.path.join(HERE, "out", "sa_union.json"), "w"), indent=1, default=str)
    print("row families (leaf rows / branches):", {k: fam_tot[k] for k in sorted(fam_tot)})
    print("closed single types:", len(closed_single), " closed pair types:", len(closed_pair))
    assert len(closed_single) == 14 and len(closed_pair) == 6
    print("SA UNION PASS")


if __name__ == "__main__":
    main()
