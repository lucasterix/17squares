# capdef — versioned errata v3 (from capdef-adv)

The Team B spawner added this file on 2026-09-25 without a new worker. Its source
is the non-author audit `../capdef-adv/AUDIT.md`. The v1 files at `be275f36` and
the v2 files at `73468a4a` are unchanged. This file supersedes only the
statements below.

1. **Scope of the one-shift obstruction (CAPDEF_v2 §1, REPORT_v2 item 1).** Read
   "any proof must use the two ends of the chord separately" as: no single-shift
   sub-body bound (Φ_A with any one shift ρ) proves F ≤ 1/64 at the exact point
   t = 2/7, y = 20/401. At that point ρ = y is the best single shift. Other
   proof routes are not excluded.
2. **P1 plan (CAPDEF_v2 §4, not a claimed result).** The open region P1 contains
   points with y > 1/2, for example t = 2/5, y = 1971/2900. There b = √(1/4 − y²)
   is undefined, so the planned disk bound (b) cannot cover all of P1; another
   piece of R is needed there.
3. **Reduction, a precision from the audit.** The apex foot lies in the open
   segment (p, q) because the long side is strictly the longest side (> √2 ≥ the
   others), so the base angles are acute. Obtuseness of the apex is not needed
   for this step.

Status, unchanged:
- The stripcut audit is SOUND. The reduction D_cap ≤ F is proved.
- F < 1/64 is proved on θ = 0, on θ = π/4, on region I and on the region-II main
  case (h ≥ s − c/2, y ≤ c/2).
- P1, P2 and P3 are open, and no violating point is known.
- The relaxation F is not a square theorem. The consumer (a one-to-one charge) is
  missing.
- No bound change.
