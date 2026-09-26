"""Comparison table (formatting only; not part of the checker's trust base).

Per certificate and per class: a2 producer's exact replay max beta (from the certificate file), A3's replay
(phase1/A/a3-checker/out/replay_*.json), and this checker (s33-checker/out/replay_*.json); plus the a2 checker's
overall value (check_a2_result.json, per certificate only; a2's checker does not log per-class values).
Writes compare/per_class.csv, compare/per_class.md, compare/summary.json, compare/summary.md.
"""
import json, os, sys, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
A2 = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius"
A3 = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a3-checker/out"

CERTS = [  # (row, label, certificate file, own/A3 replay tag, a2-checker summary key)
    (1, "fixed side, eps 0, delta 1/100", "bootstrap_eps0_1_d1_100", "bootstrap_eps0_1_d1_100", "fixed_side_d100"),
    (2, "fixed side, eps 0, delta 1/125", "bootstrap_eps0_1_d1_125", "bootstrap_eps0_1_d1_125", "fixed_side"),
    (3, "growth 0.006741, delta 1/200", "bootstrap_eps6741_1000000_d1_200", "bootstrap_eps6741_1000000_d1_200", "side_growth_d200"),
    (4, "growth 0.006741, delta 7/1000", "bootstrap_eps6741_1000000_d7_1000", "bootstrap_eps6741_1000000_d7_1000", "side_growth_d7"),
    (5, "growth 0.006, delta 1/125 (near-critical)", "bootstrap_eps6_1000_d1_125", "bootstrap_eps6_1000_d1_125", "side_growth_006_d125"),
    (6, "growth 0.00337, delta 1/100 (near-critical)", "bootstrap_eps337_100000_d1_100", "bootstrap_eps337_100000_d1_100", "side_growth_c4_d100"),
    (7, "robust 0.0055, delta 1/125, Hessian x1.01", "bootstrap_eps55_10000_d1_125_hinf101_100", "bootstrap_eps55_10000_d1_125_hinf101_100_hinf101_100", "side_growth_0055_d125_robust"),
    (8, "robust 0.003, delta 1/100, Hessian x1.01", "bootstrap_eps3_1000_d1_100_hinf101_100", "bootstrap_eps3_1000_d1_100_hinf101_100_hinf101_100", "side_growth_003_d100_robust"),
    (9, "two-sided growth 0.006741, delta 1/125", "bootstrap_2s_eps6741_1000000_d1_125", "bootstrap_2s_eps6741_1000000_d1_125", "side_growth_2s_c2_d125"),
    (10, "two-sided growth 0.006, delta 1/100", "bootstrap_2s_eps6_1000_d1_100", "bootstrap_2s_eps6_1000_d1_100", "side_growth_2s_006_d100"),
]

NEG = [  # (own tag suffix on certificate, description, A3 file tag or None)
    ("bootstrap_eps0_1_d1_100_hinf3_1", "row 1, Hessian bounds x3", "bootstrap_eps0_1_d1_100_hinf3_1"),
    ("bootstrap_eps0_1_d1_100_DROP_strut_8_3_16_1", "row 1, S4 dropped", "bootstrap_eps0_1_d1_100_DROP_strut_8_3_16_1"),
    ("bootstrap_eps0_1_d1_100_DROP_strut_3_3_12_1", "row 1, S13 dropped", "bootstrap_eps0_1_d1_100_DROP_strut_3_3_12_1"),
    ("bootstrap_eps0_1_d1_100_DROP_shelfmid_6", "row 1, midpoint shelf row dropped", "bootstrap_eps0_1_d1_100_DROP_shelfmid_6"),
    ("bootstrap_eps0_1_d1_100_REPL_shelfmid_6_shelf_6_2", "row 1, shelf row replaced by the refuted vertex row", None),
    ("bootstrap_eps0_1_d1_100_TAMPERROWLIST", "row 1, certificate row list edited (class 0)", None),
    ("bootstrap_eps0_1_d1_100_TAMPERLAM", "row 1, one multiplier negated", None),
    ("bootstrap_eps0_1_d1_100_delta17_1000_rcap17_1000", "row 1 at delta = r = 17/1000", "bootstrap_eps0_1_d1_100_delta17_1000"),
    ("bootstrap_eps0_1_d1_100_eps136_10000", "row 1 with false eps = 0.0136 > c", None),
    ("bootstrap_eps6741_1000000_d7_1000_delta1_100_rcap1_100", "row 4 at delta = r = 1/100", "bootstrap_eps6741_1000000_d7_1000_delta1_100"),
    ("bootstrap_2s_eps6741_1000000_d1_125_DROP_strut_8_3_16_1", "row 9, S4 dropped", "bootstrap_2s_eps6741_1000000_d1_125_DROP_strut_8_3_16_1"),
    ("bootstrap_2s_eps6741_1000000_d1_125_eps137_10000", "row 9 with false eps = 0.0137 > c", "bootstrap_2s_eps6741_1000000_d1_125_eps137_10000"),
    ("bootstrap_2s_eps6741_1000000_d1_125_eps13708_1000000", "row 9 with eps = 1.01 x 0.013572 (refuted by config G2, |z| = 3e-5)", None),
    ("bootstrap_2s_eps6_1000_d1_100_DROP_shelfmid_6", "row 10, midpoint shelf row dropped", None),
    ("NEGE1TAMPER_bootstrap_eps0_1_d1_100", "row 1 replayed on a tampered E1 file (one numerator of x_7 changed)", None),
    ("NEGMISSCL13_bootstrap_eps0_1_d1_100", "row 1 certificate with class 13 removed", None),
    ("bootstrap_eps0_1_d1_100_delta1_50_rcap1_50", "row 1 at delta = r = 1/50 (beyond SAT radius 17/1000)", None),
]

