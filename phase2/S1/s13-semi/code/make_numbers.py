"""p2-s13-semi: generate tex/numbers.tex (all numbers of semi_e1.tex) from the checker logs and journals."""
import os, json, glob
from fractions import Fraction
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
L = os.path.join(ROOT, "logs")
Dd = os.path.join(ROOT, "data")


def j(fn):
    p = os.path.join(L, fn)
    return json.load(open(p)) if os.path.exists(p) else None


def journal(run):
    p = os.path.join(Dd, run, "journal.jsonl")
    if not os.path.exists(p):
        return None
    J = {}
    for line in open(p):
        r = json.loads(line)
        J[r["path"]] = r
    J = list(J.values())
    cl = [r for r in J if r["closed"]]
    return dict(nodes=len(J), leaves=len(cl), inner=sum(1 for r in cl if r.get("inner_systems", 0) > 0),
                cpu=sum(r["cpu"] for r in J), maxfb=max([r.get("max_fibre_bound", 0.0) for r in cl] or [0.0]))


def gfit(d):
    return 0.0135 * d + 0.15 * d * d


out = []
A0, B0 = j("checkA_leaves_main0.json"), j("checkB_leaves_main0.json")
AC, BC = j("checkA_central_central_main0.json"), j("checkB_central_central_main0.json")
jm = journal("main0")
out.append(r"\newcommand{\NleavesMain}{%d}" % A0["leaves"])
fa = Fraction(AC["worst_fibre_bound"])
out.append(r"\newcommand{\FibCentralA}{%.7f}" % (float(fa) + 5e-8))
out.append(r"\newcommand{\CERTZEROTEXT}{Producer: %d nodes, %d leaves (only the level-1 boxes 30, 57, 67 were split), "
           r"%d node systems per leaf. Checker A (python-flint arb, own row/Hessian enclosures, exact Fraction weights): "
           r"%d/%d leaves, %d node systems, %d multipliers, tree tiling and exact volume, exit 0; central box: "
           r"%d systems, %d multipliers, worst fibre bound $%s\approx%.7f$, exit 0. Checker B (pure Python integers, own "
           r"$E_1$ loader, vertex form with first/second-order automatic differentiation, integer replay): %d/%d leaves, "
           r"%d systems, %d multipliers, tiling by containment, pairwise disjoint interiors and exact volume, exit 0; "
           r"central box worst fibre bound $%.7f$, exit 0.}" % (
               jm["nodes"], jm["leaves"], 128, A0["leaves_ok"], A0["leaves"], A0["systems_verified"], A0["lambdas"],
               AC["systems"], AC["lambdas"], AC["worst_fibre_bound"], float(fa), B0["leaves_ok"], B0["leaves"],
               B0["systems_verified"], B0["lambdas"], BC["worst_float"]))
# growth levels
levels = []
for p in sorted(glob.glob(os.path.join(L, "checkA_level_*.json"))):
    a = json.load(open(p))
    run = os.path.basename(p)[len("checkA_level_"):-5]
    b = j("checkB_level_%s.json" % run)
    jl = journal(run)
    levels.append((Fraction(a["delta_k"]), Fraction(a["DL"]), run, a, b, jl))
levels.sort()
rows = []
txt = []
for dk, G, run, a, b, jl in levels:
    okA = a["ok"]; okB = b is not None and b["ok"]
    rows.append(r"$%s$ & $%.4f$ & $%s$ & $%.3e$ & $%.3e$ & $%.2f$ & $%.2f$ & %d/%d & %s/%s\\" % (
        run, float(dk), "%d/%d" % (G.numerator, G.denominator), float(G), gfit(float(dk)), float(G) / gfit(float(dk)),
        float(G) / gfit(min(float(dk) + 0.0025, 0.03)) if float(dk) < 0.03 else float(G) / gfit(0.03),
        a["leaves_ok"], a["leaves"], "A ok" if okA else "A FAIL", "B ok" if okB else "B FAIL"))
    txt.append(r"%s: %d nodes, %d leaves (%d inner), A: %d systems (%d inner), %d multipliers; B: %d systems, %d multipliers" % (
        run, jl["nodes"], jl["leaves"], jl["inner"], a["systems_verified"], a["inner_systems"], a["lambdas"],
        b["systems_verified"] if b else -1, b["lambdas"] if b else -1))
