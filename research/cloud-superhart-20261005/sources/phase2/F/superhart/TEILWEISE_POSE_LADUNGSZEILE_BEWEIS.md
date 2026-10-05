# Globale Ladungszeile aus einer teilweise bepreisten Poseüberdeckung

**BEWIESEN.** Sei w ein gültiges nichtnegatives Regel-/Bahnengewicht mit
Packungsbudget M(w). Für jede ursprüngliche Klasse i sei Γ_i eine
vollständig geprüfte Ladungsuntergrenze. Die Klassen haben Anzahlen n_i.
Sei P eine beliebige Teilmenge einer gültigen endlichen Poseüberdeckung.
Für v∈P, Klasse i(v), sei g_v eine vollständig geprüfte Untergrenze der
Ladung jedes Klassenquadrats, dem Pose v zugewiesen wird. Setze

    Δ_v = max(0, g_v−Γ_(i(v))),
    R = M(w)−Σ_i n_i Γ_i.

Dann gilt für jede Packung und jede eindeutige zugehörige Posezuweisung

    Σ_(v∈P) Δ_v x_v ≤ R.

Dabei zählt x_v die Posebesetzung. Eine Binärvariable benötigt zusätzlich
Kapazität eins der Pose, etwa aus dem Zentrumsdurchmesser ihrer Lagekachel.
Der Ladungssatz selbst gilt auch mit ganzzahligen Besetzungszahlen.

Beweis: Ein Quadrat der Klasse i trägt stets mindestens Γ_i. Falls seine
gewählte Pose v∈P liegt, trägt es zugleich mindestens g_v und daher
mindestens Γ_i+max(0,g_v−Γ_i). Die eindeutige Posezuweisung verhindert
doppeltes Addieren der Zusatzladung. Summation über sämtliche Quadrate
liefert die linke Seite plus Σ n_i Γ_i als Ladungsuntergrenze. Die gültige
Budgetobergrenze ist M(w). Subtraktion ergibt den Satz.

Weder muss jede Pose bepreist sein noch müssen örtliche Slotgruppen
besetzt sein. Alle nicht bepreisten Posen behalten ihre ursprüngliche
Klassenuntergrenze. Negative Winkel dürfen bei der einzelnen
Ladungsauswertung per D4-Invarianz gespiegelt werden; die geometrische
Posezuweisung bleibt gemeinsam und unverändert. Mehrere solche Zeugen
liefern mehrere gleichzeitig notwendige lineare Zeilen, mit demselben
Posezählvektor, aber eigenen vollständig geprüften Klassenminima und
Budgets.

**Zertifikatsanforderung:** Rationales w und Budget; die ganzen
ursprünglichen Klassenminima; eindeutige Posebezeichner; unabhängige
rationale Herleitung sämtlicher positiven Stückuntergrenzen. Die
unbepreiste Ergänzung braucht keine neue geometrische Annahme. Die
Entdeckung eines Gewichts oder ein Float-LP-Status erfüllt diese
Prüfanforderung nicht.

**Implementierungsstand:** `common_pose_pool_pilot.py
--global-pose-charge` wendet diese Zeile derzeit mit vollständig
numerisch bepreisten Winkelketten an. Der Satz ist BEWIESEN; die
konkreten neuen Gewicht-/Posezeilen sind vor ihrem rationalen Replay
NUMERISCH. Ein gemeinsames unzulässiges LP müsste anschließend mit
rationalen Zeilen und einer rationalen Widerspruchskombination geprüft
werden. Eine mögliche notwendige Posebelegung ist keine tatsächliche
Packung.
