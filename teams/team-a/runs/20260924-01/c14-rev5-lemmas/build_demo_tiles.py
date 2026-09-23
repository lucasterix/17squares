"""build_demo_tiles.py -- builds a small REAL demonstration tile that uses both devices, from an
existing certified tile of c14-orbit20-2 (read-only input, never modified):

  inputs: teams/team-a/runs/20260923-04/c14-orbit20-2/certs_tile/{X_0101-0102_mm, H1H1_pm, H1H1_pp}
          (si 20; strong wl + aa(11) (+ ta); 41 / 93 / 192 certified boxes)
  outputs: demo_tiles/DEMO_X_0101-0102_mm_rk, DEMO_H1H1_pm_rk_ad, DEMO_H1H1_pp_rk_ad
          (.header.json, .jsonl.gz) in this directory, where
          * the 3 boxes inside the cut become rank-cut leaves {"box", "rk"} (their trees are dropped);
          * the straddling box becomes {"box", "rkclip": [{"box": piece, "tree": T}]} with the piece
            recomputed by rank_cut_kept_pieces and T its original tree (a tree valid on a box is
            re-verified on the piece by the kernel; nothing is assumed);
          * every 8-option branch aa:a:b of the listed pairs is replaced by the 2-option branch ad:a:b
            (X demo: 12:21 only, which that tile never branches on; H1H1 demos: all 11 diagonal pairs,
            the generalisation D4 of s1_reduce_check.py; 12:21 itself occurs only in the point certs);
          * the header declares rank_cut (tag, r, class, dependencies) and s1_reduced.
The demos are format/compatibility tests on real certificates.  They change no coverage claim: the
source tiles are incomplete, and so are the demos (coverage is recomputed exactly and printed).
Usage: python3 build_demo_tiles.py      (then c14_rankcut_s1red.py verify-tile {o20|kc} demo_tiles/DEMO_...)
"""
import gzip
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14_rankcut_s1red as M   # noqa: E402

SRCDIR = os.path.join(M.ROOT, "teams/team-a/runs/20260923-04/c14-orbit20-2/certs_tile")
# (source job, demo name, set of aa pairs to reduce; None = every aa pair of the header)
DEMOS = [("X_0101-0102_mm", "DEMO_X_0101-0102_mm_rk", {"12:21"}),
         ("H1H1_pm", "DEMO_H1H1_pm_rk_ad", None),
         ("H1H1_pp", "DEMO_H1H1_pp_rk_ad", None)]


def build(src, name, pairs):
    SRC = os.path.join(SRCDIR, src)
    OUT = os.path.join(HERE, "demo_tiles", name)
    hdr, recs = M.read_tile(SRC)
    if pairs is None:
        pairs = set(hdr.get("aa_pairs", []))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    h2 = dict(hdr)
    h2["job"] = name
    h2["derived_from"] = "c14-orbit20-2 certs_tile/%s (read-only)" % src
    h2["s1_reduced_pairs"] = sorted(pairs)
    h2["rank_cut"] = {"tag": M.RANK_CUT_TAG, "r": str(M.R), "class": "C14-exactly-three",
                      "depends": M.DEPENDS_RANK_CUT + M.DEPENDS_BASE}
    h2["s1_reduced"] = M.S1_RED_TAG
    out, cnt = [], {"rk": 0, "rkclip": 0, "ordinary": 0, "ad_branches": 0, "dropped_subtrees": 0}
    for r in recs:
        st = M.rank_cut_status(r["box"])
        if st == "cut":
            out.append({"box": r["box"], "rk": M.RANK_CUT_TAG})
            cnt["rk"] += 1
            continue
        t, nb, nd = M.reduce_tree(r["tree"], pairs)
        cnt["ad_branches"] += nb
        cnt["dropped_subtrees"] += nd
        if st == "straddle":
            pcs = M.rank_cut_kept_pieces(r["box"])
            out.append({"box": r["box"], "rkclip": [{"box": [[str(a), str(b)] for a, b in pc], "tree": t} for pc in pcs]})
            cnt["rkclip"] += 1
        else:
            out.append({"box": r["box"], "tree": t})
            cnt["ordinary"] += 1
    json.dump(h2, open(OUT + ".header.json", "w"))
    with gzip.open(OUT + ".jsonl.gz", "wt") as fh:
        for r in out:
            fh.write(json.dumps(r, separators=(",", ":")) + "\n")
    print("demo tile written:", os.path.relpath(OUT, M.ROOT), cnt, flush=True)


def main():
    for src, name, pairs in DEMOS:
        build(src, name, pairs)


if __name__ == "__main__":
    main()
