# Historische Fehleranalyse und überprüfbare Rechenbudgets

**Keiner der geprüften vorhandenen Ansätze deckt bereits den gesamten globalen Optimalitätsbereich ab und besitzt zugleich eine bezahlbare obere Schranke für die verbleibende Gesamtarbeit.** Die vollständige universelle Ausschließung reicht im hier verifizierten Projektstand bis4,66001. Der Endpunkt U≈4,675530093604551 bleibt offen. Das ist eine Bestandsaussage über belegte Verfahren und Artefakte, kein mathematischer Unmöglichkeitssatz über künftige Beweisideen.

Dieser Auftrag wurde durch eine konkrete, reproduzierbare Daten- und Rechenprüfung bearbeitet:62 gezielt ausgewählte Quellen wurden read-only gehasht und lokal eingefroren;19 Ansätze mit Gültigkeitsbereich, Versagensmechanismus und wiederverwendbaren Ergebnissen erfasst; sämtliche80-Kern-Budgets, Kostenfaktoren und endlichen Bibliotheksgrößen exakt rational berechnet und mit einem zweiten Rechenweg geprüft. Es gab keine schweren Wiederholungen, keinen Server und keine Änderung von Originaldateien. SOURCES.json enthält absolute Herkunftspfade, Dateigrößen, Zeitstände und SHA256; sources/ bewahrt die gelesenen Versionen. Kein global atomarer Snapshot wird behauptet.

## 1. Welche Aussagen die bisherigen Rechnungen tragen

