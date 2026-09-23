#!/usr/bin/env python3
"""closure-v2: build FIFTEEN_CORE_CLOSURE_v2.tex from the pinned original by listed,
asserted text replacements (documentary repairs only).

Input (read-only, never modified): teams/team-a/runs/20260923-01/closure-writeup/FIFTEEN_CORE_CLOSURE.tex
  sha256 must equal c3809c47c0e6132703a7ef85ad97545e11f6d33435f47eea7eb64e686ef89b68 (the bytes at 7bac6d4).
Output: FIFTEEN_CORE_CLOSURE_v2.tex next to this script.
Each replacement is (change id, old text, new text); old text must occur exactly once in the
original, and the replacements must not overlap. The change ids are those of CHANGES.md.
Run from the worktree root:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/closure-v2/make_v2.py
Expected last line: MAKE V2: OK (<n> replacements)
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ORIG = os.path.join(ROOT, 'teams/team-a/runs/20260923-01/closure-writeup/FIFTEEN_CORE_CLOSURE.tex')
PIN = 'c3809c47c0e6132703a7ef85ad97545e11f6d33435f47eea7eb64e686ef89b68'
OUT = os.path.join(HERE, 'FIFTEEN_CORE_CLOSURE_v2.tex')
V2DIR = r'\path{teams/team-a/runs/20260923-03/closure-v2/}'

R = []

# ---------------------------------------------------------------- V0 header
R.append(('V0', r"""\author{Team A, run 20260923-01, synthesis worker \texttt{closure-writeup}\\
Candidate claim \texttt{TEAM-A-R02-FIFTEEN} (not master-accepted)}
\date{23 September 2026}""",
r"""\author{Team A, run 20260923-01, synthesis worker \texttt{closure-writeup};\\
version~2 (documentary repairs only): run 20260923-03, worker \texttt{closure-v2}\\
Candidate claim \texttt{TEAM-A-R02-FIFTEEN} (not master-accepted)}
\date{23 September 2026 (version~2)}"""))

# ---------------------------------------------------------------- D4 wording
R.append(('D4', r"""Theorem~\ref{thm:main}. Three different Team A workers produced the proofs
with separate code. A non-author adversary""",
r"""Theorem~\ref{thm:main}. Three different Team A workers produced the proofs,
with separate producers and non-author verifiers. A non-author adversary"""))

# ---------------------------------------------------------------- V1 version note + D1 compile note
R.append(('V1', r"""survives. No \TeX{} engine was available: the source was checked structurally
by a script, not compiled.
""",
r"""survives. No \TeX{} engine was available: the source was checked structurally
by a script, not compiled. (Team~B compiled version~1 with pdflatex after
applying only repair D1 below and reported no errors and no undefined
references; this version~2 was again checked only structurally, by
\path{teams/team-a/runs/20260923-03/closure-v2/check_v2.py}.)

\medskip\noindent\textbf{Version~2.} This is a documentary revision of the pinned
version~1, \path{RUN/closure-writeup/FIFTEEN_CORE_CLOSURE.tex} (commit
\texttt{7bac6d4}, sha256 \texttt{c3809c47c0e61327\dots}), which is left unchanged.
It applies the text repairs T1--T4 and the repairs CERT-PROVENANCE and CONSTANTS
found by the non-author adversary of version~1 (\path{RUN/xaudit-closure-writeup/})
and by its resolvers, and the findings D1--D4 and F1 of Team~B's cross-audit
(\texttt{9bb200c}). The theorem statement, its domain, the constants, the
certificates and the proofs are unchanged, apart from the corrected wording
listed one change per line in
\path{teams/team-a/runs/20260923-03/closure-v2/CHANGES.md}. No label or status
is upgraded. Section~\ref{sec:audits} is the audit record.
"""))

# ---------------------------------------------------------------- CONSTANTS
R.append(('CONSTANTS-a', r"""The script
\path{RUN/closure-writeup/closure_constants.py} re-checks exactly, in 52 checks,
every constant of this setting and every elementary inequality used in the proof
sketches below. Margins quoted from audits, such as certificate minima and the
distances of witnesses from the relaxations, are the auditors' exact values and
are cited, not re-checked there.""",
r"""The script
\path{RUN/closure-writeup/closure_constants.py} checks the constants and the
numerical inequalities between them (52 checks). The series bounds, the
monotonicity of $\ell$, the chord profile and threshold, the poke identities, the
$G_{k\pm1}$ identities and the X-mode orderings are proved in
\path{RUN/resolve/xaudit-closure-writeup-fw5f0/REPORT.txt} and checked by its
\path{rs_constants.py} (228 checks). Margins quoted from audits, such as
certificate minima and the distances of witnesses from the relaxations, are the
auditors' exact values and are cited, not re-checked by these two scripts."""))

