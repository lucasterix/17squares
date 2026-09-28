# Analyse des Musters (3,3,3,3) ohne Ecke (f = 12) und symmetrische Aufteilungen

Stand: in Arbeit. Alle Zahlen sind numerische Suchergebnisse (Float-LPs), keine Zertifikate. Zertifikate entstehen erst durch die exakte Prüfung.

## 1. Symmetrisierung: ungebunden = gebunden für D4-invariante Muster

Das Muster P = (keine Ecke; B, R, T, L = 3, 3, 3, 3) ist unter D4 invariant.

Sei (w, Γ) eine zulässige Lösung des ungebundenen Muster-LPs (Klassen: Innen, vier Seitenstreifen). Für g ∈ D4 ist dann auch (g·w, g·Γ) zulässig: Die Ladung erfüllt charge_{g·w}(g·p) = charge_w(p), und die Klassen werden von g permutiert. Der Zielwert c·w − 5 − 3·Σ Γ_Seite bleibt dabei gleich.

Das Mittel über D4 ist wieder zulässig. Es hat denselben Zielwert und ist D4-invariant. Damit gilt:

- Der ungebundene LP-Wert von (3,3,3,3) ist gleich dem Wert des gebundenen Profils (5 Innen, 0 Ecken, 12 Seiten).
- Das gilt für jede D4-abgeschlossene Variablenmenge, insbesondere für das volle System (27904 ungebundene Variablen ↔ 3509 Orbits).

## 2. Befund: Gitter-LP exakt am Bedarf

Gebundenes volles System, Winkelgitter 0,5°, Profil (5, 0, 12): Der Wert ist 5,000000 bei Bedarf 5 (Status Optimal).

- Das Gitter-LP ist eine Unterschranke des Intervall-LPs.
- Deshalb kann **kein einzelnes Ladungszertifikat** dieses Systems das Muster (3,3,3,3) ausschließen, bei keiner Intervallfeinheit.
- Dasselbe gilt für das Muster selbst: Das ungebundene KEEP-LP mit feinen Intervallen hat den Wert 5,02727.
- Ein Ausschluss braucht daher eine Aufteilung (B&B).
- Der laufende automatische B&B hielt entlang seines Hauptasts bis Tiefe 10 den Wurzelwert 5,027273. Die gewählten Schnitte trafen den Träger der dualen Lösung nicht.

## 3. Duale Lösung: Rahmenring der 4,7071-Familie

Die duale Lösung (fraktionale Packung) des gebundenen LPs zeigt Folgendes:

- Masse 4 der 12 Seitenquadrate sitzt unmittelbar neben den Ecken, bei x ≈ 0,80 … 1,13 und y ≈ 0,5, achsenparallel. Wir nennen diese Quadrate „Eckschmieger“.
- Die übrigen Seitenquadrate liegen bei x ≈ 1,5, 2,1, 2,5 und 3,0 … 3,2.
- Die Innenquadrate liegen etwa 1,5 von zwei Wänden entfernt, dazu eins nahe der Mitte.

Das ist der Rahmenring der Atlasbecken bei L = 4 + 1/√2 ≈ 4,70711, zum Beispiel Becken 100, 96 und 107. Diese Becken haben 4, 10 bzw. 7 Rassler. Ihre Eckquadrate können entlang der Wand gleiten; verschieben sich alle vier windradartig über die Schwelle D, entsteht das Muster (3,3,3,3). Das Muster ist also bei L ≈ 4,7071 realisierbar, nur 0,68 % über T.

## 4. Eckzonen-Lemma (bewiesen, elementar)

Eckzone der Breite W = 2/5 an der Ecke BL auf der Wand B: Zentren in [D, D+W] × [1/2, D). Analog gibt es acht Zonen, zwei je Ecke.

**Lemma.** In den beiden Zonen einer Ecke liegt zusammen höchstens ein Quadrat.

**Beweis.**
1. Nicht überlappende Einheitsquadrate haben einen Zentrumsabstand ≥ 1, weil jedes Quadrat die offene Inkreisscheibe vom Radius 1/2 enthält.
2. Jedes Zentrum hat mindestens den Abstand 1/2 von jeder Wand.
3. Zwei Zentren in den Zonen derselben Ecke unterscheiden sich in jeder Koordinate um höchstens D + W − 1/2 = 7/10. Ihr Abstand ist also höchstens (7/10)·√2 < 1.
4. Für zwei Zentren in derselben Zone gilt die Schranke erst recht.

## 5. Gebundene Gitter-LPs mit Eckzonen

Klassen: Innen (5); hugL und hugR, das sind die Eckzone am linken bzw. rechten Ende des unteren Streifens, jeweils mit Winkel in [0°, 45°]; Mitte [D+W, T−D−W] × [0, D].

