# Phase 2: Plan, Version 2 (freigegeben 26.09.2026, eingearbeitet 12:55)

Version 1 liegt unverändert in `PLAN_v1.md` (SHA-256 593d0805…1ab6f).

## Änderungsvermerk v1 → v2

Der Nutzer hat v1 mit 7 Pflicht-Änderungen und Entscheidungen zu §6 freigegeben.

| Nr. | Änderung | Wo eingearbeitet |
|---|---|---|
| 1 | S2 ohne falsches Go: zusätzlich mindestens zwei Fernbereichs-Winkelmuster, nämlich die 4+1/√2-Kreuzfamilie und S007 (4,681690 mit einem Quadrat bei 21,6°). Das Go-Kriterium ist **absolut**: Jedes getestete Muster muss mit Schnitten ≤ 10¹⁰ Knoten ergeben. Die Reduktion gegenüber der Basis ist nur noch Zusatzinformation. | §2 S2 |
| 2 | S2-Schätzer validieren, bevor eine n = 11- oder n = 17-Zahl berichtet wird: vollständige Bäume für n = 5–8; Verhältnis Schätzung/exakt bei gleicher Tauchgangzahl; bei Verzerrung über Faktor 3 ein robusterer Schätzer. Die Validierung ist Teil von S2.1. | §2 S2.1 |
| 3 | S1.1 berechnet das volle Modulspektrum auf den Fasern. Daraus folgen die B&B-Variablen, mindestens (θ, φ₇) plus die Pose von Quadrat 1, also etwa 4–6 Dimensionen. G1 berichtet δ* **und** g(δ*); weiter nur bei δ* ≥ 0,02 **und** g(δ*) ≥ 3·10⁻⁴. | §2 S1 |
| 4 | S2-Variante „statische Ladungstabelle“: minimale Ladung je (Zentrumszelle, Winkelfenster) bei L = U, einmal vorab berechnet; am Knoten nur ein Summentest, kein LP. Float genügt. | §2 S2 |
| 5 | S2-Variante „Ketten zuerst verzweigen“, gemessen gegen die normale Fail-first-Reihenfolge. | §2 S2 |
| 6 | Neuer Pflicht-Strang S6 Fernbereichs-Theorie (SIX-TILT und/oder FULL-RING mit Vorsprüngen), ≤ 20 CPU-h. | §2 S6 |
| 7 | Welle 0 prüft die externe Front (nur lesen, 0 CPU), einschließlich der Priorität unserer Ergebnisse. Das Ergebnis geht in den G1-Bericht. | §2 S7, §3 |

**Entscheidungen des Nutzers zu §6 (v1)**
- **Workflows:** freigegeben. Welle 0 mit bis zu 7 Agenten, Welle 1 mit bis zu 8, Welle 2 wie geplant.
- **Kampagne C:** läuft während Welle 0 weiter. Zu Beginn von Welle 1 wird `touch phase1/C/STOP` gesetzt, danach folgt S5.
- **Web und PDF:** tectonic darf Bundle und Schriften nachladen. jlevys Doku und die Quellen aus Punkt 7 dürfen gelesen werden.
- **Budget:** Rundendeckel 175 CPU-h, darunter S2 ≤ 35 und S6 ≤ 20. Keine Einzelrechnung über 50 CPU-h ohne Rückfrage.
- **Meldungen:** kurze Chat-Meldung nach jedem erreichten Meilenstein; Kurzbericht bei G1 und G2. G2 entscheidet der Nutzer.
- **Abschluss:** BERICHT Phase 2 und HANDOFF wie in Phase 1.

## 0. Stand bei Planung (26.09., 11:00)

- **Kampagne C:** kein Alarm.
  - 79,3 von 200 CPU-h verbraucht; 17 101 Ketten; 2 195 E1-Treffer, also p₁₇ = 0,128.
  - Endpunkte unter 4,70: nur E1, Burns und zweimal 4,688103. Nichts unter U.
  - Katalog: 391 Einträge, das sind 3 mehr als im Bericht.
- **Sonst** wurde seit dem HANDOFF nichts gerechnet.

