# Synthese der ausgeführten Astra-Welle – 27.09.2026

**Es gibt einen gemessenen, unabhängig geprüften Fortschritt beim Wiederverwenden von Konflikten: rund 33,1% weniger lokale CPU-Arbeit und960 zusätzliche exakte Abschlüsse auf demselben Pilotfallraum. Der globale Optimalbeweis ist nicht erreicht und seine verbleibende Gesamtarbeit ist weiterhin nicht kalkulierbar.** Der 80-Kern-Server bleibt deshalb vorerst ungenutzt. Lean und Veröffentlichung bleiben zurückgestellt.

Die Welle lief auf dem vorhandenen Mac mit drei Astra-Unteragenten und unabhängigen Kreuzprüfungen. Originale und bestehende Originaljobs blieben unverändert. Sämtliche neuen Artefakte stehen unter diesem Ordner; die kompakte Konfliktbibliothek ist ein tatsächlich exportiertes Ergebnis, keine bloße Empfehlung.

## 1. Was tatsächlich schneller und stärker geworden ist

Der erfolgreiche Pilot liegt bei der exakten rationalen Containerseite **L=467/100=4,67**. Untersucht wurden sämtliche sechs Fünferbelegungen eines2×3-Tile-Eckbereichs. Vier geschlossene Winkelintervalle pro Quadrat ergeben jeweils1024 Kinder, zusammen 6144 vorab festgelegte Testzellen. Training auf allen5120 Drei-/Vierquadratzellen ist von diesen Fünferbelegungen getrennt. Die Raum-/Winkelfamilie wurde vor der Messung eingefroren; offene Fälle werden vollständig mitgezählt.

| Kennzahl auf denselben6144 Testzellen | Direkter Oracle-Aufruf | Mit gelernten Konflikten | Veränderung |
|---|---:|---:|---:|
| Exakt geschlossene Zellen | 2932 | 3892 | +960; +15,625 Prozentpunkte der Testfamilie |
| Offene Zellen | 3212 | 2252 | 960 weniger; rund 29,9% weniger offene Fälle |
| Davon Solverlimit/UNKNOWN | 2436 | 1476 | 960 weniger |
| Davon relaxiert möglich, weiter offen | 776 | 776 | unverändert |
| CPU einschließlich Lernen, Import, Erzeugung, Zertifikaten und armbezogenem Replay | 155,243s | 103,870s | **51,373s bzw.33,09% weniger; Faktor1,495** |
| Zugeordnete Wallzeit derselben Komponenten | 157,101s | 105,719s | rund 32,7% weniger |
| Armbedingte Ergebnisartefakte | 14.884.630Bytes | 8.676.490Bytes | rund 41,7% weniger |

Alle960 zusätzlichen Abschlüsse stammen aus vormals UNKNOWN-Zellen. Kein Baseline-Abschluss geht verloren. Der Importarm verwendet3739-mal geprüfte kleinere Konflikte; weitere153 Abschlüsse entstehen direkt. **3899 unterschiedliche Zertifikate wurden vom Root-Agenten nochmals vollständig geprüft**, einschließlich eigener Regeneration der Domäne, Quellhashbindung und jeder Importimplikation. Eine weitere unabhängige Kostenprüfung bestätigt die obige Bilanz. Die Daten liegen in `master/metrics.json`, `master/accounting.json`, `master/INDEPENDENT_REPLAY.json` und `MASTER_COST_INDEPENDENT.json`.

Der Vergleich bezahlt die Trainingsarbeit mit. Die frühen Zahlen115,61→85,67s ließen den abschließenden armbezogenen Replay noch separat; die obige Bilanz ersetzt diese Zwischenzahl. Gemeinsamer gemessener Verwaltungsaufwand wird konservativ beiden Armen zugerechnet; die zusätzliche Paarprüfung nur dem neuen Arm. Frühe Interpreterimports und kleine Exportbefehle sind nicht vollständig erfasst. Es handelt sich um einen gepaarten Mac-Lauf mit laufenden Fremdjobs, nicht um eine statistisch garantierte Laufzeitkonstante. Ein33%-Vorteil ist hier belegt, für den gesamten Optimalbeweis nicht.

Ein vollständiger zusätzlicher Vergleich aller240 Paarzellen findet keinen Paarwiderspruch im verwendeten Paaroracle. Alle3739 importierten Testzellen besitzen ausschließlich dort relaxiert mögliche Paare. Der beobachtete Nutzen geht damit über diesen Paarvorfilter hinaus. Das beweist weder die geometrische Realisierbarkeit jedes Paars noch die Minimalität der Drei-/Vierquadratsupports.

## 2. Die negativen Vorversuche bleiben Teil des Ergebnisses

