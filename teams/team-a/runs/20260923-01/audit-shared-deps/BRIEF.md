# Brief — audit-shared-deps (common-mode dependencies of the three closure routes)

The three fifteen-core routes (`joint-x-decide`, `joint-lp-decide`, `core-plus-x`
at `c6f8e6f`) share some inputs. A defect in a shared input would break
several routes at once. TKPG, TA1 and SC1 were re-audited in wave 2
(`chain-audit-tkpg-ta1/`, `sc1-audit/`). Identify and audit the REST.

1. From each route's own documents (JX.md, JOINT_BUDGET.md, CORE_PLUS.md, and
   their RESULT.md files), list every external result used: the derivation
   packing ⇒ R (`archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-C/REPORT.md` §1, `archive/packing17_proof_7pc6f5x7/responses/r3_20260922/xaudit-family-C/REPORT.md` §1),
   the type reduction T1-T3, domination (xaudit-C F3), the boundary-column
   lemma, the component lemma, anisotropic hitting (AH1), connected
   footprints (CF1), `lem:overlap`, `cor:pin`, and any others. Tabulate which
   routes use each one.
2. For every shared input NOT freshly audited in this run, audit it now:
   re-derive it from PROBLEM.tex and TOKEN_STRUCTURE.tex yourself, with a
   verdict SOUND / REPAIRABLE / FAILED and exact checks (Fraction). The main
   targets are the derivation packing ⇒ R, T1-T3 with domination, and the
   boundary-column lemma.
3. Check that each route's version of a shared input matches what that input
   proves (same scale s, same conventions, same regime), for example that
   JX's 36-class reduction and joint-lp's six classes are each justified.
4. Verdict on common-mode risk: which single defect would break two or three
   routes at once, and is it now excluded?
