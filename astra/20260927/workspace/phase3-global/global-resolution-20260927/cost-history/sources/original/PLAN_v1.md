# Phase 2: Planvorschlag (Stand 26.09.2026, ca. 11:30, NICHT freigegeben)

Grundlage: `phase1/HANDOFF.md` §4 und §5, `phase1/BERICHT_2026-09-26.md`, `phase1/A/LOCAL_E1_ASSEMBLED.md`,
Einzelergebnisse `phase1/results/*.md`. Bis zur Freigabe läuft nichts außer Kampagne C.

## 0. Stand bei Planung

- **Kampagne C (11:00):** kein Alarm, keine `ALERT_CANDIDATE_BELOW_U.md`, kein STOP.
  - 9 Worker laufen mit nice 10 und je 85–88 % CPU; caffeinate ist aktiv, der Rechner hängt am Netz.
  - Verbraucht: 79,3 von 200 CPU-h, also 62,3 CPU-h seit 03:28, rund 8,4 CPU-h pro Stunde.
  - Deckel ohne Zusatzlast etwa 01–03 Uhr am 27.09.; mit Phase-2-Last später, weil C niedrigere Priorität hat.
  - 17 101 Kampagnenketten, 2 195 E1-Treffer, p₁₇ = 0,128 (v2 0,13–0,17, v1 0,06–0,10), 128 CPU-s pro Treffer.
  - Endpunkte unter 4,70:
    - E1: 2 195;
    - Burns: 1 618, davon 562 unpoliert und höchstens 10⁻⁵ über L_B;
    - 4,688103: 2 (bekanntes Niveau, erstmals als Endpunkt).
  - Nichts unter U.
  - Katalog: 391 Minima unter 4,75, das sind 3 mehr als im Bericht, und kein neues Niveau.
  - Entdeckungsschranke: jetzt 3/N ≈ 1,8·10⁻⁴ pro Kette, am Deckel etwa 7·10⁻⁵ (rund 43 000 Ketten).
- **Sonst:** Seit dem HANDOFF wurde nichts gerechnet oder geändert. Neuer sind nur C/STATUS.md, C/BUDGET.md und C/catalogue.jsonl.

## 1. Leitidee und Prioritäten

Phase 1 hat zwei scharfe Werkzeuge geliefert:
- **LOCAL-E1:** Radius 0,01, exakt;
- **Taschen-Satz:** E1-Typ, alle Blockwinkel, aber nur für exakte Winkelmuster und E1s Trennlinien.

Offen ist, ob die globale Überdeckung überhaupt bezahlbar ist. Deshalb weiche ich in der Reihenfolge von HANDOFF §4 ab:

| Prio | Strang | entspricht HANDOFF §4 | Warum |
|---|---|---|---|
| 1 | **S1 SEMI-E1**: Taschen-Satz und LOCAL-E1 zu einem semi-globalen Satz verbinden | Punkte 1 und 4 (Radius) | Bleibender Wert unabhängig vom Rest. Jede globale Architektur braucht ihn als Endstück: Je größer die Kugel um E1, desto billiger die Überdeckung dort. |
| 1 | **S2 Überdeckungs-Pilot als Gate**: messen, nicht beweisen | Punkt 3 | Das Wort-Endspiel für vier weitere Wörter lohnt nur, wenn die Überdeckung bezahlbar ist. Die Messung ist billig (≤ 25 CPU-h), die Wortsätze sind es nicht. |
| 1 | **S3 Sichern**: LOCAL-E1-Manuskript und Reparaturen aus den Reviews | Punkt 4 (tex, Prüfer) | Macht Phase 1 publikationsreif. Wenig Rechnen. |
| 2 | **S4 Burns-Wort** mit offenen Winkelfenstern als Vorlage | Punkt 2 (nur Burns) | nächster Konkurrent (Marge 0,0021); menschlicher Beweis liegt vor; die Verlustterm-Technik braucht auch S1 |
| — | M2, L3 und Cantrell erst nach einem Go in Gate G2 | Punkt 2 (Rest) | siehe Prio 1, S2 |
| Pflicht | **S5 C-Auswertung** nach dem Deckel | Punkt 5 | mechanisch |