## 1. Leitidee und Prioritäten

Phase 1 hat zwei scharfe Werkzeuge geliefert:
- **LOCAL-E1:** Radius 0,01, exakt;
- **Taschen-Satz:** E1-Typ, alle Blockwinkel, aber nur für exakte Winkelmuster.

Ob die globale Überdeckung bezahlbar ist, weiß niemand. Deshalb wird sie zuerst gemessen (S2), bevor Wortsätze für weitere Becken entstehen.

| Prio | Strang | Budget (CPU-h) |
|---|---|---|
| 1 | S1 SEMI-E1 (Hauptsatz) | ≤ 60 |
| 1 | S2 Überdeckungs-Pilot als Gate (absolutes Go-Kriterium) | ≤ 35 |
| 1 | S3 Sichern (LOCAL-E1-Manuskript, Reparaturen, 2. Prüfer) | ≤ 8 |
| 1 | S6 Fernbereichs-Theorie (SIX-TILT / FULL-RING), Pflicht | ≤ 20 |
| 2 | S4 Burns-Wort offen (Vorlage fürs Wort-Endspiel) | ≤ 18 |
| Pflicht | S5 C-Auswertung (nach STOP zu Beginn von Welle 1) | ≤ 5 |
| Pflicht | S7 Front-Check (nur lesen) | 0 |
| — | Reviews, Welle 2 | ≤ 15 |
| | **Summe** | **≤ 161** (Deckel 175) |

- M2, L3 und Cantrell kommen erst nach einem Go in G2.
- Kettenschnitte als Knotenschranke bringen bei festen Winkeln nichts, denn sie sind LP-Folgerungen. Stattdessen wird die Verzweigungsreihenfolge „Ketten zuerst“ getestet (Änderung 5).
- Bedingtes Counting per LP kostet 5–13 min je Knoten. Es kommt nur als Stichprobe vor. Die statische Ladungstabelle ersetzt es als billige Knotenschranke (Änderung 4).

## 2. Stränge

### S1 SEMI-E1 (≤ 60 CPU-h)

**Ziel.** Jede Packung mit Seite ≤ U, deren 13 Kernquadrate in Kartenabstand ≤ δ* von E1 oder einem D4-Bild liegen, gehört zur E1-Familie. Dazu ein Wachstum L − U ≥ g(δ) für 0,01 < δ ≤ δ*.
- Mindestziel δ* = 0,03; Ziel 0,05.

**Weg.**
- Für δ ≤ 0,01 gilt LOCAL-E1.
- Darüber arbeitet ein Taschen-B&B in wenigen Pose-Variablen P.
  - P wird aus dem Modulspektrum abgeleitet.
  - Bekannte Moduln aus LOCAL-E1: θ₇⁺ 0,0135; θ₁⁺ und x₁⁺ 0,0144; θ₁⁻ 0,0194; y₁⁻ 0,0198; Blockwinkel ≈ 0,029.
  - Erwartet wird mindestens P = (θ, φ₇, Pose von Quadrat 1), also 4–6 Dimensionen.
- Die übrigen Kartenrichtungen laufen per Bootstrap auf jeder P-Faser. Nahe E1 tragen die Fasermoduln c′(P); weiter weg trägt die Taschenmarge gegen Lipschitz-Verluste.
- Dazu Typ-Erzwingung bis δ*: SAT-Trennlinien, Schlitze, Band P7a, Quadrat 5 mit Quadrat 4 im Modell.

| ID | Welle | Inhalt | Status-Ziel | CPU |
|---|---|---|---|---|
| S1.1 | 0 | Scouting (Details unten) | FLOAT | ≤ 3 |
| S1.2 | 1 | Typ-Erzwingung bis δ*, zwei Intervall-Implementierungen | VERIFIZIERT-EXAKT | ≤ 20 |
| S1.3 | 1 | Faser-Bootstrap bzw. Taschen-B&B in P mit freien Rahmen- und Strebenwinkeln | VERIFIZIERT-EXAKT | ≤ 25 |
| S1.4 | 2 | Zusammensetzung und zwei adversariale Reviews (mathematisch, numerisch; möglichst anderes Modell) | BEWIESEN mod. exakt | ≤ 5 |
| S1.5 | 1, optional | Fenster (0,45; 0,65) rad des nicht-straffen Satzes schließen (Vereinigungs-Hindernisse) | VERIFIZIERT-EXAKT | ≤ 15 |

