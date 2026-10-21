#!/usr/bin/env python3
"""si20-depmap: build the SI20 dependency map (hashes, pins, git blobs, release-tar members, per-job rows).

Read-only consolidation. No geometry, no certificate verification, no leaf replay.
Run from the worktree root:
    /opt/homebrew/bin/python3 teams/team-a/runs/20260924-05/si20-depmap/depmap_build.py [TARBALL]
Writes only teams/team-a/runs/20260924-05/si20-depmap/depmap.json and prints a short summary.
TARBALL (optional) = local copy of the release asset team-a-si20-closure-20260924.tar.gz; if absent the
tar columns are recorded as null. Git is used read-only (show, ls-tree) via CommandLineTools git.
"""
import hashlib
import json
import os
import subprocess
import sys
import tarfile

assert __debug__, "never run with python -O"
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
ROOT = os.getcwd()
OUT = "teams/team-a/runs/20260924-05/si20-depmap/depmap.json"
assert os.path.isfile(os.path.join(ROOT, "PROBLEM.tex")), "run from the worktree root"

RUNS = "teams/team-a/runs/"
PROD = RUNS + "20260923-04/c14-orbit20-2/"
XA = RUNS + "20260923-04/xaudit-c14-orbit20-2/"
KC = RUNS + "20260924-04/si20-kernel-check/"
CA = RUNS + "20260924-04/si20-closure-audit/"
RS = RUNS + "20260924-04/resolve/si20-closure-audit-f0/"
REL = RUNS + "20260924-04/si20-release/SI20_RELEASE.md"
KL = RUNS + "20260923-03/c14r2-kernelA-coupled/"
MR = "research/master/h16-c14-review-20260923/"
C_PROD = "431e83c"      # producer + xaudit frozen
C_AUD = "62e782b7"      # kernel check + closure audit + resolver
C_REL = "c0389a65"      # release note (tag team-a-si20-20260924)
C_KL = "ece1cd5"        # coupled kernel lineage pinned by si20-kernel-check
C_MASTER = "f2ed548"    # accepted C14-FOUND
EXPECTED_TAR = "0652e0f6ff7512cace939dcab288549be9f27628512eccb7654d5729236593cf"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def gitblob(b):
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def run(args):
    return subprocess.run([GIT, "-C", ROOT] + args, check=True, capture_output=True).stdout


_lstree = {}


def lstree(commit, path):
    key = (commit, path)
    if key not in _lstree:
        out = run(["ls-tree", "-r", commit, "--", path]).decode()
        _lstree[key] = {ln.split("\t", 1)[1]: ln.split()[2] for ln in out.splitlines() if "\t" in ln}
    return _lstree[key]


def blob_at(commit, path):
    d = lstree(commit, os.path.dirname(path) + "/")
    return d.get(path)


def read(path):
    with open(os.path.join(ROOT, path), "rb") as f:
        return f.read()


def pins(pinfile, base):
    """Parse 'sha  relpath' lines; return {repo_path: sha}."""
    out = {}
    for ln in read(pinfile).decode().splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        parts = ln.split()
        if len(parts) >= 2 and len(parts[0]) == 64:
            out[os.path.normpath(base + parts[1])] = parts[0]
    return out


PINS = {}
for pf, base in [(KC + "INPUTS_SHA256.txt", PROD), (KC + "CODE_SHA256.txt", KC),
                 (KC + "kernel/KERNEL_SHA256.txt", KC + "kernel/"), (CA + "MANIFEST_SHA256.txt", CA),
                 (RS + "MANIFEST_SHA256.txt", RS), (XA + "out/audited_inputs_sha256.txt", PROD)]:
    PINS[pf] = pins(pf, base)

TAR = {}
tar_path = sys.argv[1] if len(sys.argv) > 1 else None
tar_sha = None
if tar_path and os.path.isfile(tar_path):
    with open(tar_path, "rb") as f:
        tar_sha = sha(f.read())
    with tarfile.open(tar_path, "r:gz") as tf:
        for m in tf.getmembers():
            if m.isfile():
                TAR[os.path.normpath(m.name)] = sha(tf.extractfile(m).read())

records = []


