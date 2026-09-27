# Forensische Rekonstruktion des unterbrochenen 17-Quadrate-Workflows

Stand der Einsicht: 27.09.2026, ungefähr 17:53–17:59 Uhr Europe/Berlin (CEST, UTC+2). Verfasser: Astra-Unteragent der neuen Codex-Sitzung. Ausschließlich projektbezogene Claude-Sitzungen, Projektartefakte und zugehörige Rechenprozesse wurden gelesen. Originaldateien und Originalprozesse wurden weder verändert noch gestoppt. Die vorliegenden Aussagen über frühere Zertifikate sind eine Rekonstruktion aus Dateien und Logs, keine erneute mathematische Prüfung durch diesen Bericht.

## 1. Ergebnis

Der jüngste unterbrochene Workflow ist **nicht** die anfänglich benannte Session `2738d2bd-fe5d-4145-8fbd-47cb8c86561e`. Diese enthält den kritischen Bericht vom 25.09. und endet am 25.09. um 22:00 Uhr Berliner Zeit. Die relevante Nachfolgesitzung heißt **`468dd23d-ec70-4db2-8bf1-157de6ecaa5e`**. Sie hat nach den Wellen G und N zuletzt die Wellen **E, N4 und N5** betrieben. Um 17:17–17:25 Uhr wurden fast alle dortigen Agenten als fehlgeschlagen verbucht; der Lead antwortete zuletzt um **17:27:52** mit dem expliziten Wochenlimit-Hinweis. Mehrere vorher gestartete Rechenprozesse liefen unabhängig davon weiter.

Der harte mathematische Engpass bleibt die globale Typ-Erzwingung bzw. Abdeckung aller Packungen mit Seitenlänge unter Bidwells U = 4,675530093604550951634… . Es liegen viele lokale bzw. bedingte Ausschlusssätze, exakte Checker-Infrastruktur und numerische Architekturtests vor. **Ein vollständiger Beweis von s₁₇ = U ist im geprüften jüngsten Bestand nicht dokumentiert.** Ebenso ist aus den neuen N5-Zwischenständen noch keine verbesserte globale Untergrenze ableitbar.

Die unmittelbar sinnvolle Fortsetzung ist die **vollständige unabhängige Prüfung der inzwischen fertig gerechneten 117 le5a-Winkelkacheln**. Die Produktion endete um 17:42, nach dem Agentenabbruch; vor dem Abbruch waren nur vier Testkacheln geprüft. Das ist eine echte, kleine Prüflücke ohne Verdopplung laufender Produktion. Der Lead der neuen Codex-Sitzung hat diesen Weg bereits in `experiments/e1-angular-replay` begonnen.

## 2. Quellen, Sitzung und Modellbeleg

Claude-Projektwurzel:

`/Users/lucas/.claude/projects/-Users-lucas-Documents-famora-QPR/`

Arbeitsbestand:

`/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/`

Zentrale Sitzungsdateien:

- `2738d2bd-fe5d-4145-8fbd-47cb8c86561e.jsonl`: alter Bewertungsbericht, letzte inhaltliche Antwort 2026-09-25T20:00:09.210Z. Der Text erklärt ausdrücklich, dass dort nichts Neues rigoros bewiesen wurde; mehrere damals berichtete Zahlen waren nach Verlust von Arbeitsdateien nicht mehr nachprüfbar.
- `468dd23d-ec70-4db2-8bf1-157de6ecaa5e.jsonl`: Hauptquelle für die folgende Umsetzung. Letzte Fehlermeldung 2026-09-27T15:27:52.022Z: Wochenlimit; Reset wird für 29.09., 16 Uhr Berlin, angezeigt. Der Reset ist lediglich historisch angezeigte Information.
- `468dd23d-…/workflows/*.json` sowie die zugehörigen `subagents/workflows/*/journal.jsonl`: technische Ausführungszustände und Rückgabewerte.

**Modell:** In der alten Sitzung enthalten 196 Assistant-Einträge `message.model = claude-opus-5-5`; in der jüngsten Sitzung sind es 875, neben 19 synthetischen Einträgen. Die vier jüngsten Workflowobjekte enthalten ebenfalls `defaultModel = claude-opus-5-5`. Das belegt den aufgezeichneten Modellnamen. Es rechtfertigt keine Spekulation über tatsächliche interne Modellidentität oder über jedes einzelne als „Cross-Modell“ bezeichnete Review. Die neue Codex-Sitzung ist ein anderer Arbeitslauf.