| Ansatz | Belastbare Beobachtung / exakter Bereich | Warum noch kein vollständiger globaler Weg | Weiterverwendbarer Rest |
|---|---|---|---|
| G6: wörtliche Kettenschranke | Der reine B1-Test auf enthaltenen Quadratfamilien ist nach dem dortigen Lemma vakuos; Disjunktionsinformation ist nötig. | Dieselbe Ungleichung gilt auch für überlappende Familien. | Disjunktive Kettenpropagation und saubere Lemmas. |
| G6: verbesserter Festwinkelbaum |33 vollständige FLOAT-Bäume n5–10; bester gemessener CPU-Faktor7,08. Kein n17-Knuth-Lauf im validierten Regime. | Kein n17-Gesamtabschluss und keine freie-Winkel-/Endpunktdeckung. Teilbaumgewinne können den schweren Rest nicht abschätzen. | Engine, kontrollierte Teilbäume, Probing, Stützkegel-Lemma. |
| G8: Besetzung zuerst |6×6-Tiling und74 exakte minimale Tileverbote; beim genannten TU-Bündel92.620.145 Überlebende moduloD4. | Orientierungsmuster und innere Geometrie bleiben offen; Überlebende konzentrieren sich nicht auf bekannte Endspiele. | Exakte Zuordnung an Tilegrenzen, Verbote, dynamische Zählung. |
| G9: Ladungsbibliothek |43 konkrete Bündel; mehrere vollständig zweitgeprüfte Klassenanzahlsätze.22/1140 Klassenvektoren in der angegebenen Relaxation ausgeschlossen. | Die benannten unabhängigen Kern-/Site-Designs sehen kleine Überlappungen naheE1 schlecht. Das widerlegt keine beliebige künftige Charging-Methode. | Ganzzahlige Tabellen, Klassenobergrenzen, zweiter Prüfer, korrigierter LP-Produzent. |
| G10: lokale Tabellen |448 akzeptierte Zertifikate; Tabellen auf höchstens zwei Quadraten und Wänden; keine echte Dreiertabelle. | Scharf in engen Boxen, aber keine globale Lokalisierung; dreifache Fensterbreite blieb im Beispiel nach800 Ketten offen. | Lokale geometrische Zertifikate und robuste Checker. |
| G11: universeller Baumwert |Universelles Support-Potential-Lemma; scharfes E1-/Burns-Wortendspiel; exakte Gegenzeugen gegen reduzierte Rahmen-/Relationsklassen. | L≥Baumwert ist universell; Baumwert≥U wird nur unter zusätzlichen Wort-/Musterbedingungen bewiesen. Diese werden global nicht erzwungen. | Exakte Worttheoreme, Relations- und Richtungsnotwendigkeit. |
| N2: Würfel-CEGAR |Freie-Winkel-Reproofs für n5/n6 exakt; äußeres Lernen nur Faktor1,005 im geprüften n5-Vergleich. | Die n17-Gesamtkosten sind nicht zertifiziert. Gemessene minimale Tauchtiefe ist keine minimale Tiefe jedes Blatts. | Fraction-Prüfer, vollständiges kleines Proofschema, geometrischer Oracle. |
| N4: SMT-Portfolio |Deutliche lokale Solvergewinne. E1-Festwinkelzelle d11 in71,884CPU-s. | Einzelzellen und Solver-UNSAT ersetzen weder vollständige Domäne noch unabhängigen globalen Proof. Cubing war hier CPU-teurer. | SMT-Encodings, Portfolioauswahl, Partitionierungsbenchmarks. |
| N5 G-S |Abschließende Datei meldet LIMIT bei4,62:3362 Klauseln,93.288 Instanzen,94.302 Oracleaufrufe,1800,2CPU-s. | LIMIT ist nicht UNSAT; keine Sättigung und kein vollständiger Masterbeweis.4,62 liegt inzwischen unter der bestätigten Front. | Hierarchischer Klassenmaster und lokale Beweisjournale. |
| N5 G-P |Einzelne harte4,645-Survivors mit eigenen Bündeln geschlossen; E1 bei4,645 LB0,99384/UB1,00189, nicht konvergiert. | Ein einzelner erschlagener Survivor ist kein globaler PB-Abschluss.4,642/4,645 sind heute Kalibrierung. | Kelley-Schleife, Gewichtstransport mit neuer exakter Zielprüfung. |
| E: Atlas und lokale Worttypen |26 von68 gespeicherten Levels genau zugeordnet;158 von235 Varianten; viele unzugeordnete Beispiele sitzen an entarteten Forcing-Rändern. | Der Atlas ist keine vollständige Klassifikation aller Minimierer. Enge offene Typen decken weder ihre eigenen Randfälle noch den globalen Raum. | Exakte Packungszeugen, Embeddings, konkrete Randzweige. |
| E1-Winkelfortsetzung |117 Tiles aufgelistet,74 Claims exakt replayt:44 EMPTY und30 LOCAL;43 noclaim. | Auflistung aller117 ist kein Ausschluss aller117;19 Forcing-Bedingungen und Chart-/Radiusguards bleiben Voraussetzungen. | Prüfer und exakte Endspiel-Inclusionschnittstelle. |
| E/le6 stärkere Paarschnitte |XP spart teils Tauchtiefe, kostet aber deutlich mehr je Aufruf und erzeugt mehr UNKNOWN. | Kein validierter Ganzbaumgewinn; gleiche-Winkel-Kernrelaxation behält ihre Informationsgrenze. | Stärkere Paardeckungen und reproduzierbare Diagnosen. |
| Wave1 gemeinsamer Master |Bei4,67 exakt+960 abgeschlossene lokale Kinder und33,1% weniger vollständig verrechnete CPU;430 exportierte kompakte Klauseln. |2252/6144 Kinder offen;0/6 volle freie-Winkel-Belegungen geschlossen.58,144% diskrete globale Rootverbote sind keine Computequote. | Funktionsfähiger, prüfbarer Konfliktimport mit offenem Rest. |
| Wave1 Minimiererfilter |0/32 neue Abschlüsse unterU;9 exakte Obstruktionen des uniformen Abstiegsfilters; echte oberhalbU-Transitzeugen. | Vereinigung möglicher Kontakte verliert disjunktive Korrelation; über-U-Erfolge lösen unter-U-Rest nicht. | Ableitungsprüfer und präzise Obstruktionszeugen. |
| Wave1 Endspielübergabe |Synthetische Randkontrollen geprüft; echteR034-Restkachel bleibt mit Hülle≈0,055452 außerhalb0,034. |Keine neue reale Restkachel geschlossen. | Vollständig bezeichnete Endspiel-API mit Guards. |