Die ursprünglich gröbere3×3-Eckfamilie lieferte bei vollen Winkelintervallen **0/126** Abschlüsse in beiden Armen. Ihre vollständige Vorzeichenzerlegung lieferte **0/4032**, davon 3751 relaxiert mögliche und281 unentschiedene Zellen. Es entstanden keine Trainingskonflikte. Der spätere erfolgreiche2×3-Test ist ausdrücklich ein anderer, erneut vorab eingefrorener Testfallraum. Er darf nicht als nachträglicher Speedup der alten4032 Fälle ausgegeben werden.

Damit kennen wir eine wichtige Grenze: Wiederverwendung hilft erst, wenn die Geometrie hinreichend grobe, tatsächlich beweisbare Konflikte produziert. Der bloße gemeinsame Master beseitigt die Schwäche einer sehr groben Paarrelaxation nicht.

## 3. Exakte Reichweite im globalen groben Fallraum

Die neuen Klauseln sind gültige lokale Verbote für jede17-Quadrate-Packung, die ihre Voraussetzungen erfüllt. Für L=4,67 lässt sich ihre Reichweite ohne riesigen17er-Suchlauf exakt zählen:36 Mittelpunkttiles,17 belegte Tiles und vier Winkelklassen ergeben

**C(36,17)·4^17 = 147.703.866.897.884.774.400 formale Ausgangszellen.**

Eine deterministische Zuordnung behandelt Mittelpunkte auf Tilegrenzen; geschlossene Boxen überdecken danach alle Fälle. Je Tile kann höchstens ein Quadrat zugeordnet werden, weil seine Tile-Diagonale kleiner als1 ist und jedes Quadrat einen offenen Kreis vom Radius1/2 enthält. Die Winkelintervalle überdecken alle Orientierungen modulo90°.

Nur in der ursprünglichen Ecke entfernen die967 Trainingsklauseln exakt **10,8641%** dieses Zählraums. Nach bewiesenem Transport durch die acht Containersymmetrien sind es **58,1440%**. Es bleiben

**61.822.878.297.866.708.704 formale Zellen.**

Die Zählung berücksichtigt Überschneidungen und die gemeinsame Anzahl17 exakt. Die vier 3×3-Eckblöcke sind disjunkt; innerhalb jedes Blocks werden die überlappenden2×3-/3×2-Streifen gemeinsam gezählt. Ein anderer Agent hat sämtliche **1.953.125 lokalen Eckbelegungen direkt enumeriert** und die Zählpolynome und Endzahl bestätigt. Belege: `GLOBAL_COUNT.json`, `GLOBAL_D4.json`, `GLOBAL_D4_TASK.md`, `endgame/D4_INDEPENDENT_REPLAY.json`.

**58,14% ist weder Beweisfortschritt in Prozent noch eine Compute-Ersparnis.** Es ist eine exakte Quote diskreter Zellen dieser ausdrücklich genannten äußeren Darstellung bei4,67. Die Zellen sind unterschiedlich schwierig und überlappen an geometrischen Rändern. Die Quote ist zudem nicht gegenüber sämtlichen früheren Projektklauseln neuheitsbereinigt. Alle verbleibenden Zellen könnten viel teurer sein als die ausgeschlossenen. Der Transfer auf größere L oder den exakten Endpunkt U ist nicht bewiesen.

## 4. Tatsächlich exportierte kleinere Beweisbibliothek

Reine Teilmengen-Subsumption entfernt überflüssige Klauseln, ohne neue geometrische Annahmen:

- **967→430 Klauseln**, also55,53% weniger Regeln;51 Dreier- und379 Vierersupports bleiben.
- **3.694.574→1.829.334Bytes** Zertifikatspayload, also50,49% weniger.
- Identische Ausschlusswirkung auf sämtlichen 15.625 lokalen Belegungszuständen; damit unveränderte Wirkung auch nach Symmetrietransport und in beliebigen größeren Mustern mit derselben Geometrie.

Die Bibliothek steht ausführbar nutzbar mit Manifest und430 Zertifikaten in `compact-library/`, insgesamt1.903.526Bytes zum Exportzeitpunkt. Das ist eine zusätzliche Speicher-/Regelreduktion nach dem Benchmark. Ihre Wirkung wird nicht rückwirkend in die gemessenen 33,09% CPU-Ersparnis eingerechnet. Die Klauseln besitzen weiterhin feste Zielseite, Boxen und Winkelklassen.

## 5. Minimiererfilter und Endspielübergabe

Der neue rationale Abstiegstest ist implementiert und unabhängig geprüft. Er schließt auf der entscheidenden primären Familie **0/32 Boxen unter U** zusätzlich aus. Alle32 bleiben offen. Für11 von 12 engen historischen Transitboxen oberhalb U existieren dagegen exakte Abstiegsbelege und echte geprüfte17-Quadrate-Packungszeugen: Diese Belege sind nicht bloß vakuose Aussagen über leere Boxen. Stationäre und degenerierte Kontrollen werden nicht fälschlich verworfen.

