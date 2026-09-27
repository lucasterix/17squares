# Phase 3: frischer Global-Intake und vier voneinander unabhängige Piloten

Erhebung 27.09.2026, 18:32–18:35 CEST. Originalwurzel `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2`. Nur gelesen; keine Originaldatei verändert, kein Prozess gestoppt, kein schwerer Lauf gestartet. 85 kleine Quellen (839413 Bytes) wurden unter `phase3-global/intake/` frisch gesichert. Alle waren während ihres jeweiligen Lesevorgangs stabil; das ist kein atomarer Schnappschuss aller laufenden Jobs. Dateihashes, Zeitstempel und Rohzahlen stehen in `reviews/INTAKE.json`.

## Entscheidungsrelevanter Befund

Es gibt **weiterverwendbare globale Infrastruktur**, aber noch keinen experimentell belegten kalkulierbaren Weg bis zum vollständigen Optimalitätsbeweis. Der jüngste aktive N4-Lauf liefert reale Solverfortschritte auf Teilinstanzen; N5 besitzt einen schnellen gemeinsamen Klassenmaster mit beweisfähigen lokalen Klauseln; le6 hat neue Kontrollmessungen fertiggestellt. Diese Kontrollen sprechen gegen die einfache Hoffnung, durch stärkere Paarrelaxationen oder andere Einzelsquare-Splitregeln allein den globalen Engpass zu beseitigen.

Das unmittelbar wertvollste Globalstück ist jetzt **Klauseltransport und wiederverwendbares Lernen im gemeinsamen Master, auf Zielseiten oberhalb der aktuellen Front**, begleitet von einer ehrlichen Totalarbeitsmessung. Einzelne weitere Becken zu zertifizieren, einen älteren LIMIT-Lauf unverändert zu wiederholen oder Druck-/Lean-Artefakte zu erzeugen ist dafür nicht erforderlich.

## 1. Aktuelle Front und richtige Zielschwelle

Der neue Arbeitsordner enthält einen abgeschlossenen, heute unabhängig reproduzierten Nachweis:

`experiments/kleddamag-466001-full/theorem.json`

Status `PASS_COMPLETE_SEVENTEEN_SQUARE_EXCLUSION`, Ziel `466001/100000`, alle 2168 Intervalle in beiden Implementierungen mit identischen Minima und Zellzahlen; Budget 17000402008, Mindestladung 1000026844, Überschuss 54340, acht Negativkontrollen. Dies ist die externe Kleddamag-Schranke mit gepinntem Commit `57519bb74085157cb7047ae94c599bce4a006430`; der neue Arbeitslauf hat sie repliziert. Der Intake hat diesen großen Replay nicht nochmals ausgeführt. [Gepinnte Originalquelle](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/bounds/4.66001/PROOF.md)

Damit ist der hier übernommene Stand **4,66001 < s₁₇ ≤ U≈4,675530093604551**. Alle vorhandenen N5-Ziele **4,62, 4,642 und 4,645 sind Kalibrierung**, keine neue Front. Nützliche nächste Messpunkte sind beispielsweise 4,661 und 4,67 sowie U−10⁻⁴, sofern die Eingaben dafür mathematisch neu validiert werden.

Wichtig: Ein bei 4,62 bewiesenes geometrisches Nogood muss bei 4,67 nicht gelten. Ebenso gelten die bei 4,645 erzeugten Ladungstabellen laut Code nur für T≤4,645 via Zentren-Skalierung. Sie dürfen für größere T nicht einfach weiterbenutzt werden. Ein volles Optimalitätsargument erfordert schließlich Abdeckung bis **U**, mit gültiger Übergabe der E1-Nähe an den lokalen Satz; eine endliche Folge von UNSAT-Läufen bei U−ε beweist für sich nicht s₁₇=U.

## 2. Lebendiger Status statt STATE-Text

