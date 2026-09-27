# Phase 3 – globaler Optimalitätsweg

Stand: 27.09.2026, 20:28 CEST. Status: zweite Kontakt- und Geometriewelle abgeschlossen. Maßgeblich: [aktuelle Synthese](wave2-contact-20260927/SYNTHESE.md), [WAVE_RESULT](wave2-contact-20260927/WAVE_RESULT.json). 29/32 ausgewählte Boxen exakt geschlossen; neue universelle Kernreduktion auf höchstens 44 Knoten/84 Kanten. Globaler Optimalbeweis und kalkulierbarer Wochen-/Monatsabschluss weiterhin offen.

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


## Neuer maßgeblicher Stand: globale Struktur und Architekturgrenze

[RESULT.json](global-resolution-20260927/RESULT.json) bindet die aktuellen Aussagen. Die Front4,66001<s₁₇≤U ist unverändert; keine globale CPU-Einsparung oder Abschlusslaufzeit ist neu belegt.

- Universeller neuer Projektbaustein: Jeder echte lokale Minimierer besitzt einen physischen planaren Kontaktstützkomplex mit≤52 positiven Kraft-/Drehmomentbeiträgen. Mit einem getaggten äußeren Containerknoten:≤70Knoten,≤104Inzidenzkanten undq₃+2q₄≤32. [Beweis](global-resolution-20260927/math/PLANAR_CONTACT_COMPLEX.md) und [unabhängiges Review](global-resolution-20260927/math/PLANAR_CONTACT_COMPLEX_REVIEW.md). Kein Genericity-/Starrheitsargument; unbelastete Quadrate bleiben geometrisch zu berücksichtigen. Keine kleine Topologieanzahl oder Laufzeitgarantie folgt bereits daraus.
- Exakte neue Barriere: Bei4,675 besitzt eine17er-Grobzuweisung für jede ihrer24310Neunergruppen einen eigenen echten Packungszeugen;121rationale Zeugen decken alle≤9-Projektionen,131072Masken unabhängig geprüft. Gilt per bewiesenem Zentren-Transport bisU und weiter. Isolierte Teilpackungs-Nogoods bis9 können diese Zuweisung nicht schließen. Globale Nichterweiterbarkeit, feinere Zustände oder gemeinsame Posen bleiben möglich. Keine gemeinsame17er-Packung behauptet.
- Die zuvor als nächster Schritt genannten getrennten Kontaktzweige wurden inzwischen tatsächlich vollständig getestet:154/154Zweige auf9Boxen,0neueAbschlüsse, keinTimeout. Gleichartige Wiederholung nicht priorisieren.
- Aktueller Kleddamag-Head am27.09.,17:46UTC unverändert57519bb…:4,66001, kein öffentlicher Optimalbeweis. Private Fortschritte unbekannt.

Nächste sinnvolle Forschungsentscheidung: den universellen physischen Kontaktstruktursatz in eine vollständige, geometrisch wirksame Reduktion umsetzen, oder gemeinsame Posekonsistenz am registrierten17er-Gegenmodell vollständig durchsetzen. Erforderlich bleibt ein geschlossener Globalrest einschließlichEndpunkt und eine obere Gesamtkostenschranke. [Abschlussvertrag](global-resolution-20260927/cost-history/COMPLETION_CONTRACT.md). KeinServer-GO, keineLean-/Publikationsarbeit; keine neuen automatisch laufenden Astrajobs.

## Neuester Abschluss: Kontaktstruktur und gemeinsame Geometrie

Die neueste Welle ist vollständig geprüft und abgeschlossen. Einstieg: [SYNTHESE.md](wave2-contact-20260927/SYNTHESE.md), [WAVE_RESULT.json](wave2-contact-20260927/WAVE_RESULT.json), [ROOT_CHECK.json](wave2-contact-20260927/ROOT_CHECK.json). Drei Astra-Fachagenten und Root; nur vorhandener Mac. Keine fortlaufenden Astra-Pilotjobs dieser Welle.

- Neuer notwendiger Strukturbeweis: ausgewählter physischer Stressgraph zweifach zusammenhängend; unverzweigte Zweikraftketten mit höchstens fünf Körpern, 46 nichtleere gerichtete A/D-Wörter. Nach Kontraktion höchstens 44 Kernknoten und 84 Kanten. Reine Wandketten und Kerne ohne Verzweigungskörper mit genau einem Verzweigungskontakt ausgeschlossen. Vollständiger unabhängiger Review, Katalog und gekoppelte Körperbudgetzählung vorhanden. Keine globale Typanzahl oder CPU-Garantie.
- Identischer gepaarter Geometriepilot: 4→22/32 ganze primäre Boxen geschlossen, 18 neue/0 verlorene; einschließlich Produzenten- und unabhängiger Prüfung 4,026251→3,411451 CPU-s, 15,27% weniger. Zusammenführen überlappender Normalwinkelintervalle ist in den geprüften Ausschlüssen korrekt; keine allgemeine Dominanz jeder neuen LP-Hülle behauptet.
- Adaptive vollständige Verfeinerung: sieben weitere ganze Boxen geschlossen; insgesamt 29/32, alle 158 Leereblätter und 1305 Baumknoten unabhängig geprüft. Neuer erfolgreicher Ausführungspfad kumuliert 215,243344 instrumentierte CPU-s. Offen: transit360_wide, basin0_primary, basin1_primary, zusätzliche coarse17_full_classes; 500 offene Teilblätter. Die 32 Boxen sind keine universelle Deckung. Ihre obere Grenze 4,67553 liegt noch unter U.
- Physischer Kraftfilter entfernt 656/3449 Zeilen, aber 0/32 Abschlüsse. Affiner Kraftfilter ebenfalls 0/32; einfacher gemeinsamer Winkelansatz auf den vier Restfällen 0/4. Diese Varianten nicht unverändert wiederholen.

Nächster sinnvoller Forschungsanschluss: vollständige diskrete Kernzählung unter gemeinsamem Körper-/Wrench-/Vertexbudget und globale geometrische Realisierung aller 17 Körper. [Konkreter Enumeratorvertrag und Budgetaudit](wave2-contact-20260927/topology/ENUMERATION_BUDGET_AUDIT.md). Alle 17 Körper dürfen weiter Verzweigungskörper sein; A-Verschiebungen und unbelastete Körper bleiben erforderlich. Zuerst vollständige kontrollierte Teilzählung samt Geometrieanschluss, dann belastbare Gesamtbudgetentscheidung. Universelle Untergrenze unverändert, kein Server-GO, keine Lean-/Publikationsarbeit.
