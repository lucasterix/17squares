# Phase 2: Plan, Version 2.1 (26.09.2026, 15:40; v2 freigegeben 12:55)

Version 2 liegt unverändert in `PLAN_v2.md` (SHA-256 40939b47…c1dc0, identisch mit dem Eintrag im Hash-Datensatz vom 26.09., 11:50 UTC). Version 1 liegt in `PLAN_v1.md` (SHA-256 593d0805…1ab6f).

## Änderungsvermerk v2 → v2.1

Grundlage: die Antworten und die neue Lage des Nutzers vom 26.09., 13:48, am 26.09. um 15:20 an den Primärquellen nachgeprüft.

| Nr. | Änderung | Wo eingearbeitet |
|---|---|---|
| A | Externe Front aktualisiert und verifiziert. Die Angaben des Nutzers stimmen; einzige Korrektur: Chang betrifft n = 68/83/87, nicht 69. | §0a |
| B | Die Annahme „Counting gesättigt bei ~4,62“ ist überholt. Sie stand im Bericht vom 25.09. (Z. 144, 176, 262). | §0a, §1 |
| C | S2 bewertet die Überdeckung im Fenster [4,640; U). Dazu kommen der Kostenverlauf über L und ein Kontrollanker bei 4,640020. | §2 S2 |
| D | S2-Variante (d) prüft Kleddamags v1.1.0-Gewichte und -Regeln als Kandidaten, mit Attribution. Der Download erfolgt erst nach Freigabe. | §2 S2 |
| E | S3 zielt auf ein arXiv-fähiges Preprint mit KI-Offenlegung und Zitaten der Vorarbeiten (neu: S3.5, S3.6). | §2 S3 |
| F | Datierter Nachweis: SHA-256-Datensatz vom 26.09., 11:50 UTC, nachgeprüft um 15:22. Externe Bezeugung erst nach Freigabe. | §6 |
| G | Welle 0 wurde 13:51–15:10 durch das Session-Limit unterbrochen und läuft als Fortsetzung weiter. Neu vorgeschlagen: S8 (optional), eine unabhängige Nachrechnung von Kleddamag v1.1.0. | §3, §2 S8 |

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

**Nachtrag 26.09., 15:20**
- **C:** 104,5 von 200 CPU-h; 23 015 Ketten; 2 937 E1-Treffer; nichts unter U.
- **Welle 0:** S3.1, S3.2 und S7 sind fertig. S1.1, S2.1, S4.1 und S6 laufen seit 15:10 als Fortsetzung, siehe §3.

## 0a. Externe Front (verifiziert 26.09., 15:20 MESZ)

| Quelle | Befund | Status |
|---|---|---|
| Kleddamag v1.1.0 (Commit 13821dd, 26.09., 06:47 UTC; Lizenz MIT) | Neue Schranke s₁₇ > 232001/50000 = 4,640020, siehe Details unten. | behauptet, extern unbestätigt |
| Guzhou, R052-Fortsetzung (Commit 6f64e4b, 25.09., 16:50 UTC) | 4,62003 mit exaktem C++-Replay | behauptet |
| Guzhou, R052 | 4,62002, in jlevys PR #235 mit V4/C3 bewertet | extern bewertet (PR noch offen) |
| jlevy/squares | Letzter Commit 25.09., 08:00 UTC (n = 11, rung 0/1). PR #235 (Aufnahme von R052 und Planung) ist offen, ungemergt und ohne Kommentare. Kein lokaler Satz für E1. | — |
| Kingbird (Stand 24.09., 15:18 GMT) | n = 17 unverändert: Bidwell 1998, 4,67553009360455, Grad 18. Chang hat im September 2026 n = 68, 83 und 87 verbessert. Der Eintrag zu n = 83 „extends the s(17) found by John Bidwell“, verbessert s(17) aber nicht. | — |

**Details zu Kleddamag v1.1.0**
- 2 048 Orientierungsintervalle.
- Budget M = 16 978 369 232 und Γ_min = 998 727 933, also 17Γ_min − M = 5 629 > 0.
- Gewichtete Schwellen plus paarweise schneidende Gewinner-Teilmengen-Regeln (Fano-Tripel, Budget 1).
- Zwei exakte Replays der Autoren in Python und Node.js.
- Zertifikat `bounds/4.640020/certificate.json`: 704 821 B, SHA-256 5f4f0988…8dda.
- Laut Release hat OpenAI Codex die Mathematik erkundet und implementiert. Es gibt keine Formalisierung und kein menschliches Peer-Review.