Die vollständige maschinenlesbare Matrix einschließlich zusätzlicher Unterfälle und Belegzuordnung steht in FAILURE_MATRIX.json. Historische Statuswörter wie BEWIESEN oder VERIFIZIERT werden in dieser Übersicht auf ihren ausdrücklich angegebenen Bereich beschränkt. Diese Prüfung wiederholt die historischen Großreplays nicht.

Zwei besonders wichtige Korrekturen: G11s Universalität betrifft die Ungleichung mit den tatsächlich zulässigen Relationen, nicht automatisch die universelle ZahlU. G9s beobachtete Designgrenze betrifft konkrete Sites/Regeln/Boxminima, nicht jede adaptiv gekoppelte globale Ladung. Frühere subjektive Erfolgswahrscheinlichkeiten werden nicht übernommen.

## 2. Frische Originalbefunde jenseits veralteter STATE-Dateien

Gezielt neu gelesen wurde der am27.09. um18:37:57CEST fertig geschriebene N4-Checkpoint `N/n4-portfolio/cc/E1_s12_d11_cvc5p64/run_p1_summary.json`:64/64 Teilfälle UNSAT,329,644132CPU-s und335,303s Wallzeit. Verglichen mit71,883893CPU-s für die entsprechende Einzelinstanz ist das etwa4,586mal mehr Solver-CPU, noch ohne zusätzliche Würfelerzeugung. Eine bessere Lastverteilung auf vielen Kernen wäre eine andere Messgröße und ist hier nicht bewiesen.

Weiter bestätigt ein finales le1-Primärlog39616 Roots,701100 Knoten,370358 Blätter und0fail bei4170,7CPU-s. Das ist ein abgeschlossener lokaler Produktionslauf; daraus wird ohne Gesamt-Domänen-/Zweitprüferbeleg kein neuer Globalclaim. Die le3b-Logs melden zusätzliche lokale Abschlüsse, enthalten aber auch depth/cap-Ergebnisse. le5b/data/summary.json ist erkennbar älter als das weiter fortgeschriebene core_i.log. Diese Fälle zeigen, warum STATE und eine alte summary nicht allein die aktuelle Vollständigkeit beweisen.

N5s finale G-S-Datei sagt ausdrücklich LIMIT. Seine leere Survivor-Liste bedeutet lediglich, dass im abgearbeiteten Ausschnitt kein ungeklärter Survivor gespeichert wurde; sie beweist nicht, dass der Master keine weitere Belegung mehr besitzt. Das alte4,62/4,642/4,645-Programm wird durch die später unabhängig bestätigte4,66001-Front zur Kalibrierung.

## 3. Was80Kerne in2,6 oder12Wochen tatsächlich bereitstellen

Alle Zahlen sind zunächst **Referenzkern-Stunden**, wenn ein Zielkern denselben nutzbaren Durchsatz wie der gemessene Mac-Kern hat. Bei gemessenem Durchsatzverhältnisρ sind die Kapazitäten zusätzlich mitρ zu multiplizieren. Ohne Servermessung istρ unbekannt. Der Faktorη beschreibt die nutzbare Effizienz einschließlich Leerlauf, Lastschieflage und serieller/IO-Anteile.η=0,75/0,5/0,25 sind Szenarien, keine hier gemessenen Servereffizienzen.

| Zeit | Idealη=1 | η=0,75 | η=0,5 | η=0,25 |
|---|---:|---:|---:|---:|
|2Wochen|26.880h|20.160h|13.440h|6.720h|
|6Wochen|80.640h|60.480h|40.320h|20.160h|
|12Wochen|161.280h|120.960h|80.640h|40.320h|