| Strang | Zustand bei Erhebung | Belastbarer Beleg |
|---|---|---|
| N4 Portfolio | **aktiv**; cvc5part64/opensmt-Cubephase seit 18:32:22 | `logs/queue.log`; PID 94815 `code/cc_run.py run cc/E1_s12_d11_cvc5p64 opensmt 1 300 p1`, aktives OpenSMT-Kind; noch kein Summary um 18:35 |
| N5 G-S Klassenmaster | beendet seit 17:53:39, **LIMIT** | `out/cal462_D3.json`, `logs/cal462_D3.stdout/.time` |
| N5 G-P Ladungsleiter | Seed-Transport fertig seit 17:29:38; kein eigentlicher neuer Ladder-Abschluss dokumentiert | `logs/queue.log` endet `SEED4642 DONE`; Tabellen/Bündel vorhanden |
| E/le6 Cluster-Cuts | Queue2 und Queue3 **fertig** seit 18:12:14 bzw. 18:27:51 | beide Queuelogs enthalten vollständige `rc=0`-Abschlüsse und DONE; neue JSONs vorhanden |

Die STATE-Dateien enden deutlich früher. Insbesondere die le6-Splitpolicy-Ergebnisse und N4-Cube-Messungen fehlen dort noch. In keinem der vier Stränge liegt ein finaler globaler RESULT-Abschluss vor, der diese neuen Daten bereits integriert.

## 3. N4: fertige Benchmarks, richtige Reichweite

### Feste Winkel und feste Trennungspräfixe

`N/n4-portfolio/results/ladder_opensmt.jsonl` belegt für OpenSMT:

| Instanz | CPU-s | Ergebnis |
|---|---:|---|
| E1_s12_d14 | 1,815 | UNSAT |
| E1_s12_d12 | 61,311 | UNSAT |
| E1_s12_d11 | 71,884 | UNSAT |
| E1_s12_p13 / p12 / p11 / p10 | 148,695 / 114,151 / 130,198 / 128,397 | UNSAT |
| E1_s12_p9 / p8 | 191,447 / 250,150 | UNSAT |
| E1_s12_p7 | 301,275 | Timeout, SIGXCPU |
| Burns_s21_d10 / d8 | 0,081 / 0,126 | UNSAT |
| Burns_s21_d6 | 301,261 | Timeout |

Der E1-Ladder-Lauf endet am ersten Timeout. Die später im ursprünglichen Kommando aufgezählten p6…p1/full wurden damit **nicht** sämtlich ausgeführt. `ladder_run.py`-Exit 0 ist kein Erfolg für die gesamte angegebene Liste.

Die Instanz `E1_s12_d11` hat laut `inst/index.json` 17 **feste** Winkel, 14 festgelegte Trennungsliterale, Seite 4,675430093604551. Die −39,804958°-Darstellung der sechs gleichen Quadratwinkel ist im Solverprofil eine gültige modulo-90°-Orientierung; sie ist nicht die unveränderte positive 50,195°-Wortkonvention des lokalen E1-Checkers.

Gegenmessungen auf derselben E1_d11-Instanz: cvc5_ms 252,036 CPU-s, Yices 311,270. Für E1_d12: 136,633 bzw. 220,365. OpenSMT ist also auf diesen Instanzen tatsächlich schneller. Die n11-Kontrolle `Trump11_0.002` löst OpenSMT in 166,540 CPU-s, cvc5 in 309,185, Yices in 537,788. Das ist ein **festes 11-Winkelprofil**, kein universeller freier n=11-Beweis.

### Cube-and-conquer: erster Lauf ist kein Gewinn

`cc/E1_s12_d11_face128/run_p1_summary.json` ist um 18:32:18 fertig:

- 585 erzeugte Cubes; 585/585 UNSAT durch OpenSMT;
- Summe 227,603 CPU-s, Maximum 63,233, Median 0,0302;
- 251,465 s Wall bei einem Worker, dazu Cube-Generierung mit 95 s Wall.