| (hL, hR) | Gitterwert | Status |
|---|---:|---|
| (0, 0) | – | Unbounded, d. h. schon fraktional unzulässig |
| (1, 0) | – | Unbounded |
| (1, 1) | – | Unbounded |
| (2, 0) | – | Unbounded |
| (3, 0) | – | Unbounded |
| (2, 2) | 5,000000 | Optimal, nicht ausgeschlossen |
| (4, 0) | 5,000000 | Optimal, nicht ausgeschlossen |

**(4, 0) mit Innenring/Kern (R = 3/2):** Mit einem Kernquadrat und vier Ringquadraten fällt der Gitterwert auf 3,9545 < 4 (Bedarf = Ringanzahl). Das ist der erste Wert unter dem Bedarf. Die duale Lösung vorher hatte genau diese Struktur: vier Innenquadrate etwa 1,5 von zwei Wänden, eins in der Mitte.

Die vollständige Behandlung läuft als gebundener B&B (`tbnb.py`):
- **Wurzel:** die 15 Eckzonen-Fälle.
- **Aufteilungen:** Innenring/Kern, danach x/y/Winkel an den Stellen der dualen Masse.
- **Zertifizierung:** `tbnb_certify.py`. Sie prüft das Baumnachspiel, die Fallregel und das Zonenlemma exakt, dazu ein exaktes Zertifikat je Blatt (`verify_classprofile.py`) und die JS-Nachrechnung.

## 6. Erkennbarkeit gequetschter Becken

Test: Jedes Atlasbecken wird auf Seite T gestaucht; die Zentren werden mit T/L_b skaliert, die Einheitsquadrate bleiben. Dann wird geprüft, ob eine ungebundene Regel (volles System) über ihr Budget belegt ist.

| Becken | L_b | Regeln über Budget |
|---|---:|---:|
| E1 (0) | 4,67553 | 0 (echte Packung, wie erwartet) |
| 100 | 4,70711 | 704 |
| 107 | 4,70711 | 682 |
| 96 | 4,70711 | 79 |
| 65 (f = 10) | 4,69455 | 117 |
| 157, 160 | 4,72858 | 898, 779 |
| 187 | 4,74615 | 442 |

Bei exakten Positionen erkennt das Ladungssystem die Überlappungen also. Ein lokalisierender B&B kann diese Konfigurationen grundsätzlich ausschließen, wenn die Boxen klein genug werden.

## 7. Innenring und Kern (symmetrische Aufteilung für Schritt 2)

Die Innenbox [D, T−D]² wird in zwei Teile zerlegt:
- **Ring:** Abstand zur nächsten Wand in [D, R), kanonisch [D, T−D] × [D, R].
- **Kern:** [R, T−R]².

Beide Klassen sind D4-verträgliche Einzelboxen. Das gebundene Verfahren bleibt also anwendbar. Beispiel f = 6 mit 4 Ecken und R = 3/2:
- Ungeteilt ist das Gitter-LP bei +0,074 über dem Bedarf.
- Mit einem Kernquadrat liegt es bei 9,787 < 10, also −0,213.
- Ohne Kernquadrat: 10,363 < 11, also −0,637.
- Mit zwei Kernquadraten liegt er bei 9,023 > 9, also knapp darüber (+0,023). Hier sind weitere Aufteilungen nötig.
- Die übrigen Kernanzahlen laufen.

## 8. Gültigkeit der Aufteilungen im gebundenen Rahmen

Ein Quadrat gehört zu einem gebundenen Stück, wenn ein D4-Bild von ihm mit Winkel in [0°, 45°] im Stück liegt. Zulässig sind drei Aufteilungen:

- **x-, y- und Winkel-Teilung eines Stücks** in zwei abgeschlossene Hälften. Das Bild, das im Stück lag, liegt in einer der Hälften. Die Kinder (k, n − k) decken den Knoten ab.
- **Innenring/Kern** eines D4-invarianten Quadratstücks [a, T−a]² bei R. Liegt ein Bild darin, liegen alle vier Drehungen darin. Ist der kleinste Wandabstand kleiner als R, liegt die Drehung mit dieser Wand unten im Ring [a, T−a] × [a, R]. Sonst liegt das Quadrat im Kern [R, T−R]². Der Winkel bleibt bei Drehungen gleich.
- **Eckzonen** (nur an der Wurzel): Die Anzahl der Stücke-Quadrate in den Zonen ist durch das Lemma aus Abschnitt 4 beschränkt, und zwar durch 4 − c bei c besetzten Ecken. Der Grund: Ein Eckquadrat und ein Zonenquadrat derselben Ecke haben einen Zentrumsabstand ≤ √((D+W−1/2)² + (D−1/2)²) < 1.

Grenze des gebundenen Rahmens: Jedes Quadrat wird einzeln kanonisiert, die relative Lage geht verloren. Für Ausschlüsse (Schritte 1, 2a und 2b) genügt das. Für die Klassifikation in 2c nahe E1 braucht es den ungebundenen B&B.
