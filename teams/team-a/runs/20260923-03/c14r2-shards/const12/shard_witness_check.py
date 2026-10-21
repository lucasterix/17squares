"""shard_witness_check.py (shard const-1, NEW): EXACT replay of a witness file written by
shard_witness.py.  No floats: reads the rational tilts m and centres, and checks them with
the VERIFIER's own rows (c14x_verify.Inst) exactly as shard_witness.exact_check does: the
variable box and one satisfied option for every disjunction (all 14 cores, all pairs, all
valid window ends; in coupled mode also every chain row the verifier accepts).
Usage: python3 shard_witness_check.py WITNESS.json [...]   -> WITNESS PASS / FAIL per file"""
import json
import sys
from fractions import Fraction as Q
import shard_witness as W

ok_all = True
for f in sys.argv[1:]:
    w = json.load(open(f))
    regs = [tuple(r) for r in w["regions"]]
    mids = [Q(m) for m in w["m"]]
    absx = [Q(x) for x in w["centres"]]
    coupled = w["mode"] == "coupled"
    ok, info, minmarg, nd = W.exact_check(w["si"], regs, w["signs"], mids, absx, coupled,
                                          w.get("chain_rows_checked", []))
    ok_all &= ok
    print(("WITNESS PASS" if ok else "WITNESS FAIL"), f, w["job"], w["mode"],
          f"{nd} disjunctions, min exact margin {float(minmarg):.3e}" if ok else info)
print("ALL WITNESSES PASS" if ok_all else "SOME WITNESS FAILED")