INFO = [
    ("bootstrap_2s_eps6741_1000000_d1_125_widen1_100", "row 9, signed enclosures widened 1%", "bootstrap_2s_eps6741_1000000_d1_125_widen1_100"),
    ("bootstrap_2s_eps6_1000_d1_100_widen1_100", "row 10, signed enclosures widened 1%", "bootstrap_2s_eps6_1000_d1_100_widen1_100"),
    ("bootstrap_eps0_1_d1_100_hinf11_10", "row 1, Hessian x1.1", "bootstrap_eps0_1_d1_100_hinf11_10"),
    ("bootstrap_eps0_1_d1_100_hinf6_5", "row 1, Hessian x1.2", "bootstrap_eps0_1_d1_100_hinf6_5"),
    ("bootstrap_eps55_10000_d1_125_hinf101_100_hinf102_100", "row 7 with own bounds x1.02", None),
    ("bootstrap_eps3_1000_d1_100_hinf101_100_hinf102_100", "row 8 with own bounds x1.02", None),
    ("bootstrap_eps6_1000_d1_125_hinf101_100", "row 5 with own bounds x1.01", None),
    ("bootstrap_eps337_100000_d1_100_hinf101_100", "row 6 with own bounds x1.01", None),
    ("bootstrap_eps0_1_d1_100_delta101_10000_rcap101_10000", "row 1 at delta = r = 0.0101", None),
    ("bootstrap_eps0_1_d1_100_delta105_10000_rcap105_10000", "row 1 at delta = r = 0.0105", None),
    ("bootstrap_eps0_1_d1_100_delta11_1000_rcap11_1000", "row 1 at delta = r = 0.011", None),
    ("bootstrap_eps0_1_d1_100_delta12_1000_rcap12_1000", "row 1 at delta = r = 0.012", None),
    ("bootstrap_2s_eps6741_1000000_d1_125_delta1_100_rcap1_100", "row 9 at delta = r = 1/100 (c/2 to 1/100, VERMUTUNG)", "bootstrap_2s_eps6741_1000000_d1_125_delta1_100"),
    ("bootstrap_2s_eps6741_1000000_d1_125_delta1_100_rcap1_100_widen1_100", "row 9 at 1/100, widened 1%", "bootstrap_2s_eps6741_1000000_d1_125_delta1_100_widen1_100"),
]


def load(p):
    try:
        return json.load(open(p))
    except FileNotFoundError:
        return None


def producer_values(certfile):
    d = json.load(open(os.path.join(A2, certfile + ".json")))
    out = {c["index"]: c["exact_max_beta"] for c in d["classes"]}
    del d
    return out


def fmt(x):
    if x is None:
        return "-"
    if x == 0:
        return "0"
    if x < 1e-3:
        return "%.2e" % x
    return "%.6f" % x


