"""make_open_set.py -- c14r2-merge: write OPEN_SET_R2.json (exact open multisets per structure, per kernel and
mode, refined order-free closure) from r2_closure.json, and print a compact table of excluded orbits.
Cells are written ix lx iy ly (constant: '0B02' = ix 0, label B, iy 0, label 2; moving: '1e220e22')."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    d = json.load(open(os.path.join(HERE, "r2_closure.json")))
    out = {"note": "CONDITIONAL on C14-TOK and C14X (coupled mode also on the coupled rows). Open = not excluded "
                   "by the merged certificates; NOT a claim that a packing exists.", "open": {}}
    for k in ("AD_refined", "AC_refined", "BD_refined", "BC_refined"):
        r = d["results"][k]
        out["open"][k] = {"constant": r["const_open_lists"], "moving": r["moving_open_lists"],
                          "const_excluded": r["const_excluded"], "moving_excluded": r["moving_excluded"]}
        print(k, "const", r["const_excluded"], "/21, moving", r["moving_excluded"], "/190;",
              "const open", r["const_open"], "moving open", r["moving_open"])
    same = all(d["results"][f"A{m}_refined"]["const_open_lists"] == d["results"][f"B{m}_refined"]["const_open_lists"] and
               d["results"][f"A{m}_refined"]["moving_open_lists"] == d["results"][f"B{m}_refined"]["moving_open_lists"]
               for m in "DC")
    out["kernels_identical_open_sets"] = same
    print("open sets identical under kernels A and B (both modes):", same)
    json.dump(out, open(os.path.join(HERE, "OPEN_SET_R2.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
