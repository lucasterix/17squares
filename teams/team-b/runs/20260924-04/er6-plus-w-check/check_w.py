"""Non-author diff check of the ER6PLUS W1-W4 wording repairs against 55fc512.

Read-only.  Python 3.12 standard library.  Uses only read-only git plumbing
(`git ls-tree`, `git cat-file`).  Never run with -O (assertions are not used for
verdicts, but keep the convention).

Replay (from the repository root):
    python teams/team-b/runs/20260924-04/er6-plus-w-check/check_w.py

Writes (LF, deterministic):
    teams/team-b/runs/20260924-04/er6-plus-w-check/out_check.json
    teams/team-b/runs/20260924-04/er6-plus-w-check/tex_diff.txt
"""
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys

COMMIT = "55fc512"
DIR = "teams/team-b/runs/20260924-03/er6-plus/"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], check=True,
                          capture_output=True).stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


def committed_files():
    out = git("ls-tree", "-r", COMMIT, "--", DIR).decode()
    res = {}
    for line in out.splitlines():
        meta, path = line.split("\t", 1)
        _, typ, blob = meta.split()
        assert typ == "blob"
        res[path] = git("cat-file", "blob", blob)  # raw committed bytes
    return res


ENV_RE = re.compile(
    r"\\begin\{(theorem|lemma|proposition|corollary|definition|proof|remark|"
    r"equation\*?|align\*?|gather\*?|multline\*?|displaymath|claim|"
    r"assumption|hypothesis|conjecture)\}(.*?)\\end\{\1\}", re.S)
MATH_RE = re.compile(r"\$\$.*?\$\$|\$[^$]*\$|\\\[.*?\\\]|\\\(.*?\\\)", re.S)


def envs(text):
    return [(m.group(1), m.group(2)) for m in ENV_RE.finditer(text)]