def entry(path, role, commit):
    b = read(path)
    h = sha(b)
    blob = blob_at(commit, path)
    e = {"path": path, "role": role, "sha256": h, "bytes": len(b), "commit": commit,
         "git_blob_equal": (blob == gitblob(b)) if blob else None}
    pm = {pf.split("/")[-2] + "/" + pf.split("/")[-1]: (PINS[pf][os.path.normpath(path)] == h)
          for pf in PINS if os.path.normpath(path) in PINS[pf]}
    e["pins"] = pm
    if TAR:
        t = TAR.get(os.path.normpath(path))
        e["tar_member"] = t is not None
        e["tar_equal"] = (t == h) if t else None
    records.append(e)
    return e


def master_entry(path, role):
    b = run(["show", C_MASTER + ":" + path])
    e = {"path": C_MASTER + ":" + path, "role": role, "sha256": sha(b), "bytes": len(b)}
    records.append(e)
    return e


# 1. accepted C14-FOUND sources (master, f2ed548)
for p, r in [(MR + "MASTER_LEMMAS.tex", "C14-FOUND analytic note"),
             (MR + "REPORT.md", "C14-FOUND acceptance scope"),
             (MR + "inputs/c14/foundation/c14-struct-decide/C14X.md", "C14-FOUND: W14, X14, typing, B1-B3, P, TT, TC"),
             (MR + "inputs/c14/coupled/DERIVATION.md", "C14-FOUND: coupled ch, tc, pk:lc/hc"),
             (MR + "inputs/c14/orbit20/ORBIT20.md", "S1/S2/W+ original statements (S2 not accepted)"),
             (MR + "inputs/c14/orbit20/o20_verify.py", "master-reviewed frozen kernel copy (ta excluded)")]:
    master_entry(p, r)

# 2. lemma/derivation files inside the SI20 lineage
for p, r, c in [(PROD + "PROOF_SI20.txt", "SI20 proof skeleton", C_PROD),
                (PROD + "S2_REDERIVATION.txt", "S2 re-derivation (producer)", C_PROD),
                (KC + "kernel/DERIVATION_STRONG.md", "wl/aa/ta derivation (kernel lineage)", C_AUD),
                (KC + "kernel/DERIVATION.md", "coupled-row derivation copy", C_AUD),
                (REL, "release note", C_REL)]:
    entry(p, r, c)

# 3. kernels: producer, non-author kernel, xaudit kernel, closure audit, resolver
KERNEL = {
    "producer (o20_verify lineage)": [(PROD + f, C_PROD) for f in
                                      ["o20_verify.py", "verify_jobs.py", "cover_union.py", "closure20.py",
                                       "o20_symm.py", "final_rename.sh"]],
    "non-author kernel (si20-kernel-check)": [(KC + f, C_AUD) for f in
                                              ["kernel/xa_lib.py", "kernel/kc_coupled.py", "sk_strong.py",
                                               "sk_verify.py", "sk_closure.py"]],
    "xaudit kernel (xaudit-c14-orbit20-2)": [(XA + f, C_PROD) for f in
                                             ["xk_core.py", "xk_verify.py", "xk_cover.py", "xk_symm.py",
                                              "run_replay.sh"]],
    "closure audit (si20-closure-audit)": [(CA + f, C_AUD) for f in
                                           ["sa_geom.py", "sa_struct.py", "sa_s2.py", "sa_symm.py",
                                            "sa_union.py", "sa_closure.py", "run_all.sh"]],
    "resolver (si20-closure-audit-f0)": [(RS + "rc_check.py", C_AUD)],
}
for role, lst in KERNEL.items():
    for p, c in lst:
        entry(p, "kernel: " + role, c)


# static step map (item 2 of the brief); lemma labels: MASTER_LEMMAS.tex has NO \label commands, so items are
# cited by printed number (shared theorem counter: Lemma 1, Corollary 2, Lemma 3, Corollary 4), heading or tag.
ML = "f2ed548:" + MR + "MASTER_LEMMAS.tex"
CX = "f2ed548:" + MR + "inputs/c14/foundation/c14-struct-decide/C14X.md"
DV = "f2ed548:" + MR + "inputs/c14/coupled/DERIVATION.md"
OR = "f2ed548:" + MR + "inputs/c14/orbit20/ORBIT20.md"
AUD = {"XA2": XA + "REPORT.txt", "KC": KC + "REPORT.txt", "CA": CA + "REPORT.txt", "RS": RS + "REPORT.txt",
       "MASTER": "f2ed548:" + MR + "REPORT.md", "MASTER-SI20": "e4cc84d:research/master/progress-review-20260924/REPORT.md"}
