"""neg_controls12.py (c14r3-si12, NEW; modelled on neg_controls.py of c14-orbit20-2): negative controls on THIS
worker's si-12 certificates, run against BOTH kernels: the inherited verifier o20_verify.py (verify_record) and the
non-author kernel of si20-kernel-check (kernel2/sk_strong.py check_record).  Every tampered record must be REJECTED.
 T1 a single record whose tree uses ta rows, checked with strong = [aa, wl] (S2 rows unavailable);
 T2 one option of the first branched disjunction deleted;
 T3 one Farkas multiplier of ONE multi-row leaf divided by 1000, separately for each of the first 30 multi-row
    leaves of a pair record (a leaf with slack may legitimately stay valid): mandatory that at least one tampered
    tree is rejected and that the two kernels give the SAME verdict on every tampered tree;
 T4 a closed-single record (S12_0B02_m, tilt box inside [1/128, 3/40] and containing one of the control tilts)
    re-read as a record of the hole cell 0102 (same sign): the relaxation there HAS exact points (control_cross12.py),
    so acceptance would be a kernel error;
 T5 the same record with the sign flipped (S12_0B02_m read as 0B02+) -- only a control if it fails;
 T6 the tilt box of a pair record widened by (MMAX-MMIN)/128 in coordinate 0;
 T7 a pair record read under the si-20 hole set {(1,1),(2,2)};
 T8 a record read with wl dropped (core boxes of W14 only).
Positive controls first: the untampered records pass both kernels.
Usage: python3 neg_controls12.py [PAIRJOB]   (default pair job P12_0102_mm)  -> NEG CONTROLS 12 PASS"""
import copy
import gzip
import json
import os
import sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "kernel2"))
import o20_verify as OV    # noqa: E402
import sk_strong as SK     # noqa: E402

KC = SK.KC
H12 = [[0, 1], [1, 2]]
H20 = [[1, 1], [2, 2]]


def v_o20(holes, cells, signs, box, strong, tree):
    return OV.verify_record(holes, cells, signs, box, strong, tree)


def v_sk(holes, cells, signs, box, strong, tree):
    return SK.check_record(holes, cells, signs, box, strong, tree)


def rejected(f):
    try:
        f()
    except (AssertionError, KeyError, ValueError, TypeError, KC.LeafFail, KC.Unsupported) as e:
        return True, type(e).__name__
    return False, None


def records(job):
    hdr = json.load(open(os.path.join(HERE, "certs_tile", job + ".header.json")))
    with gzip.open(os.path.join(HERE, "certs_tile", job + ".jsonl.gz"), "rt") as fh:
        recs = [json.loads(line) for line in fh]
    return hdr, recs


def uses(t, fam):
    if "f" in t:
        return any(n.startswith(fam + ":") for n, _ in t["f"])
    if "e" in t:
        return False
    if "z" in t:
        return uses(t["lo"], fam) or uses(t["hi"], fam)
    return t["b"].startswith(fam + ":") or any(uses(s, fam) for s in t["c"].values())


def has_multi_leaf(t):
    if "f" in t:
        return len(t["f"]) >= 2
    if "e" in t:
        return False
    if "z" in t:
        return has_multi_leaf(t["lo"]) or has_multi_leaf(t["hi"])
    return any(has_multi_leaf(s) for s in t["c"].values())


def scale_one(t):
    if "f" in t and len(t["f"]) >= 2:
        t["f"][0][1] = str(Q(t["f"][0][1]) / 1000)
        return True
    if "e" in t or "f" in t:
        return False
    if "z" in t:
        return scale_one(t["lo"]) or scale_one(t["hi"])
    return any(scale_one(s) for s in t["c"].values())


def scale_kth(t, k, cnt):
    """divide the first multiplier of the k-th multi-row leaf (depth-first order) by 1000; cnt = [counter]."""
    if "f" in t:
        if len(t["f"]) >= 2:
            if cnt[0] == k:
                t["f"][0][1] = str(Q(t["f"][0][1]) / 1000)
                cnt[0] += 1
                return True
            cnt[0] += 1
        return False
    if "e" in t:
        return False
    if "z" in t:
        return scale_kth(t["lo"], k, cnt) or scale_kth(t["hi"], k, cnt)
    return any(scale_kth(t["c"][o], k, cnt) for o in sorted(t["c"]))


