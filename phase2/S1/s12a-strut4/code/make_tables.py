"""p2-s12a-strut4: build tex/results_table.tex and tex/negctl_table.tex from the checker logs (no computation)."""
import json, glob, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
L = "../logs/"


def lastjson(f):
    t = open(f).read().strip().splitlines()
    for line in reversed(t):
        line = line.strip()
        if line.startswith("{"):
            return json.loads(line)
    raise ValueError(f)


ex = dict(l.split() for l in open(L + "exit_codes.txt") if l.strip())
exn = dict(l.split() for l in open(L + "exit_codes_neg.txt") if l.strip())
rows = []
for dom, srch in (("D02", "search_d0.02.log"), ("D03", "search_D03.log"), ("D03u18", "search_D03u18.log"), ("D02u18", "search_D02u18.log")):
    if not os.path.exists(L + f"check2_{dom}.json") or os.path.getsize(L + f"check2_{dom}.json") == 0:
        continue
    c1 = lastjson(L + f"check1_{dom}.json"); c2 = lastjson(L + f"check2_{dom}.json"); s = lastjson(L + srch)
    codes = c1["codes"]
    assert c1["codes"] == c2["codes"] == s["codes"] and c1["leaves"] == c2["leaves"] == s["leaves"]
    ncode = lambda k: codes.get(str(k), 0)
    obst = sum(ncode(10 + j) for j in range(7))
    rows.append((dom, c1, c2, s, ncode(1), ncode(2), ncode(3), obst))
out = [r"\section{Results}", r"\begin{center}\small", r"\resizebox{\textwidth}{!}{\begin{tabular}{lrrrrrrrr}", r"\toprule",
       r"domain & leaves & T0 & T1 & T2 (obst.) & T3 & check1 & check2 & CPU (s) L1/c1/c2\\", r"\midrule"]
for dom, c1, c2, s, n1, n2, n3, no in rows:
    F = lambda n: f"{n:,}".replace(",", "{,}")
    out.append(rf"{dom} & {F(c1['leaves'])} & {F(n1)} & {F(n2)} & {F(no)} & {F(n3)} & "
               rf"{F(c1['checked'])}/{F(c1['leaves'])}, exit {c1['exit']} & {F(c2['checked'])}/{F(c2['leaves'])}, exit {c2['exit']} & "
               rf"{s['cpu']:.1f}/{c1['cpu_s']:.1f}/{c2['cpu_s']:.1f}\\")
out += [r"\bottomrule", r"\end{tabular}}", r"\end{center}"]
out.append(r"Both checkers: parameters of the certificate equal the hard-coded domain constants, the leaves tile the root "
           r"box (check1: " + rows[1][1]["tiling_msg"] + r" for D03; check2: exact volume and "
           + rows[1][2]["tiling_msg"].split(",")[0] + r"), $0$ failed leaves, $0$ bisections needed in check2. "
           r"Obstacle codes $10+j$, $j=0..6$ for $(8,16,5,0,12,3,11)$: D03 "
           + ", ".join(f"{k}:{v}" for k, v in sorted(rows[1][1]['codes'].items(), key=lambda kv: int(kv[0])) if int(k) >= 10)
           + r". Certificate SHA-256: D02 \texttt{" + rows[0][1]["sha256"][:16] + r"\ldots}, D03 \texttt{"
           + rows[1][1]["sha256"][:16] + r"\ldots} (full hashes in \file{MANIFEST.json}).")
# scaling (Layer 1 only)
sc = []
for f in sorted(glob.glob(L + "run_scaling.log")):
    for line in open(f):
        line = line.strip()
        if line.startswith("{"):
            sc.append(json.loads(line))
out += [r"\paragraph{Scaling} (Layer 1 only, window $\Theta=[\frac{13}{25},\frac{123}{100}]$, $u_{\min}=-\frac4{25}$, "
        r"same weights as D03; a closed run is a candidate certificate, not checked):", r"\begin{center}\small",
        r"\begin{tabular}{lrrr}", r"\toprule", r"$\delta$ & status & leaves & CPU (s)\\", r"\midrule"]