**Zwei bewusste Abweichungen vom Pilot-Vorschlag in HANDOFF §4.3**
- **Kettenschnitte (B1) bringen bei festen Winkeln im Zellbaum nichts.** Eine Kette ist eine nichtnegative Summe entschiedener Trennungs-Halbebenen, also eine LP-Folgerung. Der Review von B1 sagt dasselbe: chain ≤ LP. Nutzen haben sie erst bei Winkelboxen, also später.
- **Bedingtes Counting (B5) kostet 5–13 Minuten pro LP und konvergierte nahe E1s Winkel oft nicht.** Als Knotenschranke eines großen Baums taugt es deshalb nicht. Im Pilot kommt es nur als Stichprobe an etwa 20 flachen Knoten vor.
- **Getestet werden:** Wort-Schluss (Taschen- bzw. Burns-Satz schließt ganze Teilbäume) und positionelle Erzwingung (B4, Satz 3.4) als Propagation.

## 2. Stränge, Meilensteine, Abbruchkriterien, Budget

### S1 SEMI-E1 (Hauptsatz der Runde; Budget ≤ 60 CPU-h einschließlich optionalem S1.5)

**Ziel.** Jede Packung mit Seite ≤ U, deren 13 Kernquadrate in Kartenabstand ≤ δ* von E1 oder einem D4-Bild liegen, gehört zur E1-Familie. Dazu kommt ein quantitatives Wachstum L − U ≥ g(δ) für 0,01 < δ ≤ δ*.
- Mindestziel δ* = 0,03, also das Dreifache von LOCAL-E1.
- Ziel δ* = 0,05.

**Weg.** LOCAL-E1 deckt δ ≤ 0,01. Für 0,01 < δ ≤ δ* gilt:
- Die schwächste Mode (Taschenquadrat 7, θ₇⁺, c = 0,0135) und der Blockwinkel werden exakt über den Taschen-Satz behandelt, per B&B in (θ, φ).
- Die übrigen Kartenrichtungen laufen per Bootstrap auf jeder (θ, φ)-Faser („Faser-Bootstrap“). Nahe (θ₀, φ₀) tragen die Moduln ohne die Taschenmoden. Weiter weg trägt die Taschenmarge (FLOAT-Steigung 1,07/rad) gegen Lipschitz-Verluste.
- Dazu kommt Typ-Erzwingung bis δ*: SAT-Trennlinien, Schlitze, Bandhypothese P7a, Quadrat 5 im Blockwinkel mit Quadrat 4 im Modell.
- Die Alternative, B&B des Taschenmodells mit Verlusttermen, entscheidet S1.1.

| ID | Welle | Inhalt | Status-Ziel | CPU |
|---|---|---|---|---|
| S1.1 | 0 | Scouting: Wachstumskurve g(δ) für δ ∈ [0,01; 0,1] per NLP über echte Packungen; Margen aller Typbedingungen über δ-Kugeln; Faser-Moduln c′ ohne (θ, φ)-Moden und Hesse-Skalen ⇒ Prognose für δ* und Wahl des Wegs | FLOAT | ≤ 3 |
| S1.2 | 1 | Typ-Erzwingung bis δ* (Intervall, zwei Implementierungen) | VERIFIZIERT-EXAKT | ≤ 20 |
| S1.3 | 1 | Faser-Bootstrap bzw. verallgemeinerter Taschen-B&B mit freien Rahmen- und Strebenwinkeln (\|Neigung\| ≤ δ*) | VERIFIZIERT-EXAKT | ≤ 25 |
| S1.4 | 2 | Zusammensetzung + zwei adversariale Reviews (mathematisch, numerisch; möglichst anderes Modell) | BEWIESEN mod. exakt | ≤ 5 |
| S1.5 | 1, optional | Fenster (0,45; 0,65) rad des nicht-straffen Satzes schließen: Blattzertifikat für Vereinigungen von Hindernissen (O1∪O10, O15∪H3) | VERIFIZIERT-EXAKT | ≤ 15 |

