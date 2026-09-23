"""pin_replay.py -- closeout/pin-route2: hash-pinned replay of Route II certificate sets.

Provenance/reproducibility only.  Steps:
 1. full sha256 + size of every file in joint-lp-decide/{certs,certs_full,certs_patch}
    (via the read-only symlinks in this directory), compared with LARGE_CERT_MANIFEST.json
    as committed at 7bac6d4 (read with git show) and with the working-tree copy;
 2. for every *.jsonl.gz: re-hash, run the NON-AUTHOR verifier adv/xv_verify.py
    (byte-identical copy of xaudit-joint-lp-decide/xv_verify.py @ 7bac6d4) under a
    1500 s perl alarm, capture exit code / wall time / summary, re-hash afterwards;
 3. per-file checkpoints in logs/, final table pinned_replay.json.
The producer's verify_certs.py is never run.  Floats appear only in the verifier's
printed min_bound (informational); certification inside xv_verify.py is Fraction-exact.

Usage: /opt/homebrew/bin/python3 pin_replay.py [NPROC] [only-DIR/CLASS ...]
"""
import hashlib, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))
RUN = "teams/team-a/runs/20260923-01"
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
PY = "/opt/homebrew/bin/python3"
COMMIT = "7bac6d4"
DIRS = ("certs", "certs_full", "certs_patch")
VERIFIER = os.path.join(HERE, "adv", "xv_verify.py")
LOGS = os.path.join(HERE, "logs")
ALARM = 1500


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_show(path):
    return subprocess.run([GIT, "-C", WT, "show", f"{COMMIT}:{path}"], check=True,
                          capture_output=True).stdout


def main():
    nproc = sys.argv[1] if len(sys.argv) > 1 else "4"
    only = set(sys.argv[2:])
    os.makedirs(LOGS, exist_ok=True)
    man_git = json.loads(git_show(f"{RUN}/LARGE_CERT_MANIFEST.json"))["files"]
    man_wt = json.load(open(os.path.join(WT, RUN, "LARGE_CERT_MANIFEST.json")))["files"]
    ver_git = hashlib.sha256(git_show(f"{RUN}/xaudit-joint-lp-decide/xv_verify.py")).hexdigest()
    ver_here = sha(VERIFIER)
    assert ver_git == ver_here, "verifier copy differs from 7bac6d4 blob"
    rows = []
    present = set()
    for d in DIRS:
        base = os.path.join(HERE, "joint-lp-decide", d)
        for fn in sorted(os.listdir(base)):
            key = f"joint-lp-decide/{d}/{fn}"
            present.add(key)
            p = os.path.join(base, fn)
            h, n = sha(p), os.path.getsize(p)
            mg, mw = man_git.get(key), man_wt.get(key)
            rows.append({"file": key, "sha256": h, "bytes": n,
                         "manifest_7bac6d4": (mg is not None and mg["sha256"] == h and mg["bytes"] == n),
                         "manifest_worktree": (mw is not None and mw["sha256"] == h and mw["bytes"] == n)})
    missing = sorted(k for k in man_git if k.startswith("joint-lp-decide/") and k not in present)
    print(f"hashed {len(rows)} files; all match manifest@{COMMIT}: "
          f"{all(r['manifest_7bac6d4'] for r in rows)}; missing from disk: {missing}", flush=True)
    for r in rows:
        fn = r["file"]
        if not fn.endswith(".jsonl.gz"):
            r["verifier"] = "not a certificate stream (summary JSON; xv_verify.py does not read it)"
            continue
        d, cls = fn.split("/")[1], fn.split("/")[2][: -len(".jsonl.gz")]
        tag = f"{d}/{cls}"
        ck = os.path.join(LOGS, f"{d}_{cls}.result.json")
        if only and tag not in only:
            if os.path.exists(ck):
                r.update(json.load(open(ck)))
            continue
        if os.path.exists(ck):
            prev = json.load(open(ck))
            if prev.get("sha256_before") == r["sha256"] and prev.get("exit_code") is not None:
                r.update(prev)
                print(f"{tag}: checkpoint reused (exit {prev['exit_code']})", flush=True)
                continue
        cmd = ["perl", "-e", "alarm shift; exec @ARGV", str(ALARM), PY, VERIFIER, d, cls, nproc]
        t0 = time.time()
        with open(os.path.join(LOGS, f"{d}_{cls}.log"), "w") as lf:
            pr = subprocess.run(cmd, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            lf.write(pr.stdout)
        wall = round(time.time() - t0, 1)
        h_after = sha(os.path.join(HERE, "joint-lp-decide", d, f"{cls}.jsonl.gz"))
        summ = None
        for line in pr.stdout.splitlines()[::-1]:
            if line.startswith("{"):
                try:
                    summ = json.loads(line)
                    break
                except ValueError:
                    pass
        res = {"sha256_before": r["sha256"], "sha256_after": h_after,
               "command": f"cd {RUN}/closeout/pin-route2 && perl -e 'alarm shift; exec @ARGV' {ALARM} "
                          f"{PY} adv/xv_verify.py {d} {cls} {nproc}",
               "exit_code": pr.returncode, "wall_seconds": wall, "summary": summ}
        json.dump(res, open(ck, "w"), indent=1)
        r.update(res)
        v = summ["verdict"] if summ else "NO SUMMARY"
        print(f"{tag}: exit {pr.returncode}, {wall}s, {v}", flush=True)
    out = {"commit": COMMIT, "verifier": "teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xv_verify.py",
           "verifier_sha256": ver_here, "alarm_seconds": ALARM, "nproc": nproc,
           "missing_from_disk": missing, "rows": rows}
    json.dump(out, open(os.path.join(HERE, "pinned_replay.json"), "w"), indent=1)
    print("wrote pinned_replay.json", flush=True)


if __name__ == "__main__":
    main()
