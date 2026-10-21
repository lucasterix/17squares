"""prefix_check.py -- si4-verify task 1 (own code; exact Fractions; no kernel arithmetic; no assert statements).

Checks, on the frozen object teams/team-a/runs/20260924-06/c14r3-moving/work4/certs/:
 (a) every file's sha256 equals FROZEN_SHA256_SPAWNER.txt;
 (b) the cff8876f start state: START_SHA256.txt entries equal MERGED_R2_CERT_MANIFEST.json, the merged files
     still have those bytes, and START_mtriples_summary_si4.json records equal the merged records;
 (c) for the 3 jobs continued from cff8876f state (ahh_mpm, chh_ppm, chh_ppp): the decompressed original
     certificate lines are a byte-identical PREFIX of the decompressed new lines (the gzip streams are
     recompressed by c14x_cont.work, so compressed bytes cannot be a prefix); the summary record keeps job, si,
     regions, signs, init, depth and init_boxes; the old cont_slices are a prefix of the new ones; box counts add
     up; and every NEW leaf box lies inside exactly one open 'T' box of the old record (the continuation only
     refines boxes that were open);
 (d) for the 3 symmetry-derived jobs: the file is a full certificate file (one record per box, boxes == record),
     line i's box is the permuted box of the source's line i (image[p[k]] = source[k]), init_boxes are the
     permuted source init_boxes, signs are the permuted source signs, the regions are unchanged and the
     permutation only exchanges squares of equal cell; the trees are NOT checked here (both kernels verify each
     derived file as a certificate of its own sign class);
 (e) the 6 si-4 records already complete at cff8876f are unchanged in the new summary.
Usage: /opt/homebrew/bin/python3 prefix_check.py  -> writes prefix_check.json; prints PREFIX CHECK PASS/FAIL.
"""
import gzip
import hashlib
import json
import os
import sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.normpath(os.path.join(HERE, "..", ".."))
MERGE = os.path.join(RUNS, "20260923-03", "c14r2-merge")
W4 = os.path.join(RUNS, "20260924-06", "c14r3-moving", "work4")
FROZ = os.path.join(W4, "certs")
PRE = "mtriples_04_"
CONT = [PRE + "0e001e11-0e111e22-0e111e22_mpm", PRE + "0e111e11-0e111e22-0e111e22_ppm",
        PRE + "0e111e11-0e111e22-0e111e22_ppp"]
KEEP = ("job", "si", "regions", "signs", "init", "depth", "init_boxes")
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)
        print("FAIL", msg, flush=True)
    return cond


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def lines(p):
    with gzip.open(p, "rb") as fh:
        return fh.read().split(b"\n")


def qbox(b):
    return tuple((Q(x[0]), Q(x[1])) for x in b)


def inside(a, B):
    return all(B[k][0] <= a[k][0] and a[k][1] <= B[k][1] for k in range(len(a)))


def cnt(t):
    if "f" in t or "e" in t:
        return 1
    if "z" in t:
        return cnt(t["lo"]) + cnt(t["hi"])
    return sum(cnt(c) for c in t["c"].values())