Gegen dieselbe unpartitionierte OpenSMT-Instanz mit 71,884 CPU-s sind das **3,17× mehr Solver-CPU**, noch ohne Generierung. Parallelisierung könnte Wallzeit verändern, behebt aber diesen Totalarbeitsnachteil nicht automatisch. Die zweite Variante cvc5part64 war beim Snapshot noch aktiv; deren unfertige Ergebnisse werden nicht als endgültiger Speedup ausgegeben.

### Freie Winkel: nur lokale Boxpiloten

`results/pilot.jsonl`: QF_LRA-HULL bei E1_d16, L=U−0,001, 17 Winkel ±0,05° in 35,345 CPU-s; ±0,1° in 48,740; ±0,2° in 21,505. Bei U−0,0001 und ±0,05°: 17,011 CPU-s. Alle UNSAT-Antworten. Größere Boxen müssen nicht langsamer sein, weil der Solver seine Suchstrategie ändert; daraus folgt kein Monotoniebruch des geometrischen Problems. Polynomiell kodierte freie Winkel scheitern hier bei z3/Yices am 240-s-Limit. HULL-Soundness, vollständige Statement-Abdeckung und unabhängige Beweiskette müssen getrennt verifiziert werden.

**Gültigkeitsgrenze:** Diese Messungen sind Solverantworten/Float-Benchmarkdaten. SAFE-Datenprüfungen und der vorbereitete CPC/Ethos-Weg sind wertvoll, machen aber noch nicht jede neue UNSAT-Zeile zu einem unabhängig nachgerechneten Satz. `results/projection.json` extrapoliert nur aus vier tiefen Zellen; diese alte Kurvenanpassung ist kein belastbares globales Arbeitsbudget.

## 4. N5 G-S: schnelle gemeinsame Suche, fehlender Gesamtschluss

Finale Kalibrierung `out/cal462_D3.json` bei T=4,62, D=3:

- `status=LIMIT`, 1800,2 CPU-s, 3362 Iterationen;
- 94302 Oracle-Aufrufe, 3362 Basisklauseln, 93288 hinzugefügte Instanzen;
- 2766 direkte lokale und 328 direkte volle Widerlegungen;
- 268 geschlossene Refinementbäume, 5226 Refinementzellen, 0 offene Refinementbäume;
- 0 Survivors und 0 Survivor-Nogoods in diesem Lauf;
- Klassenverallgemeinerung/Oracle dominieren; `t_master=109,67 s` ist nur ein kleiner Teil.

„0 Survivors“ bedeutet lediglich, dass die bisher bearbeiteten Mastermodelle widerlegt wurden. Der Master wurde nicht erschöpft. Die internen Teilzeitfelder sind verschachtelt und dürfen nicht naiv summiert werden.

Weiterverwendbar sind `src/cm2.py`, die hierarchischen Winkel-Literale, `src/refine.py`, `src/check_clauses.py`, `src_n2/check_proof.py`, die konkret protokollierten Klauseln/Translationen und das Statistikjournal. Der Checker überprüft Literale, Boxen, Farkasbäume und erlaubte D₄-/Translationsinstanzen. Er kann `end=LIMIT` trotzdem mit Exit 0 akzeptieren: dies besagt **nur Klauselkorrektheit**. Er zählt zudem unzertifizierte Survivor-Nogoods; deren bloße Anwesenheit macht seinen Exitcode nicht zwingend ungleich 0. Für einen späteren globalen Abschluss sind daher gesonderte Guards `end=UNSAT`, `survivor_ng_uncertified=0`, überprüfte Masteraxiome und eine finale Master-Widerlegung notwendig.

Die stärkeren Klassen-/AOF-Caps im G-S-Master unterscheiden sich von den konservativeren G-P-Caps (c0≤13 versus ≤14). Vergleiche der beiden Methoden müssen diese Axiome angleichen oder getrennt ausweisen.