STEPS = [
 ["S0 class, cores, tokens, Fix", "C14-FOUND", ML + " sec 'Cores and tokens' (l(eps)>s core; tokens; constant index <=> p in [ks,ks+d]; constant K => all indices constant)", "W14/W+ boxes (o20_verify; xa_lib.w14_bounds)", "MASTER accepted; RS sec3 item1"],
 ["T1 typing 18 types, live J", "C14-FOUND (+SI20-internal instance)", CX + " sec1 W14 (W1,W2), sec2 Thm X14 + Typing lemma, sec3 (B1)-(B3); W2 = " + ML + " Lemma 3 consequence", "typing box (o20_verify; xa_lib; xk_core)", "XA2 1.4 SOUND; CA sec3 SOUND; RS items 2-3"],
 ["T2 direction packing=>relaxation", "C14-FOUND", CX + " sec3 Proposition (direction); PROOF_SI20.txt sec2", "-", "XA2 1.5; MASTER"],
 ["T3 S1 rows aa", "C14-FOUND", ML + " Lemma 3 (Near-axis separation), tag (S1)", "aa (pair jobs only)", "MASTER accepted; XA2 1.2; KC sec2; RS item9"],
 ["T4 S2 rows ta", "CANDIDATE (not in C14-FOUND)", OR + " sec3 Lemma S2; " + PROD + "S2_REDERIVATION.txt; " + KC + "kernel/DERIVATION_STRONG.md", "ta (all 14 singles; _ta/_tb pair jobs)", "XA2 1.1 SOUND; KC sec2 PROVED; CA sec2 SOUND; master read (MASTER-SI20), not accepted"],
 ["T5 W+ boxes wl", "C14-FOUND", ML + " tag (W+) (constant holes)", "wl in strong of all 34 jobs (box tightening)", "MASTER accepted; XA2 1.4; KC sec2; RS item10"],
 ["T6 pk np/p/lo/hi", "C14-FOUND", CX + " sec3 (P); MASTER REPORT strict-poke paragraph", "pk:np,p,lo,hi", "MASTER; XA2 1.3; RS item4"],
 ["T7 pk lc/hc", "C14-FOUND", DV + " sec4 Lemma LW", "pk:lc,hc (pair jobs)", "MASTER; XA2 1.3; RS item5"],
 ["T8 tt", "C14-FOUND", CX + " sec3 (TT)", "tt (pair jobs)", "MASTER; RS item6"],
 ["T9 tc coupled", "C14-FOUND", CX + " sec3 (TC) coupled mode; " + DV + " sec3", "tc (all jobs)", "MASTER; XA2 1.3; RS item7"],
 ["T10 ch", "C14-FOUND", DV + " sec2 (W2 = " + ML + " Lemma 3 consequence)", "ch (pair jobs except pm_tb)", "MASTER; XA2 1.3; RS item8"],
 ["T11 enclosures + certificate logic", "C14-FOUND", CX + " sec3 Enclosures/Certificates; MASTER REPORT kernel paragraph", "o20_verify bytes 72f6a598 = master-reviewed copy", "MASTER (ta excluded); RS items 11-12"],
 ["T12 checked renamings D,H,DH,DS,HDS", "SI20-internal", PROD + "o20_symm.py, final_rename.sh, certs_derived/", "each image verified from scratch", "XA2 sec3; CA sec4 SOUND"],
 ["T13 label exchange (same type)", "SI20-internal", PROD + "PROOF_SI20.txt sec3", "cover step only", "XA2 1.6; KC sec4 PROVED; CA sec4"],
 ["T14 domain union", "SI20-internal", PROD + "out/cover_replay.json; " + KC + "CLOSURE.json; " + XA + "out/xk_cover.json; " + CA + "out/sa_union.json", "o20_verify.covered; sk_closure; xk_cover; sa_union", "XA2 sec3; KC sec4; CA sec5 SOUND"],
 ["T15 14 single types", "SI20 sub-claim SINGLES", "jobs S_* and images", "tc,ta,pk + wl boxes", "XA2; KC; CA"],
 ["T16 6 same-cell pair types", "SI20 sub-claim TILE2", "jobs H1H1_* and images", "tt,tc,ta,aa,pk,ch + wl", "XA2; KC; CA"],
 ["T17 pigeonhole 1140 multisets", "SI20-internal", PROD + "closure20.py -> out/closure_replay.json; sk_closure -> CLOSURE.json; sa_closure -> sa_closure.json", "-", "XA2; KC; CA sec6 SOUND; master recheck (MASTER-SI20)"],
 ["T18 transfer H1 -> H0 (x -> V-x)", "SI20-internal", PROD + "REPORT.txt sec2 last paragraph", "-", "XA2 1.6; CA sec4; RS R3"],
]