# ---------------------------------------------------------------- T1 (convention C2)
R.append(('T1-a', r"""$\ell\cap\intr Q$, possibly empty. A supporting line has an empty chord. Chord
lengths of a fixed square vary continuously along parallel lines.""",
r"""$\ell\cap\intr Q$, possibly empty. A supporting line has an empty chord. Along a
family of parallel lines the chord length of a fixed square is lower
semicontinuous: a compact subsegment of the open chord on one line stays in
$\intr Q$ on all nearby lines. It is not continuous in general: for $Q=[0,1]^2$
(which may be one of the two remaining squares) the vertical chord has length $1$
for $0<x<1$ and is empty at $x=1$. Continuity is used only near a strict poke
(Section~\ref{sec:routeI}), where the nearby lines cross exactly the two edges at
the extreme vertex, so that the chord endpoints are affine in the position of the
line."""))

# ---------------------------------------------------------------- D1 (compile fix)
R.append(('D1', r"""\begin{lemma}[lem:gaps, with the master's repair $E\subset[0,L]$]\label{lem:gaps}""",
r"""\begin{lemma}[lem:gaps, with the master's repair {$E\subset[0,L]$}]\label{lem:gaps}"""))

# ---------------------------------------------------------------- R update (audit-shared-deps)
R.append(('AUD-a', r"""A dedicated fresh audit
(\path{RUN/audit-shared-deps/}, wave~4) was still running when this document was
written; its verdict is not used here.""",
r"""The dedicated fresh
common-mode audit \path{RUN/audit-shared-deps/} (wave~4, \texttt{7bac6d4}) was
still running when version~1 was written. It has since found the derivation
packing $\Rightarrow$ R SOUND, together with every other shared input
(Section~\ref{sec:audits})."""))

# ---------------------------------------------------------------- T1 (Prop R sketch)
R.append(('T1-b', r"""The atoms hold at every point of the
open pieces, not only at generic phases: a violation of a pinned condition is
an open set and would contain a generic probe, and the sum budgets pass to limits
by continuity of chord lengths.""",
r"""The atoms hold at every point of the
open pieces, not only at generic phases. A violation of a gap atom (a chord of
$Q_j$ meeting the open set $B$) happens on an open set of lines. So does a
violation of a sum atom, because chord length is lower semicontinuous
(Convention~(C2)) and a sum of lower semicontinuous functions is lower
semicontinuous. Either violation would therefore happen on a generic probe, which
is excluded. Continuity of chord lengths is not used here."""))

# ---------------------------------------------------------------- F1 pointer in STRUCT record
R.append(('F1-a', r"""STRUCT is a \emph{candidate} and is not master-accepted.
Every conclusion that uses it is labelled CONDITIONAL.""",
r"""STRUCT is a \emph{candidate} and is not master-accepted.
Every conclusion that uses it is labelled CONDITIONAL. Team~B's cross-audit
finding F1 on the parts of STRUCT that Route~I uses is recorded in
Remark~\ref{rem:F1}; it changes no label."""))

