"""kc_triple_selftest.py -- end-to-end self-test of the N = 3 (ctriples) code path of kc_replay.py.

Builds, in kc_selftest/certs/ (my own directory), a SYNTHETIC but mathematically valid ctriples job
from a verified coupled pair job of c14-merge (cpairs_20_0102-0102_pp): the triple (0102, 0102, X) with
signs (+,+,+).  Each pair record (box b0 x b1, tree) is paired with each F-domain box f of (X,+);
the record (b0 x b1 x f, same tree) is valid because the pair relaxation is a sub-relaxation of the
triple one (rows mention T0, T1, cores only; T2's variables get zero coefficients).  NOTE: with N = 3
the core variables start at index 6 instead of 4; the trees contain no z-splits, so the tree is
unchanged.  The initial boxes are F(0102,+)^2 x F(X,+).  Expected: PASS.  Then a copy with one record
removed must FAIL the 3-D tiling, and a copy whose record extends past its initial box must FAIL.
Singles files are copied (not linked) from c14-merge/certs.  Prints KC_TRIPLE_SELFTEST PASS/FAIL.
"""
import gzip
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "..", "20260923-01", "c14-merge", "certs"))
PY = "/opt/homebrew/bin/python3"
PAIR = "cpairs_20_0102-0102_pp"
XCELL = [0, "B", 0, "B"]


def build(dst, variant):
    if os.path.exists(dst):
        shutil.rmtree(dst)
    os.makedirs(dst)
    ss = [js for js in json.load(open(os.path.join(SRC, "singles_summary.json"))) if js["si"] == 20]
    json.dump(ss, open(os.path.join(dst, "singles_summary.json"), "w"))
    for js in ss:
        f = os.path.join(SRC, js["job"] + ".jsonl.gz")
        if os.path.exists(f):
            shutil.copyfile(f, os.path.join(dst, js["job"] + ".jsonl.gz"))
    pj = [js for js in json.load(open(os.path.join(SRC, "cpairs_summary.json"))) if js["job"] == PAIR][0]
    sx = [js for js in ss if js["regions"][0] == XCELL and js["signs"][0] == 1][0]
    fx = [o[0] for o in sx["open"]]
    assert fx, "F-domain of the third cell is empty; choose another cell"
    recs = [json.loads(line) for line in gzip.open(os.path.join(SRC, PAIR + ".jsonl.gz"), "rt")]
    out = []
    for r in recs:
        for f in fx:
            out.append({"box": r["box"] + [f], "tree": r["tree"]})
    if variant == "drop":
        out = out[1:]
    if variant == "overhang":
        b = out[0]["box"][2]
        out[0]["box"][2] = [b[0], "41422/100000"] if b[1] != "41422/100000" else ["1/128", b[1]]
    name = "ctriples_20_0102-0102-0B0B_ppp"
    with gzip.open(os.path.join(dst, name + ".jsonl.gz"), "wt") as fh:
        for r in out:
            fh.write(json.dumps(r) + "\n")
    init = [ib + [f] for ib in pj["init_boxes"] for f in fx]
    js = {"job": name, "si": 20, "regions": pj["regions"] + [XCELL], "signs": [1, 1, 1], "init": 4, "depth": 12,
          "boxes": len(out), "open": [], "init_boxes": init, "labels": True}
    json.dump([js], open(os.path.join(dst, "ctriples_summary.json"), "w"))
    return len(out), len(init)


def run(dst, tag):
    shutil.rmtree(os.path.join(HERE, "kc_out", tag), ignore_errors=True)
    r = subprocess.run([PY, os.path.join(HERE, "kc_replay.py"), dst, tag, "1"], capture_output=True, text=True)
    res = [json.loads(line) for line in open(os.path.join(HERE, "kc_out", tag, "coupled.jsonl"))]
    return r.returncode, res[0]["verdict"], res[0].get("why", ""), res[0].get("leaves")


def main():
    fails = []
    base = os.path.join(HERE, "kc_selftest")
    for variant, expect in (("ok", "PASS"), ("drop", "FAIL"), ("overhang", "FAIL")):
        dst = os.path.join(base, variant, "certs")
        nrec, ninit = build(dst, variant)
        rc, verdict, why, leaves = run(dst, "selftest_" + variant)
        print(f"{variant}: records {nrec}, initial boxes {ninit}, verdict {verdict} (expected {expect}) {why[:80]} leaves {leaves}")
        if verdict != expect or rc != 0:
            fails.append(variant)
    print("KC_TRIPLE_SELFTEST PASS" if not fails else f"KC_TRIPLE_SELFTEST FAIL {fails}")


if __name__ == "__main__":
    main()
