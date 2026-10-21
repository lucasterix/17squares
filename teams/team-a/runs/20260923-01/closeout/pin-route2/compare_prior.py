"""compare_prior.py -- compare this replay's verifier summaries with the adversary's own
summaries committed at 7bac6d4 (xaudit-joint-lp-decide/xv_results/*.json, read via git show).
Fields compared: roots, reached, uncovered, unreached_records, records_checked,
records_expected, farkas_leaves, min_bound, regime_ok, empty_varbox, partial_depth_leaves,
extra_pairs, failures, verdict.  (secs is not compared.)  Writes compare_prior.json.
Usage: /opt/homebrew/bin/python3 compare_prior.py
"""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
PRE = "teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xv_results/"
KEYS = ["roots", "reached", "uncovered", "unreached_records", "records_checked", "records_expected",
        "farkas_leaves", "min_bound", "regime_ok", "empty_varbox", "partial_depth_leaves",
        "extra_pairs", "failures", "verdict"]
out, allsame = {}, True
for fn in sorted(os.listdir(os.path.join(HERE, "adv", "xv_results"))):
    mine = json.load(open(os.path.join(HERE, "adv", "xv_results", fn)))
    prior = json.loads(subprocess.run([GIT, "-C", WT, "show", f"7bac6d4:{PRE}{fn}"], check=True,
                                      capture_output=True).stdout)
    diff = [k for k in KEYS if mine.get(k) != prior.get(k)]
    out[fn] = {"identical_on_compared_fields": not diff, "differing_fields": diff}
    allsame &= not diff
    print(fn, "IDENTICAL" if not diff else f"DIFF {diff}")
json.dump({"all_identical": allsame, "files": out}, open(os.path.join(HERE, "compare_prior.json"), "w"), indent=1)
print("ALL IDENTICAL" if allsame else "DIFFERENCES FOUND")