# historic pin (e07cb9d originals): the two appended tile files are expected to differ (exact prefix, xaudit)
HIST = pins(PROD + "COPIED_FROM_c14-orbit20_SHA256.txt", PROD)

# cross-lineage identities
xid = {}
o20 = sha(read(PROD + "o20_verify.py"))
xid["o20_verify == f2ed548 frozen copy"] = o20 == sha(run(["show", C_MASTER + ":" + MR + "inputs/c14/orbit20/o20_verify.py"]))
xid["o20_verify == 20260923-03/c14-orbit20 (worktree)"] = o20 == sha(read(RUNS + "20260923-03/c14-orbit20/o20_verify.py"))
for f in ["xa_lib.py", "kc_coupled.py", "kc_strong.py", "DERIVATION_STRONG.md", "DERIVATION.md"]:
    xid["kernel/%s == %s:%s" % (f, C_KL, KL + f)] = sha(read(KC + "kernel/" + f)) == sha(run(["show", C_KL + ":" + KL + f]))

# 4. certificates (34 jobs) and union / closure outputs
V = json.load(open(os.path.join(ROOT, KC + "VERDICTS.json")))
jobs = []
for name in sorted(V["jobs"]):
    j = V["jobs"][name]
    cert = PROD + j["file"]
    hdr = cert.replace(".jsonl.gz", ".header.json")
    ec = entry(cert, "certificate " + name, C_PROD)
    eh = entry(hdr, "header " + name, C_PROD)
    hj = json.loads(read(hdr))
    fam = sorted({k.split(":")[0] for k in j["rowuse"]})
    jobs.append({"job": name, "cells": j["cells"], "signs": j["signs"], "strong": sorted(j["strong"]),
                 "derived_from": hj.get("derived_from"), "records": j["records"], "kernel_check_pass": j["pass"],
                 "leaves": j["leaves"], "row_families": fam, "ta_rows": j["rowuse"].get("ta", 0),
                 "cert_sha256": ec["sha256"], "header_sha256": eh["sha256"],
                 "kc_sha_equal": ec["sha256"] == j["sha256"] and eh["sha256"] == j["header_sha256"]})
# producer replay summaries: same bytes and PASS for every job?
prod_ok = {}
for f in ["out/replay_main.json", "out/replay_derived.json", "out/replay_derived2.json"]:
    d = json.load(open(os.path.join(ROOT, PROD + f)))
    assert d["_verifier_sha256"] == o20
    for k, v in d.items():
        if k.startswith("_"):
            continue
        prod_ok[k] = (v["ok"] is True, v["cert_sha256"], v["header_sha256"], v["boxes"], v["leaves"])
for jb in jobs:
    p = prod_ok.get(jb["job"])
    jb["producer_replay_pass"] = bool(p and p[0] and p[1] == jb["cert_sha256"] and p[2] == jb["header_sha256"]
                                      and p[3] == jb["records"] and p[4] == jb["leaves"])

for p, r, c in [(PROD + "out/replay_main.json", "producer verify summary (computed jobs)", C_PROD),
                (PROD + "out/replay_derived.json", "producer verify summary (images, part 1)", C_PROD),
                (PROD + "out/replay_derived2.json", "producer verify summary (images, part 2)", C_PROD),
                (PROD + "out/cover_replay.json", "producer domain union (20 types)", C_PROD),
                (PROD + "out/cover_union.json", "producer domain union (first run)", C_PROD),
                (PROD + "out/closure_replay.json", "producer 1140 closure (replay)", C_PROD),
                (PROD + "out/closure.json", "producer 1140 closure (first run; cited by claim_si20.json)", C_PROD),
                (KC + "VERDICTS.json", "non-author per-record verdicts", C_AUD),
                (KC + "CLOSURE.json", "non-author union + 1140 closure", C_AUD),
                (KC + "out/verdicts_shard0.jsonl.gz", "non-author raw verdicts shard 0", C_AUD),
                (KC + "out/verdicts_shard1.jsonl.gz", "non-author raw verdicts shard 1", C_AUD),
                (XA + "out/xk_replay_A.json", "xaudit replay A", C_PROD),
                (XA + "out/xk_replay_B.json", "xaudit replay B", C_PROD),
                (XA + "out/xk_cover.json", "xaudit union + closure", C_PROD),
                (CA + "out/sa_union.json", "closure-audit union", C_AUD),
                (CA + "out/sa_closure.json", "closure-audit 1140 closure", C_AUD),
                (CA + "out/sa_s2.json", "closure-audit S2 tests", C_AUD),
                (RS + "rc_check.json", "resolver inventory", C_AUD)]:
    entry(p, r, c)

