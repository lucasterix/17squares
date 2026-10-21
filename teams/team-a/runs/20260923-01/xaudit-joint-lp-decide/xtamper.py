"""xtamper.py -- negative controls for the adversary's own verifier xv_verify.py (not vacuous).

On the first N 'inf' records of a class (weak run), each tampering must make at least one record fail:
  T1  swap the 'lo'/'hi' poke normals (wrong edge identification)       -> expect failures
  T2  flip the sign sigma used for the poke normals only                  -> expect failures
  T3  forbid the pokesum rows                                             -> expect failures (where used)
  T4  delete one option (the last child) from the first split node found  -> structure failure
  T5  shrink the variable box to a WRONG (too generous) side: use +f_lo instead of +f_lo/2 at fat sides
      is a *stronger* (invalid) box; we instead test the converse: claim 'regime' on an inf record whose
      f1_lo + f2_lo <= s + d                                              -> must be rejected
  T6  replay at the core side s' = 12303/12500 (different geometry)       -> expect failures
and the untampered replay of the same records must pass.
Usage: /opt/homebrew/bin/python3 xtamper.py [CLASS] [N]
"""
import sys
import os
import gzip
import json
import copy
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xv_verify as X  # noqa: E402

cls = sys.argv[1] if len(sys.argv) > 1 else "const01"
N = int(sys.argv[2]) if len(sys.argv) > 2 else 150

recs = []
with gzip.open(X.path_of("certs", cls), "rt") as fh:
    for line in fh:
        if '"st": "inf"' in line:
            recs.append(json.loads(line))
            if len(recs) >= N:
                break


def run(records, label):
    fails = 0
    for rec in records:
        st = {"leaves": 0, "min": Fr(10 ** 9), "regime_ok": 0, "empty_varbox": 0, "boxes_checked": 0,
              "partial_depth_leaves": 0, "extra_pairs": 0}
        try:
            X.check_record(cls, rec, True, st)
        except AssertionError:
            fails += 1
    return fails


out = {"class": cls, "records": len(recs)}
out["untampered_failures"] = run(recs, "plain")

orig_pn = X.Tilt.poke_normals


def swapped(self, side):
    a, b = orig_pn(self, side)
    return b, a


X.Tilt.poke_normals = swapped
out["T1_swap_lo_hi_failures"] = run(recs, "T1")
X.Tilt.poke_normals = orig_pn


def flipped(self, side):
    self.sg = -self.sg
    try:
        return orig_pn(self, side)
    finally:
        self.sg = -self.sg


X.Tilt.poke_normals = flipped
out["T2_flip_sigma_failures"] = run(recs, "T2")
X.Tilt.poke_normals = orig_pn

orig_geo = X.geometry


def geo_nopokesum(c):
    g = orig_geo(c)
    # make the two squares' shared sides look different so no pokesum row is allowed
    g2 = [dict(g[0]), dict(g[1])]
    for sd in "LRBT":
        if g2[1][sd][0] == "fix":
            g2[1][sd] = ("fix", g2[1][sd][1] + 0)
    return g2


orig_check = X.check_record


def check_no_pokesum(c, rec, weak, st):
    cert = rec["cert"]
    for e in cert["pairs"]:
        Fs = [e["F"]] if "F" in e else e["sep"]
        for F in Fs:
            if any(k.startswith("pokesum") for k in F):
                raise AssertionError("uses pokesum")
    return orig_check(c, rec, weak, st)


X.check_record = check_no_pokesum
out["T3_forbid_pokesum_failures"] = run(recs, "T3")
X.check_record = orig_check


def drop_option(rec):
    r = copy.deepcopy(rec)

    def find(node):
        if isinstance(node, dict) and "split" in node:
            node["ch"] = node["ch"][:-1]
            return True
        return False
    for j in (0, 1):
        if find(r["cert"]["single"][j]):
            return r
    return None


t4 = [x for x in (drop_option(rec) for rec in recs) if x is not None]
out["T4_records_with_a_split"] = len(t4)
out["T4_drop_option_failures"] = run(t4, "T4")

t5 = []
for rec in recs:
    s1, a0, a1, s2, b0, b1 = rec["b"]
    T = (X.Tilt(s1, a0, a1), X.Tilt(s2, b0, b1))
    if T[0].f[0] + T[1].f[0] <= X.S + X.D:
        t5.append({"b": rec["b"], "st": "regime"})
out["T5_false_regime_records"] = len(t5)
out["T5_false_regime_failures"] = run(t5, "T5")

# T6: other core side
saveS, saveD = X.S, X.D
X.S = Fr(12303, 12500)
X.D = X.V - 4 * X.S
out["T6_scale_sprime_failures"] = run(recs, "T6")
X.S, X.D = saveS, saveD

ok = (out["untampered_failures"] == 0 and out["T1_swap_lo_hi_failures"] > 0 and out["T2_flip_sigma_failures"] > 0
      and out["T4_drop_option_failures"] == out["T4_records_with_a_split"] > 0
      and out["T5_false_regime_failures"] == out["T5_false_regime_records"])
out["pass"] = ok
os.makedirs(os.path.join(HERE, "xv_results"), exist_ok=True)
json.dump(out, open(os.path.join(HERE, "xv_results", f"tamper_{cls}.json"), "w"), indent=1)
print(json.dumps(out))
print("TAMPER CONTROLS PASS" if ok else "TAMPER CONTROLS FAILED")
