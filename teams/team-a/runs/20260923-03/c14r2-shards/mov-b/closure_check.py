"""closure_check.py -- (NEW, own code) re-derives the sign-wise pigeonhole closure of C14X.md s4
for si 166 and 168 from the per-job 'complete' flags in certs/verify.json (written by the
byte-identical verifier).  Cells are taken from verify.json's closure_moving entry.
A multiset of three cells is excluded iff a sub-multiset S (|S| = 1 or 2) satisfies: for every
sign vector of S, the job of S with those signs is complete, or (|S| = 2) the single job of one
member with its sign is complete.  Prints the number of open multisets per structure."""
import itertools, json, os
H = os.path.dirname(os.path.abspath(__file__))
v = json.load(open(os.path.join(H, "certs", "verify.json")))
comp = {}
for name, j in v["jobs"].items():
    lvl = name.split("_")[0]
    comp[(lvl, j["si"], tuple(tuple(r) for r in j["regions"]), tuple(j["signs"]))] = j["complete"]
for si in (166, 168):
    cells = [tuple(c) for c in next(c for c in v["closure_moving"] if c["si"] == si)["cells"]]
    def single(r, g): return comp.get(("msingles", si, (r,), (g,)), False)
    def closed(S):
        for sg in itertools.product((1, -1), repeat=len(S)):
            if len(S) == 1:
                if not single(S[0], sg[0]): return False
                continue
            if comp.get(("mpairs", si, S, sg), False) or any(single(S[q], sg[q]) for q in range(2)):
                continue
            return False
        return True
    op = [ms for ms in itertools.combinations_with_replacement(cells, 3)
          if not any(closed((r,)) for r in ms)
          and not any(closed((ms[a], ms[b])) for a, b in ((0, 1), (0, 2), (1, 2)))]
    print(si, "cells", len(cells), "multisets", len(list(itertools.combinations_with_replacement(cells, 3))), "open", len(op))