def main():
    a2chk = json.load(open(os.path.join(A2, "check_a2_result.json")))["summary"]
    rows_csv = ["row,certificate,class,producer_a2,A3,own,own_success,A3_success"]
    md = ["| row | class | a2 producer | A3 | own (Rust) |", "|---|---|---|---|---|"]
    summary = []
    for (row, label, cf, tag, key) in CERTS:
        own = load(os.path.join(ROOT, "out", "replay_%s.json" % tag))
        a3 = load(os.path.join(A3, "replay_%s.json" % tag))
        prod = producer_values(cf)
        o = {r["class"]: r for r in own["results"]} if own else {}
        t = {r["cls"]: r for r in a3["results"]} if a3 else {}
        maxdiff_a3 = 0.0
        own_le_prod = 0
        for c in range(32):
            ov = o[c]["max_beta"] if c in o else None
            av = t[c]["maxBeta"] if c in t else None
            pv = prod.get(c)
            rows_csv.append("%d,%s,%d,%s,%s,%s,%s,%s" % (row, cf, c, pv, av, ov, o[c]["success"] if c in o else None, t[c]["success"] if c in t else None))
            md.append("| %d | %d | %s | %s | %s |" % (row, c, fmt(pv), fmt(av), fmt(ov)))
            if ov is not None and av is not None and max(ov, av) > 1e-6:
                maxdiff_a3 = max(maxdiff_a3, abs(ov - av))
            if ov is not None and pv is not None and ov <= pv + 1e-12:
                own_le_prod += 1
        s = dict(row=row, label=label, certificate=cf + ".json",
                 own_success="%d/%d" % (own["n_success"], own["n_classes"]) if own else None,
                 own_worst=own["worst"] if own else None,
                 own_checks=own["checks"] if own else None, own_failures=own["failures"] if own else None,
                 own_stats=own["stats"] if own else None,
                 A3_success="%d/%d" % (a3["n_success"], a3["n_classes"]) if a3 else None,
                 A3_worst=dict(cls=a3["worst"]["cls"], maxBeta=a3["worst"]["maxBeta"]) if a3 else None,
                 producer_worst=max(prod.values()), producer_worst_class=max(prod, key=prod.get),
                 a2_checker_worst=a2chk[key]["own_max_beta"], sha256=own["sha256"] if own else None,
                 own_minus_A3_max_abs=maxdiff_a3, own_le_producer_classes=own_le_prod)
        summary.append(s)
    negs = []
    for (tag, desc, a3tag) in NEG:
        own = load(os.path.join(ROOT, "out", "replay_%s.json" % tag))
        a3 = load(os.path.join(A3, "replay_%s.json" % a3tag)) if a3tag else None
        negs.append(dict(control=desc, own="%d/%d" % (own["n_success"], own["n_classes"]) if own else None,
                         own_failures=own["failures"] if own else None,
                         A3="%d/%d" % (a3["n_success"], a3["n_classes"]) if a3 else None))
    infos = []
    for (tag, desc, a3tag) in INFO:
        own = load(os.path.join(ROOT, "out", "replay_%s.json" % tag))
        a3 = load(os.path.join(A3, "replay_%s.json" % a3tag)) if a3tag else None
        infos.append(dict(run=desc, own="%d/%d" % (own["n_success"], own["n_classes"]) if own else None,
                          own_worst=own["worst"] if own else None,
                          A3="%d/%d" % (a3["n_success"], a3["n_classes"]) if a3 else None,
                          A3_worst=(a3["worst"]["maxBeta"] if a3 else None)))
    open(os.path.join(HERE, "per_class.csv"), "w").write("\n".join(rows_csv) + "\n")
    open(os.path.join(HERE, "per_class.md"), "w").write("\n".join(md) + "\n")
    json.dump(dict(certificates=summary, negative_controls=negs, info=infos), open(os.path.join(HERE, "summary.json"), "w"), indent=1)
    L = ["# Comparison: foreign Rust checker (p2-s33) vs a2 and A3", "",
         "Max beta = final max_j beta_j (one-sided) or max_j max(B+_j, B-_j) (two-sided); success iff < 1.", "",
         "| row | certificate | own classes | own worst (class, var) | A3 classes | A3 worst (class) | a2 producer worst (class) | a2 checker worst | max abs own-A3 per class | own <= producer (classes) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for s in summary:
        ow = s["own_worst"] or {}
        aw = s["A3_worst"] or {}
        L.append("| %d | %s | %s | %s (%s, %s) | %s | %s (%s) | %s (%s) | %s | %.2e | %d/32 |" % (
            s["row"], s["label"], s["own_success"], fmt(ow.get("max_beta")), ow.get("class"), ow.get("argmax"),
            s["A3_success"], fmt(aw.get("maxBeta")), aw.get("cls"), fmt(s["producer_worst"]), s["producer_worst_class"],
            fmt(s["a2_checker_worst"]), s["own_minus_A3_max_abs"], s["own_le_producer_classes"]))
    L += ["", "## Negative controls (must be rejected)", "", "| control | own classes certified | own check failures | A3 classes certified |", "|---|---|---|---|"]
    for n in negs:
        L.append("| %s | %s | %s | %s |" % (n["control"], n["own"], n["own_failures"], n["A3"] or "-"))
    L += ["", "## Robustness / information (not claims)", "", "| run | own | own worst | A3 | A3 worst |", "|---|---|---|---|---|"]
    for n in infos:
        ow = n["own_worst"] or {}
        L.append("| %s | %s | %s (class %s) | %s | %s |" % (n["run"], n["own"], fmt(ow.get("max_beta")), ow.get("class"), n["A3"] or "-", fmt(n["A3_worst"])))
    ex = open(os.path.join(ROOT, "logs", "exit_codes.txt")).read().strip().splitlines()
    ex += ["# extra run (run_extra.sh, same binary):"] + open(os.path.join(ROOT, "logs", "exit_codes_extra.txt")).read().strip().splitlines()
    L += ["", "## Pipeline exit codes (logs/exit_codes.txt, verbatim)", "", "```"] + ex + ["```"]
    open(os.path.join(HERE, "summary.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