`CLOUD_HANDOFF.md` ist auf 26.09. ungefähr 20:55 datiert und für eine damalige Cloud-Brücke geschrieben. Seine Angaben „läuft“, Budget, Push-Ziel und lokale Einschränkungen sind **historisch**, nicht der aktuelle Arbeitsauftrag und keine neue Autorisierung. Die Welle-G-Synthese `G/gx-synthesis/SYNTHESE.md` (27.09. ca. 07:15) ist eine wertvolle Strategiequelle, wurde aber durch E/N teilweise überholt.

## 3. Drei verschiedene Statusbegriffe müssen getrennt werden

1. **Workflow `completed`** bedeutet nur, dass der Wrapper fertig zurückkehrte. Drei der vier jüngsten Workflowobjekte liefern leere Ergebnislisten. Die Journale enthalten `failed` für deren Agenten. Das ist kein erfolgreicher Abschluss ihrer Mathematik.
2. **Checkpoint `running-or-interrupted`** in `checkpoints/STATUS.tsv` ist ein Sammelstatus für fehlenden strukturierten Abschluss. Er beweist nicht, dass ein Agent oder ein Rechenprozess noch läuft. Viele historische Wiederholungen derselben Aufgabe stehen mehrfach darin.
3. **Aktuelles Ergebnis einer Hintergrundrechnung** kann neuer sein als STATE, RESULT und sogar die final strukturierte Agentenantwort. Maßgeblich sind dann das konkrete Ausgabeformat, Ende-/Exit-Marker und die Prozessbeobachtung.

Ein besonders klarer Fall: Die strukturierte `rv-bisector`-Antwort, erneut am 17:25 an den Lead geliefert, sagt, neun kompilierte Variantenkontrollen seien nicht ausgeführt worden. Tatsächlich liegen `runs/chain2.done` und alle neun Ausgaben mit Returncodes schon seit 16:32 vor. Die Rechnung lief nach dem früheren Agentenabschluss weiter. Ebenso ist die le4-Krawczyk-Prüfung längst fertig, obwohl STATE sie noch als laufend nennt.

### Jüngste Workflowobjekte

| ID | Start Berlin | Letzter Zeitstempel Berlin | Wrapperstatus / fachlicher Inhalt |
|---|---:|---:|---|
| `wf_74b14601-d4d` | 15:44:32 | 17:25:21 | completed; nur `rv-bisector` als strukturiertes Resultat, sieben E-Agenten failed |
| `wf_3b68b85d-6b2` | 15:44:33 | 17:18:23 | completed; le5b und le7 failed, Ergebnisliste leer |
| `wf_7ab5a19e-88a` | 15:21:48 | 17:19:50 | completed; N4 failed, Ergebnisliste leer |
| `wf_c033bf39-278` | 16:23:37 | 17:19:23 | completed; beide N5-Agenten failed, Ergebnisliste leer |

## 4. Fachlicher Stand der jüngsten E-Welle

Alle Pfade in diesem Abschnitt sind relativ zur oben angegebenen `phase2`-Wurzel.