**S1.1 (Scouting) im Einzelnen**
- volles Modulspektrum aller Kartenrichtungen ±eᵢ bei E1 in Karte B′;
- Fasermoduln c′(P) für die Kandidaten P₀ = (θ, φ₇), P₁ = P₀ + Pose von 1 und weitere nach Spektrum;
- Hesse-Skalen auf den Fasern und daraus die Faser-Bootstrap-Radien;
- Wachstumskurve g(δ) für δ ∈ [0,01; 0,1] per NLP über echte Packungen;
- Margen aller Typbedingungen über δ-Kugeln;
- Prognose: δ*, g(δ*), P und Kosten für S1.2/S1.3.

**Gate G1 (neu).** S1.2 und S1.3 laufen nur, wenn δ* ≥ 0,02 **und** g(δ*) ≥ 3·10⁻⁴ (beides FLOAT-Prognose). Sonst gehen die Mittel an S1.5 und S4, und SEMI-E1 wird als FLOAT-Notiz abgelegt.

**Abbruch**
- Mehr als 5·10⁷ Knoten in einer Box oder mehr als 45 CPU-h für S1.2+S1.3: δ* auf den zertifizierten Wert zurücknehmen.
- Zertifikate mit weniger als 5 % Hesse-Reserve zählen nicht.
- S1.5: Abbruch bei mehr als 5·10⁷ Knoten oder einer FLOAT-Marge > −0,005 im Fenster.

### S2 Überdeckungs-Pilot (Gate; ≤ 35 CPU-h)

**Frage.** Ist Stufe 0 bezahlbar, also feste Winkelmuster mit freien Zentren?
- Stufe 0 ist das n = 17-Analogon zu jlevys T-036 (≈ 1,4–1,7·10⁸ Zellen bei n = 11).
- Hochgerechnet ergab sie 10¹³–10¹⁴ Knoten und ist damit der dominante Kostenblock.

**Engine.**
- Disjunktiver Zellbaum bei festen Winkeln:
  - je Paar die Oktagon- bzw. Quadrat-Halbebenen;
  - LP-Knoten mit HiGHS;
  - Symmetriebrechung in den Winkelklassen;
  - Propagation nach B4, Satz 3.4.
- Größenschätzung ohne Bau des Baums per Tauchgang-Schätzer.

**Winkelmuster** (Änderung 1). Die Muster sind aus den Katalogen exakt zu belegen.

| Muster | Zusammensetzung | Quelle |
|---|---|---|
| E1 | 10 × 0°, 6 × 39,805°, 1 × 36,624° (Rattler 9 achsparallel) | Referenz |
| Burns | 11 × 0°, 6 × 39,63° | Referenz |
| Kreuzfamilie 4 + 1/√2 | 16 × 0°, 1 × 45°: 12 Rahmenquadrate plus s(5)-Innenmuster | Konstruktion |
| S007 = 4,681690 | 9 × 0°, 6 × 41,928°, 1 × 37,410°, 1 × 21,601° | `work/probe-structure/basins_all.json` |
| optional | ein Profil mit höchstens 5 großen Neigungen | — |
| Kalibrierung n = 11 | Trump-Muster, verglichen mit jlevy | jlevy |

**Varianten**
- (a) Basis: LP plus Propagation, Fail-first-Verzweigung;
- (b) Wort-Schluss: Knoten, deren LP-Region im E1- oder Burns-Typ liegt, schließt der Taschen- bzw. Burns-Satz;
- (c) hypothetischer Kugel-Schluss mit Radius 0,01, 0,03 und 0,05;
- (d) **statische Ladungstabelle** (Änderung 4):
  - Die minimale Ladung je (Zentrumszelle, Winkelfenster) bei L = U wird einmal vorab berechnet.
  - Gewichte kommen eingefroren aus Kleddamag/R052-artigen Zertifikaten und/oder als reoptimierte Punktgewichte aus `work/probe-profile-charging`.
  - Am Knoten wird nur Σᵢ min_charge(cellᵢ, windowᵢ) > M geprüft. Float genügt.