sc_rows = {0.03: dict(status="OK (= D03)", leaves=rows[1][1]["leaves"], cpu=rows[1][3]["cpu"])}
for d in sc:
    sc_rows[d["delta"]] = dict(status=d["status"] if d["status"] == "OK" else f"ABORT (queue {d['queue']:,})",
                               leaves=d["leaves"], cpu=d["cpu"])
for dlt in sorted(sc_rows):
    r = sc_rows[dlt]
    out.append(rf"{dlt} & {r['status']} & {r['leaves']:,} & {r['cpu']:.1f}\\".replace(",", "{,}").replace("(queue {,}", "(queue "))
out += [r"\bottomrule", r"\end{tabular}", r"\end{center}"]
open("../tex/results_table.tex", "w").write("\n".join(out) + "\n")

# negative controls
desc = {"TA": "E1 leaf: code 3 $\\to$ 12 (false overlap claim)", "TB": "E1 leaf: code 3 $\\to$ 2 (false $h\\ge\\frac32$)",
        "TC": "E1 leaf deleted (gap)", "TD": "stored $\\delta$ $0.02\\to0.03$, checked as D03",
        "TE": "stored $u_{\\min}$ $-0.16\\to-0.18$, checked as D02u18",
        "TF": "enclosures weakened in Layer 1 (rotation terms dropped)", "D02": "genuine D02 certificate presented as D03",
        "D03u18": "genuine D03u18 certificate presented as D03u20 ($u_{\\min}=-0.20$)",
        "D02u18": "genuine D02u18 certificate presented as D02u20 ($u_{\\min}=-0.20$)"}
out = [r"\begin{center}\small", r"\begin{tabular}{p{7.2cm}ccp{4.2cm}}", r"\toprule",
       r"control & check1 & check2 & reason\\", r"\midrule"]
for k in ("TA", "TB", "TC", "TD", "TE", "TF", "D02", "D03u18", "D02u18"):
    keys = [x for x in exn if x.startswith(f"neg_check1_{k}_as_")]
    if not keys:
        continue
    key = keys[0]
    dom = key.split("_as_")[1]
    j1 = lastjson(L + f"neg_check1_{k}_{dom}.json"); j2 = lastjson(L + f"neg_check2_{k}_{dom}.json")
    why = []
    if not j1["params_match"]: why.append("params")
    if not j1["tiling"] or not j2["tiling"]: why.append("tiling")
    if j1["failed"] or j2["failed"]: why.append(f"failed leaves $\\ge{min(j1['failed'], j2['failed'])}$")
    out.append(rf"{k}: {desc[k]} & exit {exn[key]} & exit {exn[key.replace('check1', 'check2')]} & {', '.join(why)}\\")
ng = json.load(open(L + "negctl.json"))
w = ng["W"]
out.append(r"witness (\file{data/witness\_d03u18.json}): valid, $h=" + w["exact"]["h"].strip("[]").split("+/-")[0].strip()
           + r"<\frac32$, rejected for all codes at radii $0,10^{-9},10^{-6},10^{-4}$ & rejected & rejected & truly infeasible for the "
           r"conclusion\\")
fam = [g for g in ng["G"] if g["name"].startswith("E1")]
out.append(r"$E_1$ and its family slides " + ", ".join(g["name"].split()[-1] for g in fam)
           + r" (true packings): never T0/T2 & ok & ok & code 3 accepted at $E_1$ by both\\")
out += [r"\bottomrule", r"\end{tabular}", r"\end{center}", f"\\noindent\\file{{code/negctl.py}} exit {ng['exit']}."]
open("../tex/negctl_table.tex", "w").write("\n".join(out) + "\n")
print("ok", [r[0] for r in rows], len(sc_rows))
