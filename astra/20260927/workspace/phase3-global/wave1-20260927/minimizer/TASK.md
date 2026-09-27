# Welle 1: exakt geprüfter uniformer Abstieg auf eingefrorenen Poseboxen

Auftrag vom 27.09.2026. Ziel ist eine tatsächlich implementierte notwendige Minimiererbedingung, kein globaler Optimalitätsclaim. Mac, höchstens ein schwerer Worker, maximal 30 CPU-Minuten. Originale bleiben unverändert. Keine Lean-/Publikationsarbeit.

Vor der Messung festgelegte Familie:

- Historische Transitdaten `baseline-solo/phase2/E/le7-transit/data/transit663.npz`, Indizes 0,60,...,660 (12 Einträge). Je zwei Poseboxen mit Mittelpunkt-Halbradien 1/100 und 3/100, Halbwinkelparameterbreiten 1/1000 und 1/200. Rationaler gemeinsamer L-Bereich [4669/1000,467553/100000], echt unter U und über der globalen Front 4.66001. Diese 24 Boxen sind die primäre Vergleichsfamilie.
- Erste acht vorhandene Becken aus `G/g5-kkt-enum/data/basins_all.json`, gleiche L-Domäne, Mittelpunkthalbbreite 1/100, t-Halbbreite 1/500. Acht harte primäre Fälle.
- Dieselben 12 Transitdaten mit kleiner Box (Position 1/10000, t 1/100000) und L-Intervall um die originale historische Seitenlänge (±1/100000): Kalibrierung mit tatsächlichen lockeren 17-Quadrate-Suchdaten nahe U. Kein unter-U-Ausschlussclaim für den Teil oberhalb U.
- Erste vier historische stationäre Becken mit kleiner Box (Position 1/10000,t 1/100000,L±1/100000). Numerische stationäre Kontrollquellen, keine neu bewiesene globale Minimalität. E1 ist separat aus dem früheren exakten Beweis bekannt.
- Exakte Kontrollen: 2×2-Achsengitter bei L=2; 2×3-Gitter bei L=3 (nur eine benötigte Stressrichtung); lockeres 2×2-Gitter bei L=201/100 als positive Abstiegskontrolle. Diese kleinen künstlichen Kontrollen zählen nicht als globaler Fortschritt.

Zusammen 51 Boxen: 32 primär, 12 Transitkalibrierungen, 7 Kontrollen. Indizes und Rationalisierung werden vor dem Lauf als FAMILY.json mit Hash eingefroren. Keine Auswahl nach beobachtetem Filtererfolg.

Jeder t-Mittelpunkt wird aus dem historischen Winkel modulo π/2 in [-π/4,π/4] gewonnen und auf 2^-30 gerundet; Zentren und L auf 2^-30. Diese Rationalzahlen definieren die neuen Boxen exakt. Floatdaten sind nur Herkunft, keine Beweisprämisse. Winkel bleiben unabhängig frei über die nichttrivialen t-Intervalle.

Baseline: sichere geometrische Intervallleerheit (Wand-Vertex sicher außerhalb oder alle acht Separationsstücke eines Paars sicher unmöglich). Filter: für sämtliche potentiell gültigen Paarstücke alle potentiell aktiven Vertexrows berücksichtigen, plus echte Wandrows. Ein rationaler Geschwindigkeitsvektor mit Ldot=-1 muss für jede relevante Row eine exakt strikt positive untere Richtungsableitung besitzen. Künstliche Boxwände sind nicht geschützt; der Abstieg darf die Suchbox verlassen. Gültige Trennzweige und degenerierte Mehrfachkontakte bleiben enthalten.

Solver-LP ist nur Vorschlagsgenerator. Standalone Python/Fraction-Checker baut Geometrie und Ableitungsintervalle aus FAMILY neu auf. Proof: glatte Rows, strikt positive Ableitungen auf aktiven Constraints, positive Slack der nicht geschützten Rows, daher lokaler echter Abstieg für jede echte Packung in der Box. UNKNOWN bleibt OPEN. Der Baseline-Filter ist keine starke vollständige geometrische Engine; ein relativer Gewinn ist nur gegenüber dieser festgelegten Baseline zu verstehen.

Ausgaben: FAMILY.json/FREEZE.json, certificates.jsonl, metrics.json, CHECK.json, gezielte Manipulationskontrollen, RESULT.md. Zahlen: ganze Familie, CPU/Wall, Bytes, Baseline-Abschlüsse, zusätzliche NO_MINIMIZER, OPEN. Eigene Prüfung exakt, spätere unabhängige Prüfung durch anderen Agenten erforderlich.