**Recovery-Lücke:** `cm2.py` besitzt keinen Resume-Parameter oder Replay-Loader und öffnet `.certs.jsonl.gz` mit `wt` sowie `.stats.jsonl` mit `w`. Das vorhandene gzip ist ein Beweisjournal, **kein direkt wiederaufnehmbarer Suchcheckpoint**. Ein naiver Neustart mit demselben `--out` überschreibt den Verlauf. Ein überprüfter Klausel-Import mit Wiederherstellung des Masters ist deshalb ein konkretes Global-Infrastrukturstück.

## 5. N5 G-P: konkrete Bündel, noch kein Leiterabschluss

Die finalen Primärergebnisse sind unverändert:

| Ziel / Klasse | Ergebnis |
|---|---|
| 4,645, tiefster n2-S7-Survivor | LB 1,0617095504; eigenes Bündel tötet diese Klasse |
| 4,645, tiefster n2-S6-Survivor | LB 1,0568195765; eigenes Bündel tötet diese Klasse |
| 4,645, E1-Klasse | LB 0,9938440370; nicht getötet; nichtkonvergierte Design-UB 1,0018892008 |
| 4,642, E1-Klasse | LBsum 1000912735913 > M 999999999376; Verhältnis 1,00091273654; Primär-killed |

Das sind keine universellen s₁₇-Schranken. Die letztere kleine positive Marge braucht einen zweiten exakten Rechenpfad. Ein nichtkonvergiertes Design-UB ist keine bewiesene universelle Unmöglichkeit jeder möglichen Ladungsmethode. Der aktuelle Datenbestand beweist weder GO noch NO-GO der ganzen Familie bei 4,66…U.

Die sieben transportierten Startbündel/-tabellen bei 4,642 sind seit 17:29:38 fertig. `src/loop.py` implementiert tatsächlich den Kelley-Zyklus Master→tiefste Survivor→Bündeldesign→exakte Tabelle→Master und einen `--start_it`-Resume aus `out/ladder_<tag>.jsonl`. Ein neuer Loop mit finalem globalem Abschluss ist jedoch nicht ausgeführt dokumentiert. Zudem ist ein HiGHS-INFEASIBLE im Loop ausdrücklich nur ein Signal, danach die exakte Masterzertifikation separat zu starten.

## 6. le6: neue Kontrollen schließen einfache Hoffnung aus

Alle folgenden Werte sind FLOAT/Beobachtungen des beschriebenen Suchbaums, keine mathematischen Baumuntergrenzen.

| Lauf | Dives | Tiefe min / Median | CPU pro Call | Kernaussage |
|---|---:|---:|---:|---|
| E1@4,645 Basis | 376 | 29 / 37 | 53,6 ms | Vergleichsstandard |
| E1@4,645 XP, unabhängig | 88 | 27 / 36 | 141,2 ms | etwas flacher, deutlich teurer; UNK 26,3% statt 13,2% |
| E1@4,645 Violationsplit | 52 | 87 / 111 | 41,7 ms | deutlich tiefer |
| E1@4,645 Strong branching | 20 | 80 / 108 | 13,6 ms | 18079 Calls; deutlich schlechtere Gesamtarbeit |
| E1@4,645 XP+Strong | 8 | 31 / 59 | 93,5 ms | keine Entlastung des Engpasses belegt |
| E1@U−10⁻⁴ Basis | 121 | 29 / 38 | 50,7 ms | tiefer Boden bleibt |
| E1@U−10⁻⁴ XP, unabhängig | 38 | 29 / 38 | 140,3 ms | Boden unverändert, UNK 28,1% |

Der U-nahe gepaarte XP-Replay bearbeitet 121 Basispfade, hat aber 27 neue nicht-INF-Blätter. Der gemeldete Knuthmittelwert fällt nur von 1,468·10¹⁶ auf 1,258·10¹⁶, während ein Call etwa fünfmal so teuer wird. Diese Mittelwerte werden zusätzlich durch die folgende Auswertungswahl verzerrt.

