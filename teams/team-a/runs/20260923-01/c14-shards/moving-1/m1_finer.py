"""m1_finer.py -- shard moving-1, INFORMATION ONLY (not a certificate, not used in any claim).

Reads a verify.json written by c14x_verify.py (jobs + closure_moving) and asks, for this
shard's structures, how many of the still-open three-cell multisets would be excluded by a
FINER sign-wise rule:

  multiset (a,b,c) is excluded if for EVERY sign triple (s_a,s_b,s_c) there is a
  VERIFIED-COMPLETE job of some sub-multiset with the matching signs (a single of one cell,
  or a pair / coupled pair of two of the cells).

The verifier's own rule (closure_of) requires one sub-multiset to be closed for all of its
sign combinations; the finer rule may mix sub-multisets across sign triples.  Validity of the
finer rule (sketch): a packing realising (a,b,c) has definite signs (s_a,s_b,s_c); the matching
complete sub-job excludes every packing whose T squares in those cells have those signs.
The count below uses only verifier-checked job records ("complete": true).
Usage: python3 m1_finer.py certs/verify.json
"""
import itertools
import json
import sys

MINE = [3, 8, 16, 26, 31, 32, 33, 42, 50, 66, 75, 77, 111, 112, 120, 123, 133, 140, 142, 144,
        148, 154, 155, 157, 159, 167, 169, 172, 175, 178, 186]


def main():
    v = json.load(open(sys.argv[1]))
    done = set()
    for name, j in v["jobs"].items():
        lvl = name.split("_")[0]
        if not lvl.startswith("m") or not j.get("complete"):
            continue
        done.add((lvl, j["si"], tuple(tuple(r) for r in j["regions"]), tuple(j["signs"])))
    tot_open = tot_fine = 0
    for c in v["closure_moving"]:
        si = c["si"]
        if si not in MINE or not c["open_multisets"]:
            continue
        nf = 0
        for t in c["open_multisets"]:
            t = [tuple(x) for x in t]
            ok = True
            for sg in itertools.product((1, -1), repeat=3):
                hit = any(("msingles", si, (t[q],), (sg[q],)) in done for q in range(3))
                for a, b in ((0, 1), (0, 2), (1, 2)):
                    for lvl in ("mpairs", "mcpairs"):
                        if (lvl, si, (t[a], t[b]), (sg[a], sg[b])) in done:
                            hit = True
                if not hit:
                    ok = False
                    break
            nf += ok
        tot_open += len(c["open_multisets"])
        tot_fine += nf
        print(f"si {si}: open {len(c['open_multisets'])}, would close under the finer rule {nf}")
    print(f"total open {tot_open}; finer rule would close {tot_fine} (information only)")


if __name__ == "__main__":
    main()
