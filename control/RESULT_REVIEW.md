# Master relevance review for every new substantive team result

This is a standing instruction requested by the user on 24 September 2026.
At every active master progress/research review, assess new results for BOTH
mathematical validity and contribution to OPT. Persist the assessment and give
the user a plain-German explanation. The separately user-authorized watchdog
in `control/WATCHDOG.md` now triggers periodic delivery reviews; this policy
also applies to manual reviews.

Use `templates/MASTER_RESULT_REVIEW.md` inside the existing review package.
Keep the compact index in `control/RESULT_REVIEWS.json`. Do not commission
another reporting worker or require a duplicate proof report from a team.
Unchanged results are linked, not repeatedly re-audited. A changed conclusion
gets a new dated/versioned record referring to the previous review.

## Two independent axes

**Validity stage:** reported; triaged; independently audited candidate;
master accepted; inherited exact; disputed; refuted; inconclusive; planned.
Record what was actually checked. A second kernel is not an analytic audit,
and a committed positive audit is not master acceptance. 'Planned' has no
result. Correctness is not decided by majority votes or a numerical score.

**Contribution category:** use the following German labels when reporting.

| ID / user label | Requirement | Do not imply |
|---|---|---|
| breakthrough / Durchbruch | A rigorously admitted result changes the global situation: exact better packing refutes G, matching unrestricted bound, or a proved structural advance removes a major global obstruction with an explicit explanation of what remains | A promising numerical candidate, another convenient reformulation, or an unproved global bridge is already a breakthrough |
| global_bound / Schrankenfortschritt | Admitted strictly better unrestricted lower or upper bound, stated exactly and compared to the previous accepted one | Every decimal improvement is a breakthrough or determines the optimum |
| partial_theorem / Teilbeweis | A complete admitted theorem on a precisely stated restricted class or a proved substantive component of the global argument | The rest of the configuration space is covered |
| proof_ingredient / Fortschritt in Aufgabe X | A new proved lemma, necessary constraint, uniform subdomain result, or justified algorithmic mechanism tied to an explicit task; state its evidence stage | A necessary inequality alone excludes configurations or guarantees scalability |
| method_obstruction / Nachgewiesene Grenze eines Ansatzes | An exact counterexample/model witness or proved limitation, with the exact failed hypotheses/model and its verification | All stronger relaxations or all geometry in the family are impossible; failed search is a counterexample |
| verification / Absicherung | Independent audit, full replay, coverage/dependency reconciliation of an existing result | Newly discovered mathematical coverage |
| infrastructure / Technischer Fortschritt | Reproducibility, checker portability, packaging or execution repair | A changed bound or proof of a geometrical claim |
| no_demonstrated_gain / Kein belegter zusätzlicher Gewinn | Overlap, inconclusive attempt, null construction batch, equivalent reduction, or only a plan | Worthlessness or proof that the route can never work |

One record may have secondary contributions. For example, a new bound may also
be a breakthrough; an accepted alternative proof may currently add zero coverage
but supply a reusable mechanism. State both facts instead of forcing one score.
For an unaccepted result, list its potential category explicitly as conditional:
"Kandidat für einen Teilbeweis; Prüfung offen." Never promote the adjective
because the author or an internal adversary called it SOUND.

## Review sequence

1. Pin producer and relevant auditor commits; read changed mathematical content.
   A launch, receipt or merge is delivery information, not a theorem result.
2. Extract exact quantifiers: L range, square count, tilt count/thresholds,
   signs, centre domains, contacts, branches and dependencies. Check evidence
   availability. Separate claims when the file mixes different assertions.
3. Identify O1-O8 and P0-P8 in the decision plan. Explain the intended missing
   implication and why this result would help it. Check same-model feasible
   controls and basic consistency before expensive replays.
4. Compare with the UNION of relevant accepted scopes, not merely one weaker
   predecessor. If subsumption/novelty is unknown, say so. Candidate scopes are
   a separate comparison and cannot be silently treated as admitted facts.
5. Examine proof, code, arithmetic, complete coverage and objections as required
   by the claim. State performed versus inherited versus not yet performed
   checks. Low relevance can justify deferring admission, never weaker standards
   for a result actually admitted.
6. State before/after bounds and domains. A domain may be described by explicit
   predicates/boxes; coordinate volume and leaf/orbit counts are not global
   completion percentages. Explain whether k=7 was affected or only tested as
   a feasible control. Local results explicitly retain their global complement.
7. Decide: admit; bounded follow-up; repair exact objection; reuse without more
   compute; defer; stop mechanism with a reopening condition. Update the queue
   at the same checkpoint if the decision changes a team's next action.
8. Give a short German result card in the user update and index the full review.
   Lead with the most consequential mathematical change, including 'no new
   mathematical result' when only operations or verification changed.

## Minimum user-facing result card

**[Name] — [category], [validity stage].**
Previously / now: the exact new fact in plain language.
Contribution to OPT: which bound, class or missing implication changes.
Still open: the precise complement or unproved dependency.
Decision: the next bounded action or stop/reopening condition.

For several results use a compact comparison table, followed by details only
for significant gaps or changes. Distinguish 'global breakthrough' from
'breakthrough within task X'. If a classification changes after audit, explain
the reason and correct dependent status; retain the earlier record as history.

## Examples using the current baseline

- H16W105: accepted restricted partial theorem/global necessary angle condition;
  at least three widths >21/20 at L<=V. No scalar-bound improvement. Its recent
  master replay is additional verification, not another exclusion.
- SI20: accepted partial theorem closing one complete C14 orbit. It does not
  settle all C14, let alone the k>=4 complement.
- RDZB: candidate for a partial theorem; independent audit delivered, master
  integration pending. Exact additional scope must be compared on admission.
- GRID-DEFICIT: unaudited master draft for a proof ingredient. No r=2 uniform
  exclusion or globally available anchors are asserted.
- TLS launch: planned experiment, no new result yet. A k=7 feasible control
  passing is not evidence that the method constrains the k=7 complement.
- Exact sixteen-square controls: method obstruction only for exclusions whose
  actual hypotheses hold for those sixteen; not seventeen-square feasibility.
- SI20 Windows P10: reported path-key portability issue with source cause
  inspected, operational repair pending. No new theorem and no demonstrated
  geometrical contradiction of SI20.

No honest plan guarantees new mathematical knowledge from every pilot. An
inconclusive attempt is labelled inconclusive, and its resource decision is
recorded separately. The point is to avoid repeating it without new information.