**Konkreter Methodikfehler für Performance-Schlüsse:** `src/replay17.py` sortiert standardmäßig die flachsten Dives zuerst (`--order shallow`). Unter Zeitlimit entstehen daher nichtrepräsentative Präfixe. Außerdem wird `knuth_cut_paths` nur über neue INF-Blätter gemittelt, während `knuth_base` alle bearbeiteten Basispfade enthält; `leaf_not_inf` verschwindet aus dem Erfolgsdurchschnitt. Eine scheinbar stark verkleinerte Knuthzahl bei C3/LAB/XP ist deshalb kein fairer Faktor für den gesamten Baum. Beim konservativen kombinierten Oracle müssten unentschiedene neue Blätter auf die alte Methode zurückfallen, samt deren Kosten, und die identischen Pfade müssten gleich gewichtet bleiben.

Die unabhängig neu gezogenen 38 XP-Dives bei U−10⁻⁴ liefern zwar eine viel kleinere Knuthzahl als 121 Basisdives; bei solch schwanzlastigen Schätzern und unterschiedlichen Stichproben ist das kein nachgewiesener Global-Speedup. Ebenso belegen gemessene Mindesttiefen nur diese Stichproben, kein universelles No-Go-Theorem.

## 7. Recovery: exakte Ein-/Ausgabeschnittstellen

Alle folgenden Operationen sind **Vorlagen für isolierte Arbeitskopien**, keine Aufforderung, Originalskripte erneut auf ihren Originalausgaben zu starten. Der aktive N4-Job läuft bereits und soll nicht dupliziert werden. `phase3-global/intake` enthält bewusst kleine Ergebnisse, keine vollständige ausführbare Kopie aller Abhängigkeiten.

| Baustein | Fertiger Input / Einstieg | Output / Wiederaufnahmegrenze |
|---|---|---|
| G-S Klauselprüfung | `src/check_clauses.py out/cal462_D3.certs.jsonl.gz data` | JSON-Prüfsummary auf stdout; benötigt lokal vendorte `src_n2`-Checker, Tabellenhashes. Bestätigt Klauseln, nicht UNSAT. |
| G-S kontrollierter neuer Pilot | `src/cm2.py --T <rational> --tables <validierte Liste> --depth 3 --refine 200 --time_limit <neues Limit> --out <neuer Stamm>` | `.json`, `.stats.jsonl`, `.certs.jsonl.gz`. Kein Resume. Für T>4,645 neue Tabellen oder `--no_charges`; auch dann übrige Masteraxiome auditieren. |
| G-P lokaler Ceiling-Gate | `src/ceiling.py --T <rational> --src E1 --iters <cap> --budget_s <cap> --export --out <neuer Stamm>` | `.json`, `.log`, konkretes `..._bundle.json`; keine automatische vollständige globale Prüfung. |
| G-P Tabellenbildung | `ext/g9/src/tables.py --bundle <bundle.json> --n 6 --out <table.json>` | exakte ganzzahlige Tabelle im Primärpfad; unabhängiger zweiter Pfad zusätzlich nötig. |
| G-P Master | `src/ladder_mip.py --tables <Liste> --K 4 --time_limit <cap> --out <json>` | unterschiedliche Klassen-Zählvektoren N und integernachgeprüfte Survivors; MIP-Suchstatus bleibt FLOAT. |
| G-P Loop | `src/loop.py --T <T> --tag <neu> --lib <Tabellen> --K 4 --max_bundles <cap> ...` | `out/ladder_<tag>.jsonl`, `out/mip_<tag>_itNN.json`, Targets/Bündel/Tabellen, CPU-Ledger; Resume über `--start_it`, Tag/History/Tabellenpfade konsistent halten. |
| le6 identische Pfade | `src/replay17.py --src out/e1_U_base.json --xp --smart --order original --out <neu>` | deterministischer gepaarter Datensatz; vor Erfolgsbewertung oben beschriebene Zensierung beheben. Basispfade sind in `per_dive` gespeichert. |
| le6 Oracle | `src/ccuts.py`: OracleCC / C3Tables; `src/dive17.py` | XP/LIN/LAB/C3-Module und vollständige lokale Pfade; Samplingkontrollen aus `src/test_cuts.py`; kein automatischer neuer unabhängiger Proofchecker für alle Cuts. |
| N4 einzelne Instanz | `code/portfolio.py <result.jsonl> <CPUcap> <configs> <instnames>` | Instanz über `inst/index.json` identifizierbar; enthält SHA/Seite/Winkel/Faces. Ausgaben teils append/skip, vor Restart Codepfad lesen. |
| N4 Boxlift | `code/box_encode.py --cell <name> --dL <...> --delta <...> --vary all --out <neu>` | feste/HULL/polynomiale Boxformate; anschließend Safe-Encoding- und Positivkontrollen, nicht nur Solverlauf. |
| N4 Cube-Run | `code/cc_run.py gen ...`; `code/cc_run.py run <dir> opensmt 1 <cap> <neuer_tag>` | `cubes.json`, SMТ2-Cubes, `run_<tag>.jsonl`, Summary. `run` öffnet Ausgabe mit `w` und hat **keinen per-cube Resume**. |
| N4 Beweisroute | `code/proof_run.py <result.jsonl> <cap> <extra> <instnames>` | CPC/Ethos-Belege; in-file Referenzbindung verwenden; die frühere CLI-Referenzoption hat manipulierte Referenzen nicht sicher erkannt. |

