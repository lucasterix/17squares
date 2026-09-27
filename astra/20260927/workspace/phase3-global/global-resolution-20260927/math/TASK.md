# Unabhängige globale Reduktionsprüfung

Ziel: aus vorhandenen, wirklich bewiesenen Mechanismen einen vollständigen globalen Reduktionssatz oder die genaue verbleibende Blockade formulieren. Keine Katalogvollständigkeit, generische Starrheit oder unbewiesene Symmetrie voraussetzen. Originale und frühere Pilotartefakte bleiben unverändert.

Vorab festgelegte kleine Probe: die neun bereits exakten Dualhindernisse des Wave-1-Minimiererfilters auf ihre Verwendung unterschiedlicher Separationsstücke desselben Quadratpaares prüfen. Zusätzlich rational am Mittelpunkt zählen, welche der verwendeten Zeilen tatsächlich aktiv sind und ob der Mittelpunkt überhaupt eine Packung im Zielcontainer ist. Diese Probe erzeugt keine neuen Packungs- oder NO_MINIMIZER-Zertifikate. Sie entscheidet nur, ob die alten Hindernisse die Aussage über kompatible Zweige schon belegen können.

Höchstens ein Worker; diese Auswertung soll Sekunden, nicht das erlaubte Maximum von 15 CPU-Minuten benötigen. Kein neuer großer Solverlauf. Quellen: eingefrorene FAMILY.json und obstructions.jsonl in wave1-20260927/minimizer. Vollständiges Ergebnis und Quellenhashes nach math/BRANCH_OBSTRUCTION_AUDIT.json.

## Konkret autorisierte Fortsetzung: kompatible Zweige (vor Messung)

Genau die neun vorhandenen Obstruktionsboxen werden geprüft, keine nach Ergebnis ausgewählten Ersatzfälle. Geteilt wird bei jedem Paar, dessen alter Dualsupport mehr als ein Separationsstück benutzt (1–4 Paare je Box). Für jedes geteilte Paar werden **alle** Stücke aufgenommen, deren vier exakte Intervallobergrenzen nichtnegativ sind, auch Stücke ohne alte Dualzeile. Die kartesische Menge dieser Auswahlen deckt jede echte Packung der Box; Ränder werden nicht entfernt.

In einem Zweig werden an geteilten Paaren nur potenziell aktive Zeilen seines ausgewählten, als gültig vorausgesetzten Stücks geschützt. Alle anderen Paare behalten den alten konservativen Schutz, einschließlich des Weglassens gleichmäßig strikt getrennter Paare. Der Vektor hat dL=-1; alle geschützten gerichteten Ableitungen müssen exakt eine positive Untergrenze haben. Es werden keine künstlichen Boxwände geschützt. Ein Zweigzertifikat gilt nur unter seinen ausdrücklich gespeicherten Stückhypothesen. Die ganze Box ist erst NO_MINIMIZER, wenn alle Zweige geschlossen sind. Noch offene oder aus Zeitgründen nicht untersuchte Zweige bleiben OPEN.

Budget: maximal 15 CPU-Minuten einschließlich Replay und Kontrollen, genau ein Worker, keine Serverrechnung. Der Hersteller benutzt denselben begrenzten LP-Vektorentwurf wie Wave 1; der Checker rechnet rational ohne Solver nach. Erwartete Testgröße vorab unbekannt; Zweigzahl und Unterbrechungen werden vollständig protokolliert. Gegen die alte Baseline 0/9 werden volle Boxabschlüsse und offene Zweige ausgewiesen. Negativkontrollen: fehlender Zweig, falscher Stückschlüssel, umgekehrter/Null-Abstiegsvektor bei vorhandenen Positivzertifikaten. Reine Teilzweigabschlüsse sind kein globaler Optimalitätsnachweis.
