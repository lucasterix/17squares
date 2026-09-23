"""tamper_test.py -- negative controls for verify_certs.py: corrupted certificates must be REJECTED.

Takes the first few 'inf' records of certs/switch0.jsonl.gz and const00, applies one corruption at a
time, and checks that verify_certs.check_box raises.  Corruptions:
  T1 set every multiplier of one Farkas leaf to 0;
  T2 halve the largest multiplier of one Farkas leaf -- informative only: a certificate with slack
     can remain VALID after this change, so acceptance is not an error;
  T3 drop one option child of a single-square split;
  T4 replace a row name in a Farkas leaf by the same row of another option (not valid on the branch);
  T5 delete one certified leaf pair;
  T6 claim 'regime' for a box with f1_lo + f2_lo <= s + d;
  T7 shift the tilt box (certificate used on a box it was not computed for) -- informative only.
Replay: /opt/homebrew/bin/python3 tamper_test.py     (expected last line: TAMPER TESTS PASS)
"""
import os
import sys
import gzip
import json
import copy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verify_certs as VC   # noqa: E402

ok_all = True


def rejects(cls, rec):
    try:
        VC.check_box(cls, rec, {"leaves": 0, "min": 10 ** 9, "boxes": {}})
    except (AssertionError, KeyError, ValueError):
        return True
    return False


def first_F(node):
    """path to the first Farkas leaf with >= 2 multipliers inside a single tree"""
    if isinstance(node, dict) and "F" in node and len(node["F"]) >= 2:
        return node
    if isinstance(node, dict) and "ch" in node:
        for ch in node["ch"]:
            got = first_F(ch)
            if got is not None:
                return got
    return None


def first_split(node):
    if isinstance(node, dict) and "ch" in node:
        return node
    return None


for cls in ("switch0", "const00"):
    recs = []
    with gzip.open(os.path.join(HERE, "certs", f"{cls}.jsonl.gz"), "rt") as fh:
        for line in fh:
            d = json.loads(line)
            if d.get("st") == "inf" and "single" in d.get("cert", {}):
                recs.append(d)
            if len(recs) >= 40:
                break
    counts = {f"T{i}": [0, 0] for i in range(1, 8)}
    for rec in recs:
        assert not rejects(cls, rec), "genuine certificate rejected"
        for j in (0, 1):
            leaf = first_F(rec["cert"]["single"][j])
            if leaf is None:
                continue
            r2 = copy.deepcopy(rec)
            lf = first_F(r2["cert"]["single"][j])
            for k in lf["F"]:
                lf["F"][k] = "0"
            counts["T1"][0] += 1
            counts["T1"][1] += rejects(cls, r2)
            r2 = copy.deepcopy(rec)
            lf = first_F(r2["cert"]["single"][j])
            kmax = max(lf["F"], key=lambda k: VC.Q(lf["F"][k]))
            lf["F"][kmax] = str(VC.Q(lf["F"][kmax]) / 2)
            counts["T2"][0] += 1
            counts["T2"][1] += rejects(cls, r2)
            r2 = copy.deepcopy(rec)
            lf = first_F(r2["cert"]["single"][j])
            names = list(lf["F"])
            victim = next((n for n in names if " poke " in n and " m=" in n), None)
            if victim is not None:
                parts = victim.split()
                m = int(parts[3][2:])
                parts[3] = f"m={(m + 1) % 5}"
                lf["F"][" ".join(parts)] = lf["F"].pop(victim)
                counts["T4"][0] += 1
                counts["T4"][1] += rejects(cls, r2)
            sp = first_split(rec["cert"]["single"][j])
            if sp is not None:
                r2 = copy.deepcopy(rec)
                r2["cert"]["single"][j]["ch"].pop()
                counts["T3"][0] += 1
                counts["T3"][1] += rejects(cls, r2)
        if rec["cert"]["pairs"]:
            r2 = copy.deepcopy(rec)
            r2["cert"]["pairs"].pop()
            counts["T5"][0] += 1
            counts["T5"][1] += rejects(cls, r2)
        s1, a0, a1, s2, b0, b1 = rec["b"]
        sq1, sq2 = VC.Sq(s1, VC.Q(a0), VC.Q(a1)), VC.Sq(s2, VC.Q(b0), VC.Q(b1))
        if sq1.f.l + sq2.f.l <= VC.SS + VC.DD:
            r2 = {"b": rec["b"], "st": "regime"}
            counts["T6"][0] += 1
            counts["T6"][1] += rejects(cls, r2)
        r2 = copy.deepcopy(rec)
        w = VC.Q(a1) - VC.Q(a0)
        if VC.Q(a1) + w <= VC.QMAX:
            r2["b"] = [s1, str(VC.Q(a0) + w), str(VC.Q(a1) + w), s2, b0, b1]
            counts["T7"][0] += 1
            counts["T7"][1] += rejects(cls, r2)
    for t, (n, k) in counts.items():
        must = t not in ("T2", "T7")
        good = (k == n) if must else True
        ok_all = ok_all and good and (n > 0 or t in ("T4", "T5", "T7"))
        print(("PASS " if good else "FAIL ") + f"{cls} {t}: rejected {k}/{n}" + ("" if must else " (informative)"))
print("TAMPER TESTS PASS" if ok_all else "TAMPER TESTS FAIL")