- (e) **Ketten zuerst** (Änderung 5): zuerst die Paare möglicher Ketten verzweigen, bei E1 und Burns also Stapel → Block → Eckquadrat entlang der Blockrichtung, sonst Paare mit möglichem Seitenkontakt entlang der dominanten Richtung. Gemessen gegen Fail-first.

| ID | Welle | Inhalt | CPU |
|---|---|---|---|
| S2.1 | 0 | Engine; **Schätzer-Validierung** (Details unten); Zeit je Knoten bei n = 11 und 17, aber noch keine Größenzahlen; Muster-Definitionen belegen; Entwurf der Varianten (b)–(e) | ≤ 6 |
| S2.2 | 0 | jlevys T-035/T-036-Statistik lesen (Teil von S7) | 0 |
| S2.3 | 1 | Ladungstabelle berechnen; Schätzungen für alle Muster und Varianten, bei L = U − 0,002 und U − 10⁻⁴, jeweils mit der validierten Tauchgangzahl; bedingtes Counting als Stichprobe an ~20 flachen Knoten | ≤ 29 |

**Schätzer-Validierung (Teil von S2.1)**
- Vollständige Bäume für n = 5, 6, 7, 8, mit exakter Knotenzahl und Negativkontrolle: bei s(n) + ε muss ein zulässiges Blatt auftauchen.
- Die Tauchgang-Schätzung mit derselben Tauchgangzahl wie später wird wiederholt gegen die exakte Zahl gestellt; berichtet wird die Verteilung des Verhältnisses.
- Ist die Verzerrung größer als Faktor 3 (Median oder typischer Wert), wird auf einen robusteren Schätzer umgestellt und genauso validiert. Kandidaten sind stratifiziert bzw. Chens Heuristic Sampling oder Purdom mit partiellem Backtracking.

**Gate G2** (Ende Welle 1; die Entscheidung trifft der Nutzer)
- **Go (absolut):** Für **jedes** getestete Muster, also E1, Burns und beide Fernmuster, ergibt die Schätzung mit Schnitten ≤ 10¹⁰ Knoten. Die Reduktion gegenüber der Basis ist nur Zusatzinformation.
- **No-Go:** Ein Muster liegt bei ≥ 10¹² Knoten, oder die Reduktion ist < 10². Dann wird die Überdeckung archiviert und das Programm auf die Publikation lokaler und semi-globaler Sätze umgestellt.
- **Dazwischen:** eine gezielte Runde für bessere Knotenschranken.
- **Vorbehalte:**
  - Schätzungen gelten nur mit bestandener Validierung.
  - Weicht die n = 11-Kalibrierung um mehr als Faktor 100 von jlevy ab, gelten nur relative Faktoren.
  - Das Ergebnis ist FLOAT.

### S3 Sichern (≤ 8 CPU-h, Pflicht)

| ID | Welle | Inhalt |
|---|---|---|
| S3.1 | 0 | `local_e1.tex` aus `LOCAL_E1_ASSEMBLED.md` neu schreiben und mit a2_radius_Bp.tex und slot_exact.tex zu einem Manuskript zusammenführen. Dabei: Thm 8.2 BEWIESEN mit ρ = 1/100; Lemma 2.3 nur für ρ ≤ 1/30; Konstante 0,006741, „exakt c/2“ bleibt VERMUTUNG; robuste Ersatzzertifikate nennen. PDF über tectonic (Nachladen erlaubt). |
| S3.2 | 0 | Reparaturen aus den Reviews. B3: Prüfer modusrichtig, Domäne und R_loc fest verdrahtet (Manipulationstest T3 muss scheitern), Scope-Texte, Quadrat 5 als tragende Hypothese. B1: Satz 5.4, Bem. 5.6, Kor. 3.4, Label EXTERN. B4: Urteil „Level 0 tot“ korrigieren, F_L3 hat zwei Winkel, Schwellen post hoc. Neue Versionen in phase2, **phase1 bleibt unverändert**. |
| S3.3 | 1 | Zweiter fremder Prüfer für die Radius- und Bootstrap-Zertifikate (robuste Varianten), in anderer Sprache oder Bibliothek als a2 und A3 |
| S3.4 | 2 | Review des Manuskripts, möglichst mit anderem Modell |

