"""Non-author check of the WP147 v2 cosmetic fixes F1, F2, M1 (Team B).

Replay from the repository root:
    python teams/team-b/runs/20260923-01/wp147-v2-fix-check/fix_check.py
Standard library only; read-only git (git show / git ls-files / git diff).
Prints one line per check and 'FIX CHECK OK' iff all checks pass (exit 0).
"""
import difflib
import hashlib
import json
import re
import subprocess
import sys

WP = "teams/team-b/runs/20260922-01/wpoint/"
TEX = WP + "WP147_PROOF_v2.tex"
BASE = "5849d32"
PIN = "65d74da"
FAIL = []


def git_bytes(commit, path):
    return subprocess.run(["git", "show", f"{commit}:{path}"], check=True,
                          capture_output=True).stdout


def wt_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (": " + detail if detail else ""))
    if not ok:
        FAIL.append(name)


ENV_RE = re.compile(
    r"\\begin\{(theorem|lemma|proposition|corollary|definition|remark|claim|"
    r"proof|equation\*?|align\*?)\}.*?\\end\{\1\}", re.S)


def envs(text):
    return [(m.group(1), m.start(), m.end(), m.group(0)) for m in ENV_RE.finditer(text)]


# ---- (1) diff of the proof document -------------------------------------
base = git_bytes(BASE, TEX)
new = wt_bytes(TEX)
bt, nt = base.decode("utf-8"), new.decode("utf-8")
bl, nl = bt.split("\n"), nt.split("\n")
ops = [o for o in difflib.SequenceMatcher(None, bl, nl, autojunk=False).get_opcodes()
       if o[0] != "equal"]
hunks = [(t, i1 + 1, i2, j1 + 1, j2) for t, i1, i2, j1, j2 in ops]
print("diff hunks (type, base lines, new lines):", hunks)
check("1a exactly two hunks: title line 17 and P2 lines 431-434 -> 431-435",
      hunks == [("replace", 17, 17, 17, 17), ("replace", 431, 434, 431, 435)])
check("1b F1 title line", bl[16] == r"(status: \emph{candidate})\\" and
      nl[16] == r"(status: \emph{candidate}, independent audits pending)\\")
old_p2 = " ".join(" ".join(bl[430:434]).split())
new_p2 = " ".join(" ".join(nl[430:435]).split())
teamA = (r"(an exception after it, for instance when the \tv{--log} file, written at the "
         r"start, can no longer be written at the end, makes the exit code nonzero, prints a "
         r"traceback and leaves the log record at \tv{RUNNING})")
check("1c F2 uses Team A wording (with \\tv)", teamA in new_p2)
old_rest = old_p2.replace(
    r"(an exception after it, for instance when the optional \tv{--log} file cannot be "
    r"written, only makes the exit code nonzero)", "@@")
new_rest = new_p2.replace(teamA, "@@")
check("1d rest of P2 sentence word-identical after rewrap",
      "@@" in old_rest and old_rest == new_rest, new_rest[:80] + "...")
eb, en = envs(bt), envs(nt)
check("1e environment count equal", len(eb) == len(en), f"{len(eb)} vs {len(en)}")
check("1f every theorem/lemma/proof/equation environment byte-identical",
      [e[3] for e in eb] == [e[3] for e in en])
# changed character ranges lie outside every environment
off = [0]
for line in nl:
    off.append(off[-1] + len(line) + 1)
changed = [(off[j1 - 1], off[j2]) for _, _, _, j1, j2 in hunks]
inside = [(a, b, e[0]) for a, b in changed for e in en if a < e[2] and e[1] < b]
check("1g changed lines outside all environments", not inside, str(inside))
# text outside the two hunks identical (sanity)
check("1h outside the hunks byte-identical",
      bl[:16] == nl[:16] and bl[17:430] == nl[17:430] and bl[434:] == nl[435:])

# ---- (4) LF only -----------------------------------------------------------
check("4a tex working tree LF only", b"\r" not in new, f"{len(new)} bytes")
check("4b tex base blob LF only", b"\r" not in base)

# ---- (2) pinned manifest ---------------------------------------------------
r = subprocess.run([sys.executable, WP + "make_manifest_wp147.py", "--check"],
                   capture_output=True, text=True)
out = (r.stdout + r.stderr).strip()
check("2a make_manifest_wp147.py --check", r.returncode == 0 and "MANIFEST OK" in out,
      out.splitlines()[-1] if out else "")