**Gate G1 (Ende Welle 0).** Ist die Prognose für δ* < 0,02, werden S1.2 und S1.3 gestrichen. Die Mittel gehen dann an S1.5 und S4, und SEMI-E1 wird als FLOAT-Notiz abgelegt.

**Abbruch**
- Mehr als 5·10⁷ Knoten in einer Faserbox oder mehr als 45 CPU-h für S1.2+S1.3: δ* auf den zertifizierten Wert zurücknehmen.
- Zertifikate mit weniger als 5 % Hesse-Reserve zählen nicht. Robuste Varianten sind Pflicht; das ist die Lehre aus A2.
- S1.5: Abbruch bei mehr als 5·10⁷ Knoten oder wenn FLOAT irgendwo im Fenster eine Marge > −0,005 zeigt. Das hieße, die Relaxation ist dort fast zulässig und braucht mehr Quadrate.

### S2 Überdeckungs-Pilot (Gate; Budget ≤ 25 CPU-h)

**Frage.** Ist „Stufe 0“ bezahlbar? Stufe 0 heißt: E1s feste Winkelmuster, Zentren frei. Das ist das n = 17-Analogon zu jlevys T-036 bei n = 11 (≈ 1,4–1,7·10⁸ Zellen, ≈ 98 Kernstunden).
- Hochgerechnet auf n = 17 sind es 7,9·10¹²–1,3·10¹⁴ Knoten (Bericht 25.09.). Das ist der dominante Kostenblock.
- Geht schon Stufe 0 nicht, geht die Überdeckung nicht.

**Methode.**
- Disjunktiver Zellbaum bei festen Winkeln: je Paar die Oktagon-Halbebenen; LP-Knoten (HiGHS); Symmetriebrechung innerhalb der Winkelklassen durch lexikographische Ordnung.
- **Knuth-Schätzer:** zufällige Wurzel-Blatt-Tauchgänge schätzen die Baumgröße erwartungstreu, ohne den Baum zu bauen.
- Varianten:
  - Basis: LP + Propagation nach B4, Satz 3.4;
  - plus Wort-Schluss mit dem E1- und dem Burns-Typ;
  - plus hypothetischer Kugel-Schluss mit Radius 0,01, 0,03 und 0,05. Das misst, was δ* aus S1 für die Überdeckung wert ist.

| ID | Welle | Inhalt | CPU |
|---|---|---|---|
| S2.1 | 0 | Engine und Schätzer. Sanity: n = 5 (s = 2 + 1/√2) und n = 6 (s = 3) müssen bei s − ε schließen und bei s + ε ein zulässiges Blatt finden (Negativkontrolle) | ≤ 3 |
| S2.2 | 0 | jlevys öffentliche T-035/T-036-Doku lesen (nur lesen, nichts herunterladen): Zellzahlen, Tiefen, Blatttypen, Verzweigungsregel | 0 |
| S2.3 | 1 | Schätzungen mit ≥ 10⁴ Tauchgängen je Variante: n = 11 (Trump-Muster; Kalibrierung gegen jlevy) und n = 17 (E1- und Burns-Muster), jeweils bei L = U − 0,002 und U − 10⁻⁴; bedingtes Counting als Stichprobe an ~20 flachen Knoten | ≤ 20 |

**Gate G2 (Ende Welle 1; die Entscheidung liegt bei dir).**
- **Go:** n = 17-Schätzung mit Schnitten ≤ 10¹⁰ Knoten **und** Reduktion ≥ 10³ gegenüber der Basis. Dann baut die nächste Runde einen echten Stufe-0-Baum und das Wort-Endspiel für M2, L3 und Cantrell.
- **No-Go:** ≥ 10¹² Knoten oder Reduktion < 10². Dann wird die globale Überdeckung archiviert, mit einer Deckennotiz samt Zahlen. Das Programm stellt um auf die Publikation lokaler und semi-globaler Sätze.
- **Dazwischen:** eine gezielte Runde für bessere Knotenschranken.

