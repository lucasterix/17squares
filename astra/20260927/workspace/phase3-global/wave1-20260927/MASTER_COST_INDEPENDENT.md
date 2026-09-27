# Unabhängige Kostenprüfung des gemeinsamen Masters

27.09.2026. Ausgewertet wurden die vorhandenen JSONL-Records, eingefrorene Domäne, Produzentencode, `accounting.py/json`, `master/metrics.json` und `INDEPENDENT_REPLAY.json`. Eine `ARM_AUDIT.json` war nicht vorhanden; die armbezogene Rechnung steht in `accounting.json`. **Keine Oracle- oder Beweisneuberechnung.** Eigene Statistikprüfung: rund 0,20 CPU-/Wall-Sekunden; vollständige maschinenlesbare Nachrechnung und Quellhashes in `MASTER_COST_INDEPENDENT.json`.

**Urteil:** Der lokale Kostenvergleich stimmt. Unter Einrechnung von Training, Importprüfung und armbezogener Abschlussprüfung sinkt die gemessene CPU-Zeit konservativ von **155,24 auf 103,87 Sekunden**, Faktor **1,495** beziehungsweise **33,09% weniger**. Zugleich werden auf derselben endlichen Testfamilie 960 zusätzliche Kinder geschlossen. Dies ist ein gemessener lokaler Wiederverwendungsgewinn, kein globaler Laufzeitgewinn und kein Server-GO.

## Domäne und tatsächlich unterschiedliche Ergebnisse

Die Rohrecords stimmen vollständig mit dem vorab eingefrorenen Manifest überein: 5.120 Trainingszellen und 6.144 Testzellen, sechs Belegungen von jeweils fünf der sechs Eckkacheln, je 1.024 geschlossene rationale Winkelkinder. Ziel ist **T=4,67**, oberhalb der bekannten Front und unter U. Keine individuelle Testzelle wurde nach Erfolg ausgewählt. Allerdings wurde dieser feinere dritte Pilot nach zwei erfolglosen gröberen Pilotvarianten gewählt; es ist kein blindes global repräsentatives Benchmark.

| Status | Baseline | Wiederverwendung |
|---|---:|---:|
| CLOSED | 2.932 | 3.892 |
| FEAS_OPEN | 776 | 776 |
| UNK | 2.436 | 1.476 |
| Offen gesamt | 3.212 | 2.252 |

Alle **960 zusätzlichen CLOSED** waren bei der Baseline UNK und wurden durch Import geprüft geschlossener Teilmengen abgeschlossen. Keine Baseline-Closure geht verloren. Insgesamt 3.739 Imports bestehen aus 2.779 bereits bei der Baseline geschlossenen und 960 vorher ungelösten Testfällen.

Training und direkter Test haben denselben Höchstwert von **256 Orakelknoten je Aufruf**. Das Training ist zusätzliche Arbeit der neuen Methode und wird vollständig belastet. Beide Testarme verwenden dieselbe Domäne, alternierende Reihenfolge und denselben direkten Oracle. Das gemeinsame Zeitbudget wurde nicht ausgeschöpft: weder UNKNOWN_BUDGET noch ERROR noch CERT_REJECTED erscheinen in den Testrecords. Der Vergleich ist somit kein Artefakt ungleich abgeschnittener Testlisten. Unterschiedliche Schlussstatus sind gerade der gemessene Effekt der zusätzlich bezahlten Teilmengenbelege; sie beweisen keine inhärente Unlösbarkeit des Baseline-Verfahrens.

**Keines der sechs vollständigen Belegungsmuster mit allen freien Winkeln ist erledigt.** 2.252 Winkelkinder bleiben offen. FEAS_OPEN bedeutet lediglich Zulässigkeit einer Relaxation. Die 960/6.144 entsprechen 15,625 Prozentpunkten dieses diskreten Teilproblems, keinem Anteil der globalen 17-Quadrate-Geometrie.

## Nachgerechnete Kosten