**Folgen**
- Die Lücke U − 4,640020 beträgt 0,035510; zu 4,62002 waren es 0,05551.
- Die Sättigungsannahme ist überholt.
  - Gewichtete Schwellen umgehen jlevys Kapazität-1-Decke (S7).
  - Die bewiesene Decke 4,65625 gilt nur für reine Punktgewichte, nicht für diese Regelklasse.
  - Die tatsächliche Counting-Decke ist OFFEN.
- Die Vermutung „Counting sieht die Kette, aber nicht die Tasche“ (`design/results/arch-structural.md` Z. 130, f(45°) = 4,62132) ist WIDERLEGT, sofern 4,640020 hält.
- jlevys Schwelle für einen eigenen n = 17-Counting-Produzenten („nur wenn die Decke ≥ 4,64“) ist erreicht (S7). Der Wettbewerbsdruck steigt, deshalb die Priorität sichern (§6).
- Die Phase-1-Berichte bleiben als datierte und gehashte Dokumente unverändert. Die neuen Frontzahlen gelten ab hier und im G1-Bericht.
- In den Welle-1-Prompts wird „counting certificates can never reach U“ ersetzt durch: „no counting certificate beyond 4.640020 (claimed) is known; the ceiling is open“.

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
- **v2.1:** Externes Counting steht bei 4,640020 (behauptet). Die Überdeckung muss also nur noch das Fenster [4,640; U) der Breite 0,0355 schließen. Ihre Kosten entstehen aber fast ganz nahe U. Ein eigener Counting-Strang bleibt außerhalb des Plans; Kleddamags Regeln gehen nur als Knotenschranke in S2 (d) ein.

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
- **Fenster (v2.1):** S2 bewertet die Überdeckung im Fenster [4,640; U). Unterhalb von 4,640020 schließt Kleddamags Zertifikat, falls es bestätigt wird. Bindend bleibt L → U.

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
  - Gewichts-Kandidaten (v2.1), in dieser Reihenfolge:
    1. **Kleddamag v1.1.0**: gewichtete Schwellen und paarweise schneidende Gewinner-Teilmengen-Regeln (Fano-Tripel, Budget 1). Laut S7 ist das die stärkste öffentliche Ladung je Quadrat.
    2. R052-artige Gewichte.
    3. Reoptimierte Punktgewichte aus `work/probe-profile-charging`.
  - **Attribution** in Code, Daten-README und Manuskript (MIT-Lizenz: Copyright-Hinweis mitführen).
  - Download freigegeben und erledigt (26.09., 15:31): `phase2/external/kleddamag-v1.1.0/` mit 32 Dateien und 1,9 MB. Alle Git-Blob-Hashes stimmen, das Zertifikat hat SHA-256 5f4f0988…8dda. `PROVENANCE.md` und `LICENSE` (MIT) liegen bei.
  - **Kontrollanker:** Mit den v1.1.0-Gewichten muss der Summentest bei L = 4,640020 die Wurzel schließen (17Γ_min − M = 5 629 > 0). Sonst ist die Tabelle falsch implementiert. Ob die Regeln bei größerem L tragen, gehört zur Messung.
  - Am Knoten wird nur Σᵢ min_charge(cellᵢ, windowᵢ) > M geprüft. Float genügt.
- (e) **Ketten zuerst** (Änderung 5): zuerst die Paare möglicher Ketten verzweigen, bei E1 und Burns also Stapel → Block → Eckquadrat entlang der Blockrichtung, sonst Paare mit möglichem Seitenkontakt entlang der dominanten Richtung. Gemessen gegen Fail-first.