def main():
    res = {"frozen": {}, "continued": {}, "derived": {}, "unchanged": []}
    # (a)
    for ln in open(os.path.join(W4, "FROZEN_SHA256_SPAWNER.txt")):
        h, p = ln.split()
        f = os.path.basename(p)
        got = sha(os.path.join(FROZ, f))
        res["frozen"][f] = got
        check(got == h, "frozen sha256 " + f)
    check(sorted(os.listdir(FROZ)) == sorted(res["frozen"]), "frozen dir holds exactly the listed files")
    # (b)
    man2 = json.load(open(os.path.join(MERGE, "MERGED_R2_CERT_MANIFEST.json")))["certs"]["files"]
    for ln in open(os.path.join(W4, "START_SHA256.txt")):
        h, p = ln.split()
        f = os.path.basename(p)
        if f.endswith(".jsonl.gz"):
            check(man2[f]["sha256"] == h, "START entry vs merged manifest " + f)
            check(sha(os.path.join(MERGE, "certs", f)) == h, "merged file bytes " + f)
    start = json.load(open(os.path.join(W4, "START_mtriples_summary_si4.json")))
    merged = {r["job"]: r for r in json.load(open(os.path.join(MERGE, "certs", "mtriples_summary.json")))}
    check(all(merged[r["job"]] == r for r in start), "START records equal merged records")
    check(sorted(r["job"] for r in merged.values() if r["si"] == 4 and r["job"].startswith(PRE + "0e001e11-0e111e22-0e111e22")
                 or r["si"] == 4 and r["job"].startswith(PRE + "0e111e11-0e111e22-0e111e22"))
          == sorted(r["job"] for r in start), "START = all merged records of the two si-4 multisets")
    old = {r["job"]: r for r in start}
    new = {r["job"]: r for r in json.load(open(os.path.join(FROZ, "mtriples_summary.json")))}
    check(set(old) <= set(new), "every start record present in the new summary")
    # (c)
    for j in CONT:
        ro, rn = old[j], new[j]
        Lo = lines(os.path.join(MERGE, "certs", j + ".jsonl.gz"))
        Ln = lines(os.path.join(FROZ, j + ".jsonl.gz"))
        check(Lo[-1] == b"" and Ln[-1] == b"", "files end with newline " + j)
        Lo, Ln = Lo[:-1], Ln[:-1]
        check(len(Lo) == ro["boxes"] and len(Ln) == rn["boxes"], "line counts equal summary boxes " + j)
        check(Ln[:len(Lo)] == Lo, "old lines are a byte-identical prefix " + j)
        for k in KEEP:
            check(ro[k] == rn[k], "summary field kept: %s %s" % (k, j))
        oc, nc = ro.get("cont_slices", []), rn.get("cont_slices", [])
        check(nc[:len(oc)] == oc, "old cont_slices prefix " + j)
        added = nc[len(oc):]
        check(sum(s["new_boxes"] for s in added) == rn["boxes"] - ro["boxes"], "box counts add up " + j)
        check(bool(added) and added[0]["start_boxes"] == len(ro["open"]), "first new slice starts from the old open boxes " + j)
        check(all(o[-1] == "T" for o in ro["open"]) and not rn["open"], "old open boxes all T; new record complete " + j)
        T = [qbox(o[:-1]) for o in ro["open"]]
        nleaf_new, bad = 0, 0
        for ln in Ln[len(Lo):]:
            rec = json.loads(ln)
            b = qbox(rec["box"])
            if sum(1 for t in T if inside(b, t)) != 1:
                bad += 1
            nleaf_new += cnt(rec["tree"])
        check(bad == 0, "every new leaf box inside exactly one old T box " + j)
        nleaf_old = sum(cnt(json.loads(ln)["tree"]) for ln in Lo)
        check(nleaf_old == ro["farkas_leaves"] and nleaf_old + nleaf_new == rn["farkas_leaves"],
              "tree-leaf counts equal summary farkas_leaves " + j)
        res["continued"][j] = {"old_boxes": len(Lo), "new_boxes": len(Ln), "old_T_open": len(T),
                               "old_leaves": nleaf_old, "new_leaves_total": nleaf_old + nleaf_new,
                               "new_slices": len(added), "bad_new_boxes": bad}
    # (d)
    for j, rn in new.items():
        dv = rn.get("derived")
        if not dv or j + ".jsonl.gz" not in res["frozen"]:
            continue        # round-2 derived records (unchanged, not in the frozen dir) are covered by (e)
        src, perm = new[dv["from"]], dv["perm"]
        N = len(perm)
        check(dv.get("map") == "none" and sorted(perm) == list(range(N)), "derived: perm-only map " + j)
        regs = [tuple(r) for r in src["regions"]]
        check(all(regs[perm[i]] == regs[i] for i in range(N)), "derived: perm fixes cells " + j)
        check([tuple(r) for r in rn["regions"]] == regs, "derived: regions unchanged " + j)
        img = [None] * N
        for i in range(N):
            img[perm[i]] = src["signs"][i]
        check(rn["signs"] == img, "derived: signs are the permuted source signs " + j)
        check(rn["signs"] != src["signs"], "derived: a different sign class " + j)

        def pb(b):
            o = [None] * N
            for i in range(N):
                o[perm[i]] = b[i]
            return o
        check(sorted(map(json.dumps, rn["init_boxes"])) == sorted(json.dumps(pb(b)) for b in src["init_boxes"]),
              "derived: init_boxes permuted " + j)
        Ls = lines(os.path.join(FROZ, dv["from"] + ".jsonl.gz"))[:-1]
        Ld = lines(os.path.join(FROZ, j + ".jsonl.gz"))[:-1]
        check(len(Ld) == rn["boxes"] == len(Ls) == src["boxes"], "derived: full record count " + j)
        badb, nleaf, same_tree = 0, 0, 0
        for a, b in zip(Ls, Ld):
            ra, rb = json.loads(a), json.loads(b)
            if rb["box"] != pb(ra["box"]):
                badb += 1
            nleaf += cnt(rb["tree"])
            same_tree += rb["tree"] == ra["tree"]
        check(badb == 0, "derived: every box is the permuted source box " + j)
        check(nleaf == rn["farkas_leaves"], "derived: leaf count " + j)
        check(Ld != Ls, "derived: file differs from source (not a pointer or copy) " + j)
        res["derived"][j] = {"from": dv["from"], "perm": perm, "records": len(Ld), "leaves": nleaf,
                             "records_with_identical_tree_text": same_tree}
    # (e)
    for j, ro in old.items():
        if j in CONT:
            continue
        check(new[j] == ro, "unchanged complete record " + j)
        check(not os.path.exists(os.path.join(FROZ, j + ".jsonl.gz")), "not re-written in frozen dir " + j)
        res["unchanged"].append(j)
    res["fails"] = fails
    json.dump(res, open(os.path.join(HERE, "prefix_check.json"), "w"), indent=1)
    for j, v in res["continued"].items():
        print("continued", j[12:], v)
    for j, v in res["derived"].items():
        print("derived", j[12:], "from", v["from"][12:], v["perm"], v["records"], v["leaves"],
              "identical-tree records", v["records_with_identical_tree_text"])
    print("unchanged records", len(res["unchanged"]))
    print("PREFIX CHECK PASS" if not fails else "PREFIX CHECK FAIL (%d)" % len(fails))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