m1 = json.loads(wt_bytes(WP + "MANIFEST_WP147.json"))
m1_pin_blob = git_bytes(PIN, WP + "MANIFEST_WP147.json")
check("2b MANIFEST_WP147.json byte-identical to 65d74da blob",
      wt_bytes(WP + "MANIFEST_WP147.json") == m1_pin_blob, sha(m1_pin_blob))
bad = []
for e in m1["files"]:
    w = wt_bytes(e["path"])
    p = git_bytes(PIN, e["path"])
    if not (w == p and sha(w) == e["sha256"] and len(w) == e["bytes"]
            and (b"\r" not in w) == e["lf_only"]):
        bad.append(e["path"])
check(f"2c all {len(m1['files'])} pinned files = 65d74da blobs and manifest sha/bytes/lf",
      not bad, str(bad))
ext = m1.get("external_read_only", [])
print("   external_read_only entries:", len(ext))

# ---- (3) v2 manifest --------------------------------------------------------
r = subprocess.run([sys.executable, WP + "make_manifest_wp147_v2.py", "--check"],
                   capture_output=True, text=True)
out = (r.stdout + r.stderr).strip()
check("3a make_manifest_wp147_v2.py --check", r.returncode == 0 and "MANIFEST V2 OK" in out,
      out.splitlines()[-1] if out else "")
m2b = wt_bytes(WP + "MANIFEST_WP147_v2.json")
m2 = json.loads(m2b)
bad = []
for e in m2["files"]:
    w = wt_bytes(e["path"])
    ok = sha(w) == e["sha256"] and len(w) == e["bytes"] and (b"\r" not in w) == e["lf_only"]
    print(f"   {'ok ' if ok else 'BAD'} {sha(w)} {len(w):6d} {e['path'].split('/')[-1]}")
    if not ok:
        bad.append(e["path"])
check(f"3b all {len(m2['files'])} v2 entries: recomputed sha256/bytes/lf match", not bad, str(bad))
paths = [e["path"] for e in m2["files"]]
check("3c REPORT_WORDING_V2.md listed (M1)", WP + "REPORT_WORDING_V2.md" in paths)
rw = wt_bytes(WP + "REPORT_WORDING_V2.md")
check("3d REPORT_WORDING_V2.md unchanged vs 5849d32", rw == git_bytes(BASE, WP + "REPORT_WORDING_V2.md"),
      sha(rw))
pm = m2["pinned_manifest"]
check("3e pinned_manifest sha256 = 65d74da blob", pm["sha256"] == sha(m1_pin_blob))
check("3f MANIFEST_WP147_v2.json LF only", b"\r" not in m2b, f"sha256 {sha(m2b)} {len(m2b)} bytes")
claimed = {"WP147_PROOF_v2.tex": ("b3d25fbf4afa235c7ef131a0baa5bf45063e4e994e92ada2c95746da8792d524", 35506),
           "make_manifest_wp147_v2.py": ("d8ee11ead50ceeeaf1ad1f629cb35451e14920498e6cdc6bbe59e37a1c38cd4d", 6370),
           "MANIFEST_WP147_v2.json": ("f0d6eafd6b01f91ac451124097c5fbc7b419d3d1b2831cca89bfd7bf66181bb7", 4757)}
bad = [n for n, (h, b) in claimed.items() if (sha(wt_bytes(WP + n)), len(wt_bytes(WP + n))) != (h, b)]
check("3g producer-quoted sha256/bytes of the three changed files", not bad, str(bad))
# every v2-listed file not changed by the fix (other than tex and generator) = 5849d32 blob
unchanged = [p for p in paths if not p.endswith(("WP147_PROOF_v2.tex", "make_manifest_wp147_v2.py"))]
bad = [p for p in unchanged if wt_bytes(p) != git_bytes(BASE, p)]
check("3h other v2-listed files byte-identical to 5849d32", not bad, str(bad))
# which wpoint files differ from 5849d32 in the working tree
d = subprocess.run(["git", "diff", "--name-only", BASE, "--", WP], capture_output=True,
                   text=True, check=True).stdout.split()
u = subprocess.run(["git", "ls-files", "--others", "--exclude-standard", "--", WP],
                   capture_output=True, text=True, check=True).stdout.split()
print("   wpoint paths changed vs 5849d32:", d, "untracked:", u)
listed = set(paths) | {e["path"] for e in m1["files"]}
extra = [p for p in d + u if p not in listed and not p.endswith(("MANIFEST_WP147_v2.json", "checkpoint.json"))]
check("3i every changed/untracked wpoint file is listed, the manifest itself or checkpoint.json",
      not extra, str(extra))

print("FIX CHECK OK" if not FAIL else "FIX CHECK FAILED: " + ", ".join(FAIL))
sys.exit(0 if not FAIL else 1)