| Aufgabe | Konkreter belegter Stand | Was noch offen ist |
|---|---|---|
| **le1 Cantrell-Doppelbogen** `E/le1-arch` | Production `code/run_prod.sh` / `code/eng/bb_archbf_loc.py` arbeitet an 80 Restpaaren. Chunk A war laut Checkerlog/STATE für acht Paare, 3520 Wurzeln und 87398 Knotenzertifikate geprüft. Aktuelles `runs/prod.log` ging bis 18496 Wurzeln, 533292 Primärknoten, 0 Fehler, 3125 CPU-s; Prozess PID 39256 läuft. | Produktion abschließen lassen; anschließend weitere vollständige Paare extrahieren, getrennt prüfen, Gesamtüberdeckung aller 80 Paare nachweisen. Die bisherige Primärproduktion ist kein fertiger Familienbeweis. Breitere Fenster zeigten echte Relaxationsverluste. |
| **le2 M2 Region B** `E/le2-m2b` | Full-word F-Produktion erreicht in `runs/run_F.log` TOTAL: 1377 neue/fortgesetzte Wurzeln, 57174 Knoten, 20520 Blätter, 0 endgültige Fehler, 1217 CPU-s; die Zählung ist nach Restart und deshalb nicht naiv gleich Gesamtdeckung. Vorher nur Slab 21 explizit geprüft. H1a läuft seit 17:30 mit Fenster 0,1°, PID 85490. | Vollständigkeit/Checker für F, danach H1a/H1b, negative Kontrollen und finaler Region-B-Satz. Frühere `attempt fail` sind adaptive Fenster-Fallbacks, keine Gegenbeweise. |
| **le3a X000/B012/4.683507** `E/le3a-types` | X000: 1070 Fernwurzeln primär gelöst; 1036 Checker-Akzeptanzen, 34 wegen Box-Dualsolve zurückgewiesen und zum feineren Raster gegeben. Multi-Basis-Zertifikate für kritische lokale Zellen vorbereitet. Die Zertifikatsdatei `cert/x000_sub05.jsonl` schrieb nach Agentenabbruch weiter. | Feinraster, vollständige Checker-Deckung, B012/4.683507-Schalen, robuste Negativkontrollen. Primär „rigorous“ allein ist nicht unabhängige Verifikation. |
| **le3b 4.683014/018/5293** `E/le3b-types` | Ein T293-Lokalsatz mit w=1/2°, Positionsfenster 1/20 ist im STATE mit unabhängigem C++-Check dokumentiert: 20523 Knoten, 10262 Blätter, 1,99·10⁻⁴ Marge. `runs/job1.log` ist inzwischen DONE. T293t weitere Fenster primär ok. | T014t wird bei 1/4 und 1/2°, T018t schon bei 1/10° mit `domain` abgelehnt: **nicht als erfolgreicher lokaler Ausschluss zählen**. Domain/degenerierte Links analysieren, übrige Ladder-Zertifikate prüfen, Familien und NCs fehlen. |
| **le4 exakte Atlaszugehörigkeit** `E/le4-atlas-exact` | `RESULT.md` existiert (17:17). 946/946 Mitgliedschaftsclaims im unabhängigen Checker; 235/235 aufgeweitete Repräsentanten und 229/229 aufgeweitete Polishes unabhängig auf Packbarkeit geprüft. `runs/krawczyk_iv.json/log`: 229/229 eingeschränkte Kontaktgleichungssysteme, 46/46 Negativkontrollen. 26 Levels verifiziert, X000 ein Level partiell, 41 ohne Zuordnung. | Kein neuer schwerer Krawczyk-Lauf nötig. Manifest/Synthese vervollständigen; geometrische Bedeutung der nur ausgewählten Kontaktgleichungen beachten. 38 von 42 unzugeordneten Varianten liegen numerisch auf degenerierten Zellrändern; diese Grenztypen werden durch offene Sätze nicht automatisch gedeckt. |
| **le5a E1 Winkellücke** `E/le5a-e1-angular` | Produktion `cert/tiles_w025.jsonl` endet 17:42, 117 Tiles, TOTAL 4014 s wall, 2163,59 user CPU-s. Exakte Auswertung nach der vorhandenen `mkcheck.py`-Regel: 44 EMPTY-Claims, 30 Lokalisierungsclaims, 43 ohne Claim. Bisher nur Testchecker mit vier Tiles dokumentiert. | **Jetzt vollständiger Checker-Replay**. Danach Deckung des Winkelrechtecks und Übergabe an SEMI-E1; 43 ungedeckte Tiles gezielt unterteilen oder Hauptausschlüsse entwickeln. Absolutwinkel- und Pocketband-Aufgaben sind nicht durch den Produktionsabschluss erledigt. |
| **le5b E1 außerhalb des bisherigen Typs** `E/le5b-e1-outside` | Chain-Domäne iii: 34/34 Zellen, 19019 Knotenzertifikate geprüft; core_ii: 126/126 Zellen, 6994 Zertifikate und Deckung geprüft, negative Kontrollen laut STATE. core_i-Queue lief beim Audit (PID 79296), mit laufender `cert/core_i.jsonl`. | core_i, end_i, far_i, end_ii, far_ii abschließen und prüfen. Gültigkeit hängt an definierten Paarzellen und Worttypen; keine globale E1-Typerzwingung. |
| **le6 Cluster-Cuts** `E/le6-cluster-cuts` | FLOAT-Benchmark reproduziert n2-Baseline bitgleich. XP senkt minimalen Tiefenboden von 29 auf 27, Median bleibt 37; Kosten steigen stark. Queue2/3 arbeiten weiter, zuletzt U-nahe Baseline/Replays. | Cuts gegen gröbere unbekannte Winkel testen, Resultate zu N5-Schnittstelle zusammenführen. Ein Knuth-Schätzwert oder Samplingtest ist weder Baumbeweis noch globaler Fortschrittsnachweis. |
| **le7 Transit** `E/le7-transit` | Queue endet während Audit **17:55:31**. `runs/check_bg1.json`: **110/110** Zertifikate akzeptiert, **12/12** Negativkontrollen verworfen. Zuvor nur 37 im STATE. Resultatentwurf/TeX vorhanden. | Fertige Ausgaben konsolidieren, keine Doppelproduktion. Typfestigkeit der Adversarial-LP-Tests nur FLOAT. Berechnete Passhöhen sind numerische Schätzungen mit dokumentierten Überlappungsdips, keine rigorosen kontinuierlichen Pfade. Finaler RESULT/Manifest noch nicht vorhanden. |