def main():
    out = {"commit": COMMIT, "dir": DIR}
    old_files = committed_files()
    wdir = os.path.join(ROOT, DIR)
    work = sorted(f for f in os.listdir(wdir)
                  if os.path.isfile(os.path.join(wdir, f)))
    # ---- (2)+(4) byte identity and line endings for every file ----
    rows = []
    for f in work:
        p = DIR + f
        wb = open(os.path.join(wdir, f), "rb").read()
        ob = old_files.get(p)
        rows.append({
            "file": f,
            "in_commit": ob is not None,
            "raw_identical": (ob == wb) if ob is not None else None,
            "sha256_committed": sha(ob) if ob is not None else None,
            "sha256_working": sha(wb),
            "cr_bytes_working": wb.count(b"\r"),
            "cr_bytes_committed": ob.count(b"\r") if ob is not None else None,
            "crlf_normalised_identical": (
                (wb.replace(b"\r\n", b"\n") == ob) if ob is not None else None),
            "utf8_ok": _utf8(wb),
            "ends_with_newline": wb.endswith(b"\n"),
        })
    missing = sorted(p for p in old_files if p[len(DIR):] not in work)
    out["files"] = rows
    out["committed_but_missing_in_working"] = missing

    # ---- (1) ER6PLUS.tex diff ----
    old = old_files[DIR + "ER6PLUS.tex"].decode("utf-8")
    new = open(os.path.join(wdir, "ER6PLUS.tex"), "rb").read().decode("utf-8")
    ol, nl = old.split("\n"), new.split("\n")
    sm = difflib.SequenceMatcher(a=ol, b=nl, autojunk=False)
    hunks = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        hunks.append({"tag": tag, "old": [i1 + 1, i2], "new": [j1 + 1, j2],
                      "old_text": ol[i1:i2], "new_text": nl[j1:j2]})
    out["tex_hunks"] = [{k: h[k] for k in ("tag", "old", "new")} for h in hunks]
    diff = difflib.unified_diff(ol, nl, "55fc512:ER6PLUS.tex",
                                "working:ER6PLUS.tex", n=2, lineterm="")
    with open(os.path.join(HERE, "tex_diff.txt"), "w", encoding="utf-8",
              newline="\n") as fh:
        fh.write("\n".join(diff) + "\n")

    # environments: which theorem/lemma/proof/equation bodies changed
    eo, en = envs(old), envs(new)
    env_rep = {"old_count": len(eo), "new_count": len(en),
               "same_kind_sequence": [k for k, _ in eo] == [k for k, _ in en]}
    changed = []
    for idx, ((ko, bo), (kn, bn)) in enumerate(zip(eo, en)):
        if bo != bn:
            changed.append({"index": idx, "kind": ko,
                            "math_old": MATH_RE.findall(bo),
                            "math_new": MATH_RE.findall(bn)})
    for c in changed:
        c["math_identical"] = c["math_old"] == c["math_new"]
        mo, mn = c["math_old"], c["math_new"]
        c["math_removed"] = [m for m in mo if m not in mn]
        c["math_added"] = [m for m in mn if m not in mo]
        del c["math_old"], c["math_new"]
    env_rep["changed_bodies"] = changed
    out["tex_environments"] = env_rep

    # math tokens outside the environments: whole-file multiset comparison
    def mset(t):
        d = {}
        for m in MATH_RE.findall(t):
            k = " ".join(m.split())
            d[k] = d.get(k, 0) + 1
        return d
    mo, mn = mset(old), mset(new)
    out["math_tokens_removed"] = sorted(
        (k, mo[k] - mn.get(k, 0)) for k in mo if mo[k] > mn.get(k, 0))
    out["math_tokens_added"] = sorted(
        (k, mn[k] - mo.get(k, 0)) for k in mn if mn[k] > mo.get(k, 0))
    # labels / refs / numbers in display or statement positions
    lab = re.compile(r"\\label\{[^}]*\}")
    out["labels_identical"] = lab.findall(old) == lab.findall(new)
    out["sections_old"] = re.findall(r"\\(?:sub)*section\*?\{[^}]*\}", old)
    out["sections_new"] = re.findall(r"\\(?:sub)*section\*?\{[^}]*\}", new)

    # ---- (3) claim.json ----
    co = json.loads(old_files[DIR + "claim.json"].decode("utf-8"))
    cn = json.loads(open(os.path.join(wdir, "claim.json"), "rb").read()
                    .decode("utf-8"))
    out["claim"] = {
        "old_keys": list(co), "new_keys": list(cn),
        "old_keys_all_present": all(k in cn for k in co),
        "old_values_equal": {k: co[k] == cn.get(k) for k in co},
        "key_order_prefix_preserved": [k for k in cn if k in co] == list(co),
        "added_keys": [k for k in cn if k not in co],
        "added_keys_all_as_repaired": all(
            k.endswith("_as_repaired") for k in cn if k not in co),
    }
    js = os.path.join(HERE, "out_check.json")
    with open(js, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(out, indent=1, sort_keys=False) + "\n")

    # ---- summary ----
    print("hunks:", len(hunks))
    for h in hunks:
        print(" ", h["tag"], "old", h["old"], "new", h["new"])
    print("envs old/new:", env_rep["old_count"], env_rep["new_count"],
          "kinds same:", env_rep["same_kind_sequence"],
          "changed bodies:", [(c["kind"], c["index"], c["math_identical"])
                              for c in changed])
    print("math tokens removed:", out["math_tokens_removed"])
    print("math tokens added:", out["math_tokens_added"])
    print("labels identical:", out["labels_identical"])
    for r in rows:
        print(" ", r["file"], "commit" if r["in_commit"] else "NEW",
              "raw_eq=%s" % r["raw_identical"], "CR=%d" % r["cr_bytes_working"],
              "norm_eq=%s" % r["crlf_normalised_identical"],
              r["sha256_working"][:12])
    print("missing:", missing)
    print("claim:", json.dumps(out["claim"]["added_keys"]),
          "old present:", out["claim"]["old_keys_all_present"],
          "all equal:", all(out["claim"]["old_values_equal"].values()),
          "order:", out["claim"]["key_order_prefix_preserved"],
          "only _as_repaired:", out["claim"]["added_keys_all_as_repaired"])


def _utf8(b):
    try:
        b.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


if __name__ == "__main__":
    sys.exit(main())