| ID | Welle | Inhalt | CPU |
|---|---|---|---|
| S2.1 | 0 | Engine; **Schätzer-Validierung** (Details unten); Zeit je Knoten bei n = 11 und 17, aber noch keine Größenzahlen; Muster-Definitionen belegen; Entwurf der Varianten (b)–(e) | ≤ 6 |
| S2.2 | 0 | jlevys T-035/T-036-Statistik lesen (Teil von S7) | 0 |
| S2.3 | 1 | Ladungstabelle berechnen, Kontrollanker bei 4,640020. Schätzungen für alle Muster und Varianten bei L ∈ {4,640020; 4,66; U − 0,002; U − 10⁻⁴} mit der validierten Tauchgangzahl; bei den Zwischenwerten notfalls weniger Tauchgänge, dokumentiert. Dazu die Kennzahl L*(10¹⁰) je Muster: das größte L im Fenster mit Schätzung ≤ 10¹⁰ Knoten (nur Stufe 0 mit festen Winkeln, also **keine** Schranke). Bedingtes Counting als Stichprobe an ~20 flachen Knoten. | ≤ 29 |

**Schätzer-Validierung (Teil von S2.1)**
- Vollständige Bäume für n = 5, 6, 7, 8, mit exakter Knotenzahl und Negativkontrolle: bei s(n) + ε muss ein zulässiges Blatt auftauchen.
- Die Tauchgang-Schätzung mit derselben Tauchgangzahl wie später wird wiederholt gegen die exakte Zahl gestellt; berichtet wird die Verteilung des Verhältnisses.
- Ist die Verzerrung größer als Faktor 3 (Median oder typischer Wert), wird auf einen robusteren Schätzer umgestellt und genauso validiert. Kandidaten sind stratifiziert bzw. Chens Heuristic Sampling oder Purdom mit partiellem Backtracking.

**Gate G2** (Ende Welle 1; die Entscheidung trifft der Nutzer)
- **Go (absolut):** Für **jedes** getestete Muster, also E1, Burns und beide Fernmuster, ergibt die Schätzung mit Schnitten ≤ 10¹⁰ Knoten. Die Reduktion gegenüber der Basis ist nur Zusatzinformation. Bewertet wird im Fenster [4,640; U); maßgeblich ist L = U − 10⁻⁴.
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
| S3.4 | 2 | Review des Manuskripts, möglichst mit anderem Modell; ab v2.1 als Review des Preprints (S3.5) |
| S3.5 | 1 | **Preprint-Fassung (neu, v2.1)** aus S3.1 und S3.2, siehe Preprint-Plan unten: Einleitung mit Forschungsstand und Prioritätsaussage nach S7, geprüfte Zitate, Abschnitt „Use of AI tools“, Datenverfügbarkeit, Kompilierprobe mit pdflatex |
| S3.6 | 2 | **Zitat- und Einreichungsprüfung (neu, v2.1):** jede Referenz gegen die Primärquelle; Status-Übersetzung prüfen; arXiv-Paket bauen. Eingereicht wird nur nach Freigabe des Nutzers. |

Stand 26.09.: S3.1 (`S3/s3-tex/local_e1_v2.tex/.pdf`, 40 Seiten) und S3.2 (`S3/s3-repairs/`) sind erledigt.

**Preprint-Plan (S3.5/S3.6, v2.1)**
- **Zuschnitt.** Der Arbeitstitel lautet „Local optimality and isolation of Bidwell's packing of 17 unit squares“. Die Arbeit enthält:
  - LOCAL-E1 (Satz A, Satz B);
  - den Taschen-Satz als Typ-Optimalität, einschließlich der Res_w-Identität;
  - das Schichtketten-Lemma;
  - den Burns-Wort-Satz als eigenen Abschnitt.

  SEMI-E1, S4 und S6 kommen nur hinein, wenn sie bis Welle 2 BEWIESEN bzw. VERIFIZIERT-EXAKT und reviewt sind. Sonst werden sie eine Folgearbeit.
- **Forschungsstand und Priorität (nach S7).**
  - Packung: Bidwell 1998, nach Hämäläinen 1980 (Packing Center, Kingbird).
  - Die Schließbedingung samt Grad-18-Polynom ist bekannt (Gensane–Ryckelynck 2004, Ellsworth 2023). Unsere Resultante ist eine Neuherleitung.
  - Die Kettenidentität ist bekannt (Kingbird, Burns).
  - Burns' Aussage L ≥ max(f, h) samt Quintik steht im Burns-Blog (5.8.2026). Neu ist nur der strenge Beweis mit expliziten Hypothesen.
  - LOCAL-E1 folgt jlevys BC-240-Methode für n = 11 und zitiert sie.
  - Untere Schranken: Kleddamag v1.0 und v1.1.0, Guzhou R052, Mira.
  - Rahmen: Friedmans Survey, Göbel, Stromquist, Nagamochi.
  - Jede Zitatangabe wird gegen die Primärquelle geprüft (S7-Quellentabelle). Blogs und Repos werden mit Commit-Hash und Abrufdatum zitiert.
