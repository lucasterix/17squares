# Nächste Agentenwelle: einen globalen Weg nachweisen oder gezielt verwerfen

Dieser Plan ersetzt die frühere Priorität einer lokalen Publikation. Alle Ergebnisse bleiben intern. Bestehende exakte Prüfer werden weiter genutzt; das Zurückstellen von Lean bedeutet nicht, mathematische oder rechnerische Prüfung zurückzustellen.

## Entscheidungsvorlage

Der höchste unmittelbare Nutzen liegt im Umbau von isolierten Fällen zu gemeinsam nutzbaren Ausschlüssen. Das ist eine Arbeitshypothese, keine bewiesene Überlegenheit. Parallel muss ein mathematischer Reduktionsweg entwickelt werden, weil die alten Fallzahlen nahelegen, dass reine Beschleunigung nicht reicht. Ein globaler Optimierer muss existieren; deshalb könnte die Klassifikation notwendiger Eigenschaften aller Minimierer wesentlich kleiner sein als die Klassifikation aller denkbaren Konfigurationen.

Der dritte Ansatz sucht scharfe globale Ungleichungen mit kontrollierten Gleichheitsfällen. Kleddamags Counting-Technik ist ein nützlicher Baustein, aber nicht automatisch ein vollständiges Beweissystem. Eine reine Wiederholung seines Rekordrennens ist für unser Ziel zu wenig. Feste innere Kerne haben unter den Voraussetzungen unseres Hilfslemmas eine strukturelle Restlücke; adaptive oder mit Elternbedingungen gekoppelte Modelle bleiben offen.

## Rollen und konkrete Abnahmen

Viele Agenten sind fachlich getrennte Aufträge in aufeinanderfolgenden Wellen. In dieser Sitzung können drei Unteragenten gleichzeitig arbeiten; mehr logische Rollen bedeuten keine zusätzlichen gleichzeitigen Slots. Alle rechnen zunächst auf dem Mac. Keine unbegrenzten Unterdelegationen.

| Rolle | Arbeitsauftrag | Verlangtes Ergebnis / Abbruchkriterium |
|---|---|---|
| A: vollständige Domäne | ROOT_DOMAIN prüfen und auf bestehende Parameter/Checker abbilden | Abbildungsbeweis, Randfälle, keine verlorenen Orientierungen; bei fehlender Deckung kein Globalclaim |
| B: gemeinsamer Master | N5 als Ausgangspunkt prüfen, echte Wiederverwendung kleiner Konflikte über Schwesterzellen entwerfen | Eingefrorener Test mit gleicher vollständiger Domäne gegen Variante ohne Wiederverwendung; Klauseln exakt nachprüfbar, offener Rest exportiert |
| C: Minimiererreduktion | Vorhandenen G5-Dilations-/MFCQ-Beweis nutzen; daraus gültige notwendige Bedingungen für alle aktiven Separationszweige ableiten | Ein neuer bewiesener Reduktionssatz oder explizites Gegenbeispiel; Kontaktdegeneration, redundante Zwänge und bewegliche Quadrate berücksichtigen |
| D: scharfe Ungleichung | Elterngeometrie mit bedingten Charging-/Breitenbedingungen koppeln | Aussage mit vollständiger Hypothese und Gleichheitsanalyse oder exakter Relaxationsgegenzeuge; bloßer numerischer Bound nicht ausreichend |
| E: Endspielübergabe | Bestehende E1/SEMI-/Typendspiele mit Masterdomäne verbinden | Exakte Inclusion eines vollständig bezeichneten Blattblocks; strikte räumliche Zellränder und LP-Referenzpunktversatz behandeln |
| F: unabhängige Widerlegungssuche | Reduktionsannahmen und Kandidaten U angreifen | Verifizierter Gegenzeuge, ausdrücklich offener Test oder erfolgloser Suchlauf; erfolglose Suche ist kein Beweis |
| G: unabhängiger Checker | Belege von B/C/D/E ohne Produzentenannahmen prüfen | Positive Fälle und gezielte manipulierte Negativkontrollen; abgelehnte Claims bleiben abgelehnt |
| H: Kostenprüfung | Gesamtkosten einschließlich Generierung, Extraktion, Speicherung, Replay messen | Alle Fälle/UNKNOWNs der eingefrorenen Domäne enthalten; unabhängige Testfamilie; Prognose getrennt von bewiesener Laufzeitgrenze |

## Reihenfolge und Mac-Budget

Welle 1: A/B/C; Theorie und Codeinspektion zuerst. Je Rechenpilot höchstens 30 CPU-Minuten, zunächst höchstens zwei zusätzliche schwere Worker insgesamt; Originaljobs nicht abbrechen. Bei Speicher-/CPU-Druck weniger neue Worker. Keine erneuten vollständigen 4,66001-Replays.