# closure facts read from the outputs (no recomputation)
K = json.load(open(os.path.join(ROOT, KC + "CLOSURE.json")))
facts = {"kc_multisets": [K["multisets_total"], K["multisets_open"]],
         "kc_closed_single": len(K["closed_single_types"]), "kc_closed_pair": len(K["closed_pair_types"])}
pc = json.load(open(os.path.join(ROOT, PROD + "out/closure_replay.json")))
facts["producer_open_multisets"] = len(pc["open_multisets"])
sc = json.load(open(os.path.join(ROOT, CA + "out/sa_closure.json")))
facts["closure_audit_keys"] = sorted(sc)[:12]

# 5. rank-cut adapter: does any executed SI20 module import it?
rk_hits = {}
for role, lst in KERNEL.items():
    for p, c in lst:
        t = read(p).decode(errors="replace")
        hit = [w for w in ("c14_rankcut", "rankcut_s1red") if w in t]
        rk_hits[p] = hit
facts["rankcut_imported_by_si20_module"] = sorted(p for p, h in rk_hits.items() if h)
facts["tar_rankcut_members"] = sorted(m for m in TAR if "rankcut" in m) if TAR else None

summary = {
    "files": len(records),
    "worktree_git_blob_mismatch": [e["path"] for e in records if e.get("git_blob_equal") is False],
    "no_git_blob": [e["path"] for e in records if "commit" in e and e.get("git_blob_equal") is None],
    "pin_mismatch": [e["path"] for e in records if any(v is False for v in e.get("pins", {}).values())],
    "tar_sha256": tar_sha, "tar_sha_expected_match": (tar_sha == EXPECTED_TAR) if tar_sha else None,
    "tar_members": len(TAR) if TAR else None,
    "tar_missing": [e["path"] for e in records if TAR and "commit" in e and not e.get("tar_member")],
    "tar_missing_expected": [REL],
    "tar_unequal": [e["path"] for e in records if TAR and e.get("tar_equal") is False],
    "jobs": len(jobs), "records": sum(j["records"] for j in jobs), "leaves": sum(j["leaves"] for j in jobs),
    "jobs_kc_all_pass": all(j["kernel_check_pass"] == j["records"] for j in jobs),
    "jobs_producer_replay_pass": all(j["producer_replay_pass"] for j in jobs),
    "jobs_kc_sha_equal": all(j["kc_sha_equal"] for j in jobs),
    "cross_identities": xid, "facts": facts,
    "historic_copy_pin_differs": sorted(p for p, h in HIST.items()
                                        if os.path.isfile(os.path.join(ROOT, p)) and sha(read(p)) != h),
}
doc = {"worker": "si20-depmap (run 20260924-05)", "summary": summary, "audit_reports": AUD,
       "steps": [dict(zip(["step", "status", "source", "kernel_rows", "audits"], x)) for x in STEPS],
       "jobs": jobs, "files": records}
with open(os.path.join(ROOT, OUT), "w") as f:
    json.dump(doc, f, indent=1, sort_keys=True)
    f.write("\n")
s = dict(summary)
print(json.dumps({k: s[k] for k in s if k not in ("facts",)}, indent=1)[:3000])
print("facts:", json.dumps(facts)[:800])
ok = (not summary["worktree_git_blob_mismatch"] and not summary["pin_mismatch"] and summary["jobs"] == 34
      and summary["records"] == 4854 and summary["leaves"] == 7732624 and summary["jobs_kc_all_pass"]
      and summary["jobs_producer_replay_pass"] and summary["jobs_kc_sha_equal"] and all(xid.values())
      and not facts["rankcut_imported_by_si20_module"] and facts["kc_multisets"] == [1140, 0]
      and facts["producer_open_multisets"] == 0
      and (not TAR or (summary["tar_sha_expected_match"] and not summary["tar_unequal"]
                       and summary["tar_missing"] == [REL])))
print("DEPMAP BUILD PASS" if ok else "DEPMAP BUILD FAIL")