# ---------------------------------------------------------------- T1 (strict-poke continuity, side disjunction)
R.append(('T1-c', r"""The windows are closed and pairwise
separated and chords vary continuously, so the limit chord lies in one $H_m$.""",
r"""The windows are closed and pairwise
separated, and near a strict poke the chord endpoints vary continuously (they are
affine in the position of the line, which crosses the same two edges), so the
limit chord lies in one $H_m$."""))

# ---------------------------------------------------------------- T3 (psum)
R.append(('T3', r"""$p_1K_2+p_2K_1\le\gamma K_1K_2$. On that line there are four near-axis chords of
length at least $1$, so $p_1/K_1+p_2/K_2\le\gamma$; a non-positive poke makes its
own term non-positive.""",
r"""$p_1K_2+p_2K_1\le\gamma K_1K_2$. On every line just outside the end (in the
adjacent part of $X_4$; in R-mode, in the adjacent full piece) there are four
near-axis chords of length at least $1$, so the chords of $Q_1,Q_2$ there have
total length at most $\gamma$. As the line tends to the end, the chord of a
strictly poking square tends to $p_j/K_j$, which gives
$p_1/K_1+p_2/K_2\le\gamma$; a non-positive poke makes its own term
non-positive."""))

# ---------------------------------------------------------------- Team B + certs_R provenance in Route I
R.append(('PROV-I', r"""\texttt{certs\_R} is kept out of Git (Appendix~\ref{app:hashes}).""",
r"""\texttt{certs\_R} is kept out of Git (Appendix~\ref{app:hashes}); its 38 files are
pinned by SHA-256 in \path{RUN/LARGE_CERT_MANIFEST.json}.

\medskip\noindent\textbf{Cross-team audit of Route~I} (Team~B,
\texttt{9bb200c}; Section~\ref{sec:audits}). Team~B re-derived the route and
found both modes SOUND. Its own exact kernel replayed the committed X-mode
certificates, and it regenerated the R-mode certificates from the committed
\texttt{jx\_tile.py} and verified them with the same kernel, with the counts
stated in Theorems~\ref{thm:JX} and~\ref{thm:JXR}. For each of the 36 R-mode
certificate files, the canonical digest of Team~B's regenerated file (its
records with the timing field \texttt{secs} removed) equals that of Team~A's
pinned local file (\path{teams/team-a/runs/20260923-03/closure-v2/canonical_compare.py},
information on provenance, not a proof)."""))

# ---------------------------------------------------------------- C2 near-miss resolver
R.append(('AUD-b', r"""It is
not load-bearing, and a resolver is assigned in wave~4.""",
r"""It is
not load-bearing. The resolver \path{RUN/resolve/xaudit-joint-lp-decide-f0/}
(\texttt{7bac6d4}) repaired the wording: the near-miss is an exact configuration
that violates R and is not in the class const11, so it says nothing about the
feasibility of R; Theorem~J is unaffected."""))

# ---------------------------------------------------------------- CERT-PROVENANCE Route II
R.append(('PROV-II', r"""All three certificate directories of this route are
kept out of Git (Appendix~\ref{app:hashes}).""",
r"""All three certificate directories of this route are
kept out of Git (Appendix~\ref{app:hashes}). Their 24 files are pinned by full
SHA-256 in \path{RUN/LARGE_CERT_MANIFEST.json}; the adversary of Route~II had pinned
only two short hash prefixes. The non-author, hash-pinned replay
\path{RUN/closeout/pin-route2/} (\texttt{061367e}) found all 24 files equal to the
manifest and ran the adversary's unmodified \texttt{xv\_verify.py} on each
certificate stream of exactly these bytes: the six classes of \path{certs/} are
COMPLETE with 3,086,627 Farkas leaves in total, the five classes of
\path{certs_full/} are COMPLETE with 2,756,014 leaves, and \path{certs_patch/}
const11 is INCOMPLETE with 230 uncovered boxes, as stated above."""))

