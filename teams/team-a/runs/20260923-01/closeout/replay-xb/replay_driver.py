"""Closeout replay driver (replay-xb): xaudit-b-struct, xaudit-b-lp, xaudit-b-dtl @ 8a8f82d.

Reproducibility only. For each delivered replay command: hash every file in the
producer directory before and after (so undeclared writes are also caught), run
the command under `perl -e 'alarm shift; exec @ARGV' 1500 python3 -B ...` from the
directory the replay command expects, record exit code, wall time and tail.
Also compares every file in the directory with its blob at 8a8f82d beforehand.
Writes replay_log.json next to this file. Does not restore anything itself.

Replay: /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/closeout/replay-xb/replay_driver.py
(from the worktree root).
"""
import hashlib, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))
RUN = "teams/team-a/runs/20260923-01"
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
PY = "/opt/homebrew/bin/python3"
COMMIT = "8a8f82d"

JOBS = [
    # (directory, script, args, cwd ('root' or 'dir'), declared outputs)
    ("xaudit-b-struct", "xa_struct_check.py", [], "root", []),
    ("xaudit-b-lp", "xa_sat.py", [], "dir", []),
    ("xaudit-b-lp", "xa_hosting.py", ["inputs/obstruction_certificate.532630f.json"], "dir", ["xa_o3_summary.json"]),
    ("xaudit-b-lp", "xa_e1_chain.py", ["inputs/e1_rational_at_V.532630f.json",
                                       "../../../../../archive/legacy_workspace/candidate_data.json"], "dir", []),
    ("xaudit-b-dtl", "check_dtlc.py", [], "root", ["check_dtlc_output.json"]),
    ("xaudit-b-dtl", "check_dtl.py", [], "root", []),
    ("xaudit-b-dtl", "tex_structure.py", [], "root", []),
]


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def snapshot(d):
    out = {}
    for base, _, files in os.walk(d):
        if "__pycache__" in base:
            continue
        for fn in files:
            p = os.path.join(base, fn)
            out[os.path.relpath(p, ROOT)] = sha(p)
    return out


def committed_sha(rel):
    r = subprocess.run([GIT, "-C", ROOT, "show", f"{COMMIT}:{rel}"], capture_output=True)
    if r.returncode != 0:
        return None
    return hashlib.sha256(r.stdout).hexdigest()


def main():
    log = {"commit": COMMIT, "jobs": [], "pre_tree_check": {}}
    for d in sorted({j[0] for j in JOBS}):
        snap = snapshot(os.path.join(ROOT, RUN, d))
        mism = {k: v for k, v in snap.items() if committed_sha(k) != v}
        log["pre_tree_check"][d] = {"files": len(snap), "differs_from_commit": sorted(mism)}
    for d, script, args, cwd, outs in JOBS:
        ddir = os.path.join(ROOT, RUN, d)
        spath = os.path.join(RUN, d, script) if cwd == "root" else script
        wd = ROOT if cwd == "root" else ddir
        cmd = ["perl", "-e", "alarm shift; exec @ARGV", "1500", PY, "-B", spath] + args
        before = snapshot(ddir)
        t0 = time.time()
        r = subprocess.run(cmd, cwd=wd, capture_output=True, text=True)
        dt = time.time() - t0
        after = snapshot(ddir)
        changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
        lines = (r.stdout + ("\n[stderr]\n" + r.stderr if r.stderr.strip() else "")).rstrip().splitlines()
        rec = {
            "directory": d, "script": script,
            "command": f"(cd {'<root>' if cwd == 'root' else RUN + '/' + d}) perl -e 'alarm shift; exec @ARGV' 1500 "
                       + " ".join([PY, "-B", spath] + args),
            "exit": r.returncode, "seconds": round(dt, 2),
            "declared_outputs": outs,
            "outputs_sha_before": {o: before.get(os.path.join(RUN, d, o)) for o in outs},
            "outputs_sha_after": {o: after.get(os.path.join(RUN, d, o)) for o in outs},
            "changed_files": changed,
            "tail": lines[-8:],
        }
        log["jobs"].append(rec)
        print(f"{d}/{script}: exit={r.returncode} t={dt:.1f}s changed={changed}")
        for ln in lines[-3:]:
            print("   |", ln[:160])
    with open(os.path.join(HERE, "replay_log.json"), "w") as f:
        json.dump(log, f, indent=1, sort_keys=True)
    print("pre-tree check:", {k: v["differs_from_commit"] for k, v in log["pre_tree_check"].items()})


if __name__ == "__main__":
    main()