Formel: B=80·168·Wochen·η·ρ. Sie ist in BUDGET.json für alle zwölf Tabellenzeilen exakt rational hinterlegt. Rechenzeit ist nicht allein durch80 zu teilen: Selbst im idealisierten Amdahl-Modell ergeben1% serieller Anteil nur44,69fachen Speedup,5% nur16,16fachen und10% nur8,99fachen; Kommunikation und Speicherdruck können weiter kosten.

Ein finanzierter6-Wochen-Lauf beiη=0,5 würde also höchstens40.320 Referenzkern-Stunden nutzbarer Arbeit erlauben, nicht80.640. Damit wäre z.B. ein endlicher vollständig definierter Auftrag mit genau40.000 solchen Stunden plausibel unterzubringen. Keiner der geprüften globalen Restaufträge besitzt derzeit eine solche obere Kostenschranke.

## 4. Erforderliche Reduktionen unter den historischen Annahmen

**Diese Tabelle berechnet Verhältnisse unter Szenarien, keine gesicherten Laufzeiten des Globalbeweises.**

G6 berichtet für die besten gemessenen Varianten probabilistische untere Konfidenzszenarien von13,95 beziehungsweise950CPU-Jahren für jeweils einen Burns-, E1- beziehungsweiseS007-Festwinkelbaum naheU. Die Voraussetzungen der Knuth-/Wiederholungsauswertung und des gemessenen Knotendurchsatzes bleiben wesentlich. Es sind keine deterministischen oberen Restkostengrenzen. Wenn selbst ein unteres Szenario über dem Budget liegt, zeigt das die nötige Verbesserung; wenn es darunter liegt, ist damit noch kein vollständiger Lauf bezahlbar bewiesen.

| Historisches Kostenszenario |2Wochen ideal|6Wochen ideal|12Wochen ideal|6Wochen beiη=0,5|
|---|---:|---:|---:|---:|
| G6 Burns:13CPU-Jahre, ein Profil |4,24×|1,41×|0,71×|2,82×|
| G6 E1:95CPU-Jahre, ein Profil |30,96×|10,32×|5,16×|20,64×|
| G6 S007:950CPU-Jahre, ein Profil |309,60×|103,20×|51,60×|206,40×|
| N2 gerundetes altes Gesamtmodell3·10^10CPU-h |1.116.071×|372.024×|186.012×|744.048×|

Ein Wert0,71 bedeutet nur, dass die untere Szenariogröße unter der idealen Kapazität liegt. Er ist kein GO. Außerdem wären die G6-Profile nur einzelne feste Winkelkonfigurationen; freie Winkel, weitere Typen und Gleichheitsfälle kommen hinzu und sind in dieser Tabelle nicht bewertet.

Das N2-Modell ist besonders vorsichtig zu lesen. DESIGN.md benutzt8,4·10^7 Cube-Survivors, etwa4·10^11 Zellen je Würfel als geometrischen Mittelwert dreier Stichproben und angenommene3Mikrosekunden pro Zelle nach sehr optimistischen Implementierungsverbesserungen. Das exakte Produkt ist2,8·10^10CPU-h, gerundet3·10^10. Weder der Stichprobenmittelwert noch die3Mikrosekunden sind ein bewiesener globaler Grenzwert. Die im Bericht teils verwendete Formulierung „≥3·10^10“ darf daher nicht als mathematische CPU-Untergrenze weitergeschrieben werden. Die gemessenen ursprünglichen Oraclekosten lagen vielmehr in Millisekunden, die angenommene Beschleunigung war bereits im Modell enthalten.

