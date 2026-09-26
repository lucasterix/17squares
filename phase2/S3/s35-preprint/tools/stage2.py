#!/usr/bin/env python3
"""Stage 2 of the preprint build (p2-s35-preprint): editorial transformation of the stage-1 fragments.

Reads ../build/stage1/<frag>.tex (verbatim source pieces with prefixed labels) and writes ../src/<frag>.tex.
Every replacement asserts how often it matches, so nothing is changed by accident.  The edits are:
  * status translation (project labels BEWIESEN / VERIFIZIERT-EXAKT / FLOAT / VERMUTUNG / WIDERLEGT / OFFEN / EXTERN
    -> untagged theorem with proof / \\CA / \\NUM in remarks / \\CONJ / \\REFUTED / \\OPEN / \\LIT);
  * floating-point statements moved out of theorem statements into remarks (content unchanged);
  * internal work-package names removed from theorem titles (kept in certificate paragraphs);
  * references to internal drafts, strands and absolute paths replaced by neutral wording;
  * cross-references to cut parts redirected.
No mathematical statement, formula or constant is changed; tools/check_math_preserved.py verifies that every
math segment of the stage-1 pieces that is not deliberately cut still occurs in the preprint.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
S1 = ROOT / "build" / "stage1"
SRC = ROOT / "src"

LOG = []


def rep(t, old, new, count=1, tag=""):
    n = t.count(old)
    if count is None:
        if n < 1:
            sys.exit(f"[{tag}] expected >=1 match, got 0 for: {old[:80]!r}")
    elif n != count:
        sys.exit(f"[{tag}] expected {count} matches, got {n} for: {old[:80]!r}")
    LOG.append((tag, n, old[:60].replace("\n", " ")))
    return t.replace(old, new)


def rex(t, pattern, new, count=None, tag="", flags=0):
    t2, n = re.subn(pattern, new, t, flags=flags)
    if count == "any":
        pass
    elif count is not None and n != count:
        sys.exit(f"[{tag}] regex expected {count}, got {n}: {pattern}")
    elif count is None and n < 1:
        sys.exit(f"[{tag}] regex expected >=1, got 0: {pattern}")
    LOG.append((tag, n, "re:" + pattern[:56]))
    return t2


AGENT_TITLE = r"; (?:a1b|a2|a4b|A3)(?:, (?:A3|a2))?\]"


def generic_status(t, tag):
    # untagged theorem-like headers: drop \st{BEWIESEN} directly after \label{...}
    t = rex(t, r"(\\label\{[^}]*\})\\st\{BEWIESEN\}\s*$", r"\1", tag=tag + ":BEWIESEN-hdr", flags=re.M, count="any")
    t = t.replace(r"\st{VERIFIZIERT-EXAKT}", r"\CA")
    t = t.replace(r"\st{FLOAT}", r"\NUM")
    t = t.replace(r"\st{WIDERLEGT}", r"\REFUTED")
    t = t.replace(r"\st{VERMUTUNG}", r"\CONJ")
    t = t.replace(r"\st{OFFEN}", r"\OPEN")
    left = re.findall(r"\\st\{[^}]*\}", t)
    if left:
        sys.exit(f"[{tag}] unhandled status tags: {left}")
    return t


def do_le_math(t):
    g = "le_math"
    t = rep(t, "this manuscript", "this paper", count=3, tag=g)
    t = rep(t, r"See Section~\ref{le:sec:intro}:", r"See Section~\ref{sec:intro}:", tag=g)
    t = rep(t, "\\file{SOLUTION_20260922_2045.tex} of the repository \\texttt{lucasterix/17squares} (archive\n"
               "\\file{packing17_proof_7pc6f5x7/reviews/coord_snapshot_20260922_r2/}; SHA-256",
            "\\file{SOLUTION_20260922_2045.tex} of the project repository~\\cite{ProjectRepo} (directory\n"
            "\\file{archive/packing17_proof_7pc6f5x7/reviews/coord_snapshot_20260922_r2/}; SHA-256", tag=g)
    t = rep(t, "(In the project this identity is the closing condition of the block chain shared by $E_1$ and\n"
               "Burns' packing, strand B; it is not used below.)",
            "(This identity is the closing condition of the block chain shared by $E_1$ and\n"
            "Burns' packing, see Part~II and \\cite{KingbirdSVG17,BurnsNear2026}; it is not used in Part~I.)", tag=g)
    t = rep(t, r"\noindent\emph{Verification.}", r"\noindent\emph{Certificate and checks.}", count=7, tag=g)
    t = rep(t, "\\noindent Smallest positive gaps at $E_1$ \\st{FLOAT} (80 digits): $(4,5)$ $0.0231613$, $(4,13)$ $0.024$, $(9,13)$\n"
               "$0.0240519$, $(3,7)$ $0.0394691$.",
            "\\begin{remark}[smallest gaps]\\NUM\\ Smallest positive gaps at $E_1$ (80 digits): $(4,5)$ $0.0231613$, $(4,13)$ $0.024$, $(9,13)$\n"
            "$0.0240519$, $(3,7)$ $0.0394691$.\n\\end{remark}", tag=g)
    t = rep(t, r"\label{le:lem:label}\st{BEWIESEN} given Proposition~\ref{le:prop:d4}.", r"\label{le:lem:label}\CA", tag=g)
    t = rep(t, "The old draft (its Lemma~2.2, cited elsewhere as ``Lemma~2.3'') claimed uniqueness for all $\\rho<1/(2\\sqrt2)$. Its",
            "An earlier draft of this work claimed uniqueness for all $\\rho<1/(2\\sqrt2)$. Its", tag=g)
    t = rep(t, "The repaired argument above (a4b; the estimate\n"
               "$2\\rho+\\max(\\rho,10^{-4})\\le\\frac1{10}$ is stated here precisely, a4b wrote $3\\rho+10^{-4}$) gives",
            "The repaired argument above (a4b, with the precise estimate\n"
            "$2\\rho+\\max(\\rho,10^{-4})\\le\\frac1{10}$) gives", tag=g)
    # Proposition on the family: (a)-(c) stay, the floating-point part (d) becomes a remark after the proof
    t = rep(t, r"\begin{proposition}[structure of $\Fam$]\label{le:prop:family}",
            r"\begin{proposition}[structure of $\Fam$]\label{le:prop:family}\CA", tag=g)
    t = rep(t, r"$L=U$). Then \st{BEWIESEN} given Theorem~\ref{le:thm:slot}:", r"$L=U$). Then:", tag=g)
    a = t.index(r"Moreover \st{FLOAT} (80-digit formulas and float optimisation; not used anywhere in this paper):")
    b = t.index(r"\end{proposition}", a)
    dpart = t[a:b]
    t = t[:a] + t[b:]
    dpart = rep(dpart, r"Moreover \st{FLOAT} (80-digit formulas and float optimisation; not used anywhere in this paper):",
                r"\begin{remark}[the family, numerically]\label{le:rem:familyd}\NUM\ The following is based on 80-digit formulas" "\n"
                r"and float optimisation and is not used anywhere in this paper:", tag=g)
    dpart = rep(dpart, "(square $13$ slides $0.0712$ in total, jlevy's atlas value);",
                "(square $13$ slides $0.0712$ in total);", tag=g)
    dpart = dpart.rstrip("\n") + "\n\\end{remark}\n"
    p_end = t.index(r"\end{proof}", t.index(r"\begin{proof}[Proof of (a)--(c)]")) + len(r"\end{proof}")
    t = t[:p_end] + "\n" + dpart + t[p_end:]
    t = rep(t, r"\noindent\emph{Numerical sanity check} \st{FLOAT} (\file{a4-lemmas/strut_shelf_check.py}): $2\cdot10^5$ random",
            r"\begin{remark}[numerical sanity check]\NUM\ Script \file{a4-lemmas/strut_shelf_check.py}: $2\cdot10^5$ random", tag=g)
    t = rep(t, r"$\mu_{13}\ge0.36124$ ($39.7^\circ$) \st{FLOAT}.", "$\\mu_{13}\\ge0.36124$ ($39.7^\\circ$).\n\\end{remark}", tag=g)
    t = rep(t, "\\noindent\\emph{Numerical sanity check} \\st{FLOAT}: $178\\,165$ random configurations, no violation of\n"
               "Lemma~\\ref{le:lem:shelf}; the bound is attained (tight) but never violated in A3's break searches.",
            "\\begin{remark}[numerical sanity check]\\NUM\\ $178\\,165$ random configurations, no violation of\n"
            "Lemma~\\ref{le:lem:shelf}; the bound is attained (tight) but never violated in A3's break searches.\n\\end{remark}", tag=g)
    t = rep(t, r"\label{le:lem:satvalid}\st{BEWIESEN}, numerical input \st{VERIFIZIERT-EXAKT}.", r"\label{le:lem:satvalid}\CA", tag=g)
    t = rep(t, r"\noindent\emph{Certificates} (Appendix~\ref{le:app:data}).", r"\noindent\emph{Certificates} (Section~\ref{sec:certs}).", tag=g)
    t = rep(t, "(5) \\st{FLOAT} (A5): maximisation over the $r$-box of $\\min_kg$ for the $97$ non-tight lines gives at worst $-0.00308$\n"
               "(same line), below both certified bounds, as it must be.",
            "\\begin{remark}\\NUM\\ A floating-point maximisation (A5) over the $r$-box of $\\min_kg$ for the $97$ non-tight lines gives at\n"
            "worst $-0.00308$ (same line), below both certified bounds, as it must be.\n\\end{remark}", tag=g)
    t = rep(t, " (called SLOT$(0)$ in the old draft)", "", tag=g)
    t = rep(t, "(\\file{negctl_family.py},\n\\st{FLOAT} generation)", "(\\file{negctl_family.py};\nconfigurations generated in floating point)", tag=g)
    t = rep(t, "\\begin{remark}[superseded numbers]\nThe old draft's float SLOT run reported",
            "\\begin{remark}[superseded numbers]\\NUM\nAn earlier floating-point SLOT run reported", tag=g)
    t = rep(t, "The conclusions (a)--(c) are unchanged. The old draft's Lemma~6.2 (SAT validity for the slot squares) is part (a) of\n"
               "Theorem~\\ref{le:thm:slot} and is now \\st{VERIFIZIERT-EXAKT}; its Lemma~7.1 is Theorem~\\ref{le:thm:slot}.",
            "The conclusions (a)--(c) are unchanged.", tag=g)
    t = rep(t, "(``$\\theta_7^+$''); the LP values are\n$0.0027674910001667$ and $0.0134820345218190$ \\st{FLOAT}. The constant $c$ is sharp:",
            "(``$\\theta_7^+$''). The constant $c$ is sharp:", tag=g)
    t = rep(t, "with \\texttt{mpmath.iv} at $400$ bits, and \\file{a3-checker/genuinecheck.mjs} with its own interval rows.\n",
            "with \\texttt{mpmath.iv} at $400$ bits, and \\file{a3-checker/genuinecheck.mjs} with its own interval rows.\n"
            "\\begin{remark}\\NUM\\ The LP values of the two minima in Proposition~\\ref{le:prop:moduli} are\n"
            "$0.0027674910001667$ and $0.0134820345218190$.\n\\end{remark}\n", tag=g)
    t = rep(t, "$0$ failures. \\st{FLOAT} context (old draft, HiGHS LP on the unit box): without the shelf row $\\min d_L=-0.0672$, without\n"
               "$S_4$ $-0.01348$, without $S_{13}$ $-0.2733$, without both struts $-0.3036$.",
            "$0$ failures.\n\\begin{remark}\\NUM\\ For context (an earlier draft, HiGHS LP on the unit box): without the shelf row\n"
            "$\\min d_L=-0.0672$, without $S_4$ $-0.01348$, without $S_{13}$ $-0.2733$, without both struts $-0.3036$.\n\\end{remark}", tag=g)
    t = rep(t, "$0$ failures). A \\st{FLOAT} finite-difference check at $2\\times3780$ points found no violation.",
            "$0$ failures).\n\\begin{remark}\\NUM\\ A finite-difference check of the Hessian bounds at $2\\times3780$ points found no\n"
            "violation.\n\\end{remark}", tag=g)
    t = rep(t, "on which the old draft's Theorem~8.2 was conditioned.", "on which an earlier draft's fixed-side theorem was conditioned.", tag=g)
    t = rep(t, r"\paragraph{Not claimed \st{FLOAT}.} The iteration fails in float for:",
            r"\begin{remark}[what is not claimed]\NUM\ The iteration fails in float for:", tag=g)
    t = rep(t, "first-order part of the bound on $\\varphi_7^+$ is already $\\frac12$, and the cheap first-order motions are one-sided.\n",
            "first-order part of the bound on $\\varphi_7^+$ is already $\\frac12$, and the cheap first-order motions are one-sided.\n"
            "\\end{remark}\n", tag=g)
    a = t.index(r"\begin{conjecture}[growth with exactly $c/2$]\label{le:conj:c2}")
    b = t.index(r"\end{conjecture}", a) + len(r"\end{conjecture}")
    old_conj = t[a:b]
    new_conj = (
        "\\begin{conjecture}[growth with exactly $c/2$]\\label{le:conj:c2}\\CONJ\n"
        "(a) Every packing with $0<\\delta(P)\\le1/125$ satisfies $L-U\\ge\\frac c2\\,\\delta(P)$, with $c/2=0.0067410172609\\ldots$ the half\n"
        "of the LP value of the modulus $c$.\n"
        "(b) The chart-level statement $d_L>0.006741\\|z\\|_\\infty$ holds up to $\\|z\\|_\\infty\\le1/100$.\n"
        "\\end{conjecture}\n"
        "\\begin{remark}[evidence for Conjecture~\\ref{le:conj:c2}]\n"
        "(a) \\NUM\\ The certified constant $0.006741$ is only $1.726\\cdot10^{-8}$\n"
        "below $c/2$; genuine packings pushed along the weakest direction have $(L-U)/\\delta\\ge0.013528$ (A3) and, over all $78$\n"
        "coordinate directions, $\\ge0.013788$ at $\\delta=0.002$ (A5).\n"
        "(b) (single code, near-critical): A3's exact replay of row 9's multipliers\n"
        "at $\\delta=r=1/100$ with its own near-exact signed enclosures passes $32/32$ (worst $0.90278$, class $29$), but fails\n"
        "in classes $13$ and $29$ with $1\\%$ widening; therefore (b) is not claimed.\n"
        "\\end{remark}")
    # sanity: every math segment of the old conjecture must survive in the new text
    for m in re.findall(r"\$[^$]+\$", old_conj):
        if m not in new_conj:
            sys.exit(f"conjecture rewrite lost {m}")
    t = t[:a] + new_conj + t[b:]
    t = rep(t, "\\label{le:prop:reduction}\\st{BEWIESEN} given Lemma~\\ref{le:lem:satvalid} and\nTheorem~\\ref{le:thm:slot}.",
            "\\label{le:prop:reduction}\\CA", tag=g)
    t = rep(t, "\\begin{proof}[Proof of Theorem~A]\n\\st{BEWIESEN} modulo \\st{VERIFIZIERT-EXAKT} computations.\n",
            "\\begin{proof}[Proof of Theorem~A]\n(Computer-assisted: the argument is complete modulo the certified statements it cites.)\n", tag=g)
    t = rep(t, "\\begin{proof}[Proof of Theorem~B]\n\\st{BEWIESEN} modulo \\st{VERIFIZIERT-EXAKT} computations. Let",
            "\\begin{proof}[Proof of Theorem~B]\n(Computer-assisted, as for Theorem~A.) Let", tag=g)
    t = rep(t, r"(Proposition~\ref{le:prop:family}(d)) is \st{FLOAT} and is not used",
            r"(Remark~\ref{le:rem:familyd}) is numerical only and is not used", tag=g)
    t = rex(t, r"(\\begin\{[a-z]+\}\[[^\]\n]*)" + AGENT_TITLE, r"\1]", tag=g + ":agent-titles")
    t = generic_status(t, g)
    return t


def do_le_indep(t):
    g = "le_indep"
    t = rep(t, r"\section{Verification, independence and caveats}\label{le:sec:indep}",
            r"\subsection{Part I: who checked what}\label{le:sec:indep}", tag=g)
    t = rep(t, r"\paragraph{Who checked what.} Every numerical input of the proof is \st{VERIFIZIERT-EXAKT} by at least two codes, one of",
            r"Every numerical input of the proofs of Theorems A and B is certified (\CA) and checked by at least two codes, one of", tag=g)
    t = rep(t, "\\item In the present manuscript nothing was recomputed except the SHA-256 of the cited small files\n"
               " (Appendix~\\ref{le:app:data}) and a \\st{FLOAT} evaluation of the copied source formulas.",
            "\\item For the assembly of the Part~I text nothing was recomputed except the SHA-256 of the cited files\n"
            " (Section~\\ref{sec:hashes}) and a floating-point evaluation of the copied source formulas.", tag=g)
    t = rep(t, "\\begin{center}\\small\n\\begin{tabular}{@{}p{4.2cm}p{5.0cm}p{6.3cm}@{}}\\toprule\ninput & producer and own checker & cross-agent check\\\\\\midrule\n",
            "{\\small\n\\begin{longtable}{@{}p{4.2cm}p{5.0cm}p{6.3cm}@{}}\\toprule\ninput & producer and own checker & cross-agent check\\\\\\midrule\\endhead\n", tag=g + ":layout")
    t = rep(t, "\\bottomrule\n\\end{tabular}\n\\end{center}\n", "\\bottomrule\n\\end{longtable}\n}\n", tag=g + ":layout")
    t = rep(t, r"\paragraph{Falsification attempts \st{FLOAT}} (all found nothing).",
            r"\begin{remark}[falsification attempts]\NUM\ All of the following found nothing.", tag=g)
    t = t.rstrip("\n") + "\n\\end{remark}\n"
    t = generic_status(t, g)
    return t



def pk_titles(t, tag):
    """pocket/chain/forcing theorem titles carry the project status inside the optional argument."""
    t = rex(t, r"; BEWIESEN\]", "]", tag=tag + ":title-BEWIESEN", count="any")
    return t


def do_pk_main(t):
    g = "pk_main"
    t = rep(t, "(never per square): E1 is placed as in \\texttt{SOLUTION\\_20260922\\_2045.tex}, i.e.\\ the 2-stack",
            "(never per square): E1 is placed as in Part~I (Table~\\ref{le:tab:poses}, Figure~\\ref{le:fig:e1}), i.e.\\ the 2-stack", tag=g)
    t = rep(t, "applied to individual squares --- this avoids the ``MacIver trap'').",
            "applied to individual squares; folding the angle of one square would change that square).", tag=g)
    t = rep(t, "$W$ of the source file; $U=(t_0+1)(t_0+5)/(1+2t_0-t_0^2)$.",
            "$W$ of the source file (so $w_0=W(t_0)$ with the normalised $W$ of~\\eqref{le:src:W});\n"
            "$U=(t_0+1)(t_0+5)/(1+2t_0-t_0^2)$.", tag=g)
    t = rep(t, "All hypotheses hold in E1 (most of them with equality; this is E1's contact graph with its separating\n"
               "lines, cf.\\ \\texttt{work/probe-local-e1/contacts.json}); \\texttt{code/check\\_hypotheses.py} evaluates every",
            "\\begin{remark}[the type is not vacuous]\\NUM\\ All hypotheses hold in E1 (most of them with equality; this is E1's\n"
            "contact graph with its separating lines, cf.\\ Proposition~\\ref{le:prop:e1}); \\texttt{code/check\\_hypotheses.py} evaluates every", tag=g)
    t = rep(t, "exact positions on the faces, and the $\\uu$-positions of the sliders $S_4,S_{13}$ are \\emph{not} used.\n",
            "exact positions on the faces, and the $\\uu$-positions of the sliders $S_4,S_{13}$ are \\emph{not} used.\n\\end{remark}\n", tag=g)
    t = rep(t, r"\begin{lemma}[sliders; BEWIESEN given (VQ),(VR)]", r"\begin{lemma}[sliders]", tag=g)
    t = rep(t, r"\begin{proposition}[exact closing; VERIFIZIERT-EXAKT]\label{pk:prop:exact}",
            r"\begin{proposition}[exact closing]\label{pk:prop:exact}\CA", tag=g)
    t = rep(t, r"\noindent\emph{Verification.}", r"\noindent\emph{Certificate and checks.}", tag=g)
    t = rep(t, "together with the chain: the pocket is E1's closing condition. \\qed",
            "together with the chain: the pocket is E1's closing condition. (The closing system and its polynomials are\n"
            "known~\\cite{KingbirdSVG17,GensaneRyckelynck2005}; the resultant identity is a new derivation of them,\n"
            "see Section~\\ref{sec:priority}.) \\qed", tag=g)
    t = rep(t, r"\begin{lemma}[local lemma; BEWIESEN modulo the interval checks (M),(V),(Z), which are VERIFIZIERT-EXAKT]\label{pk:lem:local}",
            r"\begin{lemma}[local lemma]\label{pk:lem:local}\CA", tag=g)
    t = rep(t, "Numerically (FLOAT) at E1: $\\nabla W_1=(2.2241,-0.0430)$, $\\nabla W_2=(1.2593,0.5173)$ per radian in\n"
               "$(\\theta,\\varphi)$, and $\\partial_LW_1=2.784$, $\\partial_LW_2=1.716$ at fixed $\\theta$.",
            "\\begin{remark}\\NUM\\ At E1: $\\nabla W_1=(2.2241,-0.0430)$, $\\nabla W_2=(1.2593,0.5173)$ per radian in\n"
            "$(\\theta,\\varphi)$, and $\\partial_LW_1=2.784$, $\\partial_LW_2=1.716$ at fixed $\\theta$.\n\\end{remark}", tag=g)
    t = rep(t, "(\\texttt{diagonal\\_lemma.py}; value FLOAT, polynomial exact)",
            "(\\texttt{diagonal\\_lemma.py}; the value is numerical, the polynomial exact)", tag=g)
    t = rep(t, "all positive (VERIFIZIERT-EXAKT).", "all positive (\\CA).", tag=g)
    t = rep(t, r"\section{Global exclusion (computer-assisted)}", r"\section{Global exclusion}", tag=g)
    t = rep(t, r"\begin{lemma}[global cover; VERIFIZIERT-EXAKT]\label{pk:lem:global}",
            r"\begin{lemma}[global cover]\label{pk:lem:global}\CA", tag=g)
    t = rep(t, "\\emph{Independent check, version 2} (\\texttt{phase2/S3/s3-repairs/b3/check\\_tree\\_v2.py}; it replaces\n"
               "b3's \\texttt{check\\_tree.py}, whose two defects were found by the review rev-b3-pocket:",
            "\\emph{Independent check} (\\texttt{phase2/S3/s3-repairs/b3/check\\_tree\\_v2.py}; it replaces\n"
            "b3's first checker \\texttt{check\\_tree.py}, whose two defects were found by the adversarial review rev-b3-pocket:", tag=g)
    t = rep(t, "\\emph{Correction (v2):}\nversion 1 said that the reported unclosable boxes",
            "\\emph{Correction:}\nan earlier version of this text said that the reported unclosable boxes", tag=g)
    t = rep(t, "are infeasible (FLOAT maximal slack inside them", "are infeasible (floating-point maximal slack inside them", tag=g)
    t = rep(t, r"\begin{lemma}[small angles; VERIFIZIERT-EXAKT]\label{pk:lem:small}",
            r"\begin{lemma}[small angles]\label{pk:lem:small}\CA", tag=g)
    t = rep(t, r"\begin{theorem}[max-tilt / pocket theorem for E1's chain-tight type]\label{pk:thm:main}",
            r"\begin{theorem}[max-tilt / pocket theorem for E1's chain-tight type]\label{pk:thm:main}\CA", tag=g)
    t = rep(t, "\\noindent\\textbf{Status.} Lemmas~\\ref{pk:lem:chain}--\\ref{pk:lem:lp}: BEWIESEN (human). Proposition~\\ref{pk:prop:exact}:\n"
               "VERIFIZIERT-EXAKT (exact rational algebra). Lemma~\\ref{pk:lem:local}: human argument + interval checks with\n"
               "two libraries (VERIFIZIERT-EXAKT). Lemmas~\\ref{pk:lem:global},~\\ref{pk:lem:small}: computer-assisted, VERIFIZIERT-EXAKT by three\n",
            "\\noindent\\textbf{Status.} Lemmas~\\ref{pk:lem:chain}--\\ref{pk:lem:lp}: proved (human proofs). Proposition~\\ref{pk:prop:exact}:\n"
            "computer-assisted (exact rational algebra). Lemma~\\ref{pk:lem:local}: human argument + interval checks with\n"
            "two libraries (computer-assisted). Lemmas~\\ref{pk:lem:global},~\\ref{pk:lem:small}: computer-assisted, checked by three\n", tag=g)
    t = rep(t, r"\begin{theorem}[E1's type without chain-tightness; computer-assisted]\label{pk:thm:nontight}",
            r"\begin{theorem}[E1's type without chain-tightness]\label{pk:thm:nontight}\CA", tag=g)
    a = t.index(r"\textbf{Open window.}")
    b = t.index(r"\emph{Certificates.} \texttt{runs/treeNT\_A.json}")
    ow = t[a:b]
    new_ow = (
        "\\emph{Certificates.} \\texttt{runs/treeNT\\_A.json}")
    ow2 = rep(ow, "\\textbf{Open window.} For $\\theta\\in(0.45,0.65)$ rad ($25.8^\\circ$--$37.2^\\circ$) the interval tree with the chain slacks as\n",
              "For $\\theta\\in(0.45,0.65)$ rad ($25.8^\\circ$--$37.2^\\circ$) the interval tree with the chain slacks as\n", tag=g)
    ow2 = rep(ow2, "``fuzzy''); FLOAT optimisation over pose and explicit slacks gives max-slack $\\le-0.057$ there",
              "``fuzzy''); floating-point optimisation over pose and explicit slacks gives max-slack $\\le-0.057$ there", tag=g)
    ow2 = rep(ow2, "the FLOAT max-slack (over pose and slacks) is $-0.149$ and $-0.062$, i.e.\\ the difficulty is that no\n"
                   "\\emph{single} obstacle overlaps $S_7$ on the whole box. VERMUTUNG: the window closes with a larger budget or a\n"
                   "certificate for unions of obstacles (e.g.\\ $O_1\\cup O_{10}$, $O_{15}\\cup H_3$).\n",
              "the floating-point max-slack (over pose and slacks) is $-0.149$ and $-0.062$, i.e.\\ the difficulty is that no\n"
              "\\emph{single} obstacle overlaps $S_7$ on the whole box.\n\\end{remark}\n"
              "\\begin{conjecture}[the open window]\\label{pk:conj:window}\\CONJ\\ The conclusion of Theorem~\\ref{pk:thm:nontight} also\n"
              "holds for $\\theta\\in(0.45,0.65)$~rad; the window closes with a larger budget or a\n"
              "certificate for unions of obstacles (e.g.\\ $O_1\\cup O_{10}$, $O_{15}\\cup H_3$).\n\\end{conjecture}\n", tag=g)
    ow2 = "\\begin{remark}[the open window]\\label{pk:rem:window}\\NUM\\ " + ow2
    t = t[:a] + ow2 + t[b:]
    t = rep(t, r"\textbf{Status:} VERIFIZIERT-EXAKT (computer-assisted), same structure as Theorem~\ref{pk:thm:main}.",
            r"\textbf{Status:} computer-assisted, same structure as Theorem~\ref{pk:thm:main}.", tag=g)
    t = rep(t, "\\section{The ($\\theta$, L)-picture (FLOAT)}\nTreating $L$ as free in the obstacle formulas",
            "\\begin{remark}[the $(\\theta,L)$-picture]\\label{pk:rem:thetaL}\\NUM\\ Treating $L$ as free in the obstacle formulas", tag=g)
    t = rep(t, "feasible iff $L\\ge L_{pocket}(\\theta)$; $W_1,W_2$ are increasing in $L$. FLOAT values\n",
            "feasible iff $L\\ge L_{pocket}(\\theta)$; $W_1,W_2$ are increasing in $L$. Floating-point values\n", tag=g)
    t = t.rstrip("\n") + "\n\\end{remark}\n"
    t = pk_titles(t, g)
    for w in ("BEWIESEN", "VERIFIZIERT", "FLOAT", "VERMUTUNG", "OFFEN", "WIDERLEGT", "MacIver"):
        if w in t:
            sys.exit(f"[{g}] leftover {w}")
    t = rep(t, "\\section{Setting, normal form, notation}\n", "\\subsection{Setting, normal form, notation}\\label{pk:sec:setting}\n", tag=g)
    t = rep(t, "\\section{Main theorem}\n", "\\subsection{Main theorem}\\label{pk:sec:main}\n", tag=g)
    t = rep(t, "\\section{", "\\subsection{", count=6, tag=g + ":demote")
    # layout only (overfull displays): split two long one-line displays
    t = rep(t, "\\[\nO_1=S_1,\\ O_{15}=[0,1]\\times(-\\infty,Y_q],\\ O_{10}=[X_r,\\infty)\\times[L-1,\\infty),\\\n"
               "H_k=\\{|\\uu\\cdot z-u_k|\\le\\tfrac12,\\ \\vv\\cdot z\\le P_k+\\tfrac12\\}\\ (k=3,8,0),\n\\]",
            "\\begin{gather*}\nO_1=S_1,\\quad O_{15}=[0,1]\\times(-\\infty,Y_q],\\quad O_{10}=[X_r,\\infty)\\times[L-1,\\infty),\\\\\n"
            "H_k=\\{|\\uu\\cdot z-u_k|\\le\\tfrac12,\\ \\vv\\cdot z\\le P_k+\\tfrac12\\}\\ (k=3,8,0),\n\\end{gather*}", tag=g + ":layout")
    t = rep(t, "\\[\nW_1(\\theta,\\varphi)=a_{hi}-a_{lo}=(X_r-1)\\cos\\varphi+(L-1-Y_q)\\sin\\varphi-1,\\qquad\n"
               "W_2(\\theta,\\varphi)=\\sigma(a_{lo}+\\tfrac12)+\\kappa(b_{hi}-\\tfrac12)-P_8-\\tfrac12 .\n\\]",
            "\\begin{gather*}\nW_1(\\theta,\\varphi)=a_{hi}-a_{lo}=(X_r-1)\\cos\\varphi+(L-1-Y_q)\\sin\\varphi-1,\\\\\n"
            "W_2(\\theta,\\varphi)=\\sigma(a_{lo}+\\tfrac12)+\\kappa(b_{hi}-\\tfrac12)-P_8-\\tfrac12 .\n\\end{gather*}", tag=g + ":layout")
    t = "\\section{Type-optimality of the pocket}\\label{sec:pocket}\n" + t
    return t


def do_pk_burns(t):
    g = "pk_burns"
    t = rep(t, r"\section{Burns's pocket and an exact derivation of Burns's quintic}",
            "\\section{Burns's word: a proof of Burns's two-certificate bound}\\label{sec:burns}\n"
            "The statement of Theorem~\\ref{pk:thm:burns} below, including both functions and both quintics, is due to\n"
            "Burns~\\cite{BurnsNear2026} (\\LIT); the proof with explicit hypotheses is new.", tag=g)
    t = rep(t, "Burns's type (its contact graph with E1-like separating lines, checked on\n\\texttt{burns\\_F2\\_exact.json}):",
            "Burns's type (its contact graph with E1-like separating lines, checked on the rational data\n\\texttt{burns\\_F2\\_exact.json} of Burns's packing):", tag=g)
    t = rep(t, r"\begin{theorem}[Burns word; BEWIESEN]\label{pk:thm:burns}", r"\begin{theorem}[Burns word]\label{pk:thm:burns}", tag=g)
    t = rep(t, "and the root in the range is\nthe catalogued $L_B$.", "and the root in the range is\n$L_B$, Burns's value~\\cite{BurnsNear2026}.", tag=g)
    a = t.index(r"\textbf{Why E1 wins.}")
    t = t[:a] + (
        "\\begin{remark}[the pocket alone beats $U$]\\label{rem:hmin}\\CA\\ For every $\\beta\\in[0,\\frac\\pi2]$: $h(\\beta)>4.6755301>U$.\n"
        "Consequently, in Theorem~\\ref{pk:thm:burns} the conclusion $L>U$ already follows from (ii)--(v) and the first part of (i)\n"
        "($u_{14}\\ge\\uu\\cdot(1,1)+\\frac12$); the links $14\\to1\\to4\\to6/8$ of the chain are needed only for the margin\n"
        "($L_B-U=0.0021182$ instead of $1.2675\\cdot10^{-4}$).\n"
        "\\emph{Certificate and checks.} $t=\\tan\\frac\\beta2\\in[0,1]$; $h-\\frac{46755301}{10^7}=N(t)/D(t)$ with integer polynomials.\n"
        "Path 1 (sympy, exact): $N$ and $D$ have no real root in $[0,1]$ and $N/D>0$ at $t=\\frac12$.\n"
        "Path 2 (python-flint): the arb root enclosures of $N$ and $D$ exclude $[0,1]$, and an adaptive arb evaluation of\n"
        "$h-\\frac{46755301}{10^7}$ over $[0,1]$ is positive on all 5504 boxes.\n"
        "Negative control: with $4.6756569>\\min h$ in place of $4.6755301$ both paths fail (two roots in $[0,1]$; a point\n"
        "of certain negativity). Script \\file{phase2/S4/s4-burns-scout/code/hmin_exact.py}, exit code 0, log\n"
        "\\file{runs/hmin_exact.log} (SHA-256 in Section~\\ref{sec:hashes}). \\NUM: $\\min h=4.67565684022791\\ldots$ at\n"
        "$\\beta=53.42537^\\circ$.\n"
        "\\end{remark}\n\n"
        "\\begin{remark}[why $E_1$ wins]\\NUM\\ E1's pocket is a \\emph{shallow} wall ($-0.098$/rad) built from the column and\n"
        "top-row gaps $g_2=\\frac{2t^2}{1-t^2}$, $g_3=\\frac{t(t+1)^2}{1+t^2}$ spanned by the single square $S_7$\n"
        "and closed by its vertex on $S_8$; it crosses the common chain curve $f$ $0.173^\\circ$ earlier.\n"
        "Burns's pocket bound $h$ is shallow as well: $h'(\\beta_B)=-0.0741$/rad. (An earlier version of this remark\n"
        "described Burns's pocket as a steep wall, $dg/d\\beta=-2.149$/rad; that slope belongs to the chain-tight form $g$\n"
        "of condition (v), not to $h$. Correction from the work package s4-burns-scout.)\n"
        "\\end{remark}\n")
    for w in ("BEWIESEN", "VERIFIZIERT", "FLOAT", "VERMUTUNG", "OFFEN", "WIDERLEGT", "catalogued"):
        if w in t:
            sys.exit(f"[{g}] leftover {w}")
    return t


def do_pk_scope(t):
    g = "pk_scope"
    t = rep(t, r"\section{Scope, and what removing each hypothesis needs}\label{pk:sec:scope}",
            "\\section{Scope of the pocket theorem, and what removing each hypothesis needs}\\label{pk:sec:scope}\n"
            "\\begin{remark}[scope]\\label{pk:rem:scope} Floating-point statements in this remark are \\NUM.", tag=g)
    t = rep(t, "outside the window $(0.45,0.65)$~rad (VERIFIZIERT-EXAKT, computer-assisted).",
            "outside the window $(0.45,0.65)$~rad (\\CA).", tag=g)
    t = rep(t, "$(0.45,0.65)$~rad ($25.8^\\circ$--$37.2^\\circ$), VERMUTUNG, supported by two independent FLOAT searches (b3: maximal",
            "$(0.45,0.65)$~rad ($25.8^\\circ$--$37.2^\\circ$), Conjecture~\\ref{pk:conj:window}, supported by two independent floating-point searches (b3: maximal", tag=g)
    t = rep(t, "KKT stress of E1 is positive on all 22 contacts (FLOAT, \\texttt{work/probe-local-e1}), so small frame\n"
               "tilts cannot lower $L$ at first order. OFFEN.",
            "KKT stress of E1 is positive on all 22 contacts (numerical; project repository, \\texttt{work/probe-local-e1}), so small frame\n"
            "tilts cannot lower $L$ at first order. \\OPEN.", tag=g)
    t = rep(t, "Version~1 claimed that the strut bounds generalise", "An earlier version claimed that the strut bounds generalise", tag=g)
    t = rep(t, "(FLOAT scan of the reviewer,", "(floating-point scan of the reviewer,", tag=g)
    t = rep(t, "i.e.\\ feasible down to about $48.1^\\circ$ (FLOAT, \\texttt{rev\\_s5axis.py},",
            "i.e.\\ feasible down to about $48.1^\\circ$ (numerical, \\texttt{rev\\_s5axis.py},", tag=g)
    t = rep(t, "$L_B=4.6776482950$, not below $U$ (FLOAT, \\texttt{rev\\_full\\_nlp.py}).",
            "$L_B=4.6776482950$, not below $U$ (numerical, \\texttt{rev\\_full\\_nlp.py}).", tag=g)
    t = rep(t, "unequal angles (not done here). OFFEN.", "unequal angles (not done here). \\OPEN.", tag=g)
    t = rep(t, "$(1.55,0.55)$ for all $\\theta$ --- FLOAT, \\texttt{relax\\_float.py}).",
            "$(1.55,0.55)$ for all $\\theta$ --- numerical, \\texttt{relax\\_float.py}).", tag=g)
    t = rep(t, "(VERMUTUNG there)", "(Conjecture~\\ref{pk:conj:window} there)", tag=g)
    t = rep(t, "i.e.\\ the full LOCAL-E1 system (strand A).", "i.e.\\ the full LOCAL-E1 system (Part~I).", tag=g)
    t = t.rstrip("\n") + "\n\\end{remark}\n"
    for w in ("BEWIESEN", "VERIFIZIERT", "FLOAT", "VERMUTUNG", "OFFEN", "WIDERLEGT"):
        if w in t:
            sys.exit(f"[{g}] leftover {w}")
    return t


def do_pk_repro(t):
    g = "pk_repro"
    t = rep(t, r"\section{Reproducibility}\label{pk:sec:repro}", r"\paragraph{Part II files (pocket theorem).}\label{pk:sec:repro}", tag=g)
    t = rep(t, "Version 2: \\texttt{phase2/S3/s3-repairs/b3/check\\_tree\\_v2.py} (checker)",
            "Independent checker: \\texttt{phase2/S3/s3-repairs/b3/check\\_tree\\_v2.py}", tag=g)
    return t


def lab_generic(t, tag):
    r"""\lab{...} status tags of the chain/forcing drafts."""
    t = rex(t, r"(\\label\{[^}]*\})\\lab\{BEWIESEN\}\s*$", r"\1", tag=tag + ":lab-BEWIESEN-hdr", flags=re.M, count="any")
    t = t.replace(r"\lab{VERIFIZIERT-EXAKT}", r"\CA")
    t = t.replace(r"\lab{FLOAT}", r"\NUM")
    t = t.replace(r"\lab{VERMUTUNG}", r"\CONJ")
    t = t.replace(r"\lab{EXTERN}", r"\LIT")
    t = t.replace(r"\lab{OFFEN}", r"\OPEN")
    left = re.findall(r"\\lab\{[^}]*\}", t)
    if left:
        sys.exit(f"[{tag}] unhandled lab tags: {left}")
    return t


def do_ch_main(t):
    g = "ch_main"
    t = rep(t, "We never replace a single $\\phi_i$ by $-\\phi_i$ (``folding'' one square); that changes the set $Q_i$ and is the MacIver trap.",
            "We never replace a single $\\phi_i$ by $-\\phi_i$ (``folding'' one square); that changes the set $Q_i$.", tag=g)
    t = rep(t, "[container anchors; task (c)]", "[container anchors]", tag=g)
    t = rep(t, r"\section{Separation: what makes projections ordered (task (a))}", r"\section{Separation: what makes projections ordered}", tag=g)
    t = rep(t, r"\section{Clusters: bent chains, staircases and tilted 2-stacks (task (b))}", r"\section{Clusters: bent chains, staircases and tilted 2-stacks}", tag=g)
    t = rep(t, r"\section{The chain value of a packing (task (e))}", r"\section{The chain value of a packing}", tag=g)
    t = rep(t, r"\section{Instances (task (d))}", r"\section{Instances}", tag=g)
    # V-shape corollary: move the E1 orientation numbers and the version note into a remark after the proof
    s1 = ("At the E1 direction $\\psi=\\theta_{E1}=50.195^\\circ$ ($c=0.6402$, $s=0.7682$; numbers \\lab{FLOAT}, for orientation only)")
    a = t.index(s1)
    b = t.index("If $\\Delta\\tan\\delta>0$, the loss is at most $s|\\Delta\\tan\\delta|$", a)
    moved = t[a:b]
    t = t[:a] + t[b:]
    moved = rep(moved, "($c=0.6402$, $s=0.7682$; numbers \\lab{FLOAT}, for orientation only)", "($c=0.6402$, $s=0.7682$; numbers for orientation only)", tag=g)
    moved = rep(moved, "\\emph{(Version 2.)} Version~1 stated the bound", "An earlier version stated the bound", tag=g)
    moved = rep(moved, "supported only numerically (\\lab{FLOAT}: $401\\times401$ grid,", "supported only numerically ($401\\times401$ grid,", tag=g)
    moved = rep(moved, "review rev-b1-b4, \\texttt{runs/b1\\_checks.json}, check D); it is not claimed.",
                "adversarial review rev-b1-b4, \\texttt{runs/b1\\_checks.json}, check D); it is not claimed.", tag=g)
    rem = "\\begin{remark}[the V-shape at $E_1$]\\label{ch:rem:vshapeE1}\\NUM\\ " + moved.rstrip("\n") + "\n\\end{remark}\n"
    pe = t.index("\\end{proof}", t.index("\\label{ch:cor:vshape}")) + len("\\end{proof}")
    t = t[:pe] + "\n" + rem + t[pe:]
    t = rep(t, "by up to $\\approx0.0376$ \\lab{FLOAT, from probe-local-e1}, i.e.", "by up to $\\approx0.0376$ \\NUM, i.e.", tag=g)
    t = rep(t, "[the restriction in Theorem~\\ref{ch:thm:equality} is necessary; added in version 2]",
            "[the restriction in Theorem~\\ref{ch:thm:equality} is necessary]", tag=g)
    t = rep(t, "The version~1 statement (``every inequality used is an equality'') is therefore false at",
            "An earlier version stated that every inequality used is an equality; this is therefore false at", tag=g)
    t = rep(t, "(Counterexample from the review rev-b1-b4, \\texttt{runs/b1\\_checks.json}, check C.)",
            "(Counterexample found in the adversarial review rev-b1-b4, \\texttt{runs/b1\\_checks.json}, check C.)", tag=g)
    t = rep(t, "[computing $\\mathrm{chain}(P)$; input for B2]", "[computing $\\mathrm{chain}(P)$]", tag=g)
    t = rep(t, "[relation to the fixed-angle LP; corrected in version 2]", "[relation to the fixed-angle LP]", tag=g)
    t = rep(t, "(Version~1 claimed $\\mathrm{chain}(P)\\le\\mathrm{LP}(P)$ for the LP of the separation type without these qualifications.)",
            "(An earlier version claimed $\\mathrm{chain}(P)\\le\\mathrm{LP}(P)$ for the LP of the separation type without these qualifications.)", tag=g)
    a = t.index("The statement ``on the float catalogue data L3, M2 and Cantrell have none")
    b = t.index("E1, Burns and the $(4,4,1)$ family are chain-tight already in the three-direction grammar.", a)
    t = t[:a] + t[b:]
    t = rep(t, "E1, Burns and the $(4,4,1)$ family are chain-tight already in the three-direction grammar. The arch-structural LP (\\texttt{e1lp.py}) reproduces $U$ at E1's angles; our DP reproduces it with a certificate supported on 6 of the 17 squares.",
            "E1, Burns and the $(4,4,1)$ family are chain-tight already in the three-direction grammar (\\NUM); for $E_1$ the DP reproduces $U$ with a certificate supported on 6 of the 17 squares.", tag=g)
    t = rep(t, "(Section~\\ref{ch:sec:numerics}, \\lab{FLOAT})", "(Remark~\\ref{ch:rem:numerics}, \\NUM)", tag=g)
    t = rep(t, "Numbering and exact data as in \\texttt{SOLUTION\\_20260922\\_2045.tex};", "Numbering and exact data as in Section~\\ref{le:sec:e1};", tag=g)
    t = rep(t, "(from the SOLUTION file)", "(from the source file of Section~\\ref{le:sec:e1})", tag=g)
    t = rep(t, "In other words, in the parametrisation of the SOLUTION file the chain equations", "In other words, in the parametrisation of that file the chain equations", tag=g)
    t = rep(t, r"\noindent\emph{Verification.}", r"\noindent\emph{Certificate and checks.}", tag=g)
    t = rep(t, "(\\texttt{work/probe-local-e1/e1.py})", "(project repository, \\texttt{work/probe-local-e1/e1.py})", tag=g)
    t = rep(t, "The contacts are those listed in \\texttt{contacts.json}", "The contacts are those of Proposition~\\ref{le:prop:e1}", tag=g)
    t = rep(t, "near $4.6776$ \\lab{EXTERN, re-evaluated to 40 digits}.", "near $4.6776$ \\LIT\\ (from~\\cite{BurnsNear2026}; re-evaluated to 40 digits).", tag=g)
    t = rep(t, "On the rational data \\texttt{burns\\_F2\\_exact.json} (a slightly dilated admissible packing,",
            "\\begin{remark}[the chain of Burns's packing]\\label{ch:rem:burnschain}\\NUM\\ On the rational data \\texttt{burns\\_F2\\_exact.json} (a slightly dilated admissible packing,", tag=g)
    t = rep(t, "equal to the file's block orientation to $10^{-13}$ degrees \\lab{FLOAT}.",
            "equal to the file's block orientation to $10^{-13}$ degrees.\n\\end{remark}\n", tag=g)
    t = rep(t, "\\emph{Exact form} \\lab{VERIFIZIERT-EXAKT relative to Burns's exact parametrisation, which is \\lab{EXTERN}}:",
            "\\emph{Exact form} (\\CA, relative to Burns's exact parametrisation, which is \\LIT):", tag=g)
    t = rep(t, "(the parametrisation used in \\texttt{work/judge/checks.py})", "(the parametrisation used in the project repository, \\texttt{work/judge/checks.py})", tag=g)
    t = rep(t, "(\\texttt{burns\\_exact\\_identity.py}; this re-derives the judges' residual $6\\cdot10^{-61}$ symbolically).",
            "(\\texttt{burns\\_exact\\_identity.py}; this re-derives symbolically a residual of $6\\cdot10^{-61}$ computed there).", tag=g)
    t = rep(t, "The tightness of the individual certificate inequalities for Burns remains \\lab{FLOAT} (F2 data).",
            "The tightness of the individual certificate inequalities for Burns remains numerical (F2 data, Remark~\\ref{ch:rem:burnschain}).", tag=g)
    t = rep(t, "\\lab{BEWIESEN for the certificate; FLOAT check in Section~\\ref{ch:sec:numerics}}",
            "(the certificate is proved; a floating-point check is in Remark~\\ref{ch:rem:numerics})", tag=g)
    t = rep(t, "(constructed here, checked in Section~\\ref{ch:sec:numerics})", "(constructed here, checked numerically in Remark~\\ref{ch:rem:numerics})", tag=g)
    t = rep(t, r"\begin{proposition}[margins at E1]\label{ch:prop:margins}\lab{VERIFIZIERT-EXAKT}", r"\begin{proposition}[margins at E1]\label{ch:prop:margins}\CA", tag=g)
    t = rep(t, "In the numbering of the SOLUTION file, for the five chain pairs", "In the numbering of Section~\\ref{le:sec:e1}, for the five chain pairs", tag=g)
    t = rep(t, r"\label{ch:thm:local}\lab{BEWIESEN, given Proposition~\ref{ch:prop:margins}}", r"\label{ch:thm:local}\CA", tag=g)
    t = rep(t, "[scope of Theorem~\\ref{ch:thm:local}; added in version 2]", "[scope of Theorem~\\ref{ch:thm:local}]", tag=g)
    t = rep(t, "(review rev-b1-b4, \\texttt{adv\\_t64b}: of 6000 ball-constrained samples only 0, 0, 2 and 15 were valid packings for the four $(\\rho,a)$ cases, \\lab{FLOAT})",
            "(adversarial review rev-b1-b4, \\texttt{adv\\_t64b}: of 6000 ball-constrained samples only 0, 0, 2 and 15 were valid packings for the four $(\\rho,a)$ cases, \\NUM)", tag=g)
    t = rep(t, "(H1)--(H4) on relative positions of b4 (\\texttt{forcing\\_v2.tex}, Theorem~3.7),", "(H1)--(H4) on relative positions of Theorem~\\ref{fo:thm:e1word},", tag=g)
    t = rep(t, "for the exact angle pattern b4's Theorem~3.7 supersedes part (i).", "for the exact angle pattern Theorem~\\ref{fo:thm:e1word} supersedes part (i).", tag=g)
    t = rep(t, "as in the LOCAL-E1 programme.", "as in Part~I.", tag=g)
    t = rep(t, "is not a pairwise statement and is not claimed here; see Section~\\ref{ch:sec:forcing}.",
            "is not a pairwise statement and is not claimed here; see Section~\\ref{sec:forcing} for forcing by open conditions.", tag=g)
    t = rep(t, "Our negative controls (Section~\\ref{ch:sec:numerics})", "Our negative controls (Remark~\\ref{ch:rem:numerics})", tag=g)
    t = rex(t, r"(\\begin\{[a-z]+\}\[[^\]\n]*); BEWIESEN\]", r"\1]", tag=g + ":title-BEWIESEN", count="any")
    t = lab_generic(t, g)
    for w in ("BEWIESEN", "VERIFIZIERT", "FLOAT", "VERMUTUNG", "OFFEN", "WIDERLEGT", "MacIver", "SOLUTION file", "B2", "b4's", "of b4 ", "version 2", "Version"):
        if w in t:
            sys.exit(f"[{g}] leftover {w}")
    t = rep(t, "\\subsection{", "\\subsubsection{", count=4, tag=g + ":demote2")
    t = rep(t, "\\section{Setting and conventions}\\label{ch:sec:setting}", "\\subsection{Setting and conventions}\\label{ch:sec:setting}", tag=g)
    t = rep(t, "\\section{", "\\subsection{", count=5, tag=g + ":demote")
    t = "\\section{The layered-chain lemma}\\label{sec:chainlemma}\n" + t
    return t


def do_ch_numerics(t):
    g = "ch_numerics"
    t = rep(t, "\\section{Numerical sanity checks}\\label{ch:sec:numerics}\nAll scripts and outputs are in the directory of this note (hashes in \\texttt{MANIFEST.json}); all numbers here are \\lab{FLOAT} unless marked.",
            "\\begin{remark}[numerical sanity checks for the chain lemma]\\label{ch:rem:numerics}\\NUM\\ Scripts and outputs are in\n"
            "\\file{phase1/B/b1-chain-lemma} of the data archive (hashes in its \\texttt{MANIFEST.json}); all numbers here are numerical unless marked.", tag=g)
    t = rep(t, "\\paragraph{Preview for B2: chain types on the catalogue} \\lab{FLOAT; catalogue biased, see BERICHT}.",
            "\\emph{Chain types on a catalogue of numerically found basins} (the catalogue is biased towards basins found by the\nsearch engines used).", tag=g)
    t = rep(t, "(with larger direction sets these defects shrink or vanish; Remark~\\ref{ch:rem:lp}).", "(with larger direction sets these defects shrink or vanish).", tag=g)
    t = t.rstrip("\n") + "\n\\end{remark}\n"
    t = lab_generic(t, g)
    for w in ("BEWIESEN", "VERIFIZIERT", "FLOAT", "VERMUTUNG", "BERICHT", "B2"):
        if w in t:
            sys.exit(f"[{g}] leftover {w}")
    return t


def do_fo_setting(t):
    g = "fo_setting"
    t = rep(t, "one has [B1, Lemma 1.2]", "one has (Lemma~\\ref{ch:lem:support})", tag=g)
    t = t.replace("\n%=====================================================================\n", "\n")
    t = "\\paragraph{Notation for forcing.}\n" + t
    return t


def do_fo_octagon(t):
    g = "fo_octagon"
    t = rep(t, "By the separating-axis lemma [B1, Lemma 2.3, proved there by a Minkowski-difference argument]",
            "By the separating-axis lemma (Lemma~\\ref{ch:lem:sat}, proved there by a Minkowski-difference argument)", tag=g)
    t = rep(t, "this is B1's same-angle dichotomy.", "this is the same-angle dichotomy of Corollary~\\ref{ch:cor:sameangle}.", tag=g)
    t = lab_generic(t, g)
    return t


def do_fo_e1word(t):
    g = "fo_e1word"
    t = rep(t, r"\label{fo:cor:e1}\lab{VERIFIZIERT-EXAKT}", r"\label{fo:cor:e1}\CA", tag=g)
    t = rep(t, "In the numbering of \\texttt{SOLUTION\\_20260922\\_2045.tex}, E1 with", "In the numbering of Section~\\ref{le:sec:e1}, E1 with", tag=g)
    t = rep(t, "Two independent code paths: [B1, Proposition 6.3] (\\texttt{local\\_forcing.py}, candidate-relation gaps) and \\texttt{code/e1word\\_margins.py} here",
            "Two independent code paths: Proposition~\\ref{ch:prop:margins} (\\texttt{local\\_forcing.py}, candidate-relation gaps) and \\texttt{code/e1word\\_margins.py} (work package b4)", tag=g)
    t = rep(t, "which the uniform ball of [B1, Theorem 6.4] excludes [B1, Remark 6.5]", "which the uniform ball of Theorem~\\ref{ch:thm:local} excludes (Remark~\\ref{ch:rem:localscope})", tag=g)
    t = rep(t, "\\emph{Version 2:} version~1 said ``with equality along E1's one-parameter family''. The five chain relations and $L(c+s)=3+2c+3s$ are identities in $\\mathbb Q(t)$ of the parametrisation of the SOLUTION file [B1, Proposition 5.1];",
            "Note: the five chain relations and $L(c+s)=3+2c+3s$ are identities in $\\mathbb Q(t)$ of the parametrisation of the source file (Proposition~\\ref{ch:prop:e1});", tag=g)
    t = rep(t, "[what Theorem~\\ref{fo:thm:e1word} adds to B1's local lemma]", "[what Theorem~\\ref{fo:thm:e1word} adds to Theorem~\\ref{ch:thm:local}]", tag=g)
    t = rep(t, "[B1, Theorem 6.4] forces the E1 chain in a ball", "Theorem~\\ref{ch:thm:local} forces the E1 chain in a ball", tag=g)
    t = rep(t, "are handled by [B1, Lemma 2.7 and Theorem 6.4(ii)] with an explicit first-order loss.",
            "are handled by Lemma~\\ref{ch:lem:deviation} and Theorem~\\ref{ch:thm:local}(ii) with an explicit first-order loss.", tag=g)
    t = rep(t, "Burns's chain is the same word after one global $D_4$ element (the half-turn $\\sigma$, possibly composed with the reflection exchanging the axes, depending on the frame of the data file) [B1, Section 5.2; B2, Section 4.2],",
            "Burns's chain is the same word after one global $D_4$ element (the half-turn $\\sigma$, possibly composed with the reflection exchanging the axes, depending on the frame of the data file) (Section~\\ref{ch:sec:instances}),", tag=g)
    t = rep(t, "(with its own margins, binding $0.127$ at the block pair 14--1 [B1, Remark 6.7], \\lab{FLOAT}).",
            "(with its own margins, binding $0.127$ at the block pair 14--1, Remark~\\ref{ch:rem:burnsmargins}, \\NUM).", tag=g)
    t = rep(t, "All three word theorems of this section (E1, Cantrell, L3) are proved only for \\emph{exact} angle patterns (axis squares exactly at $0$, block squares at an exactly common angle, $45^\\circ$ squares exactly at $45^\\circ$); any proof near these basins needs loss terms of the kind of [B1, Lemma 2.7] (version 2).",
            "Theorem~\\ref{fo:thm:e1word} is proved only for the \\emph{exact} angle pattern (axis squares exactly at $0$, block squares at an exactly common angle); any proof near $E_1$ with free angles needs loss terms of the kind of Lemma~\\ref{ch:lem:deviation}.", tag=g)
    t = rep(t, "(proved in [B3] only under the stronger hypotheses of E1's chain-tight combinatorial type)",
            "(proved in Theorem~\\ref{pk:thm:main} only under the stronger hypotheses of E1's chain-tight combinatorial type)", tag=g)
    t = rep(t, "since $f$ is increasing on $[31.37^\\circ,90^\\circ]$ [B1, Proposition 4.10]. We do not claim this combination: the hypotheses of [B3] are not implied by (H1)--(H4).",
            "since $f$ is increasing on $[31.37^\\circ,90^\\circ]$ (Proposition~\\ref{ch:prop:types}). We do not claim this combination: the hypotheses of Theorem~\\ref{pk:thm:main} are not implied by (H1)--(H4).", tag=g)
    t = lab_generic(t, g)
    for w in ("[B1", "[B2", "[B3", "BEWIESEN", "VERIFIZIERT", "FLOAT", "SOLUTION", "Version", "version"):
        if w in t:
            sys.exit(f"[{g}] leftover {w}")
    return t


def do_le_datatable(t):
    g = "le_datatable"
    t = rep(t, r"\paragraph{Results, certificates, checkers and exit codes.}",
            "\\paragraph{Part I: results, certificates, checkers and exit codes.} Paths without a directory prefix are relative to\n"
            "\\file{phase1/A/} and its work-package directories \\file{a1b-chartBprime}, \\file{a2-radius}, \\file{a3-checker},\n"
            "\\file{a4-lemmas}, \\file{a4b-slot-exact} and \\file{a5-review}.", tag=g)
    t = rep(t, "Prop.~\\ref{le:prop:family}(a)--(c); (d) & (a)--(c): via Thm.~\\ref{le:thm:slot}; (d): \\file{a4-lemmas/family_gaps.py}, \\file{pocket9.log}, \\file{s2max_check.log} (\\st{FLOAT}) & proof in text & ---\\\\",
            "Prop.~\\ref{le:prop:family}; Remark~\\ref{le:rem:familyd} & via Thm.~\\ref{le:thm:slot}; for the remark: \\file{a4-lemmas/family_gaps.py}, \\file{pocket9.log}, \\file{s2max_check.log} (numerical) & proof in text & ---\\\\", tag=g)
    t = rep(t, "\\file{vertexshelf_counterexample.py}, a1b \\file{relaxation_control.py} (\\st{FLOAT})",
            "\\file{vertexshelf_counterexample.py}, a1b \\file{relaxation_control.py} (numerical)", tag=g)
    t = rep(t, "proof in text (a4b Remark 5)", "proof in text (a4b)", tag=g)
    t = rep(t, "sharpness of $c$; rule-5 controls", "sharpness of $c$; controls", tag=g)
    t = rep(t, "none (human proofs in this manuscript) & second reader A5 (\\file{a5-review/STATE.md}); \\st{FLOAT} sanity:",
            "none (human proofs in this paper) & second reader A5 (\\file{a5-review/STATE.md}); numerical sanity checks:", tag=g)
    if r"\st{" in t:
        sys.exit("le_datatable leftover status")
    return t

HANDLERS = {
    "le_math.tex": do_le_math,
    "le_indep.tex": do_le_indep,
    "pk_main.tex": do_pk_main,
    "pk_burns.tex": do_pk_burns,
    "pk_scope.tex": do_pk_scope,
    "pk_repro.tex": do_pk_repro,
    "ch_main.tex": do_ch_main,
    "ch_numerics.tex": do_ch_numerics,
    "fo_setting.tex": do_fo_setting,
    "fo_octagon.tex": do_fo_octagon,
    "fo_e1word.tex": do_fo_e1word,
    "le_datatable.tex": do_le_datatable,
}


def main():
    only = sys.argv[1:] or list(HANDLERS)
    for name in only:
        src = (S1 / name).read_text(encoding="ascii")
        out = HANDLERS[name](src)
        (SRC / name).write_text(out, encoding="ascii")
        print(f"{name}: {len(src)} -> {len(out)} chars")
    for tag, n, s in LOG:
        print(f"  [{tag}] x{n}: {s}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
