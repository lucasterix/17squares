#!/usr/bin/env python3
"""run_resolution.py -- resolve/adversary-admit-f0 (item 2 of adversary-admit: R-A, R-B, R-C, R-D).

Runs three programs as subprocesses (never imported for a verdict, except where a section says
"in-process", which is the behaviour under test):
  object  object_8cff644/admit_indep.py      (verbatim, commit 8cff644, sha256 004215ae...)
  RA1     repaired/admit_indep_RA1.py        (adversary's one-line repair, rebuilt by make_repaired.py;
                                              byte-identical to adversary-admit/object_copy/admit_indep_repairA.py)
  R2      repaired/admit_indep_R2.py         (this resolver's repair)
Ground truth comes from indep_cert.py (resolver-written, exact, no import from the object).

Sections (run all by default, or name some on the command line):
  A  R-A big digits: B1100 (adversary's file) and own family F<m>_<variant>, m in {3, 1100, 1999}
  B  R-A under PYTHONINTMAXSTRDIGITS=640 (environment-lowered limit)
  C  R-A in-process reuse (RA1 leaves the limit at 0; R2 restores it)
  D  R-B nesting / ignored-key cases
  E  R-C V13: all violations listed, every witness re-checked exactly
  F  R-D strictly_below_reference vs improvement (incl. a toy reference in-process)
  G  equivalence on the corpus (author's 75 controls, adversary's 22 + 68 mutation files), 2 modes
  H  R-A in the --witnesses and --require-improvement modes (F1100_feas)
Writes results_<section>.json (summaries only) and prints one line per check.
Replay:  /opt/homebrew/bin/python3 run_resolution.py [A B C D E F G H]
"""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import indep_cert as C

sys.set_int_max_str_digits(0)
HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(os.path.dirname(HERE))
PY = "/opt/homebrew/bin/python3"
PROGS = {"object": os.path.join(HERE, "object_8cff644", "admit_indep.py"),
         "RA1": os.path.join(HERE, "repaired", "admit_indep_RA1.py"),
         "R2": os.path.join(HERE, "repaired", "admit_indep_R2.py")}
GEN = os.path.join(HERE, "gen")
FAIL = []


def check(ok, label):
    print(("PASS " if ok else "FAIL ") + label, flush=True)
    if not ok:
        FAIL.append(label)


def call(prog, path, flags=(), env_extra=None):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.pop("PYTHONINTMAXSTRDIGITS", None)
    if env_extra:
        env.update(env_extra)
    t = time.time()
    r = subprocess.run([PY, PROGS[prog], path] + list(flags), capture_output=True, env=env)
    secs = time.time() - t
    try:
        out = json.loads(r.stdout.decode("utf-8"))
    except ValueError:
        out = None
    return {"exit": r.returncode, "out": out, "secs": round(secs, 1),
            "stderr_tail": r.stderr.decode("utf-8", "replace")[-160:]}


def summ(res):
    o = res["out"] or {}
    return {"exit": res["exit"], "status": o.get("status"), "error": (o.get("error") or "")[:110],
            "violation_count": o.get("violation_count"),
            "listed": None if o.get("violations") is None else len(o["violations"]),
            "strictly_below_reference": o.get("strictly_below_reference"),
            "improvement": o.get("improvement"), "secs": res["secs"]}


def write_gen(name, obj_or_bytes):
    os.makedirs(GEN, exist_ok=True)
    p = os.path.join(GEN, name)
    data = obj_or_bytes if isinstance(obj_or_bytes, bytes) else json.dumps(obj_or_bytes).encode()
    with open(p, "wb") as fh:
        fh.write(data)
    return p


def truth(path):
    L, sq = C.load(path)
    r = C.certify(L, sq)
    exp = 0 if r["certified_feasible"] else (1 if r["exact_violation_count"] or r["walls"] or r["disc_pairs"] else None)
    return L, sq, r, exp