# ---------------------------------------------------------------- T4 (Lemma 7)
R.append(('T4', r"""\textbf{Lemma 7} (inner and outer
squares): a box of square parameters contains, and is contained in, explicit
concentric squares of half side $\frac12\mp m$, where""",
r"""\textbf{Lemma 7} (inner and outer
squares): every square whose parameters lie in a box contains an explicit inner
square of half side $\frac12-m$ and is contained in an explicit outer square of
half side $\frac12+m$, the two being concentric, where"""))

# ---------------------------------------------------------------- CERT-PROVENANCE Route III
R.append(('PROV-III', r"""The totals are
3,206,184 and 16,750,399, and every adversary record is clean.""",
r"""The totals are
3,206,184 and 16,750,399, and every adversary record is clean.
The non-author, hash-pinned replay \path{RUN/closeout/pin-route3/}
(\texttt{061367e}) closes the remaining provenance gap. All 41 certificate files
of \path{cert2/} carry full SHA-256 pins and equal their blobs at \texttt{7bac6d4},
and the adversary's kernel (\texttt{xk.py} and \texttt{xverify.py}, byte-identical
to the adversary's own pins) re-proved every leaf of exactly these bytes: $r=1$
(B1) VALID with 1,236 tasks and 3,206,184 leaves, and $r=0$ (B0) VALID with 7,267
tasks and 16,750,399 leaves, with 0 repairs, 0 failures and complete trees. The
negative control \path{ctl_r0_nojb} fails the tree check, as it must."""))

# ---------------------------------------------------------------- T2 (breaking pairs)
R.append(('T2', r"""The pairs of failures
that break every route are therefore $\{$SC1, STRUCT$\}$, $\{$SC1, R$\}$, $\{$SC1,
T1$\}$, $\{$SC1, a step of Route~I's analysis$\}$ and $\{$SC1, the X-mode
certificates$\}$.""",
r"""R is a single-survivor
dependency as well: if it fails, only Route~III survives. The pairs of non-shared
failures that break every route are therefore exactly these eight:
$\{$SC1, STRUCT$\}$, $\{$SC1, R$\}$, $\{$SC1, T1$\}$, $\{$SC1, a step of Route~I's
analysis$\}$, $\{$SC1, the X-mode certificates$\}$, $\{$R, AH1$\}$, $\{$R, CF1$\}$
and $\{$R, a step of Route~III's own lemmas or certificates$\}$."""))

# ---------------------------------------------------------------- F1 remark (after the reading list)
R.append(('F1-b', r"""arise from it.
\end{enumerate}
""",
r"""arise from it.
\end{enumerate}

\begin{remark}[Team~B finding F1, for the master's decision]\label{rem:F1}
Team~B's cross-audit (\texttt{9bb200c}, \S3.5 and \S7) finds that Route~I in
X-mode depends on STRUCT only through W1--W5, (Pin) and the X-lines
(Lemma~\ref{lem:W} and the paragraph after it). Team~B re-derived these from
TKPG and the separating-axis theorem alone; Route~I uses neither X(5), nor
Corollary~K, nor STRUCT's Proposition~G. Team~B therefore suggests that the
master may narrow the condition of Theorem~\ref{thm:JX} from ``CONDITIONAL on
TEAM-A-R01-STRUCT'' to ``CONDITIONAL on W1--W5 of STRUCT''. This is recorded as
the cross-auditor's finding, for the master's decision. It is not adopted here:
every label of this document, including the CONDITIONAL label of Route~I-X and
item~2 above, is unchanged.
\end{remark}
"""))

# ---------------------------------------------------------------- status of unused conditional results
R.append(('STAT', r"""master-accepted) and MP6/MP7 (unaudited) keep their current statuses.""",
r"""master-accepted) and MP6/MP7 (unaudited when version~1 was written; since audited
SOUND by Team~A in \path{RUN/mp-audit-analytic/}, \texttt{8a8f82d}, and likewise not
master-accepted) keep their current statuses."""))