Für **9/32** primäre Boxen liegt zusätzlich eine exakte Diagnose vor: Die Vereinigung aller möglicherweise aktiven Kontaktbedingungen ist für einen einheitlichen strikten Abstiegsvektor zu restriktiv. Positive rationale Kombinationen dieser geschützten Bedingungen blockieren ihn unabhängig vom gewählten Geschwindigkeitslimit. Das widerlegt diesen konkreten uniformen Filter auf diesen Boxen, nicht den Ansatz notwendiger Minimiererbedingungen insgesamt. Die nächste Version muss alternative Kontaktzweige getrennt behandeln oder ihre Korrelation erhalten. Eigene Rechenarbeit75,72 CPU-s;335.081Belegbytes; unabhängiger Replay51/51,160 Ableitungskontrollen, zwölf Packungszeugen und neun Obstruktionen geprüft.

Die Endspielübergabe prüft vollständige geschlossene Boxen relativ zur richtigen E1-Referenz.21 synthetische Tests liefern7 Inklusionen,4 Scope-Ablehnungen und10 offene Ergebnisse; acht Manipulations- und drei Randkontrollen bestehen. Die echte alte R034-Restkachel bleibt offen: sichere E1-Hülle etwa 0,055452 statt zulässiger0,034. **Neue Abschlüsse echter zuvor offener Endspielblätter:0.** Die geerbte SEMI-Beweiskette wurde dafür nicht nochmals vollständig nachgerechnet.

## 6. Wie viel näher sind wir dem Ziel?

**Ein funktionsfähiger, günstigerer und stärkerer Ausschlussbaustein ist jetzt konkret vorhanden.** Das ist mehr als eine Hoffnung auf bessere Parallelisierung: Wiederverwendung spart gemessene Gesamtarbeit und löst zusätzliche Kinder, und ihre grobe kombinatorische Wirkung ist exakt bestimmbar.

**Ein kalkulierbarer globaler Abschlussweg ist noch nicht vorhanden.** Im erfolgreichen Pilot bleiben2252/6144 Kinder offen; keines der sechs vollständigen freien Winkelmuster ist ganz geschlossen. Der harte Minimierer-Pilot bringt0/32 neue Abschlüsse. Die globalen Restklassen und der Endpunkt bisU sind weiterhin offen. Die belastbare Schranke bleibt unverändert:

**4,66001 < s₁₇ ≤ U ≈4,675530093604550951634.**

Die dokumentierten Hauptläufe und unabhängigen Nachprüfungen dieser Welle benötigen zusammen ungefähr acht lokale CPU-Minuten; kleine Starts/Exporte und Modell-Inferenz sind darin nicht vollständig erfasst. Die vorherigen Originaljobs zählen nicht dazu. Es wurde kein Serverlauf gestartet.

Die Entscheidung lautet **weiter auf dem Mac, noch kein 80-Kern-GO**. Der nachgewiesene Faktor1,495 ist nützlich, erreicht aber weder das ambitionierte10×-Screeningziel noch den erforderlichen vollständigen Restabschluss. Die astronomische formale Restzahl ist umgekehrt keine bewiesene CPU-Untergrenze: Ein stärkerer Satz könnte viele Zellen gemeinsam behandeln.

## 7. Die nächste gezielte Welle

Priorität hat jetzt die ungelöste geometrische Stärke, nicht eine weitere Splitreihenfolge. Die430 kompakten Klauseln dienen als Ausgangsbibliothek. Auf einer vorher festgelegten schwierigeren Familie müssen wir entweder sämtliche Kinder schließen oder größere, wiederverwendbare Konflikte erhalten; dabei muss der Nutzen bei Zielseiten näher anU neu bewiesen und gemessen werden. Alte4,67-Klauseln werden dafür nicht ungeprüft übernommen.

Parallel wird der Minimiererfilter genau an den neun zertifizierten Obstruktionen überarbeitet: alternative Separationszweige getrennt statt alle potentiellen Kontakte gleichzeitig erzwingen. Ein nächster Erfolg ist eine exakte Schließung echter unter-U-Boxen, nicht nur weiterer Transitfälle oberhalbU.

Erst ein solcher größerer Fallabschluss mit geprüfter Gesamtdeckung, gemessener schwerer Restklasse und endlichem Rechenauftrag begründet einen 80-Kern-Piloten. Für die gesamte Optimalität bleibt zusätzlich der lückenlose Übergang zum exakten Endpunkt nötig. Diese Welle ist abgeschlossen; weitere Forschung ist als nächste Welle definiert, nicht als heimlich laufende Automation.