**Vorbehalte**
- Knuth-Schätzer streuen stark. Berichtet werden Median, Mittel und Streuung.
- Weicht die n = 11-Kalibrierung um mehr als den Faktor 100 von jlevy ab, gelten nur relative Faktoren.
- Das Ergebnis bleibt FLOAT, also eine Messung und kein Satz.

### S3 Sichern (Budget ≤ 8 CPU-h; kein Abbruch, Pflicht)

| ID | Welle | Inhalt |
|---|---|---|
| S3.1 | 0 | `local_e1.tex` aus `LOCAL_E1_ASSEMBLED.md` neu schreiben und mit a2_radius_Bp.tex und slot_exact.tex zu einem Manuskript zusammenführen. Dabei: Thm 8.2 als BEWIESEN mit ρ = 1/100; Lemma 2.3 nur für ρ ≤ 1/30; Konstante 0,006741, „exakt c/2“ bleibt VERMUTUNG; robuste Ersatzzertifikate nennen |
| S3.2 | 0 | Reparaturen aus den Reviews: B3-Prüfer modusrichtig (W1 je Modus), Domäne und R_loc fest verdrahtet (Manipulationstest T3 muss scheitern); Scope-Texte von B3; Quadrat 5 als tragende Hypothese; B1 Satz 5.4 nur für 0 < ψ < 90°; B1 Kor. 3.4 Satz; Label EXTERN für die Literatur-Lesart; B4-Urteil „Level 0 tot“ korrigieren |
| S3.3 | 1 | Zweiter fremder Prüfer für Radius- und Bootstrap-Zertifikate (robuste Varianten), in anderer Sprache oder Bibliothek als a2 (Python) und A3 (Node/BigInt), z. B. C++ mit GMP/MPFR |
| S3.4 | 2 | Review des Manuskripts, möglichst mit anderem Modell |

- **PDF:** Offline fehlen Schriften. Mit deiner Erlaubnis lädt tectonic sein Bundle nach; sonst bleibt es bei .tex/.xdv.
- **Lean:** nicht in dieser Runde.

### S4 Burns-Wort offen (Budget ≤ 18 CPU-h)

**Ziel.** Der Burns-Satz L ≥ max(f, h) gilt bisher für exakte Muster. Er soll auf einen offenen Typ ausgedehnt werden:
- unabhängige Blockwinkel;
- Rahmen-Neigungen;
- Verlustterme nach B1.

Behauptet wird dann L > U auf dem ganzen Typ. Die Marge L_B − U = 0,0021 dient als Puffer.

| ID | Welle | Inhalt | CPU |
|---|---|---|---|
| S4.1 | 0 | Scouting: tragende Hypothesen (analog zu Quadrat 5 bei E1), Verlustrate je Winkelrichtung, erreichbare Fenster | ≤ 3 |
| S4.2 | 1 | Satz mit Beweis; exakte Teile mit zweitem Prüfer | ≤ 15 |

**Abbruch.** Ist das Fenster einer tragenden Richtung kleiner als 0,1°, bleibt es bei einer FLOAT-Notiz.

### S5 C-Auswertung (Budget ≤ 5 CPU-h, nach dem Deckel)

Schritte:
1. `pathpolish.py --skipnear 4.6755301,4.6776483`, `compare_catalogue.py`, `manifest.py`.
2. p₁₇ mit Wilson-Intervall je Engine und Modus; Entdeckungsschranke.
3. **Neu:** Good-Turing- und Chao1-Schätzung der Endpunkt-Wahrscheinlichkeitsmasse ungesehener Becken (FLOAT). Das beziffert die Vollständigkeit des Katalogs für diese Engine.
4. U-Intervall in admit.py gegen `shared/e1_exact.json` prüfen, statt nur der Repo-tex zu vertrauen.

**Empfehlung:** C nicht mit derselben Engine verlängern. Der Katalog ist gesättigt: 3 neue Einträge in 62 CPU-h. Mehr Suche nur diversifiziert (v3: Tabu gegen E1 und Burns, neue Züge), mit höchstens 50 CPU-h und eigener Freigabe.

## 3. Ablauf

