# Gemeinsamer geometrischer Ausschluss verschiedener Projektionsrichtungen

**BEWIESEN.** Für gegenseitig disjunkte Einheitsquadrate in den angegebenen
Poseboxen liefert jeder vollständige Paarbeleg eine notwendige Ungleichung

    p(x_j−x_i)+q(y_j−y_i) ≥ b.

Ihre Gültigkeit folgt aus der vollständigen Prüfung aller acht möglichen
Seitentrennrichtungen wie in `RATIONALE_PROJEKTIONSRICHTUNGEN_BEWEIS.md`.
Zusätzlich gelten die vier rationalen Lageendpunkte jedes Mittelpunkts.
Alle diese Bedingungen beziehen sich auf dieselben x_i,y_i. Daher dürfen
auch Bedingungen unterschiedlicher rationaler Richtungen addiert werden.

Wähle endlich viele dieser bewiesenen Ungleichungen L_r(x,y) ≥ b_r
und beliebige rationale Multiplikatoren λ_r>0. Es folgt

    Σ λ_r L_r(x,y) ≥ B := Σ λ_r b_r.

Schreibe die linke Seite als Σ c_ia z_ia für die x/y-Koordinaten z_ia.
Auf den angegebenen geschlossenen Lageboxen ist diese Summe höchstens

    Q := Σ c_ia * (oberer Endpunkt bei c_ia≥0,
                  unterer Endpunkt bei c_ia<0).

Falls B−Q>0 rational nachgewiesen ist, existiert keine solche lokale
Teilpackung. Exaktes Verschwinden der Koeffizienten ist nicht erforderlich;
auch ein beliebig kleiner Rest wird mit seinen gültigen Lageendpunkten
vollständig berücksichtigt. Damit brauchen die numerisch gefundenen
Multiplikatoren keine behauptete exakte LP-Dualität. HiGHS liefert nur
Kandidaten; der eigentliche Beweis besteht aus den rational geprüften
Paarpolynomen, den positiven rationalen Multiplikatoren und B−Q>0.

Das lokale Format heißt `joint_rational_projection_farkas_collection_v1`.
Es speichert sämtliche verwendeten Zeilen, die acht Richtungsbelege jeder
Paarzeile, rationale Multiplikatoren und die strikt positive Widerspruchs-
reserve. Python und JS bauen die Koordinatenkoeffizienten und deren
Boxmaximum getrennt neu auf; JS prüft die rohen Paarpolynome.

Der Beweis verallgemeinert sich auf disjunkte Posegruppen durch ihre
äußeren Hüllen: Jedes ausgewählte Quadrat aus jeder Gruppe liegt in seiner
Hülle. Ein Ausschluss dieser Hüllen schließt sämtliche entsprechenden
Kombinationen aus. Für die Verwendung als Boolesche Klausel bleibt die
bereits bewiesene OR-Äquivalenz der Gruppenselektoren anwendbar.

Ein solcher lokaler Ausschluss alleine beweist keine vollständige
Belegungsüberdeckung, keinen Klassenprofilabschluss und keinen Baum-Replay.
