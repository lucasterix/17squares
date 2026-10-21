"""symm_tree_test.py -- test of c14x_symm.Map on SINGLE-square certificates (information
only): every record of certs/singles_<si>_<reg>_<s>.jsonl.gz is mapped and each mapped tree
is checked by the byte-identical verifier's Inst/check_tree on the image cell and sign.
Usage: python3 symm_tree_test.py SI REG SIGN(p|m) MAP"""
import gzip, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_symm as S
import c14x_tile as TT
import c14x_run as R
import c14x_verify as VV
si, code, sg, mp = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
st = TT.load_structures()[si]
regs = {R.reg_code(r): r for r in R.labeled_regions(st)}
reg = regs[code]
M = S.Map(st, "swapxy" in mp, "flip" in mp, [0])
nreg = M.region(reg)
sign = 1 if sg == "p" else -1
nsign = -sign if "swapxy" in mp else sign
vst = VV.structure([tuple(c) for c in VV.orbit_reps()[si]])
stats = {"leaves": 0, "minmarg": VV.Q(10 ** 9), "boxes": 0}
n = 0
kinds = set()
def walk(t):
    if "f" in t:
        for nm, y in t["f"]:
            kinds.add(nm.split(":")[0] + (":" + nm.split(":")[-1] if nm.startswith("pk") else ""))
    elif "z" in t:
        kinds.add("z"); walk(t["lo"]); walk(t["hi"])
    elif "b" in t:
        for c in t["c"].values(): walk(c)
for line in gzip.open(os.path.join(HERE, "certs", f"singles_{si:02d}_{code}_{sg}.jsonl.gz"), "rt"):
    rec = json.loads(line)
    walk(rec["tree"])
    t2 = M.tree(rec["tree"])
    inst = VV.Inst(vst, [nreg], rec["box"], [nsign])
    VV.check_tree(inst, t2, set(), stats)
    n += 1
print("image", R.reg_code(nreg), nsign, "records", n, "leaves", stats["leaves"], "row kinds", sorted(kinds), "OK")