# ---------------------------------------------------------------- pending bullet
R.append(('AUD-c', r"""\item \textbf{Pending at the time of writing.} The wave-4 common-mode audit
\path{RUN/audit-shared-deps/}, the wave-4 falsification search
\path{RUN/fifteen-core-sanity/}, the wave-4 resolver of the C2-near-miss wording
GAP, and this document's own non-author adversary.""",
r"""\item \textbf{Items pending when version~1 was written.} All four have
reported (Section~\ref{sec:audits}): the common-mode audit
\path{RUN/audit-shared-deps/} (every shared input SOUND); the falsification search
\path{RUN/fifteen-core-sanity/} (no class packing found at $L\le V$, a HEURISTIC
result; it proves only that the class threshold is at most $4+1/\sqrt2$); the
resolver \path{RUN/resolve/xaudit-joint-lp-decide-f0/} of the C2-near-miss wording
GAP (wording repaired, Theorem~J unaffected); and the non-author adversary
\path{RUN/xaudit-closure-writeup/} of version~1 (statement SOUND; its repairs are
applied in version~2). Master review is pending."""))

# ---------------------------------------------------------------- new audit section, before Reproduction
AUDIT_SECTION = r"""\section{Audit record}\label{sec:audits}

This section is new in version~2. It lists every audit of the theorem, of its
routes and of this document, with its verdict and commit. Commits \texttt{c6f8e6f}
and \texttt{7bac6d4} are Team~A's; \texttt{061367e} holds the pinned replays and
the CONSTANTS resolver; \texttt{9bb200c} is Team~B's cross-audit, whose
\texttt{AUDIT.md} is unchanged at \texttt{ac19a81}. No audit is a master
acceptance.

\subsection{Team~A non-author adversaries}
\begin{itemize}
\item \path{RUN/xaudit-joint-x-decide/} (\texttt{c6f8e6f}), Route~I: JX, JX-R,
JX-PROPG, JX-SPRIME and JX-CONTROLS SOUND; notes N1--N3 not load-bearing
(Section~\ref{sec:routeI}).
\item \path{RUN/xaudit-joint-lp-decide/} (\texttt{c6f8e6f}), Route~II: JB-COVER,
JB-TILE-WEAK (Theorem~J), JB-TILE-STRONG5, JB-COR and RUN01-W-BUG SOUND; one
wording GAP (C2 near-miss), repaired by \path{RUN/resolve/xaudit-joint-lp-decide-f0/}
(\texttt{7bac6d4}); Theorem~J unaffected.
\item \path{RUN/xaudit-core-plus-x/} (\texttt{c6f8e6f}), Route~III: CORE-FACTS,
CORE-CORNER, Lemmas 6$^*$ and 7, B1, B0 and Corollary~B SOUND; objection O1
(child-link check) repaired in the adversary's \texttt{xverify.py}.
\item \path{RUN/xaudit-closure-writeup/} (\texttt{7bac6d4}), adversary of
version~1 of this document: TEAM-A-R02-FIFTEEN SOUND relative to its named
inputs (own derivation and own fourth exact kernel for Route~I in both modes);
Route~I-X SOUND, CONDITIONAL on TEAM-A-R01-STRUCT; E1 and $s'$ controls SOUND;
CERT-PROVENANCE GAP (closed by the pinned replays below); CONSTANTS GAP (resolved
by \path{RUN/resolve/xaudit-closure-writeup-fw5f0/}, \texttt{061367e}: an
overclaim about what a script checks, every inequality true, 228 exact checks);
text repairs T1--T4, applied in version~2. It replayed Routes~II and III only
through sources, reports and hashes, not with its own code.
\item \path{RUN/audit-shared-deps/} (\texttt{7bac6d4}), common-mode audit of the
inputs shared by the routes (container enlargement and transposition, TKPG, the
two thin constants, packing $\Rightarrow$ R, typing, T1, the boundary columns,
the component lemma, both class lists, the window-limit rows and poke sums, SAT,
AH1, CF1, the SC1 interface and the artifact versions): all SOUND, no unresolved
objection.
\item Earlier fresh audits of the inputs, cited in the sections above:
\path{RUN/chain-audit-tkpg-ta1/} and \path{RUN/sc1-audit/} (\texttt{f505750}),
\path{RUN/adversary-struct/} with its resolver (\texttt{8a8f82d}), and
\path{RUN/verify-x5-repair/} (\texttt{f505750}).
\end{itemize}

\subsection{Hash-pinned certificate replays (CERT-PROVENANCE)}
The reference for each certificate set, and the non-author replay tied to its
bytes, are as follows.
\begin{center}\small
\begin{tabular}{@{}p{3.6cm}p{4.9cm}p{6.2cm}@{}}
\toprule
set (files) & pinned by & non-author replay of these bytes\\
\midrule
\path{joint-x-decide/certs} (38) & Git \texttt{c6f8e6f}; adversary's full SHA-256 (36 files) & \texttt{ax\_verify.py}; \texttt{xc\_jx\_verify.py}; Team~B's \texttt{xa\_check.py} (36/36 hashes equal Appendix~\ref{app:hashes})\\
\path{joint-x-decide/certs_alt} (38) & Git \texttt{c6f8e6f}; adversary's full SHA-256 (36) & \texttt{ax\_verify.py}; \texttt{xc\_jx\_verify.py}; Team~B (information only)\\
\path{joint-x-decide/certs_R} (38, local) & manifest; adversary's full SHA-256 (36) & \texttt{ax\_verify.py}; \texttt{xc\_jx\_verify.py}; Team~B's regeneration, canonical digests equal 36/36\\
\path{joint-lp-decide/certs}, \path{certs_full}, \path{certs_patch} (12, 10, 2; local) & manifest; full SHA-256 in \path{RUN/closeout/pin-route2/} & \path{RUN/closeout/pin-route2/} with the adversary's \texttt{xv\_verify.py}: 6/6 and 5/5 COMPLETE, patch INCOMPLETE as stated\\
\path{core-plus-x/cert2} (14, 18, 9) & Git \texttt{c6f8e6f} and \texttt{7bac6d4}; full SHA-256 in \path{RUN/closeout/pin-route3/} & \path{RUN/closeout/pin-route3/} with the adversary's \texttt{xk.py}/\texttt{xverify.py}: B1 and B0 VALID; control fails as it must\\
SC1 \path{family-B} (16) & master's \texttt{SHA256SUMS}; Git \texttt{c317736} & \path{RUN/sc1-audit/} own verifier, 16,120/16,120 leaves\\
\bottomrule
\end{tabular}
\end{center}
These replays establish reproducibility on pinned bytes. A second execution of a
verifier is not an independent analytic audit; the analytic audits are those
listed in the other subsections.

\subsection{Cross-team audit (Team~B)}
Team~B's worker \texttt{xaudit-a-fifteen} (producer commit \texttt{9bb200c}; its
\texttt{AUDIT.md} is unchanged at \texttt{ac19a81}) reviewed Team~A commit
\texttt{3952f75}, where version~1 of this document has the same bytes as at
\texttt{7bac6d4}. It audited Route~I in full depth, re-deriving TKPG, the TA1
steps, packing $\Rightarrow$ R in the part used, T1 and the boundary columns,
W1--W5, the component tables and every row, with its own exact kernel
\texttt{xa\_check.py}: X-mode 36/36 classes, 20,716 Farkas and 128 empty leaf
pairs, 755,924 Farkas leaves; R-mode regenerated from the committed scripts,
60,230 Farkas, 128 empty and 920 SC1 leaf pairs, 2,494,612 Farkas leaves; $s'$
756,004 Farkas leaves (information only); 15/15 tamper tests; 8,400 exact
geometry tests. Verdicts:
\begin{itemize}
\item TEAM-A-R02-JX (Route~I, X-mode): SOUND; finding F1 (Remark~\ref{rem:F1}).
\item TEAM-A-R02-JX-R (Route~I, R-mode): SOUND, with SC1 on 920 leaf pairs.
\item TEAM-A-R02-FIFTEEN (the statement): SOUND on the Route~I evidence.
\item This document (version~1): SOUND-WITH-REPAIR, with documentary repairs
D1--D4 only, applied in version~2.
\item E1 negative control: SOUND.
\item Routes~II and III were \emph{not} audited by Team~B, and SC1 was not
re-audited by Team~B.
\end{itemize}

\subsection{Findings and their disposition in version~2}
\begin{center}\small
\begin{tabular}{@{}p{2.3cm}p{3.2cm}p{9.2cm}@{}}
\toprule
finding & source & disposition\\
\midrule
T1 & \texttt{xaudit-closure-writeup} & false continuity sentence replaced by lower semicontinuity in (C2) and in the proof of Proposition~\ref{prop:R}; continuity kept only at strict pokes\\
T2 & \texttt{xaudit-closure-writeup} & list of breaking pairs completed to eight (Section~\ref{sec:robust}, item~2)\\
T3 & \texttt{xaudit-closure-writeup} & psum: limit from lines just outside the end\\
T4 & \texttt{xaudit-closure-writeup} & Lemma~7 sentence corrected (inner square inside, outer square outside)\\
CERT-PROVENANCE & \texttt{xaudit-closure-writeup} & pinned replays cited (Routes~II, III); per-set table above; appendix wording narrowed\\
CONSTANTS & \texttt{xaudit-closure-writeup}; resolver & resolver's replacement text; \texttt{rs\_constants.py} added to the reproduction\\
D1 & Team~B & optional argument of Lemma~\ref{lem:gaps} braced; no other nested bracket found\\
D2 & Team~B & T1--T4 applied\\
D3 & Team~B & \path{claim_v2.json} with producer commit \texttt{7bac6d4} and every audit\\
D4 & Team~B & ``separate producers and non-author verifiers''\\
F1 & Team~B & Remark~\ref{rem:F1}; no label changed\\
\bottomrule
\end{tabular}
\end{center}

\subsection{What version~2 does not change}
The theorem, its domain and its label are those of version~1. Route~I-X is still
CONDITIONAL on the candidate TEAM-A-R01-STRUCT; SC1, TKPG and the TA1 steps keep
their inherited-audited status; RP3/RP4, MP6/MP7 and CM9 (each Team-A-audited
SOUND, none master-accepted) are not used. The claim is not master-accepted.
Version~2 itself has not yet been checked by a non-author. It is not a lower
bound for $s_{17}$: the recorded bound remains $73/16$, E1 at $U<V$ lies outside
the class, and G is unresolved.

"""
R.append(('AUD-d', r"""\section{Reproduction}\label{sec:repro}""",
          AUDIT_SECTION + r"""\section{Reproduction}\label{sec:repro}"""))