| Welle | Zeit | Agenten (Label) | CPU | Kerne |
|---|---|---|---|---|
| 0 | ab Freigabe, ~4 h Wand | p2-s1-scout, p2-s2-engine, p2-s3-tex, p2-s3-repairs, p2-s4-burns-scout (5; Wandbudget je 150 min) | ≤ 10 | ≤ 2 (C läuft) |
| G1 | danach | Kurzbericht an dich; δ*-Prognose entscheidet über S1.2/S1.3 | — | — |
| 1 | ~12–16 h | p2-s1-typeforce, p2-s1-fibre, (p2-s1-window), p2-s2-knuth, p2-s3-checker2, p2-s4-burns; S5 übernehme ich selbst (≤ 7; je 240 min) | ≤ 105 | ≤ 6, solange C läuft, sonst ≤ 9 |
| G2 | danach | Go/No-Go der Überdeckung: deine Entscheidung | — | — |
| 2 | ~6–8 h | Reviewer: SEMI-E1 mathematisch und numerisch, Burns, Knuth-Methodik, Manuskript (≤ 5; je 120 min), dann BERICHT Phase 2 und HANDOFF | ≤ 15 | ≤ 9 |

**Gesamt ≤ 135 CPU-h**, Deckel der Runde 150 CPU-h. Keine Einzelrechnung über 50 CPU-h ohne Rückfrage; geplant ist keine.

**Kampagne C.** C läuft mit nice 10 weiter bis zu seinem Deckel. Phase-2-Rechnungen haben Vorrang, dann endet C eben später. Ein Stopp ist nicht nötig. Alternative: jetzt `touch phase1/C/STOP`, dann stehen alle Kerne sofort frei.

## 4. Arbeitsregeln (HANDOFF §5, unverändert, plus eine neue)

- Ordner: `WS/phase2/<label>/`, darin `STATE.md` und `MANIFEST.json` mit SHA-256. Nie `/private/tmp`.
- Labels: BEWIESEN, VERIFIZIERT-EXAKT, FLOAT, VERMUTUNG, WIDERLEGT, OFFEN. Float ist nie eine Schranke.
- Exakte Behauptungen brauchen einen unabhängigen Prüfer in separatem Code oder zweiter Sprache, ganzzahlige Zählungen, Exit-Codes und Negativkontrollen.
- Jede BEWIESEN- oder EXAKT-Behauptung bekommt ein adversariales Review mit Widerlegungsauftrag, wo möglich mit anderem Modell.
- Kein Agent blockiert länger als 8 Minuten; jeder hat ein Wandzeitbudget. Threads: OMP, OPENBLAS, NUMBA und HiGHS auf 2 begrenzt.
- Ein ALERT stoppt alles und wird sofort gemeldet.
- **Neu:** Workflow-Skripte werden nach dem Start nicht editiert, sonst bricht der Resume-Cache. Geänderte Aufgaben laufen als neuer Workflow.

## 5. Ehrliche Einschätzung (grob)

| Ergebnis | Wahrscheinlichkeit |
|---|---|
| S3 gelingt | ~95 % |
| SEMI-E1 mit δ* ≥ 0,03 | ~40 % |
| SEMI-E1 mit δ* ≥ 0,05 | ~15–20 % |
| Burns offen mit brauchbaren Fenstern | ~50 % |
| G2 = Go | ~10–20 % |

Der wahrscheinlichste Ausgang ist No-Go bei der Überdeckung. Auch dann liefert die Runde ein publizierbares Paket: „Lokale und semi-globale Optimalität von Bidwells Packung für 17 Quadrate“, aus LOCAL-E1, SEMI-E1, dem Taschen-Satz und dem Burns-Wort.

## 6. Benötigte Entscheidungen

1. Freigabe oder Umgewichtung des Plans.
2. Workflow-Freigabe: Welle 0 als Workflow mit 5 Agenten, später Welle 1 und 2 mit je höchstens 7.
3. C bis zum Deckel laufen lassen (Empfehlung) oder jetzt stoppen?
4. Optional: tectonic-Schriften nachladen (für PDFs) und jlevys öffentliche Doku lesen (für S2.2).
