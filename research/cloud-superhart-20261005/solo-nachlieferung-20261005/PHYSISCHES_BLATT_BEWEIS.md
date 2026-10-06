# Physisches Blatt: Wandzahl-Profile eines gebundenen c=4-Knotens

Stand 05.10.2026 (F/schranke). Grundlage: `F/superhart/PHYSISCHE_PROFILE_BEWEIS.md` §1–§3 (nur gelesen). Die Fassung hier
verwendet für die Mid-Quadrate die **gebundene** Box `[6/5, T−6/5] × [0, 4/5]` selbst. Damit braucht sie den Eckabstandssatz
(`ECKENABSTAND_BEWEIS.md`, R = 1499/1000) nicht.

Bezeichnungen: `T = 4675530093604551/10¹⁵`, `D = 4/5`. Eine Packung von 17 abgeschlossenen Einheitsquadraten mit disjunkten
Innern in `[0, L]²`, `L ≤ T`, wird wie in den Klassenprofil-Prüfern auf Seite T gebracht: Zentren skaliert, Winkel gleich,
Quadrate wieder Seite 1. Zentren verschiedener Quadrate haben dann Abstand ≥ 1.

## 1. Voraussetzungen an den Knoten

Der gebundene Knoten N hat genau eine Klasse `corner` mit Zahl 4 und Box ⊆ `[0, D]²` und genau eine Klasse `mid` mit Zahl 5
und Box `[6/5, T−6/5] × [0, D]`. Die übrigen Klassen heißen `int…` und haben beliebige Boxen und Winkelketten.

Die gebundene Aussage einer Klasse lautet: Jedes ihrer Quadrate hat ein D4-Bild, dessen Zentrum in der Box liegt. Seine
Orientierung θ, genommen modulo 90° in (−45°, 45°], ist dabei ≥ 0, und `tan(θ/2)` liegt in der Kette.

## 2. Physische Stücke einer gebundenen Klasse (BEWIESEN)

Für ein Quadrat s und g ∈ D4 liegt `g(s)` genau dann im kanonischen Stück, wenn s im Stück `g⁻¹(Box, +)` liegt.
- Drehungen erhalten das Vorzeichen der Orientierung.
- Spiegelungen kehren es um.

Die physische Posemenge einer gebundenen Klasse ist daher die Vereinigung von acht Stücken: die vier gedrehten Boxen mit
Vorzeichen + und die vier gespiegelten mit Vorzeichen −. In `physical_frame_lp.images` stehen die gespiegelten Boxen als
`(T−x1, T−x0, y0, y1)` der gedrehten. Diese Vereinigung ist unter jeder gemeinsamen Isometrie aus D4 invariant.

## 3. Ecken und Wände (BEWIESEN)

**Ecken.** Ein Eckquadrat hat ein Bild mit Zentrum in `[1/2, D]²`, liegt also in einer der vier Eckzonen (Zentrum im
Abstand ≤ D von zwei angrenzenden Wänden). Eine Eckzone hat Durchmesser `(D−1/2)·√2 < 1` und enthält daher höchstens ein
Zentrum. Die vier Eckquadrate besetzen also die vier Eckzonen eineindeutig.

Die D4-Elemente, die eine Ecke auf die linke untere bringen, sind eine Drehung ρ und δρ, wobei δ die Diagonalspiegelung ist.
Die Box `[0, D]²` ist δ-invariant. Das physische Stück der Ecke i ist deshalb die Zone i mit beiden Vorzeichen.
Im Profil steht für Zone i das Bild von `[0, D]²` mit beiden Vorzeichen. Das ist eine **Obermenge** der möglichen
Zentren, nämlich von `[1/2, D]²` und der Box der Klasse `corner`. Eine Obermenge schwächt nur die Voraussetzung des
Zertifikats und ist daher zulässig.

**Mid-Quadrate.** Ein Mid-Quadrat hat ein Bild mit Zentrum `(x, y)`, `x ∈ [6/5, T−6/5]`, `y ≤ D`. Im physischen Rahmen hat
sein Zentrum also von genau einer Wand W einen Abstand ≤ D, von den beiden Nachbarwänden ≥ 6/5 > D und von der
Gegenwand ≥ T − D > D.
- Die D4-Elemente, die W auf die untere Wand bringen, sind eine Drehung ρ und σρ, mit σ: x ↦ T − x.
- Das physische Stück für W ist daher `ρ⁻¹(Box, +) ∪ (σρ)⁻¹(Box, +)`.
- Weil die Box σ-symmetrisch ist, ist das die gedrehte Wandbox mit beiden Vorzeichen.

**Wandkapazität** (superhart §1). Im geschlossenen Wandstreifen (Zentrumstiefe in `[1/2, D]`) haben zwei Zentren mit
Wandabstand ≤ 19/20 den quadratischen Abstand ≤ `(19/20)² + (3/10)² = 397/400 < 1`. Längs der Wand sortiert sind
Nachbarabstände also > 19/20.
- Fünf Zentren bräuchten mehr als 19/5 = 3,8. Verfügbar ist nur `T − 1 < 19/5`.
- Also liegen höchstens vier Quadrate im Streifen, darunter die zwei Eckquadrate dieser Wand.
- Damit hat jede Wand höchstens zwei Mid-Quadrate.