# ---------------------------------------------------------------- CONSTANTS replay item 2
R.append(('CONSTANTS-b', r"""\item Constants: \texttt{python3 RUN/closure-writeup/closure\_constants.py}.
Expected: \texttt{ALL PASS (52 checks)}.""",
r"""\item Constants: \texttt{python3 RUN/closure-writeup/closure\_constants.py}.
Expected: \texttt{ALL PASS (52 checks)}. Then
\texttt{python3 RUN/resolve/xaudit-closure-writeup-fw5f0/rs\_constants.py}.
Expected last line: \texttt{RS-CONSTANTS PASS (228 checks)}. It reads version~1
of this document for the printed fractions and writes only
\path{out/rs_constants.json} next to itself."""))

# ---------------------------------------------------------------- pinned replays in reproduction list
R.append(('PROV-R', r"""\item Route I: see the replay paragraph of Section~\ref{sec:routeI}. Route II:
Section~\ref{sec:routeII}. Route III: Section~\ref{sec:routeIII}.
\end{enumerate}""",
r"""\item Route I: see the replay paragraph of Section~\ref{sec:routeI}. Route II:
Section~\ref{sec:routeII}. Route III: Section~\ref{sec:routeIII}.
\item Pinned replays (version~2). Route~II: in \path{RUN/closeout/pin-route2/},
\texttt{python3 pin\_replay.py 4} and \texttt{python3 compare\_prior.py}
(expected last line \texttt{ALL IDENTICAL}). Route~III: in
\path{RUN/closeout/pin-route3/}, \texttt{PROCS=5 bash run\_all.sh r1\_jb r0\_jb ctl\_r0\_nojb},
then \texttt{python3 pin\_aggregate.py} (expected \texttt{PINNED REPLAY ALL OK});
\texttt{pin\_hashes.py} is run from the repository root (expected
\texttt{PIN\_HASHES OK}). Route~I, R-mode provenance:
\texttt{python3 teams/team-a/runs/20260923-03/closure-v2/canonical\_compare.py}
(expected \texttt{CANONICAL COMPARE: PASS}). Team~B's replay commands are in
\S10 of its \texttt{AUDIT.md} at \texttt{9bb200c}.
\end{enumerate}"""))

