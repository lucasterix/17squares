"""xc_provenance.py -- own provenance check for the certificate files cited by FIFTEEN_CORE_CLOSURE.tex.

Own code (hashlib, json, subprocess for read-only `git ls-tree` / `git show`).  Imports nothing from
closure-writeup.  For every certificate file of the three routes (and the 16 SC1 files) it records which
independent references its bytes match:
  G  = blob at the immutable commit c6f8e6f (resp. c317736 for the archive SC1 files),
  M  = LARGE_CERT_MANIFEST.json (and whether the manifest itself is the c6f8e6f blob),
  AF = a full-length SHA-256 pinned by a non-author adversary,
  AP = a hex PREFIX pinned by a non-author adversary (xaudit-joint-lp-decide RESULT.md text),
  T  = the per-file line of the TeX hash appendix (sha256 and byte size),
and it recomputes the TeX's set digests with the rule stated there.
It then prints a per-set table of reference coverage.  Expected final line: XC-PROVENANCE DONE (n mismatches = 0).
"""
import hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(RUN, "..", "..", "..", ".."))
RUNREL = "teams/team-a/runs/20260923-01"
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
C = "c6f8e6f"
SC1REL = "archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B"
MISM = []


def h(path):
    x = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(1 << 20)
            if not b:
                break
            x.update(b)
    return x.hexdigest()


def git(*args):
    return subprocess.run([GIT, "-C", ROOT] + list(args), capture_output=True, check=True).stdout


def tracked(commit, reldir):
    out = git("ls-tree", "-r", "--name-only", commit, reldir).decode().split("\n")
    return {p for p in out if p}


def blob_hash(commit, relpath):
    return hashlib.sha256(git("show", commit + ":" + relpath)).hexdigest()


# ------------------------------------------------------------------ references
manifest_path = os.path.join(RUN, "LARGE_CERT_MANIFEST.json")
manifest = json.load(open(manifest_path))["files"]
manifest_is_blob = h(manifest_path) == blob_hash(C, RUNREL + "/LARGE_CERT_MANIFEST.json")
ax = json.load(open(os.path.join(RUN, "xaudit-joint-x-decide", "ax_cert_hashes.json")))
AF = {}
for setname in ("certs", "certs_alt", "certs_R"):
    for n, v in ax[setname]["files"].items():
        AF["joint-x-decide/%s/%s" % (setname, n)] = v
lp_text = open(os.path.join(RUN, "xaudit-joint-lp-decide", "RESULT.md")).read()
# the adversary's own words: "JOINT_BUDGET.md 63ba0e4c, verify_certs.py b6c4510f, certs/const11 18174..., certs_patch 9ff2a357"
AP = {"joint-lp-decide/certs/const11.jsonl.gz": "18174", "joint-lp-decide/certs_patch/const11.jsonl.gz": "9ff2a357"}
for pre in ("63ba0e4c", "b6c4510f", "certs/const11 18174", "certs_patch 9ff2a357"):
    if pre not in lp_text:
        MISM.append("adversary prefix text not found: " + pre)

# TeX appendix
tex = open(os.path.join(RUN, "closure-writeup", "FIFTEEN_CORE_CLOSURE.tex")).read()
T = {}
cur = None
for line in tex.split("\n"):
    m = re.match(r"^== (\S+) --", line)
    if m:
        cur = m.group(1)
        continue
    m = re.match(r"^([0-9a-f]{64})\s+(\d+)\s+(\S+)$", line)
    if m and cur:
        T[cur + "/" + m.group(3)] = (m.group(1), int(m.group(2)))
tex_digest = {}
for m in re.finditer(r"\\texttt\{([^}]*)\} & (\d+) & \\texttt\{([0-9a-f]{64})\}", tex):
    tex_digest[m.group(1).replace("\\_", "_")] = (int(m.group(2)), m.group(3))

SETS = [("joint-x-decide/certs", "X-mode (I-X)"), ("joint-x-decide/certs_alt", "X-mode at s'"),
        ("joint-x-decide/certs_R", "R-mode (I-R)"), ("joint-lp-decide/certs", "Route II weak (Theorem J)"),
        ("joint-lp-decide/certs_full", "Route II strong (info)"), ("joint-lp-decide/certs_patch", "Route II patch (info)"),
        ("core-plus-x/cert2/r1_jb", "Route III B1"), ("core-plus-x/cert2/r0_jb", "Route III B0"),
        ("core-plus-x/cert2/ctl_r0_nojb", "Route III control (not a cert)")]