Vor Portierung speziell ändern: N4 `code/env.sh` setzt absolute Originalwurzel; G-S `src/cm.py` schreibt ALERT an einen absoluten Originalpfad; G-P `src/sample_cubes.py` enthält absolute G8-Quelle. Ein neues `cwd` allein isoliert diese Programme nicht. Alle Hash-/T-/Klassen-/Symmetrieannahmen müssen mit dem übernommenen Beweisjournal verbunden bleiben.

## 8. Vier unabhängige Pilotaufträge mit vorab messbaren Gates

Die folgenden Grenzen sind **neu vorgeschlagene Experimentgates**, keine historischen Resultate und keine eigenständige Budgetfreigabe. Die Aufträge lassen sich von vier Astra-Agenten in getrennten Ordnern ohne gegenseitige Dateimutationen bearbeiten. Keine Lean-/Publikationsarbeit. **Aktuelle Plattform ist ausschließlich der Mac.** Agenten können Analyse/Implementierung parallel erledigen, CPU-intensive Pilotmessungen müssen auf dem Mac klein und koordiniert bleiben. Ein 80-Kern-System wird weder vorausgesetzt noch jetzt empfohlen; es käme erst nach einem belegten tragfähigen Globalweg oder großem, nachgerechnetem Strukturfortschritt infrage. Höhere Parallelität ist kein Ersatz für ein gesunkenes Gesamtarbeitsbudget.

### Pilot A — Beweisbarer Klauseltransport statt Neustart des Klassenmasters

**Hypothese:** Der gemeinsame G-S-Master kann durch geprüften Import und Generalisierung derselben lokalen Konflikte große Familien verschiedener Belegungsmuster erschlagen; der Gewinn entsteht im Musterraum, nicht durch einen schnelleren Einzelbaum.

**Auftrag:** Erst vorhandenes Klauseljournal prüfen; danach einen Resume-/Replay-Loader bauen, der ausschließlich verifizierte lokale Klauseln und erlaubte Transformationen wieder einspielt. Einen deterministischen Held-out-Satz von Masterkandidaten verwenden. Test zunächst gleicher T=4,62 zur technischen Kontrolle, danach neue kleine Quellen bei T=4,661/4,67 ohne ungültig übernommene 4,645-Charges. Masteraxiome und Schluss-UNSAT getrennt protokollieren.