## 5. Review rv-bisector: abgeschlossenere Kontrollen als berichtet

Basis `R/rv-bisector`. Der alte strukturierte Bericht urteilt „accept with repairs“, ohne fatale/ernste Findings; kleinere Punkte betreffen saubere Fehlerbehandlung, Dokumentation des Bisektorlemmas und Negativkontrollen. Drei Basischecker wurden laut Bericht vollständig bzw. in ausdrücklich partiellem Modus wiederholt. Dieser Audit hat sie nicht neu ausgeführt.

Die neun angeblich offenen Variantenkontrollen liegen tatsächlich vor:

| Ausgabe unter `runs/nc/` | RC | Beobachtung |
|---|---:|---|
| `v0_orig.out` | 0 | 89195 Zertifikate akzeptiert |
| `v1_w02.out` | 1 | größeres Fenster abgelehnt |
| `v2_axisswap.out` | 1 | Achsenvertauschung abgelehnt |
| `v3_negbar.out` | 1 | negierte Bisektornormale abgelehnt |
| `v4_nofudge.out` | 0 | schärfere Version ohne Fudge akzeptiert; minimale Marge 1,074·10⁻³ |
| `v6_bigfudge.out` | 1 | große Abschwächung abgelehnt |
| `a0_orig.out` | 0 | 60616 vorhandene Zertifikate geprüft, explizit PARTIAL |
| `a1_w1.out` | 1 | vergrößertes Arch-Fenster abgelehnt |
| `a2_axisswap.out` | 1 | Achsenvertauschung abgelehnt |

Folge: Die Schlussdokumentation ist nachzutragen, nicht die identischen Varianten erneut zu rechnen. `PARTIAL` bestätigt vorhandene Wurzeln und beweist ohne separate Abdeckung keinen vollständigen Familienausschluss. Das im Review behauptete scharfe Bisektorlemma muss als mathematischer Text geprüft werden; eine 50-stellige mpmath-Vertexrechnung allein ist kein exakter Beweis.

## 6. N-Welle und die tatsächlich offenen Architekturfragen

### N2 als strategischer Vorläufer

`N/n2-cegar-arch/RESULT.md` und `DESIGN.md` dokumentieren erfolgreiche kleine n=5/n=6-Validierung und exakte Farkas-Checker. Für n=17 fällt das Votum gegen per-cube CEGAR als globalen Weg aus: schon die 4,645-Stufe wird auf mindestens ungefähr 3·10¹⁰ CPU-h geschätzt. Diese Skalenaussage ist FLOAT/Prognose. Der wesentliche neue Ansatz ist deshalb der gemeinsame Klassenmaster mit lokal gelernten Klauseln, N5 G-S; alternativ der PB-Ladungsleiter, N5 G-P. Das bloße Weiterrechnen derselben per-cube Architektur wäre keine folgerichtige Fortsetzung.

### N4 Solverportfolio

`N/n4-portfolio/STATE.md` dokumentiert SAFE-Rundungsprüfungen, Solververgleiche und einen ersten CPC/Ethos-Zertifikatsweg. OpenSMT war auf den Pilotzellen deutlich schneller als cvc5api; das sind Benchmarks. Der Prozess `code/portfolio.py results/big_cells.jsonl 600 cvc5_ms,yices E1_s12_d12,E1_s12_d11` läuft beim Audit, zeitweise mit cvc5 auf E1_s12_d11 (PID 86582). Screening, größere Zellen, vollständige Beweiszertifikatskette und abschließendes Architekturvotum sind noch zu konsolidieren. Eine einzelne UNSAT-Antwort eines nicht unabhängig geprüften Solvers ist nicht als VERIFIZIERT-EXAKT zu übernehmen.