Welle 2: D/E/F mit Ergebnissen aus Welle 1. Wieder höchstens 30 CPU-Minuten je Pilot. Ein Ziel knapp unter U wird exakt bezeichnet, beispielsweise U−1/10000 mit algebraischer Arithmetik oder ein expliziter rationaler Ersatz; eine gerundete Dezimalzahl wird nicht als exakt U−1/10000 ausgegeben. Tests bei 4,645 bleiben ausschließlich Kalibrierung.

Welle 3: G/H und Integration. Rollen wechseln, damit kein Agent allein sein eigenes Ergebnis freigibt. Nach höchstens drei CPU-Stunden zusätzlicher Pilotarbeit zusammen folgt eine Architekturentscheidung; kein automatisches Ausweiten auf Tage. Diese Anfangsgrenze dient der schnellen Falsifikation schlechter Ansätze, nicht einer Prognose der Beweiszeit.

## Wann ein Weg praktisch interessant ist

Für den Masterweg: Ein vollständig beschriebener Fallblock außerhalb bereits behandelter lokaler E1-Domänen wird exakt geschlossen oder nachweislich auf geprüfte Endspiele reduziert. Wiederverwendung muss auf einem vorher unbenutzten Testblock helfen. Offene Restfälle, Beleggrößen und gesamte CPU-Kosten zählen mit. Als ambitioniertes Screeningziel gilt eine Größenordnung weniger Gesamtkosten als der eingefrorene Baseline-Lauf; das ist ein technisches Auswahlkriterium, kein mathematischer Satz und allein noch kein Server-GO.

Für den Reduktionsweg: Ein universell gültiger Satz entfernt eine tatsächlich große Fallfamilie oder reduziert die noch zu behandelnden Parameter/Kontaktfamilien explizit. Eine unbewiesene Genericity-, Planaritäts-, Wandkontakt- oder Katalogannahme disqualifiziert den behaupteten globalen Schluss.

Für einen scharfen Ungleichungsweg: Der Satz kontrolliert den Endpunkt einschließlich Gleichheit oder beweist eine Übergabe zu vollständigen Endspielen. Nur ein weiteres rationales L<U auszuschließen ist nützlicher Teilfortschritt, aber kein Beleg für endliche Erreichbarkeit von U.

## Bedingung für den 80-Kern-Server

Erst wenn einer der obigen Wege unabhängig geprüften strukturellen Fortschritt zeigt, wird ein konkreter Serverlauf geplant: benannte endliche Fallfamilie, Zertifikatsformat, verbleibende offene Klassen, gemessene Kostenverteilung, Speicherbedarf, Abbruch-/Resume-Fähigkeit und Parallelisierung. Laufzeit nicht einfach durch 80 teilen. Vorläufige Hochrechnungen werden als solche mit Unsicherheit ausgewiesen. Ein schneller Einzelfall, ungeprüftes Solver-UNSAT oder eine optimistische Knuth-Mittelwertschätzung reicht nicht.

Ein **kalkulierbarer Optimalbeweis** liegt als Plan erst dann vor, wenn auch die gesamte Restdeckung und die Endpunktbehandlung mathematisch gesichert sind und der verbleibende Rechenauftrag quantitativ überschaubar ist. Ein Serverpilot kann früher gerechtfertigt sein, darf dann aber nicht mit diesem stärkeren Status verwechselt werden.

## Ablage und Wiederaufnahme

Aktiver Einstieg ist STATE.md in diesem Ordner. Jeder Pilot erhält eigenes Verzeichnis mit TASK.md, exakter Domäne, Quellhashes, Budget, Rohresultaten, Prüfbeleg und RESULT.md; ungelöste Aufgaben bleiben maschinenlesbar erhalten. Alte N5/cm2- und N4/cc_run-Ausgaben werden nicht als Resumeziel verwendet, weil bisherige Writer Zertifikate/Ausgaben überschreiben können. Erst eine getrennte Kopie mit geprüften Schreibpfaden und expliziter Resume-Semantik ausführen.

Fachliche Vertiefung: `reviews/GLOBALE_ARCHITEKTUREN.md` und `reviews/STATE_INTAKE.md`. Der Trennstreifenpilot aus dem Architekturbericht darf bei begründeter Auswahl Rolle D ersetzen, erweitert aber nicht das Gesamtbudget. Er braucht einen vollständigen kleinen Relationsfall; bloße Kombination inkompatibler Randprojektionen ist kein gültiger globaler Schluss.
