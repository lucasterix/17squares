# RR-20260927-131: theoretical quartic bit-time supplement admitted

27 September 2026. Baseline e2f15193acbf1ea7ec40e213f087be9ef2372c08.
No new released Team A/B delivery. This completes the retained master item
QUARTIC-BIT-TIME-AUDIT from RR069. Source Team B snapshot:
85a11540a99dd08e0c2e7547ada59d34fde9a0d7. Original theorem snapshot:
7779d0f26cb2f0a8c578b6d823f6617a53743751. Six original blobs are retained
without changes; their identities are in PROVENANCE.json.

**Absicherung; Fortschritt in Aufgabe FREE-SQUARE-Q4.** Der theoretische
Algorithmus zum Einfügen eines beweglichen Quadrats zwischen beliebig vielen
fest vorgegebenen rationalen Quadraten ist jetzt einschließlich seiner
polynomiellen Bitlaufzeit master-geprüft. Die vollständige geometrische
Entscheidung war bereits zugelassen; neu abgeschlossen ist die bislang offene
Komplexitätsprüfung. Keine neue Packungsklasse wird ausgeschlossen. Die
Aussage liefert weder einen praktischen Laufzeitwert noch einen Algorithmus,
der alle siebzehn Quadrate gleichzeitig optimal platziert.

## Checks performed and scope

The master read the complete BIT_COMPLEXITY.tex, W1/W2 repair and event-count
erratum, the load-bearing support-sector/Cramer reduction, the complete
independent bit-audit and its non-author finding check. The audit-check's
recorded working-copy hash matches the exact committed bit-audit bytes.
Source binding therefore does not silently substitute a later document.

ADMISSION.md reconstructs the entire qualitative implication: constant-local
coefficient expressions give O(B) bits; fixed-degree root separation and
Sturm/gcd-with-isolating-interval decisions give polynomial per-query cost;
O((m+1)^5) sign queries and O((m+1)^4 log(m+2)) root comparisons give polynomial
bit time. Endpoints, zero polynomials, isolated roots, contacts, m=0 and the
same degree-four witness field remain covered. The reduction is already
admitted, rather than a theorem-strength missing hypothesis.

W1 and W2 are essential and preserved. One additional wording qualification
is recorded: for normal variable-length inputs, polynomial input length follows
from m+1=O(N_input) and B<=N_input. The auditors' equality
N_input=Theta((m+1)B) would require padded common-width encoding. It is not
needed and does not invalidate the original theorem in m and B.

No symbolic/empirical enumeration, old Q4 geometric control, solver or prototype
run was repeated. The optional numeric constants and symbolic outputs are not
load-bearing for the admitted qualitative statement. They remain reported
supplements, not additional master-admitted exact bounds. No fresh citations
from the auditors' unverified bibliographic recollections are introduced.

## Relevance and decision (P0/P5/P8; O6/O7)

The one-body feasibility domain is unchanged from accepted FREE-SQUARE-Q4.
This is a reusable algorithmic complexity fact for other obstacle counts too,
not a new necessary condition on actual17-square packings. It removes an
internal proof-obligation backlog but does not establish a global obstacle
cover or a uniform useful consumer. The k=7 complement and scalar bounds
23099/5000 < s17 <= U are unchanged. WB95 remains the latest admitted packing
restriction; its proposed larger-angle extensions remain gated.

Admit BIT_COMPLEXITY.tex with W1/W2 in the theoretical scope of ADMISSION.md.
Close the retained QUARTIC-BIT-TIME-AUDIT item; do not recreate optional constant
or empirical-replay work without a named consumer needing it. B010 stays closed,
revision7 / queueB40, with a normal-intake citation update. A57 and A030/A031/B016
inputs, revisions and resource caps remain unchanged. No additional spawner,
worker, restart or interruption. Existing receipts remain A44/B35.

The next useful step for this family requires an actual fixed-obstacle consumer
or a proved uniform obstacle-domain reduction. The bit theorem alone does not
justify a new global scan. SI4, RDZB, CUT3 and construction gates are retained;
all unrelated pending/deferred work persists.
