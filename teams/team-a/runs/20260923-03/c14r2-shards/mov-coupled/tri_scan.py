"""tri_scan.py SI [MAXTRY] -- discovery driver (floats inside mwitness.run, exact check after):
for every multiset of pattern SI left open by the DECOUPLED verified jobs (closure_report.json),
try sign vectors and centre tilts of F-domain boxes (products of the verified single open
leaves, ordered from the 45-degree end) until mwitness.run finds an EXACT decoupled triple
witness.  Writes witness/w<SI>_tri_<k>_<signs>_decoupled.json on success; appends a line per
multiset to tri_scan_<SI>.log.  A witness shows the DECOUPLED relaxation cannot exclude that
multiset (it is not a packing)."""
import json, os, sys, itertools, time
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R
from mwitness import run
si = int(sys.argv[1]); maxtry = int(sys.argv[2]) if len(sys.argv) > 2 else 6
cr = json.load(open(os.path.join(HERE, "closure_report.json")))["per_structure"][str(si)]
log = open(os.path.join(HERE, f"tri_scan_{si}.log"), "a")
for k, m in enumerate(cr["open_decoupled_list"]):
    rs = [tuple(r) for r in m]
    codes = [R.reg_code(r) for r in rs]
    found = None; tries = 0
    for sg in itertools.product((1, -1), repeat=3):
        fl = [sorted(R.fleaves("m", si, rs[q], sg[q]), key=lambda b: -Q(b[1])) for q in range(3)]
        for combo in itertools.product(*[f[:int(os.environ.get("TRI_TOP", "2"))] for f in fl]):
            ms = [(Q(b[0]) + Q(b[1])) / 2 for b in combo]
            tries += 1
            res = run(si, codes, list(sg), ms, False, nodes=6000)
            if res.get("EXACT_WITNESS"):
                found = res
                break
            if tries >= maxtry:
                break
        if found or tries >= maxtry:
            break
    tag = "".join("p" if g > 0 else "m" for g in (found["signs"] if found else sg))
    if found:
        fn = os.path.join(HERE, "witness", f"w{si}_tri_{k:02d}_{tag}_decoupled.json")
        json.dump(found, open(fn, "w"), indent=0)
    log.write(time.strftime("%H:%M:%S") + f" {'+'.join(codes)} tries {tries} {'WITNESS ' + os.path.basename(fn) if found else 'none'}\n")
    log.flush()
