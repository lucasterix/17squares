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
    out["data_checks"] = data_checks(old_files, old, new, hunks)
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
    for k, v in out["data_checks"].items():
        print("data", k, ":", json.dumps(v)[:400])


def env_spans(text, kinds=("definition", "lemma", "theorem", "corollary",
                           "proof", "equation", "array", "table", "remark")):
    """1-based inclusive line spans of the listed environments."""
    lines = text.split("\n")
    spans, stack = [], []
    for n, ln in enumerate(lines, 1):
        for m in re.finditer(r"\\(begin|end)\{([a-zA-Z*]+)\}", ln):
            if m.group(2) not in kinds:
                continue
            if m.group(1) == "begin":
                stack.append((m.group(2), n))
            else:
                k, s = stack.pop()
                assert k == m.group(2)
                spans.append((k, s, n))
    assert not stack
    return spans


def data_checks(old_files, old, new, hunks):
    from fractions import Fraction as F
    from itertools import combinations
    res = {}
    # hunks vs statement/proof environments (old and new line numbers)
    so, sn = env_spans(old), env_spans(new)
    inter = []
    for h in hunks:
        for k, s, e in so:
            if not (h["old"][1] < s or h["old"][0] > e):
                inter.append(("old", k, s, e, h["old"]))
        for k, s, e in sn:
            if not (h["new"][1] < s or h["new"][0] > e):
                inter.append(("new", k, s, e, h["new"]))
    res["hunks_inside_math_envs"] = inter
    res["env_spans_count_old_new"] = [len(so), len(sn)]
    # table rows identical
    res["tables_identical"] = (re.findall(r"\\begin\{table\}.*?\\end\{table\}", old, re.S)
                               == re.findall(r"\\begin\{table\}.*?\\end\{table\}", new, re.S))
    # W4 data: producer grid, first-tested values, 1/124 and 1/120 values
    pm = json.loads(old_files[DIR + "out_mutations.json"].decode())["rho"]
    adv = json.loads(git("show", COMMIT + ":teams/team-b/runs/20260924-03/"
                         "er6-plus-adv/adv_out_mutations.json").decode())["rho"]
    grid = None
    firsts, mono = {}, True
    for k, v in pm.items():
        g = [str(x) for x in v["rhos"]]
        grid = grid or g
        assert g == grid
        bs = v["bounds"]
        mono &= all(bs[i] <= bs[i + 1] for i in range(len(bs) - 1))
        fi = next(i for i, x in enumerate(bs) if x > 10)
        firsts[k] = (v["first_rho_with_bound_gt_10"], bs[fi - 1], bs[fi])
    res["producer_grid"] = grid
    m = re.search(r"tested grid\s*\$\\rho\\in\\\{(.*?)\\\}\$", new, re.S)
    tex_grid = [x.strip() for x in m.group(1).replace("\\allowbreak", "")
                .replace("\n", " ").split(",")]
    res["tex_grid"] = tex_grid
    res["tex_grid_equals_producer_grid"] = tex_grid == grid
    res["producer_monotone_all"] = mono
    res["producer_first_prev_at"] = firsts
    advgrid = ["1/128", "1/124", "1/120", "1/112", "1/104", "1/96", "1/80",
               "1/64", "1/48"]  # from adv_check.py line 525 at 55fc512
    four = {"A (0, 3, 4, 7, 8)", "A (0, 3, 4, 7, 13)", "B (0, 3, 4)",
            "B (0, 4, 8, 13)"}
    w4 = {}
    for k, v in adv.items():
        kk = " ".join(k.split()[:-2])  # strip direction and phase
        bs = v["bounds"]
        w4[k] = {"1/124": bs[advgrid.index("1/124")],
                 "1/120": bs[advgrid.index("1/120")],
                 "first": v["first_rho_above_10"], "in_four": kk in four}
    res["adv_1_124_all_10"] = all(x["1/124"] == 10 for x in w4.values())
    res["adv_four_sets_1_120"] = {k: x["1/120"] for k, x in w4.items() if x["in_four"]}
    res["producer_four_sets_1_120"] = {
        k: pm[k]["bounds"][grid.index("1/120")] for k in pm
        if " ".join(k.split()[:-1]) in four}
    # first-tested values quoted in the tex bullet vs producer data
    tex_first = {
        "1/48": ["3,5,7,8,13", "3,4,5,7,8", "0,3,5,7,13", "0,3,4,5,7", "5,7,8,13"],
        "1/64": ["3,4,5,7,13", "3,4,5,7"],
        "1/120": ["0,3,4,7,8", "0,3,4,7,13", "0,3,4", "0,4,8,13"],
        "1/104": ["0,5,8,13"], "1/80": ["0,3,5,13"]}
    lab = {}
    for k, v in pm.items():
        t = k[k.index("(") + 1:k.index(")")].replace(" ", "")
        lab[t] = v["first_rho_with_bound_gt_10"]
    res["tex_first_values_match_producer"] = all(
        lab[t] == r for r, ts in tex_first.items() for t in ts) and \
        sum(len(v) for v in tex_first.values()) == len(lab) == 13
    # W3 data: three-element sets reaching ten; up-closure counts
    ex = json.loads(old_files[DIR + "out_explore.json"].decode())
    reach = [s for s, v in ex["sets"].items() if v["min_bound"] == 10]
    res["explore_sets_scanned"] = len(ex["sets"])
    res["explore_three_sets_reaching_10"] = [s for s in reach if s.count(",") == 2]
    res["explore_reach_count"] = len(reach)
    S = (0, 3, 4, 5, 7, 8, 13)
    B = [{0, 3, 4}, {0, 3, 5, 13}, {0, 4, 8, 13}, {0, 5, 8, 13}, {3, 4, 5, 7},
         {5, 7, 8, 13}]
    up = [c for n in range(1, 8) for c in combinations(S, n)
          if any(b <= set(c) for b in B)]
    res["upclosure_sizes"] = {n: sum(1 for c in up if len(c) == n)
                              for n in range(3, 8)}
    res["explore_reach_equals_upclosure_le5"] = sorted(reach) == sorted(
        str(c) for c in up if len(c) <= 5)
    # W1: minimum |T| over the 13 rows
    res["min_T"] = min(len(k[k.index("(") + 1:k.index(")")].split(","))
                       for k in pm)
    return res


def _utf8(b):
    try:
        b.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


if __name__ == "__main__":
    sys.exit(main())