Auch die Bezeichnung „Boden2^29“ ist nur für die untersuchten Tauchgänge belegt. Aus minimaler beobachteter Tiefe29 folgt nicht, dass jeder Blattpfad29 Splits braucht. Eine solche Aussage würde einen separaten universellen Beweis benötigen. Das Projekt kann deshalb weder einen sicheren Globalzeitbedarf von3·10^10Stunden noch dessen Gegenteil behaupten. Der solide Schluss lautet: Die erprobte Cube-Strategie hat keine belastbare bezahlbare Restkostenschranke geliefert und ihre Messungen sprechen stark gegen schlichtes Hochskalieren.

## 5. Exakt zählbare Bibliotheksarbeit ist etwas anderes als der Globalabschluss

Eine vollständige ungeordnete3-/4-Quadratbibliothek bei36 Tiles und vier Winkelklassen besitzt exakt

C(36,3)·4^3+C(36,4)·4^4 =456.960+15.079.680 = **15.536.640 Zellen**.

Diese Zahl ist beweisbar und wurde unabhängig über ganzzahlige Binomialrekurrenz kontrolliert. Sie ist viel kleiner als die147.703.866.897.884.774.400 formalen17er-Ausgangszustände, sagt aber nicht, dass3-/4-Konflikte zum globalen Schluss ausreichen. Schon Wave1 ließ nach allen dort gewonnenen Konflikten harte lokale Zellen offen.

| Angenommene gesamte Kosten je Bibliothekszelle | Ganze Bibliothek |
|---|---:|
|0,01s|43,16CPU-h|
|0,1s|431,57CPU-h|
|1s|4315,73CPU-h|
|10s|43.157,33CPU-h|
|60s|258.944CPU-h|

Bei6Wochen undη=0,5 liegt die zulässige Durchschnittszeit dieser Bibliothek bei9,3426s je Zelle; bei2Wochenη=0,5 bei3,1142s. Der lokale Wave1-Trainingsblock inklusive seiner Importzweitprüfung benötigte im Mittel0,00762749s je Zelle. Ihn unverändert auf die gesamte Bibliothek zu übertragen ergäbe32,92CPU-h, ist aber ausdrücklich keine validierte globale Kostenprognose: Andere Supports, mehr UNKNOWN, Zertifikatgrößen und der harte Rest können anders aussehen. Selbst eine ideal kostenlose vollständige Viererbibliothek wäre noch kein Optimalbeweis.

**Während dieses Audits hat der Root-Agent eine gezielte mathematische Gegenprüfung genau dieser Lücke produziert:** Eine feste17er-Belegung beiL=4,67 besitzt für jede ihrer2380 Viererunterbelegungen einen exakt geprüften eigenständigen Packungszeugen. PRODUCTION.json meldet2380/2380 und0offen bei17,396CPU-s. INDEPENDENT_CHECK.json bestätigt alle2380 mit eigenem Vertex-/SAT-Prüfer in1,147CPU-s und13 erfolgreichen Kontrollen. Deshalb kann kein Nogood aus höchstens vier dieser positiven groben Tile-/Winkelliterale, das allein auf der Unmöglichkeit der entsprechenden isolierten Teilpackung beruht, die gesamte Belegung eliminieren. Dies gilt ausdrücklich nicht für kurze Klauseln, die zusätzlich aus globaler Nicht-Erweiterbarkeit auf17 Quadrate hergeleitet werden. Jede kleinere Teilmenge ist durch Einschränkung eines Viererzeugen ebenfalls realisierbar. Die Zeugen dürfen je Vierergruppe verschieden sein: Gerade deshalb entsteht daraus **keine gemeinsame17-Quadrate-Packung**.

Damit ist eine vollständige15,5-Millionen-Bibliothek isolierter Vierer-Teilpackungskonflikte allein als Globalstrategie strukturell unzureichend, unabhängig von ihrem Rechenpreis. Höhere Supports, feinere Boxen/Winkelklassen, globale PB-/Charging-/Momentbedingungen oder eine echte Minimiererreduktion sind dadurch nicht widerlegt. Die Kostenhülle bleibt eine Bausteinrechnung, wird aber nicht als Begründung für deren massenhafte Produktion empfohlen.