def drop_option(t):
    if "f" in t or "e" in t:
        return False
    if "z" in t:
        return drop_option(t["lo"]) or drop_option(t["hi"])
    del t["c"][sorted(t["c"])[0]]
    return True


def main():
    pairjob = sys.argv[1] if len(sys.argv) > 1 else "P12_0102_mm"
    hs, rs = records("S12_0B02_m")
    hp, rp = records(pairjob)
    r_ta = next(r for r in rs if uses(r["tree"], "ta"))
    # a record with a branched tree whose tilt box lies in [1/128, 3/40]: there the hole-cell single 0102 has exact
    # relaxation points (control_cross12.py configurations with m in {1/64, 1/32, 1/16, 3/40}, T0 dropped), so any
    # acceptance in T4 would be a kernel error, not a coincidence
    small = [r for r in rs if Q(r["box"][0][1]) <= Q(3, 40) and any(Q(r["box"][0][0]) <= Q(m) <= Q(r["box"][0][1])
             for m in ("1/64", "1/32", "1/16", "3/40"))]
    r_br = next((r for r in small if "b" in r["tree"] or "z" in r["tree"]), small[0])
    r_ml = next(r for r in rp if has_multi_leaf(r["tree"]))
    r_pb = next(r for r in rp if Q(r["box"][0][1]) + (OV.MMAX - OV.MMIN) / 128 <= OV.MMAX)
    res = []
    T3 = {}
    for kname, V in (("o20_verify", v_o20), ("sk_kernel", v_sk)):
        # positive controls
        for h, r in ((hs, r_ta), (hs, r_br), (hp, r_ml), (hp, r_pb)):
            V(h["holes"], h["cells"], h["signs"], r["box"], h["strong"], r["tree"])
        res.append((kname, "T1 strong without ta", rejected(lambda: V(H12, hs["cells"], hs["signs"], r_ta["box"], ["aa", "wl"], r_ta["tree"]))))
        t2 = copy.deepcopy(r_br["tree"])
        drop_option(t2)
        res.append((kname, "T2 option deleted", rejected(lambda: V(H12, hs["cells"], hs["signs"], r_br["box"], hs["strong"], t2))))
        t3v = []
        for k in range(30):
            t3 = copy.deepcopy(r_ml["tree"])
            if not scale_kth(t3, k, [0]):
                break
            t3v.append(rejected(lambda: V(H12, hp["cells"], hp["signs"], r_ml["box"], hp["strong"], t3))[0])
        T3[kname] = t3v
        res.append((kname, "T3 multiplier / 1000 (%d of %d single-leaf tamperings rejected)" % (sum(t3v), len(t3v)),
                    (any(t3v), "see count")))
        res.append((kname, "T4 closed-single record read in hole cell 0102",
                    rejected(lambda: V(H12, ["0102"], hs["signs"], r_br["box"], hs["strong"], r_br["tree"]))))
        res.append((kname, "T5 sign flipped", rejected(lambda: V(H12, hs["cells"], [-g for g in hs["signs"]], r_br["box"], hs["strong"], r_br["tree"]))))
        b6 = [[r_pb["box"][0][0], str(Q(r_pb["box"][0][1]) + (OV.MMAX - OV.MMIN) / 128)], r_pb["box"][1]]
        res.append((kname, "T6 pair tilt box widened", rejected(lambda: V(H12, hp["cells"], hp["signs"], b6, hp["strong"], r_pb["tree"]))))
        res.append((kname, "T7 pair record under si-20 holes", rejected(lambda: V(H20, hp["cells"], hp["signs"], r_ml["box"], hp["strong"], r_ml["tree"]))))
        res.append((kname, "T8 pair record without wl", rejected(lambda: V(H12, hp["cells"], hp["signs"], r_ml["box"], ["aa", "ta"], r_ml["tree"]))))
    ok = True
    for kname, name, (rej, why) in res:
        print(kname, name, "REJECTED (%s)" % why if rej else "ACCEPTED")
        # T5 and T8 are informative: a tampering that happens to stay valid is not a kernel failure
        if name.startswith(("T1", "T2", "T3", "T4", "T6", "T7")):
            ok = ok and rej
    agree = T3["o20_verify"] == T3["sk_kernel"]
    print("T3 per-leaf verdicts agree between the two kernels:", agree)
    ok = ok and agree
    print("NEG CONTROLS 12 PASS" if ok else "NEG CONTROLS 12: A MANDATORY TAMPERING WAS ACCEPTED")


if __name__ == "__main__":
    main()
