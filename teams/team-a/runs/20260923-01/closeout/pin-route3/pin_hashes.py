"""Full sha256 (and git blob sha1) of every file of core-plus-x/cert2 and of the adversary kernel files,
compared with the git tree of the immutable input commit 7bac6d4.

Run from the worktree root:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/closeout/pin-route3/pin_hashes.py
Writes closeout/pin-route3/out/hashes.json. Git is used read-only (ls-tree) via Command Line Tools git.
"""
import hashlib, json, os, subprocess, sys

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
COMMIT = "7bac6d4"
RUN = "teams/team-a/runs/20260923-01"
CERT = RUN + "/core-plus-x/cert2"
ADV = RUN + "/xaudit-core-plus-x"
HERE = RUN + "/closeout/pin-route3"


def digests(path):
    b = open(path, "rb").read()
    return (hashlib.sha256(b).hexdigest(), hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest(), len(b))


def tree(prefix):
    out = subprocess.run([GIT, "ls-tree", "-r", COMMIT, prefix + "/"], capture_output=True, text=True, check=True).stdout
    m = {}
    for line in out.splitlines():
        meta, p = line.split("\t", 1)
        m[p] = meta.split()[2]
    return m


def main():
    t_cert = tree(CERT)
    t_adv = tree(ADV)
    files = sorted(os.path.join(dp, f) for dp, _, fs in os.walk(CERT) for f in fs)
    rows = []
    for p in files:
        s256, s1, n = digests(p)
        rows.append({"path": p, "sha256": s256, "bytes": n, "git_blob_sha1": s1,
                     "git_7bac6d4_blob": t_cert.get(p), "matches_7bac6d4": t_cert.get(p) == s1,
                     "kind": ("log" if p.endswith(".log") else "certificate")})
    missing_in_tree = sorted(set(t_cert) - set(files))
    kern = {}
    for f in ["xk.py", "xverify.py"]:
        s256, s1, n = digests(os.path.join(ADV, f))
        cs256, cs1, _ = digests(os.path.join(HERE, "kernel_copy", f))
        kern[f] = {"adv_sha256": s256, "copy_sha256": cs256, "git_7bac6d4_blob": t_adv.get(ADV + "/" + f),
                   "adv_matches_7bac6d4": t_adv.get(ADV + "/" + f) == s1, "copy_identical": s256 == cs256}
    # the adversary's own recorded pins
    pins = {}
    for line in open(os.path.join(ADV, "out/checker_hashes.txt")):
        h, f = line.split()
        pins[f] = h
    for f in kern:
        kern[f]["adv_checker_hashes_txt"] = pins.get(f)
        kern[f]["matches_adv_pin"] = pins.get(f) == kern[f]["adv_sha256"]
    cert_rows = [r for r in rows if r["kind"] == "certificate"]
    summ = {"commit": COMMIT, "n_files": len(rows), "n_certificate_files": len(cert_rows),
            "all_certificates_match_7bac6d4": all(r["matches_7bac6d4"] for r in cert_rows),
            "logs_not_in_git": [r["path"] for r in rows if r["kind"] == "log" and r["git_7bac6d4_blob"] is None], "missing_in_worktree": missing_in_tree,
            "kernel": kern, "files": rows}
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(summ, open(os.path.join(HERE, "out/hashes.json"), "w"), indent=1)
    ok = summ["all_certificates_match_7bac6d4"] and not missing_in_tree and len(cert_rows) == 41 and \
        all(k["adv_matches_7bac6d4"] and k["copy_identical"] and k["matches_adv_pin"] for k in kern.values())
    print("files %d, certificate files %d, all certificate files match %s: %s; logs not in git: %d"
          % (len(rows), len(cert_rows), COMMIT, summ["all_certificates_match_7bac6d4"], len(summ["logs_not_in_git"])))
    print("PIN_HASHES OK" if ok else "PIN_HASHES MISMATCH")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
