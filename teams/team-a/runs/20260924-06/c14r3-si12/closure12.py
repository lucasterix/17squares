"""closure12.py -- copy of closure20.py (c14-orbit20-2) with disclosed changes by c14r3-si12: the 9 cells are those of
si 12 (holes {(0,1),(1,2)}: x labels 0,1,B; y labels 1,2,B) and the optional --const0 input filter reads si 12.
The --const0 option is NOT used by this worker.  Original docstring:
closure20.py -- NEW (c14-orbit20-2): sign-wise pigeonhole closure of si 20 (holes {(1,1),(2,2)}).
A packing of C14^c(H) has three T squares; each has a cell (x label, y label in {1,2,B}; 9 cells) and a
sign, i.e. one of 18 types.  For every pair of its T squares, the pair gives a point of the pair
relaxation of their two types (dropping the third square only weakens a relaxation).  Hence a multiset
of three types is EXCLUDED as soon as one of its three sub-pairs is a CLOSED pair type (a complete,
verified pair job: every tilt box of [MMIN,MMAX]^2 certified, with the label swap for sym01 jobs).
Inputs: cover_union.py outputs (pair types covered by verified strengthened jobs), and optionally the
const-0 verify.json (original relaxation; complete si-20 pair and cpair jobs, verified there by the
byte-identical producer verifier c14x_verify.py).  Prints the open multisets.
Usage: python3 closure20.py [--const0 PATH] [--json OUT] COVER_UNION.json [...]"""
import itertools
import json
import sys

args = sys.argv[1:]
jout = None
if "--json" in args:
    i = args.index("--json")
    jout = args[i + 1]
    args = args[:i] + args[i + 2:]
const0 = None
if "--const0" in args:
    i = args.index("--const0")
    const0 = args[i + 1]
    args = args[:i] + args[i + 2:]
CELLS = ["0001", "0002", "000B", "0101", "0102", "010B", "0B01", "0B02", "0B0B"]   # [c14r3-si12 change: si-12 cells]
TYPES = [(c, s) for c in CELLS for s in (1, -1)]
closed = {}
for path in args:
    # cover_union.py output: pair types whose union of verified certified boxes covers the tilt domain
    for k, r in json.load(open(path)).items():
        if not r.get("complete"):
            continue
        key = tuple(sorted(tuple(x) for x in r["types"]))
        closed.setdefault(key, []).extend(r["jobs"])
if const0:
    v = json.load(open(const0))
    for name, j in v["jobs"].items():
        if j.get("si") != 12 or not j.get("complete"):   # [c14r3-si12 change]
            continue
        lev = name.split("_")[0]
        if lev not in ("pairs", "cpairs", "singles"):
            continue
        cells = ["%s%s%s%s" % (r[0], r[1], r[2], r[3]) for r in j["regions"]]
        key = tuple(sorted(zip(cells, j["signs"])))
        closed.setdefault(key, []).append("const0:" + name)


def excluded(ms):
    for k in (1, 2):
        for sub in itertools.combinations(ms, k):
            if tuple(sorted(sub)) in closed:
                return True
    return False


open_ms = [ms for ms in itertools.combinations_with_replacement(sorted(TYPES), 3) if not excluded(ms)]
print("closed pair types:", len([k for k in closed if len(k) == 2]), "closed single types:", len([k for k in closed if len(k) == 1]))
print("open multisets of three (cell, sign) types:", len(open_ms), "of", len(list(itertools.combinations_with_replacement(TYPES, 3))))
cellms = {}
for ms in open_ms:
    cellms.setdefault(tuple(sorted(c for c, s in ms)), []).append("".join("p" if s > 0 else "m" for c, s in ms))
print("open cell multisets:", len(cellms))
for k in sorted(cellms):
    print("  ", " ".join(k), "signs", ",".join(cellms[k]))
if jout:
    json.dump({"closed_pair_types": {"|".join(f"{c}{'+' if s > 0 else '-'}" for c, s in k): v for k, v in sorted(closed.items())},
               "open_multisets": [[list(t) for t in ms] for ms in open_ms],
               "open_cell_multisets": {" ".join(k): v for k, v in sorted(cellms.items())}}, open(jout, "w"), indent=1)