## 6. Der fehlende Beweisschritt lässt sich präzise benennen

Die bekannten Werkzeuge haben drei verschiedene Lücken:

1. **Mathematische Reduktion:** Keine vorhandene geprüfte Aussage zwingt jede hypothetische17-Packung unterU in einen endlichen bereits geschlossenen Katalog oder eine vollständig gelöste Restfamilie. Minimiererbedingungen können helfen, benötigen aber sämtliche aktiven Alternativen einschließlich Degenerationen.
2. **Vollständiger Restabschluss:** Die vollständige äußere Tile-/Winkeldomäne lässt sich definieren; ihre rechnerische oder theoretische Ausschließung ist nicht vollzogen. Ein schneller einzelner Block, viele Klauseln oder ein hoher diskreter Killanteil ersetzen diesen Abschluss nicht.
3. **Endpunkt:** Klauseln bei4,67 lassen sich nicht ungeprüft auf größere Zielseiten übertragen. Auch beliebig viele endlich gewählte rationale Ziele unterU beweisen den Endpunkt nicht. Erforderlich wäre entweder ein bewiesener Übergang zu vollständigen lokalen Endspielen oder eine direkt scharfe globale Ungleichung/ein vollständiger Minimiererausschluss bisU.

Eine Wochen-/Monatsaussage ist erst gerechtfertigt, wenn diese logischen Fragen auf einen tatsächlich endlichen, vollständig belegten Rechenauftrag reduziert sind und dessen gesamte Restkosten einschließlich der schweren offenen Fälle, Proofgenerierung, Speicherung und Replay innerhalb des Budgets kontrolliert werden. Das ist derzeit für keinen vorhandenen Ansatz gezeigt. Insbesondere ist weder die historische Erfolgsschätzung noch die Annahme,80Kerne würden einen ungemessenen Rest schon erledigen, eine Ersatzbegründung.

## Reproduzierbare Artefakte

- audit.py: read-only Quellenaufnahme und exakte Budget-/Kardinalitätsrechnung.
- SOURCES.json und sources/:62 gehashte Quellen, einschließlich gezielt neuer Originalcheckpoint.
- build_matrix.py und FAILURE_MATRIX.json:19 abgegrenzte Befunde mit Evidenzstatus.
- BUDGET.json:alle12 Effizienzszenarien, exakte Quotienten, Amdahl- und Bibliothekskosten.
- check.py und CHECK.json:Quellhashes, ganzzahlige Kardinalitäten und alle Budgetgleichungen unabhängig nachgerechnet; PASS.

Die vorhandenen Dateien beantworten somit die Kosten- und Methodenfrage evidenzbasiert. Sie behaupten weder eine neue Untergrenze noch einen vollständigen globalen Beweisweg. Der neue Vierer-Gegenzeuge ist gesondert unabhängig exakt geprüft und in der Matrix mit seinem beschränkten Gültigkeitsbereich verbindlich aufgenommen.

## Aktualisierender Nachtrag nach dem historischen Audit

Der inzwischen abgeschlossene unabhängige Vereinigungsreplay in ../cluster-barrier/angle-extension/UNION_INDEPENDENT_CHECK.json bestätigt121 exakte Teilpackungszeugen und volle Abwärtsdeckung bisSupport9 bei4,675. Der im Audit noch fehlende Sechser ist positiv geklärt. Das verschärft die dortige isolierte Vierer-/Fünferbarriere; es erzeugt weder eine gemeinsame17er-Packung noch eine Computeersparnisquote. Die aktuelle Abschlussspezifikation und die ersetzten Folgeexperimente stehen in COMPLETION_CONTRACT.md; die zusätzlichen Quellenhashes in COMPLETION_SOURCES.json. BUDGET_CERTIFIED bleibt false.