def witnesses_ok(L, sq, out):
    v = (out or {}).get("violations") or []
    return all(C.recheck_violation(L, sq, rec) for rec in v)


def par(jobs):
    with ThreadPoolExecutor(max_workers=2) as ex:
        return list(ex.map(lambda j: call(*j), jobs))


# ------------------------------------------------------------------ sections --

def sec_A():
    inputs = {"B1100_adversary": os.path.join(RUN, "adversary-admit", "mut", "bigdigits", "B1100.json")}
    for m in (3, 1100):
        for v in ("feas", "wall", "overlap", "belowU"):
            inputs["F%d_%s" % (m, v)] = write_gen("F%d_%s.json" % (m, v), C.build(m, v))
    inputs["F1999_feas"] = write_gen("F1999_feas.json", C.build(1999, "feas"))
    jobs, keys = [], []
    for name, p in inputs.items():
        for prog in PROGS:
            jobs.append((prog, p)); keys.append((name, prog))
    res = par(jobs)
    table = {}
    for (name, prog), r in zip(keys, res):
        table.setdefault(name, {})[prog] = (r, summ(r))
    out = {}
    for name, p in inputs.items():
        L, sq, cert, exp = truth(p)
        maxdig = max(max(len(str(abs(q[k].numerator))), len(str(q[k].denominator))) for q in sq for k in range(4))
        row = {"max_part_digits": maxdig, "expected_exit": exp, "exact_violation_count": cert["exact_violation_count"],
               "L_below_bracket_lo": L < C.F(9351, 2000)}
        for prog in PROGS:
            r, s = table[name][prog]
            row[prog] = s
            if prog in ("RA1", "R2"):
                check(r["exit"] == exp, "A %s %s exit %s == certified %s" % (name, prog, r["exit"], exp))
                if exp == 1:
                    check(s["violation_count"] == cert["exact_violation_count"],
                          "A %s %s violation_count %s == exact %s" % (name, prog, s["violation_count"], cert["exact_violation_count"]))
                    check(witnesses_ok(L, sq, r["out"]), "A %s %s every printed witness re-checked exactly" % (name, prog))
                    if prog == "R2":
                        check(s["listed"] == cert["exact_violation_count"], "A %s R2 listed %s == count" % (name, s["listed"]))
            elif maxdig <= 2100:
                check(r["exit"] == exp, "A %s object exit %s == certified %s (small digits)" % (name, r["exit"], exp))
        out[name] = row
        print("   %-16s dig=%4d exp=%s  object=%s/%s  RA1=%s  R2=%s  (secs %s/%s/%s)" % (
            name, maxdig, exp, row["object"]["exit"], row["object"]["status"], row["RA1"]["exit"], row["R2"]["exit"],
            row["object"]["secs"], row["RA1"]["secs"], row["R2"]["secs"]), flush=True)
    for name in ("B1100_adversary", "F1100_feas", "F1100_wall", "F1100_overlap", "F1100_belowU", "F1999_feas"):
        o = out[name]["object"]
        check(o["exit"] == 2 and o["status"] == "INTERNAL_ERROR" and "4300" in o["error"],
              "A %s object: exit 2 INTERNAL_ERROR from the 4300-digit int->str limit (R-A confirmed)" % name)
    return out


def sec_B():
    p3 = write_gen("F3_feas.json", C.build(3, "feas"))
    p400 = write_gen("F400_feas.json", C.build(400, "feas"))
    env = {"PYTHONINTMAXSTRDIGITS": "640"}
    out = {}
    for name, p, exp in (("F3_feas", p3, {"object": 0, "RA1": 0, "R2": 0}),
                         ("F400_feas", p400, {"object": 2, "RA1": 2, "R2": 0})):
        L, sq, cert, e = truth(p)
        check(e == 0, "B %s certified feasible" % name)
        for prog in PROGS:
            s = summ(call(prog, p, (), env))
            out["%s/%s" % (name, prog)] = s
            check(s["exit"] == exp[prog], "B env640 %s %s exit %s (expected %s) %s" % (name, prog, s["exit"], exp[prog], s["error"][:60]))
    return out


