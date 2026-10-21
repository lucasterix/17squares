#!/usr/bin/env python3
"""Item 5 (wp1-repaired-check): STRUCTURAL check of WP147_PROOF.tex at 65d74da (no TeX engine).

Own code; reads the blob with read-only git show.  Checks:
  S1 environment \\begin/\\end balance (stack), S2 brace balance outside verbatim and
  after removing \\{ \\}, S3 every \\ref/\\eqref has a \\label, S4 no \\input/\\include,
  S5 only standard packages.
  C* content: the statement 147/32, the certificate identity, the verifier identity, the
  repaired acceptance rule and hypotheses, the counters, and the repairs R1-R6 of
  teams/team-a/runs/20260923-02/resolve/wp147-analytic-f2 (markers chosen by hand after reading
  the whole file; the verdicts are argued in REPORT.md, these are mechanical anchors).
  M* absent items are reported as 'MISSING' (information; the report classifies them).
  Also the certificate integer facts are recomputed from the certificate (own code): n, total,
  slack, orbit sizes under the 8 maps, so that the article's numbers are checked.
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/wp1-repaired-check/tex_check.py
Expected final line: TEX CHECK: <n> checks, 0 failures, <m> missing (information)
"""
import re, subprocess, sys, hashlib

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
P = "teams/team-b/runs/20260922-01/wpoint/"


def show(path):
    return subprocess.run([GIT, "show", "65d74da:" + P + path], capture_output=True, check=True).stdout


