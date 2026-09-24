"""atcbox_mutations.py -- mutation controls for atcbox_check.py: every mutated certificate must be REJECTED.
Mutated files are written to a temporary directory outside the repository.
Usage: /opt/homebrew/bin/python3 atcbox_mutations.py   -> ATCBOX MUTATIONS PASS / FAIL
"""
import copy, gzip, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
base = json.load(gzip.open(os.path.join(HERE, "cert", "atcbox_cert.json.gz"), "rt"))
pre = base["trees"]["7"]["preorder"]
def mut(name, f):
    c = copy.deepcopy(base); f(c)
    d = tempfile.mkdtemp(); p = os.path.join(d, "m.json.gz")
    with gzip.open(p, "wt") as fh: json.dump(c, fh)
    r = subprocess.run([sys.executable, os.path.join(HERE, "atcbox_check.py"), p], capture_output=True, text=True)
    rej = "ATCBOX CHECK FAIL" in r.stdout
    reason = [l for l in r.stdout.splitlines() if l.startswith("FAIL:")]
    print("%-58s %s %s" % (name, "REJECTED" if rej else "ACCEPTED (!)", reason[0][:90] if reason else ""))
    return rej
k_ref = next(k for k, v in enumerate(pre) if v >= 0)
k_kept = next(k for k, v in enumerate(pre) if v == -2)
def m1(c): c["trees"]["7"]["preorder"][k_ref] = (pre[k_ref] + 164) % 328
def m2(c): c["trees"]["7"]["preorder"][k_kept] = 0
def m3(c): c["trees"]["8"] = {"Z": c["trees"]["7"]["Z"], "preorder": [-2]}; c["refuted_boxes"].append([7, 8])
def m3b(c):
    # tree for I_8 with its own correct typing box but only the root kept
    sys.path.insert(0, HERE); import atcbox_check as ck
    from fractions import Fraction as Fr
    iv = ck.Interval(*(Fr(x) for x in c["intervals"][8]), -1)
    c["trees"]["8"] = {"Z": [[str(v) for v in iv.Z[0]], [str(v) for v in iv.Z[1]]], "preorder": [-2]}
    c["refuted_boxes"].append([7, 8])
def m4(c):
    # collapse the first split node whose subtree contains a kept leaf into one kept leaf (enlarges the kept set)
    p = c["trees"]["7"]["preorder"]
    def span(k):
        if p[k] != -1: return k + 1
        q = k + 1
        for _ in range(4): q = span(q)
        return q
    for k in range(1, len(p)):
        if p[k] == -1:
            e = span(k)
            if -2 in p[k:e]:
                c["trees"]["7"]["preorder"] = p[:k] + [-2] + p[e:]; return
def m5(c): c["intervals"][7][0] = "492690/1280000"
def m6(c): c["sign"] = 1
def m7(c): c["trees"]["7"]["preorder"] = pre[:-1]
ok = all([mut("M1 refuted leaf: line index moved to the other axis", m1),
          mut("M2 kept leaf relabelled as refuted on line 0", m2),
          mut("M3 claim (7,8) with tree 8 = root only (wrong Z)", m3),
          mut("M3b claim (7,8) with tree 8 = root only (right Z)", m3b),
          mut("M4 collapse a subtree containing kept leaves", m4),
          mut("M5 shift an interval endpoint", m5),
          mut("M6 sign +1", m6),
          mut("M7 truncated preorder", m7)])
print("ATCBOX MUTATIONS PASS" if ok else "ATCBOX MUTATIONS FAIL")