CHILD = r'''
import importlib.util, json, sys
spec = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
res = []
for p in sys.argv[2:]:
    code, out = m.run(open(p, "rb").read())
    res.append([code, out.get("status"), sys.get_int_max_str_digits()])
print(json.dumps(res))
'''


def sec_C():
    base = C.build(3, "feas")
    p_small = write_gen("F3_feas.json", base)
    raw = json.dumps(base).encode()
    p_int = write_gen("N_note_int4301.json", raw[:-1] + b', "note": 1' + b"0" * 4300 + b"}")
    out = {"fresh_cli": {prog: summ(call(prog, p_int)) for prog in PROGS}}
    for prog in PROGS:
        check(out["fresh_cli"][prog]["exit"] == 2, "C fresh process %s on 4301-digit JSON int under ignored key: exit 2" % prog)
    for prog in ("object", "RA1", "R2"):
        r = subprocess.run([PY, "-c", CHILD, PROGS[prog], p_small, p_int], capture_output=True,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        seq = json.loads(r.stdout.decode())
        out["in_process/" + prog] = seq
        print("   in-process %s: %s" % (prog, seq))
    check(out["in_process/object"][1][0] == 2, "C object 2nd in-process call = fresh (exit 2)")
    check(out["in_process/RA1"][1][0] == 0 and out["in_process/RA1"][0][2] == 0,
          "C RA1 leaves the limit at 0; its 2nd in-process call differs from a fresh process (exit 0 vs 2)")
    check(out["in_process/R2"][1][0] == 2 and out["in_process/R2"][0][2] == 4300 and out["in_process/R2"][1][2] == 4300,
          "C R2 restores the limit (4300) and its 2nd call equals a fresh process (exit 2)")
    return out


def sec_D():
    base = C.build(3, "feas")
    raw = json.dumps(base).encode()
    cases = {}
    for depth in (50000, 1000000):
        cases["N_deep_%d" % depth] = (raw[:-1] + b', "note": ' + b"[" * depth + b"]" * depth + b"}",
                                      0 if depth == 50000 else 2)
    nested_req = json.loads(raw); nested_req["squares"][0]["x"] = [[["3/5"]]]
    cases["N_nested_required_x"] = (json.dumps(nested_req).encode(), 2)
    meta = json.loads(raw); meta["squares"][0]["note"] = json.loads("[" * 1000 + "]" * 1000)
    cases["N_nested_square_metadata"] = (json.dumps(meta).encode(), 0)
    cases["N_note_int4300"] = (raw[:-1] + b', "note": 1' + b"0" * 4299 + b"}", 0)
    cases["N_note_int4301"] = (raw[:-1] + b', "note": 1' + b"0" * 4300 + b"}", 2)
    cases["N_L_int4001"] = (raw.replace(b'"L": "6"', b'"L": 1' + b"0" * 4000, 1), 2)
    cases["N_note_float"] = (raw[:-1] + b', "note": 1.5}', 2)
    cases["N_note_dupkey"] = (raw[:-1] + b', "note": {"a": 1, "a": 2}}', 2)
    out = {}
    for name, (data, exp) in cases.items():
        p = write_gen(name + ".json", data)
        for prog in ("object", "R2"):
            s = summ(call(prog, p))
            out["%s/%s" % (name, prog)] = s
            check(s["exit"] == exp, "D %s %s exit %s (new docstring predicts %s)" % (name, prog, s["exit"], exp))
    return out


def sec_E():
    p = os.path.join(RUN, "admission-audit", "controls", "V13_all_centres_equal.json")
    L, sq, cert, exp = truth(p)
    out = {"exact_violation_count": cert["exact_violation_count"], "walls": len(cert["walls"]),
           "disc_pairs": len(cert["disc_pairs"])}
    for prog in ("object", "R2"):
        r = call(prog, p)
        s = summ(r)
        s["witnesses_ok"] = witnesses_ok(L, sq, r["out"])
        out[prog] = s
    check(out["object"]["violation_count"] == 136 and out["object"]["listed"] == 40,
          "E object V13: violation_count 136, only 40 listed (R-C confirmed)")
    check(out["R2"]["violation_count"] == 136 == cert["exact_violation_count"] and out["R2"]["listed"] == 136,
          "E R2 V13: 136 violations = exact count, 136 listed")
    check(out["R2"]["witnesses_ok"] and out["object"]["witnesses_ok"], "E every printed witness re-checked exactly")
    return out


TOY = r'''
import importlib.util, json, sys
spec = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
ref = m.Reference((2, -13), 6, 7, "toy root 13/2")
res = []
for p in sys.argv[2:]:
    code, out = m.run(open(p, "rb").read(), True, reference=ref)
    res.append([code, out.get("status"), out.get("strictly_below_reference"), out.get("improvement")])
print(json.dumps(res))
'''


def sec_F():
    out = {}
    m17 = os.path.join(RUN, "adversary-admit", "mut", "files", "M17_E1_squares_L_just_below_U.json")
    pbu = write_gen("F3_belowU.json", C.build(3, "belowU"))
    for name, p in (("M17", m17), ("F3_belowU", pbu)):
        L, sq, cert, exp = truth(p)
        check(len(cert["walls"]) > 0, "F %s infeasible by an exact vertex beyond a wall (%d wall violations)" % (name, len(cert["walls"])))
        if name == "F3_belowU":      # M17's L < U is only the checkers' comparator output, not claimed here
            check(L < C.F(9351, 2000), "F %s: L < 9351/2000 < U (below the bracket, exact)" % name)
        for prog in ("object", "R2"):
            s = summ(call(prog, p))
            out["%s/%s" % (name, prog)] = s
        o, r = out[name + "/object"], out[name + "/R2"]
        check(o["exit"] == 1 and o["status"] == "VIOLATION" and o["strictly_below_reference"] is True,
              "F %s object: VIOLATION with strictly_below_reference true (R-D confirmed)" % name)
        check(r["exit"] == 1 and r["strictly_below_reference"] is True and r["improvement"] is False,
              "F %s R2: improvement false" % name)
    pf = write_gen("F3_feas.json", C.build(3, "feas"))
    pw = write_gen("F3_wall.json", C.build(3, "wall"))
    for prog in ("object", "R2"):
        r = subprocess.run([PY, "-c", TOY, PROGS[prog], pf, pw], capture_output=True,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        seq = json.loads(r.stdout.decode())
        out["toy/" + prog] = seq
        print("   toy reference 13/2, %s: %s" % (prog, seq))
    check(out["toy/R2"][0] == [0, "FEASIBLE_AND_IMPROVEMENT", True, True]
          and out["toy/R2"][1] == [1, "VIOLATION", True, False], "F R2 improvement = feasible AND L < ref (toy reference)")
    check([x[:3] for x in out["toy/object"]] == [x[:3] for x in out["toy/R2"]], "F object and R2 agree on exit/status/strictly_below")
    return out


def norm(o):
    return {k: v for k, v in (o or {}).items() if k not in ("checker", "checker_sha256", "improvement", "violations")}


def sec_G():
    files = []
    for d, skip in ((os.path.join(RUN, "admission-audit", "controls"), "EXPECTED.json"),
                    (os.path.join(RUN, "adversary-admit", "mut", "files"), "EXPECTED_BF.json"),
                    (os.path.join(RUN, "adversary-admit", "mut", "guards"), None)):
        files += [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith(".json") and f != skip]
    jobs, keys = [], []
    for p in files:
        for mode in ((), ("--require-improvement",)):
            for prog in PROGS:
                jobs.append((prog, p, mode)); keys.append((p, mode, prog))
    t = time.time()
    res = par(jobs)
    got = {}
    for k, r in zip(keys, res):
        got[k] = r
    diffs, runs, exit_hist = [], 0, {}
    for p in files:
        for mode in ((), ("--require-improvement",)):
            o, a, b = (got[(p, mode, prog)] for prog in PROGS)
            runs += 1
            exit_hist[o["exit"]] = exit_hist.get(o["exit"], 0) + 1
            tag = os.path.basename(p) + ("/req" if mode else "")
            if not (o["exit"] == a["exit"] == b["exit"]):
                diffs.append((tag, "exit", o["exit"], a["exit"], b["exit"]))
                continue
            if norm(o["out"]) != norm(a["out"]) or norm(o["out"]) != norm(b["out"]):
                diffs.append((tag, "fields"))
            ov = (o["out"] or {}).get("violations")
            if ov is not None:
                bv = b["out"]["violations"]
                if ov != (a["out"] or {}).get("violations") or ov != bv[:40] \
                        or len(bv) != b["out"].get("violation_count", 0):
                    diffs.append((tag, "violations"))
            bo = b["out"] or {}
            if "improvement" in bo and bo["improvement"] != (bo.get("feasible") is True and bo.get("L_vs_reference") == "less"):
                diffs.append((tag, "improvement"))
    check(not diffs, "G corpus: %d files x 2 modes = %d cases x 3 programs, %d differences (exit histogram of object %s), %.0fs"
          % (len(files), runs, len(diffs), exit_hist, time.time() - t))
    for d in diffs[:10]:
        print("   diff:", d)
    return {"files": len(files), "cases": runs, "differences": diffs, "object_exit_histogram": exit_hist}


def sec_H():
    """R-A in the other modes: --witnesses (line 316 strings) and --require-improvement."""
    p = write_gen("F1100_feas.json", C.build(1100, "feas"))
    L, sq, cert, exp = truth(p)
    check(exp == 0 and L > C.F(11689, 2500), "H F1100_feas certified feasible, L = 6 > 11689/2500 > U")
    jobs = [(prog, p, fl) for fl in (("--witnesses",), ("--require-improvement",)) for prog in PROGS]
    res = par(jobs)
    out = {}
    for (prog, _, fl), r in zip(jobs, res):
        s = summ(r)
        out["%s %s" % (prog, fl[0])] = s
        o = r["out"] or {}
        if fl[0] == "--witnesses":
            want = 2 if prog == "object" else 0
            extra = prog == "object" or len(o.get("pair_witnesses") or []) == 136
            check(r["exit"] == want and extra, "H %s --witnesses exit %s (expected %s)%s" % (
                prog, r["exit"], want, "" if prog == "object" else ", 136 pair witnesses"))
        else:
            want = 2 if prog == "object" else 1
            check(r["exit"] == want and (prog == "object" or s["status"] == "FEASIBLE_NOT_IMPROVEMENT"),
                  "H %s --require-improvement exit %s status %s (expected %s)" % (prog, r["exit"], s["status"], want))
    return out


SECTIONS = {"A": sec_A, "B": sec_B, "C": sec_C, "D": sec_D, "E": sec_E, "F": sec_F, "G": sec_G, "H": sec_H}


def main():
    names = [a for a in sys.argv[1:] if a in SECTIONS] or list(SECTIONS)
    for n in names:
        print("== section", n, flush=True)
        t = time.time()
        res = SECTIONS[n]()
        with open(os.path.join(HERE, "results_%s.json" % n), "w") as fh:
            json.dump(res, fh, indent=1, sort_keys=True, default=str)
        print("   section %s done in %.0fs" % (n, time.time() - t), flush=True)
    print("TOTAL FAIL:", len(FAIL))
    for f in FAIL:
        print("  ", f)
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