| CPU-Komponente | Baseline | Wiederverwendung |
|---|---:|---:|
| Domänenerzeugung | 0,021878 | 0,021878 |
| Training einschließlich erzeugter Belege und direkter Checks | — | 26,794635 |
| Erneutes Einlesen/Validieren der Trainingsbelege | — | 12,258131 |
| Testaufrufe bzw. Imports, inklusive jeweiliger direkter Zertifizierung | 115,587114 | 46,591547 |
| Separater Abschlussreplay des jeweiligen benötigten Proofsets | 38,663785 | 17,049573 |
| Nicht zugeordneter Hauptprozess-Overhead, konservativ jedem Arm voll angelastet | 0,970524 | 0,970524 |
| Zusätzliche Paardiagnose, konservativ nur neu belastet | — | 0,183730 |
| **Summe** | **155,243301** | **103,870018** |

Der Abschlussreplay umfasst 2.932 benötigte Zertifikate für die Baseline beziehungsweise 1.120 für die neue Methode, einschließlich sämtlicher 967 geschlossener Trainingsfälle. Die kleinere Replaymenge erklärt, warum die Bilanz nach Abschlussprüfung besser wird.

Die zunächst genannten etwa **26%** sind rechnerisch ebenfalls richtig, betreffen aber nur **115,608992→85,666191 CPU-s vor dem separaten Abschlussreplay und Restoverhead**. Sie waren kein vollständiger Vergleich bis zum geprüften Endartefakt. Der reine Onlinevergleich 115,59→46,59 darf umgekehrt nicht ohne bezahltes Training/Import als Gesamtkostenersparnis beworben werden.

`verification.cpu_s` und `full_independent_replay.cpu_s` in den ursprünglichen Runmetriken sind verschachtelte Messungen desselben damaligen Gesamtchecks und dürfen nicht doppelt addiert werden. Der nachträgliche armbezogene Replay ist ein eigener Lauf und wird im Vergleich je Arm korrekt verwendet.

Die konservative Wall-Rechnung lautet 157,10→105,72 Sekunden. Armbezogene Artefaktpakete: 14.884.630→8.676.490 Bytes. Das sind berechnete getrennte Pakete einschließlich gemeinsamer Quellen; die physisch deduplizierte Gesamtablage ist eine andere Größe.

## Gesamte Forschungsrechnung und fehlende Kosten

Die bisher aufgezeichneten drei Produzentenläufe, armbezogenen Zusatzreplays und Paardiagnose ergeben **331,774990 CPU-s**. Der zusätzliche unabhängige Eltern-Replay benötigt **50,893206 CPU-s**. Zusammen sind damit **382,668196 CPU-s** tatsächlich gemessene Master-Rechenarbeit dokumentiert. Diese Zahl ist ein Forschungsledger mit beiden Vergleichsarmen, Vorversuchen und wiederholten Kontrollen; sie ist weder die Produktionszeit nur einer Methode noch die Zeit eines globalen Beweises.

Weiterhin nicht gemessen sind frühe Interpreter-/Checkerimports vor den Zeitmarken, kleine Authoring-/Exportkommandos sowie Entwicklungs- und mathematische Reviewzeit. Das ist offengelegt. Es gibt keinen Anlass, daraus exakt vollständige Maschinen- oder Projektgesamtkosten zu behaupten. Der konservativ doppelt belastete Hauptprozess-Overhead ist ein robustes Vergleichsschema, kein direkt gemessener separater Kaltstart beider Methoden.

## Servergate

**NO-GO bleibt angemessen.** Der Pilot zeigt erstmals einen tatsächlichen, exakt abgesicherten Wiederverwendungseffekt auf einem vorab definierten freien-Winkel-Teilproblem. Der nächste sachlich begründete Schritt ist ein begrenzter Mac-Test auf einer neuen, vorher festgelegten schwierigeren Familie. Es fehlen weiterhin eine geschlossene Familie außerhalb dieser Ecke, vollständige 17-Quadrate-Restdeckung, nachgewiesene Skalierung und das Endspiel bei U. Weder der Faktor 1,495 noch die zusätzlichen 960 lokalen Kinder erfüllen diese Pflichten oder rechtfertigen eine globale CPU-Hochrechnung.