def main():
    raw = show("WP147_PROOF.tex")
    tex = raw.decode("utf-8")
    n = 0
    fails, missing = [], []

    def check(c, msg):
        nonlocal n
        n += 1
        print(("ok   " if c else "FAIL ") + msg)
        if not c:
            fails.append(msg)

    def info(c, msg):
        print(("ok   " if c else "MISSING ") + msg)
        if not c:
            missing.append(msg)

    print("sha256", hashlib.sha256(raw).hexdigest())
    # S1 environments (skip inside verbatim)
    body = re.sub(r"\\begin\{verbatim\}.*?\\end\{verbatim\}", "", tex, flags=re.S)
    body_nc = re.sub(r"(?<!\\)%.*", "", body)
    stack, ok = [], True
    for m in re.finditer(r"\\(begin|end)\{([^}]*)\}", body_nc):
        if m.group(1) == "begin":
            stack.append(m.group(2))
        else:
            if not stack or stack[-1] != m.group(2):
                ok = False
                break
            stack.pop()
    check(ok and not stack, "S1 \\begin/\\end balanced")
    check(tex.count("\\begin{verbatim}") == tex.count("\\end{verbatim}"), "S1 verbatim blocks balanced")
    b = re.sub(r"\\[{}]", "", body_nc)
    b = re.sub(r"\\verb\|[^|]*\|", "", b)
    depth, neg = 0, False
    for ch in b:
        depth += (ch == "{") - (ch == "}")
        neg |= depth < 0
    check(depth == 0 and not neg, "S2 braces balanced")
    labels = set(re.findall(r"\\label\{([^}]*)\}", tex))
    refs = set(re.findall(r"\\(?:eq)?ref\{([^}]*)\}", tex))
    check(refs <= labels, f"S3 all refs defined ({len(refs)} refs, {len(labels)} labels); undefined: {sorted(refs - labels)}")
    check(not re.search(r"\\(input|include)\b", body_nc), "S4 no \\input / \\include")
    pk = re.findall(r"\\usepackage(?:\[[^]]*\])?\{([^}]*)\}", tex)
    check(set(",".join(pk).split(",")) <= {"amsmath", "amssymb", "amsthm", "geometry", "seqsplit"},
          f"S5 packages {pk}")
    check("\\end{document}" in tex and "\\documentclass" in tex, "S6 standalone document")
    # content anchors
    C = [
        ("C1 statement 147/32", r"s_\{17\}\\ge \\dfrac\{147\}\{32\}"),
        ("C2 147/32 = 75264/2^14", r"\\dfrac\{75264\}\{2\^\{14\}\}"),
        ("C3 certificate sha256", r"b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f"),
        ("C4 K=14, Lint=75264, W0=10^9, n=1848", r"\$K=14\$, \$L_\{\\rm int\}=75264\$, \$W_0=10\^9\$, \$n=1848\$"),
        ("C5 total and slack", r"16\\,973\\,646\\,912=17W_0-26\\,353\\,088"),
        ("C6 v1 sha256 (provenance)", r"30cd14c96c2ead20792467c635f6ed8ef86f6ecc28cc791c9f848c432b3f6836"),
        ("C7 kernel AST-identical claim", r"identical Python AST"),
        ("C8 R2: required set tau <= sqrt2-1", r"0\\le\\tau\\le\\sqrt2-1,\\\s*S\(c,2\\arctan\\tau\)\\subseteq"),
        ("C9 R1: tracked set = R cap B", r"\\emph\{tracked set\} is \$\\mathcal R\\cap B\$"),
        ("C10 R1: t0 > sqrt2-1 -> tracked set empty", r"If \$t_0>\\sqrt2-1\$ the tracked set is\s*empty"),
        ("C11 R1: untracked placements irrelevant", r"the verifier may do anything with untracked"),
        ("C12 R3/D5: no duplicated sure weight lemma", r"\\label\{lem:nodup\}"),
        ("C13 R3: coverage lemma (completion)", r"\\label\{lem:cover\}"),
        ("C14 R3: acceptance rule every id once, complete, identities", r"every identifier \$0,\\dots,N-1\$ has\s*returned exactly once"),
        ("C15 R3: options positive integers", r"all\s*options are positive integers"),
        ("C16 R3: W0>=1, n>=0, strict grammar", r"\$W_0\\ge1\$, \$n\\ge0\$, exactly \$4\+3n\$ tokens"),
        ("C17 prop:verifier with n = nsq", r"\$n=\$\\,\\tv\{nsq\} \(default \$17\$\)"),
        ("C18 thm proof uses defaults incl. nsq 17", r"\\tv\{--nsq 17\}"),
        ("C19 counters 749512 / 374871 / 909 / 373732 / 2048", r"nodes \$749\\,512\$, closed \$374\\,871\$, empty\s*\(inadmissible\) \$909\$, splits \$373\\,732\$"),
        ("C20 R5: no ceiling used (abstract)", r"does not use\s*any ceiling of the weight method"),
        ("C21 R5: ceiling witness 'not used' paragraph", r"is not used in this document and is not a lemma"),
        ("C22 R6: L >= 3/2 checked (used by lem:req)", r"the verifier checks \$2L_\{\\rm int\}\\ge3\\cdot2\^K\$"),
        ("C23 E1 consistency 147/32 < U", r"since \$147/32=4\.59375<U\$"),
        ("C24 status candidate, audits pending", r"status: \\emph\{candidate\}, independent audits pending"),
        ("C25 WP-1 described", r"The frozen v1 accepted the empty certificate"),
    ]
    for name, rx in C:
        check(re.search(rx, tex) is not None, name)
    check("ceiling" not in re.search(r"\\title\{(.*?)\n\\normalsize", tex, re.S).group(1).lower(), "C26 R5: title has no ceiling")
    check(not re.search(r"\\section\{[^}]*[Cc]eiling", tex), "C27 R5: no ceiling section")
    # count 'ceiling' mentions (information)
    print("info: 'ceiling' occurrences:", len(re.findall(r"ceiling", tex)))
    # items not present (information)
    info("227" in tex and "orbit" in tex, "M1 orbit structure (227 of size 8, 8 of size 4) stated in the article")
    info("67d20201" in tex, "M2 v2 verifier sha256 stated in the article itself (it points to MANIFEST_WP147.json)")
    info(re.search(r"Python~?3\.1[0-9]\.[0-9]", tex) is not None, "M3 exact interpreter version of the recorded run in the article (only 'Python 3.12' as trusted base; the version is in the replay JSON)")
    # wording checks (these are the two literal inaccuracies examined in REPORT.md)
    w1 = re.search(r"invariant under all seven non-identity maps of \$G\$, total\s*\$<17W_0\$", tex) is not None
    print("info: W1 acceptance-rule sentence says 'total <17W_0' (code: total < nsq*W0):", w1)
    w2 = re.search(r"and no interrupt signal, worker exception or dead worker occurred", tex) is not None
    print("info: W2 acceptance-rule sentence says 'no interrupt signal ... occurred':", w2)
    # certificate integer facts (own recomputation)
    cert = show("certs/WP_L1176_256.txt").decode("ascii").split()
    K, Lint, W0, npts = map(int, cert[:4])
    pts = {(int(cert[4 + 3 * i]), int(cert[5 + 3 * i])): int(cert[6 + 3 * i]) for i in range(npts)}
    check(len(pts) == npts == 1848 and len(cert) == 4 + 3 * npts, "cert: 1848 distinct points, exact token count")
    tot = sum(pts.values())
    check(tot == 16973646912 and 17 * W0 - tot == 26353088, f"cert: total {tot}, slack {17 * W0 - tot}")
    check(K == 14 and Lint == 75264 and W0 == 10 ** 9 and 75264 * 32 == 147 * 2 ** 14, "cert: header and 147/32")
    maps = [lambda x, y: (x, y), lambda x, y: (Lint - x, y), lambda x, y: (x, Lint - y),
            lambda x, y: (Lint - x, Lint - y), lambda x, y: (y, x), lambda x, y: (Lint - y, x),
            lambda x, y: (y, Lint - x), lambda x, y: (Lint - y, Lint - x)]
    seen, sizes, inv = set(), {}, True
    for p, w in pts.items():
        imgs = {f(*p) for f in maps}
        inv &= all(q in pts and pts[q] == w for q in imgs)
        if p not in seen:
            seen |= imgs
            sizes[len(imgs)] = sizes.get(len(imgs), 0) + 1
    check(inv, "cert: D4-invariant (all 8 maps, own code)")
    check(sizes == {8: 227, 4: 8}, f"cert: orbit sizes {sizes}")
    check(all(0 <= x <= Lint and 0 <= y <= Lint and w >= 1 for (x, y), w in pts.items()), "cert: inside, weights >= 1")
    print(f"TEX CHECK: {n} checks, {len(fails)} failures, {len(missing)} missing (information)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