**Messung:** Anteil zusätzlicher Kandidaten, die ohne neue Geometrie durch importierte Klauseln verschwinden; Zeit pro neuer, nichtduplizierter zulässiger Konfliktinstanz; Speicher; verbleibende Kandidaten unter einem festgelegten Präfix; Abschluss eines definierten endlichen Minimasters.

**Fortschrittsgate:** Exakter Journalcheck plus mindestens ein vollständiger beschränkter Masterabschluss; im Held-out-Test ≥10× weniger Geometriezeit bei höchstens 2× Master-/Speicheraufwand. Der Faktor gilt nur für denselben Arbeitsraum.

**Abbruch:** Nur Duplikate oder geringere Seiten transferierbar; keine Breitenwirkung oberhalb4,66001; unzertifizierte Survivor-Nogoods nötig; Masterabschluss nicht unabhängig nachvollziehbar. Dann keine bloße Verlängerung des Kalibrierungslaufs.

### Pilot B — N4-UNSAT als transportable geometrische Konfliktklausel

**Hypothese:** Ein schneller SMT-Solver kann auf Winkelboxen größere Konfliktstützen finden als das bestehende Oracle, die danach auf viele Masterkandidaten übertragbar sind.

**Auftrag:** Eine feste Sammlung ungelöster flacher Masterzellen aus A-unabhängig eingefrorenen Daten definieren. Kodierung von freien Winkelboxen und containment/SAT-Disjunktionen beweisbar verknüpfen. Auf kleinem, identischem Satz OpenSMT/cvc5 mit proof-producing Route gegenüber n2 prüfen; anschließend aus drei UNSAT-Fällen Stützmenge und D₄-/Translationsbedingungen extrahieren. Die aktuell laufende N4-Queue nicht verdoppeln.

**Messung:** Total-CPU einschließlich Kodierung, Beweisextraktion, unabhängiger Prüfung und Generalisierung; Zahl unterschiedlicher dadurch ausgeschlossener Masterbelegungen; Fensterreichweite; Größen von CPC/Farkas-Proofs. Feste Winkelprofile ausdrücklich separat ausweisen.

**Fortschrittsgate:** Drei vollständig geprüfte freie-Winkel-Refutationen mit nachgewiesener Mehrfachanwendung und ≥10× weniger Totalarbeit auf der vorab festgelegten Vergleichsmenge; oder deutlich gröbere validierte Fenster bei vergleichbarem Gesamtbudget.

**Abbruch:** Nur tiefe feste Profile werden schneller; Proofkosten vernichten Vorteil; Cubing erhöht Gesamt-CPU wie face128; keine sichere Konfliktverkleinerung/Übertragung. Ein niedriger Median bei vielen trivialen Cubes zählt nicht.

### Pilot C — Drei-/Vierquadrate-Geometrie überwindet den Paar-Kernboden?

**Hypothese:** Echte gemeinsame Winkel-/Zentrenkompatibilität kleiner Cluster schließt grobe Klassenzellen, die jede getrennte Paarrelaxation überleben; dies ist stärker als XP und andere Splitreihenfolge.

**Auftrag:** Zunächst die fertigen le6-Replays ohne Zensierung neu auswerten. Dann auf einem eingefrorenen Satz der flachsten E1- und Zufallsbelegungszellen bei T=4,67 kurze 3-/4-Quadrat-Cluster auswählen und genaue geometrische Cluster-Nogoods entwickeln. `C3Tables` als Startinterface, aber direkte gemeinsame Variable statt bloßer unabhängiger Paarprüfung kritisch prüfen. Nur lokal beweisbare Konflikte, keine behauptete Packung aus FEAS der Relaxation.

