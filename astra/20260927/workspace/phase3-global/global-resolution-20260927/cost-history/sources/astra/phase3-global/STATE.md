# Phase 3 – globaler Optimalitätsweg

Stand: 27.09.2026. Status: autorisierte Pilotwelle abgeschlossen und unabhängig geprüft in `wave1-20260927/`; kein vollständiger globaler Beweis, kein bereits kalkulierbarer Abschlusslauf.

## Verbindliches Ziel und Ressourcen

Ein vollständiger globaler Optimalitätsbeweis soll zuerst intern in diesem lokalen Projekt vorliegen. „Lokal vorliegen“ meint hier den Speicherort des vollständigen Beweises, nicht lediglich lokale E1-Optimalität. Lean-Arbeit, Manuskriptkonsolidierung zur Veröffentlichung und Veröffentlichung sind bis dahin zurückgestellt. Historische anderslautende Prioritäten sind überholt.

Zunächst ausschließlich vorhandener Mac. Der verfügbare 80-Kern-Server wird erst nach belegtem gangbarem Weg oder großen Fortschritten eingeplant. Seine Verfügbarkeit ist kein Auftrag, jetzt Serverjobs zu starten. Die nachstehenden Pilotbudgets sind Obergrenzen für die nächste Forschungswelle, keine bereits gestarteten Jobs und keine Schätzung bis zum Optimalbeweis.

## Gesicherter Ausgangspunkt

- 4,66001 < s₁₇ ≤ U ≈ 4,675530093604550951634; exaktes U aus bestehender algebraischer Konstruktion.
- Externe Untergrenze vollständig unabhängig nachgerechnet; eigene lokale und typbedingte Endspiele sind vorhanden.
- Universelle Reduktion und vollständige Endpunktdeckung fehlen. 74/117 bestätigte lokale Kacheln sind kein globaler Fortschrittsprozentsatz.
- Kleddamags öffentlicher Stand liefert globale Schranken, keinen öffentlich belegten kalkulierbaren Optimalitätsweg. Private Fortschritte unbekannt.

## Was von der letzten Welle übernommen wird

N4/N5/E-STATE-Dateien als Navigation, dazu die inzwischen neueren vollständigen Outputs aus `reviews/INTAKE.json` und `intake/`. Es wird kein alter Workflow blind fortgesetzt. N5-Ziele 4,62/4,642/4,645 dienen nur Kalibrierung. Solver-UNSAT und lokal geprüfte Klauseln sind noch kein global geprüftes UNSAT. Neue Architekturen übernehmen keine unbewiesene Typvollständigkeit.

N4-Fallzerlegung face128: 585/585 Solverabschlüsse benötigen 227,6 CPU-s gegenüber 71,9 CPU-s unzerlegt; das ist hier kein Gesamtkostengewinn. E/le6-Replays haben Selektions-/UNKNOWN-Probleme als Laufzeitprognose. Die alten großen Suchbaumprognosen sind Warnsignale für getestete Architekturen, keine unteren Komplexitätsschranken für alle mathematischen Wege.

## Priorität

1. Gemeinsamer hierarchischer Fallraum mit exakt geprüften, wiederverwendbaren Ausschlüssen und vollständiger Endspielübergabe.
2. Unabhängige mathematische Reduktion aller globalen Minimierer durch notwendige Optimalitätsbedingungen und zertifizierten Abstieg; keine bloße Kontaktgraphenliste.
3. Bedingte scharfe geometrische/Counting-Ungleichungen als Hilfe für 1 oder als eigenständiger Weg nur mit Gleichheits- und Endpunktargument.

Schnelleres Zerteilen allein, mehr Kerne allein und immer feinere feste innere Kerne sind derzeit kein begründeter Hauptweg.

## Nächster Checkpoint

Siehe `ARBEITSPLAN.md` und `contracts/ROOT_DOMAIN.md`. Vor einer Serverentscheidung muss ein neues, unabhängig geprüftes mathematisches oder algorithmisches Ergebnis vorliegen. Ein vollständig deckender kleiner Pilot mit ehrlichen Kosten wäre Fortschritt; bloß mehr Samples oder höhere Dezimaluntergrenzen rechtfertigen keine Aussage „Optimalbeweis kalkulierbar“.

Die Strategieprüfung und der Domänenvertrag sind bearbeitet. Die vom Nutzer gestartete Pilotwelle ist abgeschlossen; Abschluss und Messwerte stehen in `wave1-20260927/SYNTHESE.md`. Dies ist keine eingerichtete Hintergrundautomation.

## Ergänzung aus dem unabhängigen Architekturaudit

`reviews/GLOBALE_ARCHITEKTUREN.md` priorisiert ebenfalls gemeinsamen Master und Minimiererfilter. Es entwickelt aus der vorhandenen Dilationsregularität ein beschränktes Kontaktkräfte-Lemma; dessen Umsetzung als exakt geprüfter Filter ist offen. Ein Trennstreifenansatz zur räumlichen Variablenelimination bleibt ein kleiner Reservepilot mit unbewiesener praktischer Kompression. Das zentrale Budget in ARBEITSPLAN.md hat Vorrang vor großzügigeren Einzelvorschlägen im Fachbericht.

## Ergebnis der ausgeführten Welle

Maßgeblich: [Synthese](wave1-20260927/SYNTHESE.md) und [maschinenlesbares Ergebnis](wave1-20260927/WAVE_RESULT.json). Auf 6144 identischen lokalen Testzellen bei L=4,67: 3892 statt 2932 exakte Abschlüsse; konservative Vollkosten 103,87 statt 155,24 CPU-s, rund 33,1% weniger. 2252 Kinder und alle sechs ganzen Winkelmuster bleiben offen. Verlustfreie Klauselbibliothek 967→430. Nach D4-Transport werden 58,144% eines genau definierten groben 17er-Fallzählraums ausgeschlossen; dies ist keine Compute- oder Beweisfortschrittsquote. Minimiererfilter 0/32 zusätzliche primäre Abschlüsse, Endspieltransfer 0 neue reale Abschlüsse. Keine neue s₁₇-Schranke, kein Server-GO. Nächste Forschung: stärker korrelierte Konflikte und getrennte Kontaktzweige; keine identische Wiederholung dieser Welle.