### N5 G-S Klassenmaster

`N/n5-gs-classmaster/out/cal462_D3.json` wird um 17:53:37 final geschrieben:

- T = 231/50 = 4,62, Tiefe D=3;
- **status LIMIT**, 1800,2 CPU-s;
- 3362 Iterationen, 94302 Oracle-Aufrufe, 3362 Basisklauseln;
- 2766 lokale und 328 volle direkte Widerlegungen;
- 268 geschlossene Refinementbäume, 0 offene Refinementbäume, insgesamt 5226 Refinementzellen;
- 0 finale Survivors, aber **kein globales UNSAT**.

Das ist eine beendete Kalibrierung, kein noch laufender Job und kein mathematischer Gesamterfolg. Dass bei allen bisher bearbeiteten Kandidaten eine Widerlegung gefunden wurde, erschöpft nicht den Masterraum. `src/check_clauses.py` ist als unabhängiger Klauselprüfer vorhanden; das abschließende 16-MB-gzip-Zertifikat `out/cal462_D3.certs.jsonl.gz` sollte separat geprüft werden. Auch ein erfolgreicher Klauselcheck ersetzt nicht den fehlenden Abschluss des Masters. Vor jedem größeren Lauf ist die Lernwirkung/Abdeckung bei 4,62 zu bewerten.

### N5 G-P PB-Ladungsleiter

`N/n5-gp-pbladder/out/ceil_T4645_a.json` bestätigt numerisch/Primärpfad die neue Aussage gegenüber n2: Die beiden tiefen n2-Survivors lassen sich durch eigens entworfene Ladungsbündel töten (LB 1,06170955 bzw. 1,05681958). Die E1-Zelle bei 4,645 bleibt offen: LB=0,99384404, nicht konvergierte Design-UB≈1,00188920. Daraus folgt **nicht** die Unmöglichkeit aller späteren Bündel.

Seit dem STATE ist neu fertig:

`out/ceil_T4642_E1.json`: Bei T=2321/500=4,642 gilt im Primärpfad LBsum=1000912735913 > M=999999999376, Verhältnis 1,00091273654; `killed=true`. Das dazugehörige konkrete Bündel ist `out/ceil_T4642_E1_E1_L4.675530_bundle.json`. Die primäre Rechnung ist nicht konvergiert, das schadet einem korrekt geprüften unteren Ladungswert nicht; allerdings fehlt die unabhängige Zweitprüfung. Die Transportqueue für sieben Startbündel bei 4,642 endet um 17:29:38 mit `SEED4642 DONE`, alle einzelnen Exitcodes 0. Ein vollständiger neuer PB-Ladder-Abschluss ist noch nicht dokumentiert. Der Ausschluss einer E1-Klassenbelegung ist keine Untergrenze für sämtliche Packungen.

## 7. Lebende Prozesse und Umgang mit dem Schnappschuss

Belegte aktive Prozesse im Beobachtungsfenster waren mindestens:

- PID 39256: Cantrell-Arch-Produktion;
- PID 85490: M2 H1a;
- PID 79296: E1-outside core_i;
- N4 Portfolio samt cvc5-Kind;
- le6 U-nahe Dive-/Replay-Queue;
- X000-Feinrasterproduktion zeitweise während des Audits;
- ältere S5-Pathpolish-Rechnung, PID 21001, seit 26.09.18:35;
- außerdem ältere Tile-Table-Arbeit über einen `/usr/bin/time`-Wrapper; Wrapperexistenz allein beweist keine aktive CPU-Nutzung des eigentlichen Kindes.

le7 und N5-cal462 beendeten sich erst während des Audits. Deshalb sind PIDs und Dateigrößen keine Dauerzustände. Dateien aktiver Prozesse dürfen in einem Snapshot unvollständig sein; letzte JSONL-Zeilen können abgeschnitten und Gesamtheitsmarker fehlen. Ein sauberer späterer Resume verlangt die Prüfung von PID **und** Kommando/Arbeitsverzeichnis, nicht nur einer alten PID-Datei. Im neuen Arbeitsverzeichnis dürfen keine Shellskripte mit alten absoluten Ausgabepfaden blind gestartet werden. Viele Skripte sind auf die Originalwurzel fest verdrahtet.