report = {"manifest_is_c6f8e6f_blob": manifest_is_blob, "sets": {}}
for rd, label in SETS:
    d = os.path.join(RUN, rd)
    tr = {p.split("/")[-1] for p in tracked(C, RUNREL + "/" + rd)}
    rows = {}
    for n in sorted(os.listdir(d)):
        p = os.path.join(d, n)
        if not os.path.isfile(p) or n.endswith(".log"):
            continue
        key = rd + "/" + n
        hv, sz = h(p), os.path.getsize(p)
        refs = []
        if n in tr:
            if blob_hash(C, RUNREL + "/" + key) == hv:
                refs.append("G")
            else:
                MISM.append("git blob differs: " + key)
        if key in manifest:
            if manifest[key]["sha256"] == hv and manifest[key]["bytes"] == sz:
                refs.append("M")
            else:
                MISM.append("manifest differs: " + key)
        if key in AF:
            if AF[key] == hv:
                refs.append("AF")
            else:
                MISM.append("adversary full pin differs: " + key)
        if key in AP:
            if hv.startswith(AP[key]):
                refs.append("AP(%d hex)" % len(AP[key]))
            else:
                MISM.append("adversary prefix differs: " + key)
        if key in T:
            if T[key] == (hv, sz):
                refs.append("T")
            else:
                MISM.append("TeX appendix differs: " + key)
        rows[n] = {"sha256": hv, "bytes": sz, "refs": refs}
    lines = "".join("%s  %s\n" % (rows[n]["sha256"], n) for n in sorted(rows))
    dig = hashlib.sha256(lines.encode()).hexdigest()
    td = tex_digest.get(rd)
    if td is None or td != (len(rows), dig):
        MISM.append("TeX set digest differs for %s: %s vs %s" % (rd, td, (len(rows), dig)))
    cover = {}
    for r in rows.values():
        k = "+".join(r["refs"]) or "NONE"
        cover[k] = cover.get(k, 0) + 1
    report["sets"][rd] = {"label": label, "n_files": len(rows), "set_digest": dig, "tex_digest_ok": td == (len(rows), dig),
                          "reference_pattern_counts": cover}
    print("%-30s %-32s files=%3d refs=%s" % (rd, label, len(rows), cover))

# SC1 archive files
sums = {}
for line in open(os.path.join(ROOT, SC1REL, "SHA256SUMS.txt")):
    parts = line.split()
    if len(parts) == 2:
        sums[parts[1]] = parts[0]
trc = {p.split("/")[-1] for p in tracked("c317736", SC1REL)}
sc1 = {}
for n in sorted(os.listdir(os.path.join(ROOT, SC1REL))):
    if n.startswith("cert_k") and n.endswith(".jsonl"):
        hv = h(os.path.join(ROOT, SC1REL, n))
        refs = []
        if sums.get(n) == hv:
            refs.append("SUMS")
        if n in trc and blob_hash("c317736", SC1REL + "/" + n) == hv:
            refs.append("G(c317736)")
        if T.get("archive/.../family-B/" + n, (None,))[0] == hv or any(k.endswith("/" + n) and v[0] == hv for k, v in T.items()):
            refs.append("T")
        sc1[n] = refs
sums_tracked = "SHA256SUMS.txt" in trc and blob_hash("c317736", SC1REL + "/SHA256SUMS.txt") == h(os.path.join(ROOT, SC1REL, "SHA256SUMS.txt"))
pat = {}
for v in sc1.values():
    k = "+".join(v) or "NONE"
    pat[k] = pat.get(k, 0) + 1
report["sc1"] = {"n_files": len(sc1), "reference_pattern_counts": pat, "SHA256SUMS_tracked_at_c317736": sums_tracked}
print("%-30s %-32s files=%3d refs=%s SHA256SUMS tracked: %s" % ("archive family-B", "SC1", len(sc1), pat, sums_tracked))
if len(sc1) != 16 or any("SUMS" not in v or "G(c317736)" not in v for v in sc1.values()):
    MISM.append("SC1 files")
report["mismatches"] = MISM
report["manifest_note_claims_adversary_pins"] = "Adversaries pinned the same hashes" in json.dumps(json.load(open(manifest_path)))
json.dump(report, open(os.path.join(HERE, "out", "xc_provenance.json"), "w"), indent=1)
print("manifest committed at c6f8e6f:", manifest_is_blob)
for m in MISM:
    print("MISMATCH", m)
print("XC-PROVENANCE DONE (n mismatches = %d)" % len(MISM))