### S4 Burns-Wort offen (≤ 18 CPU-h)

**Ziel.** Der Burns-Satz L ≥ max(f, h) soll auf einen offenen Typ ausgedehnt werden:
- unabhängige Blockwinkel;
- Rahmen-Neigungen;
- Verlustterme nach B1.

Behauptet wird dann L > U auf dem ganzen Typ; der Puffer ist L_B − U = 0,0021.
- **S4.1** (Welle 0, ≤ 3 CPU-h): tragende Hypothesen, Verlustraten und Fenster, FLOAT.
- **S4.2** (Welle 1, ≤ 15 CPU-h): Satz mit zweitem Prüfer.
- **Abbruch:** Ist das Fenster einer tragenden Richtung kleiner als 0,1°, bleibt es bei einer FLOAT-Notiz.

### S5 C-Auswertung (≤ 5 CPU-h)

Zu Beginn von Welle 1 wird `touch phase1/C/STOP` gesetzt. Dann:
1. `pathpolish.py --skipnear 4.6755301,4.6776483`, `compare_catalogue.py`, `manifest.py`.
2. p₁₇ mit Wilson-Intervall je Engine und Modus; Entdeckungsschranke.
3. Good-Turing- und Chao1-Schätzung der ungesehenen Beckenmasse.
4. U-Intervall in admit.py gegen `shared/e1_exact.json` prüfen.

Keine Verlängerung mit derselben Engine.

### S6 Fernbereichs-Theorie (neu, Pflicht, ≤ 20 CPU-h)

**Ziel.** SIX-TILT und/oder FULL-RING mit Vorsprüngen.
- **SIX-TILT:** Jede Packung mit L < 4 + 1/√2 hat mindestens 6 Quadrate mit Neigung > 20°. Die Marge gegenüber U beträgt 0,0316.
- **FULL-RING mit Vorsprüngen:** 12 bündige Rahmenquadrate ⇒ L ≥ 4 + 1/√2.

**Wellen**
- **Welle 0, Scouting (≤ 3 CPU-h):**
  - Welche Aussage ist am ehesten beweisbar?
  - Was ist menschlich machbar, was braucht Rechnung?
  - Wie hängt das an H16W105, C13-T135, k ≤ 2, CM9 und FC1-RANK aus dem Repo?
  - Welche FLOAT-Margen haben die Klassenminima?
- **Welle 1:** Beweisversuch als LaTeX mit exakten Teilen und zweitem Prüfer.
- **Welle 2:** adversariales Review.

**Abbruch.** Zeigt das Scouting keinen Weg mit tragfähigen Margen, bleibt es bei einer FLOAT/VERMUTUNG-Notiz.

### S7 Front-Check (Welle 0, nur lesen, 0 CPU)

**Quellen.** jlevy/squares (PRs, Reviews, n-017, BC-Dokumente, T-035/T-036-Statistik), Guzhou0806, Kleddamag, DRMacIver, Burns-Blog, Kingbird/Friedman, arXiv.

**Fragen**
- Gibt es seit dem 25.09. Neues zu s₁₇: neue Schranken, bessere Packungen, lokale oder Isolations-Sätze für E1?
- Die Priorität unserer Ergebnisse wird ausdrücklich geprüft.

Das Ergebnis geht in den G1-Bericht.

## 3. Ablauf

**Welle 0** läuft ab sofort, etwa 3–4 h Wandzeit, als Workflow mit 7 Agenten. Jeder Agent hat 150–180 min Wandbudget, höchstens einen schweren Prozess gleichzeitig und ≤ 18 CPU-h insgesamt. C läuft mit nice 10 weiter und weicht aus.