**Wandzahlen.** Die Wandzahlen `(m_B, m_R, m_T, m_L) ∈ {0, 1, 2}⁴` haben Summe 5; das sind 16 Vektoren. Die acht
Symmetrien des Quadrats wirken darauf als zyklische Verschiebungen und Umkehrungen. Jeder Vektor ist zu genau einem der
Vertreter `(2,1,1,1)`, `(2,2,1,0)`, `(2,1,2,0)` äquivalent; die Prüfer zählen das vollständig nach.

## 4. Das Profil P_c(N) und der Satz

Für den Vertreter c besteht P_c(N) aus folgenden physischen Klassen:
- je `int`-Klasse die acht Stücke aus §2 mit ihrer Zahl und Kette;
- vier Eckklassen mit Zahl 1, Zone i (Bild von `[0, D]²`, Obermenge nach §3), beide Vorzeichen, Kette der Klasse `corner`;
- je Wand W mit `c_W > 0` eine Klasse mit Zahl `c_W`, gedrehte Box `[6/5, T−6/5] × [0, D]`, beide Vorzeichen, Kette der
  Klasse `mid`.

**Satz.** Ist P_c(N) für alle drei Vertreter c durch ein physisches Profil-Zertifikat ausgeschlossen, das Python
(`tools/verify_physical_profile.py`) und JS (`code/verify_physical.js`) bestanden haben, dann enthält N keine Packung.

**Beweis.** Sei eine Packung von N gegeben.
1. Nach §3 hat sie Wandzahlen m mit `m_W ≤ 2`. Eine gemeinsame Isometrie g ∈ D4 bringt m auf einen Vertreter c.
2. Die Klassenaussagen von N sind D4-invariant (§2), also ist `g(Packung)` wieder eine Packung von N mit Wandzahlen c.
3. Nach §2 und §3 erfüllt `g(Packung)` das Profil P_c(N):
   - Jedes `int`-Quadrat liegt in einem seiner acht Stücke.
   - Jedes Eckquadrat liegt in seiner Zone.
   - Jedes Mid-Quadrat liegt im Stück seiner Wand.
   - Die Ketten bleiben gleich.
4. Das Zertifikat zeigt `Σ n_k Γ_k > Budget`:
   - Jedes einzelne Bild einer gültigen Bahn ist für sich eine gültige Ladungsregel (Punkt: Budget 1; gewichtete Schwelle:
     `floor(Σa/k)`; schneidende Masken: 1).
   - `Γ_k` ist das exakte Minimum der Ladung über die Stücke von k, mit dem Vorzeichen des Stücks (− über das Spiegelbild).
   - Die disjunkten Kerne der Quadrate trügen also mehr Ladung als das Budget erlaubt. Widerspruch. ∎

## 5. Prüfwege

- `tools/verify_physical_profile.py` (Python) und `code/verify_physical.js` (JS) prüfen dasselbe Zertifikat unabhängig. Der
  JS-Prüfer ist aus Kleddamags JS-Prüfer `code/verify_box.js` abgeleitet; geändert sind nur die Bildgewichte und die Stücke
  mit Vorzeichen.
- Validierung 05.10.: Ein gebundenes Zertifikat (`f9_c3_r.1.0_I0`), umgeschrieben in das physische Format mit einem Stück
  je Klasse, gibt in beiden Prüfern dieselben Klassenminima und denselben Überschuss (1 578 645 672) wie die gebundenen
  Prüfer. Mit zusätzlichen Spiegelstücken (Vorzeichen −) ändern sich die Minima nicht, wie es die D4-Invarianz der
  gebundenen Gewichte verlangt.
- Die Herleitung von P_c(N) aus den Klassen von N und die Vollständigkeit der Wandzahl-Vertreter prüft der Blattprüfer
  `tools/verify_physical_leaf.py` (Python) und `code/verify_physical_leaf.js` (JS) gesondert.
- Unabhängiges Audit 06.10.2026, nur c = 4 (Cloud-Sitzung, `claude/serene-goodall-2h2lgf`, results/AUDIT_PHYSISCHES_BLATT_2026-10-06.md):
  kein Fehler in Beweis und Prüfern. Umgesetzt wurden die Empfehlungen „Eckzonen als Obermenge benennen“ (§3, §4) und
  „L der Basis = LNAT in Python prüfen“ (`tools/verify_physical_profile.py`).
- Vorzeichen-Mutationstest 06.10.2026 (`analysis/physcert/sign_mutation_test.py`, Ergebnisse in `analysis/physcert/sign_test/`):
  - Aufbau: ein Punktbild mit Gewicht 1, Budget 1, eine Klasse mit Zahl 2 und einem Stück, Halbwinkel tan(θ/2) in
    [11/125, 13/125]. Der Punkt liegt im Kern jedes Quadrats der Box bei +θ und in keinem bei −θ (Ränder ≈ 0,03 nativ).
  - Ergebnis in Python und JS: A (Stück −, Punkt p) FAIL Γ = 0, B (+, p) PASS Γ = 1, C (−, gespiegelt) PASS Γ = 1,
    D (+, gespiegelt) FAIL Γ = 0.
  - Das Muster A = D ≠ B = C zeigt, dass Stücke mit Vorzeichen − als Orientierung −θ ausgewertet werden, wie es die
    Geometrie verlangt. Bei ignoriertem Vorzeichen wäre A = B.

<!-- §6 (Hug-Blatt, c = 3, h = 1) steht lokal in F/schranke und stammt von der Ursprungssitzung; nicht Teil dieser Nachlieferung. -->
