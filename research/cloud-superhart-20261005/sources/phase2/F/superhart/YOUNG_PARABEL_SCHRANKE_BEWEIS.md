# BEWIESEN: rationale Young-/Parabelobergrenze einer Polynomkombination

Alle verwendeten notwendigen geometrischen Polynome p_j sind in einer
hypothetischen Packung nichtnegativ. Für rationale w_j≥0 gilt daher auch
P=Σ w_j p_j≥0. Um einen Kasten auszuschließen, genügt eine strikt negative
Obergrenze von P auf seinem gesamten abgeschlossenen Kasten.

Schreibe z_i für die Abweichung von der Kartenmitte, |z_i|≤r_i, und addiere
zuerst die vollständigen, exakt verschobenen Polynome:

    P = C + Σ (a_i z_i+b_i z_i²) + Σ_{i<j} d_ij z_i z_j + R(z).

R enthält sämtliche Monome höheren Gesamtgrades. Für r_i,r_j>0 liefert
das nichtnegative Quadrat (sqrt(r_j/r_i) z_i ∓ sqrt(r_i/r_j) z_j)² die
rationale Young-Abschätzung

    d_ij z_i z_j ≤ |d_ij|/2 · ((r_j/r_i)z_i²+(r_i/r_j)z_j²).

Die Quadratwurzel dient nur dieser Herleitung; der Prüfer verwendet
ausschließlich die rationalen rechten Koeffizienten. Bei einem Radius null
ist das Kreuzmonom identisch null. Addiere diese Koeffizienten zu b_i und
nenne die Ergebnisse B_i. Dann gilt im gesamten Kasten

    P ≤ C + Σ (a_i z_i+B_i z_i²) + R(z).

Das Maximum der einzelnen Parabel auf [−r_i,r_i] ist exakt bestimmbar:
Bei B_i<0 und −a_i/(2B_i) im Intervall ist es −a_i²/(4B_i).
In allen anderen Fällen ist es B_i r_i²+|a_i|r_i. Das gilt auch bei
Radius null. Die restlichen Monome werden separat durch ihre vollständigen
Intervallhüllen eingeschlossen; gerade Potenzen liegen in [0,r_i^k],
ungerade in [−r_i^k,r_i^k]. Das Produkt wird mit sämtlichen Endprodukten
eingeschlossen. Die Summe dieser rationalen oberen Werte und der
Parabelmaxima ist eine gültige Obergrenze von P.

Die neue lokale Abschlussmethode `young_quadratic_v1` ist nur für
`local_closed`-Blätter zulässig. Sie speichert die vollständige
Multiplikatorenfolge und den rationalen oberen Wert. Beide Prüfer bauen
die geometrischen Polynome aus Wand-, Trenn- und ausdrücklich gültigen
Kontaktbedingungen selbst neu auf, verschieben sie zur jeweiligen
Teilboxmitte und berechnen den Wert unabhängig. Abschluss erfordert den
gespeicherten Wert exakt gleich der Rekonstruktion und strikt kleiner null.
Es werden keine neuen geometrischen Ungleichungen vorausgesetzt.

Die HiGHS-Multiplikatorsuche und ihre Parabelstützschnitte sind lediglich
Suchhilfen. Jede ausgegebene Multiplikatorfolge wird anschließend vollständig
rational geprüft. Identisch null gewordene Kontaktzeilen werden nicht mehr
für die Wahl einer Suchrichtung verwendet; die ausgegebene Folge behält
trotzdem sämtliche ursprünglichen Zeilen und ihre Reihenfolge. Diese
Implementierungsänderung verändert keine notwendige geometrische Bedingung.