| Label | Strang | Wand | CPU-h |
|---|---|---|---|
| p2-s1-scout | S1.1 | 180 min | ≤ 3 |
| p2-s2-engine | S2.1 | 180 min | ≤ 6 |
| p2-s3-tex | S3.1 | 180 min | ≤ 1 |
| p2-s3-repairs | S3.2 | 180 min | ≤ 2 |
| p2-s4-burns-scout | S4.1 | 150 min | ≤ 3 |
| p2-s6-scout | S6 Scouting | 180 min | ≤ 3 |
| p2-s7-front | S7 | 120 min | 0 |

**G1** folgt danach mit einem Kurzbericht an den Nutzer, der enthält:
- S1: δ*, g(δ*), P und die Entscheidung über S1.2/S1.3;
- S2: Validierungsergebnis;
- S3: Stand;
- S4: Fenster;
- S6: Route;
- S7: Front.

**Welle 1** dauert etwa 12–16 h mit bis zu 8 Agenten.
- Zu Beginn wird `touch phase1/C/STOP` gesetzt; danach übernehme ich S5.
- Agenten: S1.2, S1.3, optional S1.5, S2.3 (bis zu 2 Agenten: Ladungstabelle bzw. Schätzungen), S3.3, S4.2, S6 Beweisversuch.
- Bis zu 9 Kerne.

**G2** ist die Go/No-Go-Entscheidung des Nutzers.

**Welle 2** dauert etwa 6–8 h. Es folgen Reviews von SEMI-E1 (mathematisch, numerisch), Burns, S6, der Knuth-Methodik und des Manuskripts. Danach schreibe ich BERICHT Phase 2 und HANDOFF.

**Budget.** Summe ≤ 161 CPU-h, Deckel 175. Keine Einzelrechnung über 50 CPU-h ohne Rückfrage.

**Werkzeuge.** `phase2/RUNS.txt`, `phase2/tools/checkpoint_loop.sh` (alle 5 min: Ergebnisse nach `phase2/results/`, Digests nach `phase2/progress/`) und `phase2/tools/milestone_watch.py` (Monitor-Quelle für die Meldung je Meilenstein).

## 4. Arbeitsregeln (HANDOFF §5, unverändert, plus eine neue)

- **Ablage.** Ordner `WS/phase2/<strang>/<label>/` mit `STATE.md` und `MANIFEST.json` (SHA-256). Nie `/private/tmp`. Phase-1-Dateien und das Repo nur lesen.
- **Status-Labels.** BEWIESEN, VERIFIZIERT-EXAKT, FLOAT, VERMUTUNG, WIDERLEGT, OFFEN. Float ist nie eine Schranke.
- **Prüfer.** Exakte Behauptungen brauchen einen unabhängigen Prüfer in separatem Code oder zweiter Sprache, dazu ganzzahlige Zählungen, Exit-Codes und Negativkontrollen.
- **Reviews.** Jede BEWIESEN- oder EXAKT-Behauptung bekommt ein adversariales Review mit Widerlegungsauftrag, wo möglich mit anderem Modell.
- **Laufzeit.** Kein Agent blockiert länger als 8 Minuten; jeder hat ein Wandbudget.
- **Threads.** OMP, OPENBLAS, NUMBA und HiGHS auf 2 begrenzt.
- **ALERT.** Ein Alarm stoppt alles und wird sofort gemeldet.
- **Neu:** Workflow-Skripte werden nach dem Start nicht editiert. Geänderte Aufgaben laufen als neuer Workflow.

## 5. Einschätzung (grob, unverändert)

| Ziel | Chance |
|---|---|
| S3 | ~95 % |
| SEMI-E1 mit δ* ≥ 0,03 | ~40 % |
| SEMI-E1 mit δ* ≥ 0,05 | ~15–20 % |
| Burns offen | ~50 % |
| G2 = Go | ≤ 10 % (niedriger als in v1, weil das Kriterium jetzt absolut ist und Fernmuster einschließt) |
| S6 mit einem bewiesenen Teilsatz | ~25 % (neu; die Fernklassen sind historisch zäh, siehe Repo) |