- **Status-Übersetzung.**
  - BEWIESEN wird zu Theorem oder Lemma mit Beweis.
  - VERIFIZIERT-EXAKT wird zu „computer-assisted“, mit Zertifikat, Prüfern, Exit-Codes und SHA-256.
  - FLOAT erscheint nur als Bemerkung oder numerische Evidenz, VERMUTUNG als Conjecture.
  - Keine FLOAT-Zahl wird als Schranke verwendet.
- **KI-Offenlegung.** arXiv verlangt, dass erhebliche Werkzeugnutzung einschließlich generativer KI angegeben wird. KI darf nicht als Autor erscheinen, und die Autoren tragen die volle Verantwortung für den gesamten Inhalt.
  - Ein Abschnitt „Use of AI tools“ nennt, was von Claude-Agenten (Anthropic) stammt: Exploration, Beweisentwürfe, Code, Zertifikate und Text.
  - Er beschreibt, wie geprüft wurde: unabhängige Prüfer in zweiter Sprache oder Bibliothek, Negativkontrollen, adversariale Reviews und Modellwechsel.
  - Er nennt, was nicht unabhängig geprüft wurde, und dass es keine Formalisierung in einem Beweisassistenten gibt.
  - Autorschaft und Verantwortung liegen beim Nutzer. Das setzt voraus, dass er den Text vor der Einreichung selbst prüft. Empfohlen ist zusätzlich eine menschliche Fachprüfung.
- **Daten.**
  - Die rund 0,86 GB an Zertifikaten und Replays gehören nicht in die arXiv-Einreichung. Sie kommen in ein Archiv mit DOI (z. B. Zenodo) oder in ein öffentliches Repo-Release zum Einreichungszeitpunkt.
  - Kleine Prüfer werden arXiv-Ancillary-Files.
  - Der Hash-Datensatz (§6) verknüpft Manuskript und Daten.
- **Formales.**
  - Kategorie math.MG, Cross-List math.CO, eventuell cs.CG.
  - Lizenz: Vorschlag CC BY 4.0.
  - Für die erste Einreichung in einer Kategorie verlangt arXiv ein Endorsement; das früh klären.
  - Mit pdflatex kompilieren (wie arXiv), .bbl beilegen, keine tectonic-Spezifika.
- **Entscheidungen des Nutzers:** Autorenname(n) und Affiliation, Endorser, Datenarchiv (Zenodo oder GitHub-Release), Einreichungszeitpunkt.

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

**Stand:** erledigt am 26.09. um 13:19 (`S7/s7-front/RESULT.md`); nachgeprüft um 15:20, siehe §0a.

### S8 Kleddamag-Nachrechnung (neu, optional, Welle 1, ≤ 3 CPU-h)

- Ein eigenes, unabhängiges Prüfprogramm für v1.1.0. Das Zertifikat wird nur als Daten gelesen; Kleddamags Code wird **nicht** ausgeführt.
- **Stand:** freigegeben; läuft seit 15:38 als `phase2-s8-kleddamag` (wf_c99cebd2-a43, 180 min, ≤ 3 CPU-h). Zusätzlicher Auftrag: eine Ladungs-Engine für S2 (d) und der Quotient 17Γ_T/M bei eingefrorenen Gewichten für T bis U.
- **Nutzen:**
  - eine belastbare Frontzahl („von uns nachgerechnet“);
  - Vorarbeit und Kontrollanker für die Ladungstabelle in S2 (d).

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

**Nachtrag 26.09., 15:40 (Unterbrechung von Welle 0)**
- Um 13:51 beendete das Session-Limit des Lead S1.1, S2.1, S4.1 und S6 vorzeitig. S3.1, S3.2 und S7 waren fertig.
- Ein Resume von wf_b447ad9c-d7b startete alle 7 Agenten neu, weil der Präfix-Cache nicht griff. Der Lauf wurde nach 2 min gestoppt, ohne Folgen für die fertigen Ergebnisse.
- Die Fortsetzung läuft seit 15:10 als `phase2-wave0-cont` (wf_b2f23c69-f02; Skript `tools/workflows/phase2-wave0-cont.js`) mit byte-gleichen Prompts.
- Die Restbudgets stehen als Lead-Notiz in der jeweiligen STATE.md: S1, S2 und S6 etwa 128 min, S4 etwa 98 min.
- Verwaiste Hintergrundjobs der ersten Versuche:
  - S2 batch2 läuft weiter;
  - die T1-Kampagne von S6 endete um 15:08.