## 8. Deduplizierte Fortsetzungsqueue

Die folgende Reihenfolge ist ein fachlicher Vorschlag; historische CPU-/Wall-Budgets gelten dabei nicht als neue Freigabe.

1. **le5a Full-Replay und Deckungsinventar, sofort.** `code/mkcheck.py` verwandelt Rohdaten in Checkerinput mit Header, Referenz und Claims. Der Checker ist `checker/check_loc.py`. 117 Records, 74 Claims = 44 Empty + 30 Lokalisierung; 43 Noclaims. `ALL CLAIMED VERIFIED` bedeutet nur Gültigkeit der markierten Kacheln. In der neuen Sitzung läuft diese Fortsetzung schon isoliert; nicht parallel duplizieren.
2. **Fertige Jobs dokumentarisch einsammeln.** le7: 110 Checks/12 NCs und endgültige Queueausgaben; le4: fertige Krawczyk-IV-Ergebnisse; rv-bisector: neun fertige Varianten. Ergebnisdateien/Manifeste im neuen Arbeitsordner erzeugen, originale Agententexte als historisch markieren.
3. **le5a Übergabeschnittstelle und Restdeckung mathematisch prüfen.** Reicht Positionslokalisierung <0,03 allein zusammen mit den Winkelbedingungen für den SEMI-E1-Chart? Stimmen starre Bewegungs-/Labelkonventionen, Fenster, Rundung und L-Schwelle? Welche 43 Tiles bleiben tatsächlich geometrisch offen, welche sind nur schwacher Bootstrap? Erst dann zweite Unterteilung `code/pass2.py` oder Pocket-Hauptzertifikate planen.
4. **N5 G-S Zertifikate des fertigen LIMIT-Laufs prüfen.** Positiv-/Negativkontrollen und einzelne Klauseln; danach Lern-/Abdeckungsanalyse. Kein weiteres 1800-s-Duplikat ohne neuen Erkenntniszweck.
5. **N5 G-P unabhängiger Audit des E1-Bündels bei 4,642.** Die kleine positive Marge ist ein konkreter Gate-Befund. Erst nach zweitem exaktem Rechenpfad zu geprüftem lokalen Ausschluss hochstufen; anschließend globalen PB-Master/Fortsetzung planen.
6. **Aktive E/N4-Jobs weiterlaufen lassen; fertige Abschnitte einmalig prüfen.** Arch: neue komplette Paare, M2: Gesamt-F/H1, outside: fertig abgeschlossene Domänen. CPU-intensive zusätzliche Jobs erst nach Abgleich der Maschinenlast und des bestehenden Fortschritts.
7. **Eigene echte Domain-Lücke le3b lösen.** `job1.log` liefert `domain` für T014t/T018t; das ist mehr als fehlendes Reporting. Degenerierte Kontakte/zulässige Zellfamilie analysieren, nicht als bewiesenen Ausschluss deklarieren.
8. **Globale Forschungsentscheidung aktualisieren.** N4-Speedups, N5-Klauseltransport und PB-Gate gegen den dominierenden Typ-Erzwingungsengpass prüfen. Kein vollständiger s₁₇-Beweis ergibt sich durch Addition von lokal geprüften Typen ohne universelle Zuordnung.

## 9. Aussagegrenzen dieses Berichts

Dieser Bericht validiert die Herkunft, den Zeitstand, vorhandene Resultattypen und Widersprüche zwischen Statusquellen. Die Zahlen aus früheren Checkerlogs sind als **dokumentiert**, nicht hier erneut bewiesen, zu lesen. Primäre ganzzahlige oder Intervallrechnung wird ohne unabhängige Nachprüfung nicht automatisch hochgestuft. `FLOAT`, `LIMIT`, `domain`, `PARTIAL` und `noclaim` wurden bewusst nicht in globale Theoreme umgedeutet.

Die kompakte maschinenlesbare Begleitdatei `WORKFLOW_ZUSTAND.json` enthält den Erhebungszeitpunkt, Workflow-IDs/Status/Modellfelder, Artefaktverfügbarkeit sowie die exakten fertigen N5- und Transit-Zusammenfassungen. Änderungen nach ihrem Zeitstempel sind zu erwarten, solange die Originaljobs weiterlaufen.