# ---------------------------------------------------------------- r=0 replay note
R.append(('PROV-III-b', r"""The $r=0$ replay
was stopped to free shared CPU; it is covered by the adversary's replay and by
\path{RUN/closure-writeup/cert2_consistency.py}.""",
r"""The $r=0$ replay
was stopped to free shared CPU; it is covered by the adversary's replay, by
\path{RUN/closure-writeup/cert2_consistency.py} and, since version~2, by the
hash-pinned replay \path{RUN/closeout/pin-route3/}."""))

# ---------------------------------------------------------------- appendix wording (CERT-PROVENANCE)
R.append(('PROV-A', r"""blobs at \texttt{c6f8e6f}, and the hashes pinned by the three non-author adversaries.""",
r"""blobs at \texttt{c6f8e6f}, and the hashes pinned by the non-author adversaries where such
pins exist (full SHA-256 pins exist for Route~I only; Routes~II and III are pinned by the
replays of Section~\ref{sec:audits})."""))


def main():
    b = open(ORIG, 'rb').read()
    h = hashlib.sha256(b).hexdigest()
    assert h == PIN, 'pinned original changed: ' + h
    t = b.decode('utf-8')
    spans = []
    for cid, old, new in R:
        n = t.count(old)
        assert n == 1, f'{cid}: old text occurs {n} times'
        i = t.index(old)
        spans.append((i, i + len(old), cid, new))
    spans.sort()
    for a, b2 in zip(spans, spans[1:]):
        assert a[1] <= b2[0], f'overlap {a[2]} {b2[2]}'
    out = []
    pos = 0
    for i, j, cid, new in spans:
        out.append(t[pos:i])
        out.append(new)
        pos = j
    out.append(t[pos:])
    v2 = ''.join(out)
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(v2)
    # line numbers in the original for CHANGES.md
    for i, j, cid, _ in spans:
        l0 = t.count('\n', 0, i) + 1
        l1 = t.count('\n', 0, j - 1) + 1
        print(f'{cid}: original lines {l0}-{l1}')
    print('v2 sha256', hashlib.sha256(v2.encode()).hexdigest())
    print(f'MAKE V2: OK ({len(R)} replacements)')


if __name__ == '__main__':
    sys.exit(main())