- Welle 0 endet voraussichtlich gegen 17:20; danach folgt G1.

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
- **Neu (v2.1):**
  - Ein Resume lohnt nur, wenn der erste Agent im Skript ein Ergebnis hat, denn der Cache wirkt nur auf das Präfix. Sonst läuft ein Fortsetzungs-Workflow mit den offenen Agenten und wortgleichen Prompts; Restbudgets gehen per Lead-Notiz in STATE.md.
  - Ein Resume aus einer neuen Session braucht das Journal im Session-Ordner.
  - Gehashter Inhalt (§6) bleibt immer erhalten. Vor jeder Änderung einer gehashten Datei wird die alte Fassung byte-gleich unter neuem Namen gesichert, z. B. `PLAN_v2.md`.

## 5. Einschätzung (grob, unverändert)

| Ziel | Chance |
|---|---|
| S3 | ~95 % |
| SEMI-E1 mit δ* ≥ 0,03 | ~40 % |
| SEMI-E1 mit δ* ≥ 0,05 | ~15–20 % |
| Burns offen | ~50 % |
| G2 = Go | ≤ 10 % (niedriger als in v1, weil das Kriterium jetzt absolut ist und Fernmuster einschließt) |
| S6 mit einem bewiesenen Teilsatz | ~25 % (neu; die Fernklassen sind historisch zäh, siehe Repo) |

**v2.1:** Kleddamags Sprung ändert diese Chancen nicht wesentlich, denn die Kosten der Überdeckung entstehen nahe U. Er erhöht aber den Prioritätsdruck (§0a). Lokale Sätze für E1 hat laut S7 weiterhin niemand sonst.

## 6. Datierter Nachweis (Nutzerpunkt 2, v2.1)

- **Datensatz:** `provenance/PROVENANCE_20260926T115006Z.tsv` und `.md`, erzeugt am 26.09. um 11:50:06 UTC von `tools/provenance.py`.
  - Umfang: 1 178 Dateien, 862 204 543 Bytes.
  - Gesamt-Hash (SHA-256 der TSV): `532877b8312bcac2e2315a6e6eb8e3fad111e2c711ab4b6081a234e7a702444c`.
- **Gruppen-Hashes:**
  - LOCAL-E1 (755 Dateien): `16ce1f60…7382`
  - Taschen-Satz (231): `ba3dc468…9922`
  - Burns-Wort-Beweis (11): `8ec6fa19…d84a`
  - Schichtketten-Lemma und Erzwingung (154): `32198d52…cf9a`
  - Berichte und Pläne (37): `e2ee18a1…d082`
- **Nachprüfung am 26.09. um 15:22:05 MESZ:** Alle 1 178 Dateien wurden neu gehasht. 1 177 sind unverändert, keine fehlt, und in den Gruppen ist keine hinzugekommen. Geändert ist nur `phase2/PLAN.md`, das jetzt v2.1 ist. Die gehashte v2 liegt byte-gleich als `PLAN_v2.md` vor (Hash geprüft).
- **Externe Bezeugung (freigegeben am 26.09., erledigt um 15:32–15:36):**
  - OpenTimestamps (`tools/venv-ots`, Client 0.7.2): `provenance/*.ots`, an 4 Kalender übermittelt. Die Bitcoin-Bestätigung steht noch aus; danach `ots upgrade` und `ots verify` ausführen.
  - Backup im **privaten** Repo lucasterix/17squares als **Entwurfs-Release** `solo-provenance-20260926T115006Z`, ohne Tag und ohne Commit, mit 7 Anhängen:
    - `core_20260926T115006Z.tar.gz` (165 601 529 B, SHA-256 4a6c7e1c…7272): genau die 1 178 Dateien plus Datensatz, `.ots`, `PLAN_v2.md` und `provenance.py`;
    - dazu TSV, MD, `.ots` und die Dateiliste.
  - Veröffentlichen entscheidet der Nutzer.
