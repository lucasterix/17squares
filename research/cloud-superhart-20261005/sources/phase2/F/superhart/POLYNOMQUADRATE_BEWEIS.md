# Gemeinsame Kontaktpolynome mit rationalen Quadratformen

## 1. Algebraischer Ausschluss — BEWIESEN

Die aktuell abgeleitete Kartenbox sei p=c+h, |h_i|<=r_i. Jede zulässige
Stellung erfüllt alle geometrisch notwendigen Zeilen P_l(p)>=0.
Für jede rationale affine Form

    L_j(h)=b_j+Sum_i v_ji h_i

gilt unabhängig von der Geometrie L_j(h)²>=0. Wähle beliebige rationale
nichtnegative Multiplikatoren lambda_l und eta_j. Dann ist

    Q(h)=Sum_l lambda_l P_l(c+h)+Sum_j eta_j L_j(h)² >= 0

auf jeder zulässigen Stellung. Zuerst werden alle Koeffizienten dieses
Polynoms rational addiert. Die gemeinsame Monomschranke aus
`POLYNOMSUMME_BEWEIS.md` liefert Q(h)<=B auf der gesamten Box.
Ist B<0, ist diese Karte ausgeschlossen.

Die Quadratpolynome werden **addiert**. Ihr ungeprüftes Abziehen wäre
kein gültiger Ausschluss. Der Nutzen entsteht, wenn die Addition
negative gemischte quadratische Terme algebraisch in negative Quadrate
verwandelt beziehungsweise vollständig auslöscht. Ein numerischer
Eigenvektor darf eine rationale affine Form vorschlagen; die Gültigkeit
verlangt weder die Richtigkeit dieses Eigenvektors noch einen behaupteten
Eigenwert. Entscheidend bleiben das tatsächliche rationale Quadrat und
die vollständig rational nachgerechnete gemeinsame obere Schranke.

## 2. Suche und spätere Zertifikatssemantik

Die HiGHS-Suche ergänzt die Multiplikatoren eta_j>=0 und normiert nur
die ursprünglichen geometrischen lambda_l mit Sum lambda_l=1.
Diese Normierung ist eine Suchkonvention. Die Monom-Hilfsvariablen
bleiben konvex und stückweise linear. Alle gelieferten Multiplikatoren
werden rational gerundet und der Wert B wird danach neu berechnet.

**OFFEN:** Der erste Diagnosepilot enthält noch keinen neuen
Kartenbaum-Blatttyp. Bei einem schließenden Zeugen sind die affine
Konstante und alle unterschiedlichen gültigen Variablenindizes samt
rationalen Koeffizienten vollständig zu speichern; beide unabhängigen
Prüfer müssen L_j und dessen Quadrat selbst konstruieren. Mitgelieferte
Polynomkoeffizienten sind keine geometrische Prämisse.

Ein lokaler Erfolg benötigt weiterhin die globale Überdeckung des
jeweiligen Testknotens. Ein einzelner ausgeschlossener Zensusbereich
ist kein Abschluss von G1.