out.append(r"\newcommand{\GCERTTABLE}{\begin{tabular}{@{}lcccccccc@{}}\toprule run & $\delta_k$ & $G_k$ & $G_k$ & "
           r"$g_{\rm float}(\delta_k)$ & $G_k/g_{\rm float}(\delta_k)$ & $G_k/g_{\rm float}(\delta_{k+1})$ & leaves & checkers\\"
           r"\midrule " + " ".join(rows) + r"\bottomrule\end{tabular}}")
out.append(r"\newcommand{\CERTGTEXT}{Both checkers in \emph{level} mode (leaf accepted iff every node system is closed at "
           r"$d=G_k$, or the box lies in $(-\delta_k,\delta_k)^4$ and the replayed fibre bound is $<\delta_k$; tiling of the full "
           r"pose box including the central box). " + "; ".join(txt).replace("_", r"\_") + ".}")
neg = open(os.path.join(L, "exit_codes_neg.txt")).read().split("\n") if os.path.exists(os.path.join(L, "exit_codes_neg.txt")) else []
neg = [x for x in neg if x.strip()]
npass = sum(1 for x in neg if x.endswith("PASS"))
out.append(r"\newcommand{\CHECKTEXT}{\NEGTEXT}")
nc = j("negctl_producer.json")
n2a = [r for r in nc["report"] if "N2a_pass" in r] if nc else []
out.append(r"\newcommand{\NEGTEXT}{\textbf{Negative controls} (\file{logs/exit_codes_neg.txt}, \file{logs/negctl_producer.json}): "
           r"%d/%d checker runs with the expected exit code. (N1) the node $[0,\frac9{1000}]^4$ containing $E_1$ stays open in the "
           r"producer (%s open classes) and a closed neighbouring certificate relabelled to it is rejected by both checkers. "
           r"(N2) at the poses of %d genuine growth minimisers ($|z|_\infty=0.015,0.02,0.03$; faces $\varphi_7^+$, $\varphi_0^-$, $y_1^-$; "
           r"scout data) the producer leaves %s systems open at $d=1.2\,g$ (control passes in %d/%d), closes all systems at "
           r"$d=0.5\,g$ in %d/%d cases; both checkers accept these $0.5\,g$ certificates and reject them when presented at "
           r"$1.2\,g$. (N3) tampered certificate sets (halved multiplier, negative multiplier, deleted leaf, Hessian reserve "
           r"removed, $D$ changed in the header, enlarged leaf, swapped systems, sweep order) and the fixed-side run presented "
           r"at $d=10^{-3}$ are rejected by both checkers; the T3-type domain tamper (a box certified with fibre radius $2/100$ "
           r"presented as $3/100$) is rejected. Domains, grids and the Hessian reserve are hard-coded in both checkers.}" % (
               npass, len(neg),
               str([r for r in nc["report"] if r.get("control", "").startswith("N1")][0]["open_cls_systems"]) if nc else "?",
               len(n2a), ",".join(str(r["open_at_1.2g"]) for r in n2a), sum(r["N2a_pass"] for r in n2a), len(n2a),
               sum(r["closed_at_0.5g"] for r in n2a), len(n2a)))
fl = j("float_context.json") or {}
out.append(r"\newcommand{\FLOATTEXT}{%s}" % fl.get("text", r"See RESULT.md."))
out.append(r"\newcommand{\DATATEXT}{All files with SHA-256 in \file{MANIFEST.json}: certificates \file{data/main0/shard_*.{npz,json}}, "
           r"\file{cert/central_main0.{npz,json}}, growth levels \file{data/g0*/}, node systems \file{data/systems.json}, Hessian "
           r"bounds \file{data/hess_bounds_3_100.json} (producer only), checkers \file{code/checkA.py}, \file{code/checkB.py}, "
           r"producer \file{code/producer.py}, \file{code/bb.py}, \file{code/bbg.py}, \file{code/central.py}, controls "
           r"\file{code/negctl.py}, \file{code/tamper.py}, \file{code/run_negchecks.sh}; logs and exit codes in \file{logs/}.}")
open(os.path.join(ROOT, "tex", "numbers.tex"), "w").write("\n".join(out) + "\n")
print("numbers.tex written:", len(out), "macros; levels", [(str(x[0]), str(x[1])) for x in levels])
