"""p2-s12c-slide4: build tex/results_table.tex and tex/negctl_table.tex from the checker logs."""
import json, os, re
os.chdir("/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12c-slide4")


def jl(p):
    try:
        txt = open(p).read().strip().splitlines()
        for line in reversed(txt):
            line = line.strip()
            if line.startswith("{"):
                return json.loads(line)
    except Exception:
        return None


def tm(p):
    try:
        t = open(p).read()
        u = float(re.search(r"user\s+([\d.]+)", t).group(1)); s = float(re.search(r"sys\s+([\d.]+)", t).group(1))
        return u + s
    except Exception:
        return None


rows = []
cpu_total = 0.0
for name in ("S0_d03", "SA_d03_c14", "SB_d03_u16_c14_w", "S0_d02", "SA_d02_c14", "SB_d02_u16_c14"):
    a = jl("logs/check1_%s.json" % name); b = jl("logs/check2_%s.json" % name)
    ta = tm("logs/check1_%s.time" % name); tb = tm("logs/check2_%s.time" % name)
    cpu_total += (ta or 0) + (tb or 0)
    if a is None or b is None:
        rows.append((name, "--", "--", "--", "--", "--")); continue
    codes = ", ".join("%s:%s" % (k, v) for k, v in a["codes"].items())
    rows.append((name.replace("_", r"\_"), "%d" % a["leaves"], codes, "exit %d (%.0f s)" % (a["exit"], ta or -1),
                 "exit %d (%.0f s, %d bis.)" % (b["exit"], tb or -1, b.get("bisections", 0)), "%d / %s" % (a["leaves"], b.get("verified"))))
with open("tex/results_table.tex", "w") as f:
    f.write("\\begin{table}[ht]\\centering\\scriptsize\n\\begin{tabular}{@{}p{2.3cm}rp{4.3cm}p{1.6cm}p{2.6cm}p{1.9cm}@{}}\n\\toprule\n")
    f.write("certificate & leaves & codes (count) & check1 & check2 & verified 1/2\\\\\n\\midrule\n")
    for r in rows:
        f.write(" & ".join(r) + "\\\\\n")
    f.write("\\bottomrule\n\\end{tabular}\n\\caption{Certificates (\\file{cert/*.npz}, SHA-256 in \\file{MANIFEST.json}) and checker runs "
            "(CPU seconds, user+sys). Codes of SA: $10,11,12$ = $13$ overlaps core $3,12,8$; $20,21,22$ = $9$ overlaps core $6,12,3$; "
            "$32$ floor; $33$ $R_2$; $40$ pair $(13,9)$. Codes of SB: $10,\\dots,14$ = $4$ overlaps core $8,16,5,0,3$; "
            "$20,21,22$ = $13$ overlaps core $3,12,8$; $30$ outside the bins of $13$; $31$ $u_{13}<-\\frac7{50}$; $40$ pair $(4,13)$. "
            "S0: $3$ wall/floor, $10$ core $6$. The $d02$ certificates use $\\delta=\\frac1{50}$ for the core boxes and no window.}\\label{tab:res}\n\\end{table}\n")

neg = [l.strip() for l in open("logs/exit_codes_neg.txt") if l.strip() and l.strip() != "DONE"]
g = jl("logs/negctl.out") or {}
with open("tex/negctl_table.tex", "w") as f:
    f.write("\\begin{center}\\footnotesize\n\\begin{tabular}{@{}p{12.5cm}l@{}}\n\\toprule\ncontrol & result\\\\\n\\midrule\n")
    for l in neg:
        m = re.match(r"(.*) exit (\d+)(.*)", l)
        if not m:
            continue
        what, ex, rest = m.group(1), m.group(2), m.group(3)
        f.write("%s%s & exit %s\\\\\n" % (what.replace("_", r"\_"), rest.replace("_", r"\_"), ex))
    f.write("\\bottomrule\n\\end{tabular}\n\\end{center}\n")
    if g:
        f.write("Genuine configurations (\\file{code/negctl.py}, \\file{logs/negctl.json}): %d records (%s); "
                "leaf hits S0/SA/SB = %d/%d/%d, all with code $1$; %d exact point tests (\\texttt{arb}, grid boxes of side $2^{-20}$ "
                "around genuine configurations), %d false infeasibility claims; min $u_{13}=%.4f$, min $u_4=%.4f$ over the genuine set "
                "(so $u_{13}\\ge-0.12$ and $u_4\\ge-0.12$ are genuinely false: the searches at $-0.12$ must fail).\n" % (
                    g.get("records", 0), ", ".join("%s %d" % (k.replace("_", r"\_"), v) for k, v in g.get("by_source", {}).items()),
                    g.get("S0_hits", 0), g.get("SA_hits", 0), g.get("SB_hits", 0), g.get("exact_tests", 0), g.get("exact_false_claims", -1),
                    g.get("min_u13", 0), g.get("min_u4", 0)))
print("cpu of checker runs (s):", round(cpu_total, 1))