**Messung:** Anteil bereits vor Lokalisierung aller17 Winkel ausgeschlossener Zellen, Supportgröße, CPU pro generalisiertem Nogood, Breitenwirkung auf unabhängigen Mustern, Timeoutanteil und kombinierter Fallback-Aufwand.

**Fortschrittsgate:** Mindestens ein exaktes grobes Konfliktzertifikat, das die paarweise exakte Relaxation nachweislich nicht ausschließen kann; anschließend ≥10% Schließungsrate im vorab festgelegten groben Held-out-Satz bei tragfähigen Kosten. Erst das ist eine neue Schranke, nicht nur Suchheuristik.

**Abbruch:** Konflikte erscheinen erst nach demselben 17-Winkel-Splitting; reine Paarkern-Pseudopackungen bleiben unverändert; Vorteil existiert nur nach Weglassen der UNK-Fälle. Die neuen pstrong/pviol-Daten rechtfertigen keine weitere Splitpolicy-Optimierung ohne Strukturänderung.

### Pilot D — Globales Ladebudget-Gate oberhalb der Front, inklusive E1-Obstruktion

**Hypothese:** Angepasste, lokal informationsabhängige Ladungsbündel können bei T≥4,661 große Masterfamilien entfernen; rein eingefrorene Punktgewichte sind nahe U nicht ausreichend, und dieser Unterschied muss vor weiterer Optimierung geprüft werden.

**Auftrag:** N5-G-P-Zielklassen auf T=4,661 und4,67 **neu** abbilden, E1/Burns plus einen festen Satz der tiefsten unterschiedlichen N-Klassen verwenden. Vor großem Loop pro Klasse zulässige Design-LB und belastbare, nur auf die konkrete Designfamilie bezogene Ceiling-Obstruktion bestimmen. Erfolgreiche Bündel mit zweitem exaktem Tabellenpfad kontrollieren; ansonsten eine explizite duale Obstruktion konstruieren. Keine alten4,642-Tabellen hochskalieren.

**Messung:** Marge Σmin−M, pro-T/Designfamilie korrekte Ober-/Untergrenzen, Anteil getöteter unterschiedlicher N, Bündelwachstum, Plateauverhalten; exakter Masterabschluss auf einem vorab begrenzten Ausschnitt.

**Fortschrittsgate:** Positive zweiteilig geprüfte Marge auf allen benannten schwierigen Kontrollklassen **und** substantielle Masterelimination oberhalb4,66001; oder ein sauberes No-Go nur für die untersuchte Designfamilie, das weitere nutzlose Optimierung verhindert.

**Abbruch:** E1 bleibt nach belastbarem Familien-Ceiling bei≤1; nur bekannte leichte Klassen werden getötet; Marge verschwindet bei unabhängiger Prüfung; kein Transfer über4,66001 hinaus. Ein fertiger globaler Beweis müsste zusätzlich die E1-nahe Gleichheitsregion über den lokalen Satz ausnehmen, statt sie durch ein unmögliches striktes Ladungsbudget bei U töten zu wollen.

## 9. Was die nächste Synthese vor einem langen Lauf nachweisen muss

Ein kalkulierbarer Globalweg braucht einen **endlichen, nachweislich vollständigen Außenraum**, ein geprüftes Ausschluss-/Lokalisierungsoracle, eine präzise Übergabe an die E1-Endspiele und ein auf repräsentativen Teilräumen gemessenes **Gesamtbudget samt Checker- und Wiederaufnahmekosten**. Heutige per-instance Speedups, 0 Survivor nach LIMIT oder lokale neue Fenster liefern jeweils nur einen Teil davon. Die vier Piloten sollten genau entscheiden, ob ein fehlender Teil jetzt herstellbar ist; subjektive Erfolgsquoten und Publikationsauswege sind in diesem Intake bewusst nicht fortgeschrieben.
