# E1-Slotsatz für die Cloud (G1): freie Quadrate 2, 4, 9, 13 im E1-Gebiet von 2c (30.09.2026)

Verzeichnis `phase2/E2/e1-slot-theorem` (Solo-Programm, Auftrag e1-slot-theorem). Kein ALERT: keine Packung unter U
gefunden oder berechnet. Statusmarken wie im Programm (BEWIESEN, VERIFIZIERT-EXAKT, FLOAT, VERMUTUNG, WIDERLEGT, OFFEN).

## 0. Kurzfassung

- **Satz (Abschnitt 1).** Liegen die 13 Kernquadrate in B_core um ihre E1-Posen und sitzen die vier übrigen Quadrate in
  ihren Rahmenklassen (eines in cBL, eines in sB, zwei in int – genau d2s B0-Zuordnung), dann liegen 2, 9, 4, 13 in
  expliziten, zertifizierten Slots (Vereinigungen dyadischer Bins; Hüll- und Bandboxen im Baumformat).
  Status: BEWIESEN modulo VERIFIZIERT-EXAKT (zwei unabhängige Prüfer, Negativkontrollen).
- **B_core (zertifiziert).**
  - **r051:** Position ±0,051, Winkel ±0,0529 rad = ±3,031° für alle 13 Kernquadrate. Prüfer A und B Exit 0,
    3 Negativkontrollen je Prüfer abgelehnt. Deckt d2s E1-Pfad ab Schritt 40 (alle 55 offenen Positions- und
    Winkelziel-Geschwister).
  - **rsq4:** Position ±0,051 für die Quadrate 0, 5, 8, 16 und ±0,1005 für die übrigen 9 Kernquadrate, Winkel ±3,031°.
    Prüfer A und B Exit 0, 3 Negativkontrollen je Prüfer abgelehnt. Deckt nach Umstellung der Leiter (0, 5, 8, 16
    zuerst) etwa 27 der 40 Platten der ±0,05-Stufe.
  - r070: ±0,07 / ±3,031° nur mit Prüfer A (Exit 0, inkl. paarweiser Kapazität CAP); Prüfer B aus CPU-Gründen nicht
    gelaufen (daher nicht VERIFIZIERT-EXAKT). Winkel von 4 und 13 dort unbeschränkt.
  - Uniform ±0,1 (ganz B0): nicht erreicht (paarweise Kapazität des 4-Teils scheitert an 779 von 174 235 Bins; FLOAT).
    Auch {8, 16} klein reicht nicht (183 Bins); {0, 5, 8, 16} klein reicht (Hülle 0,99326).
- **Slots (r051, Hülle).** 2: x ∈ [1/2, 103/128], y ∈ [1/2, 79/128], |θ| ≤ 9,41°; 9: x ∈ [47/32, 2],
  y ∈ [1/2, 13/16], beliebiger Winkel; 4: x ∈ [95/32, 421/128], y ∈ [121/64, 291/128], θ ∈ [13,4°; 73,0°] mod 90°;
  13: x ∈ [287/128, 331/128], y ∈ [161/128, 205/128], θ ∈ [9,4°; 78,0°] mod 90°. Bandboxen koppeln Lage und Winkel.
- **Kosten (Abschnitt 4).** Direkt geschlossen 9/55 Geschwister (d2 drop 6/55; d2s angenommene Slots 14/55);
  s63 an der Wurzel mit 4 exakten g10-Blättern (drop: 60 Knoten, offen); Winkel-Teilbäume s86, s90 im 40-Knoten-Fenster
  fast wie mit d2s angenommenen Slots (14/13 bzw. 17/7 statt 6/29 bzw. 8/25 ohne Slotsatz); s53 kaum besser als drop.
  Mit umgestellter Leiter und rsq4 schließt die Streben-Platte „6 −y" (nach d2 ohne freie Quadrate unschließbar)
  direkt mit einem exakten g10-Blatt.
- **Nicht erreicht.** B_core ±0,1; enge Winkelslots für 4 und 13; d2s ±0,05/±3°-Slots sind mit dieser Methode nicht
  beweisbar (und nach SEMIs Kettenmodell vermutlich falsch).

## 1. Satz (E1-SLOTSATZ, klassenbedingt)

Bezeichnungen wie in [TF] und [LE1]: T = 4675530093604551/10^15, U = Seite von E1, Kern
C = {0,1,3,5,6,7,8,10,11,12,14,15,16}, E1-Posen (x_i, y_i, θ_i) bei Seite U aus den exakten Daten
(`phase1/shared/e1_exact.json`), verankert in der Ecke (0,0), D4-Bild id, ein fester beschrifteter Rahmen
(θ_i = 50,195…° für 0, 3, 4, 5, 8, 13; 36,62…° für 7; sonst 0). Winkel modulo 90°.

**Satz.** Sei (ρ_p, ρ_a) eines der zertifizierten Paare (Abschnitt 2). Sei P eine Packung von 17 abgeschlossenen
Einheitsquadraten in [0, L]², L ≤ U + 1/1000 (insbesondere jede auf Seite T gestreckte Packung). Es gelte

- **(H1)** Es gibt eine injektive Zuordnung π: C → P mit |a(π(i)) − a_i|_∞ ≤ ρ_p(i) und |θ(π(i)) − θ_i|_{π/2} ≤ ρ_a
  für alle 13 Kernlabels i (r051: ρ_p(i) = 51/1000; r070: 7/100; rsq4: 51/1000 für i ∈ {0, 5, 8, 16}, sonst 201/2000;
  stets ρ_a = 529/10000 rad).
- **(H2)** Von den übrigen vier Quadraten hat eines (q2) sein Zentrum in CBL = [0, 4/5]², eines (q9) in
  SB = [6/5, T − 6/5] × [0, 4/5] und zwei (qA, qB) in INT = [4/5, T − 4/5]².

Dann kann man {qA, qB} so als {q4, q13} benennen, dass für j ∈ {2, 9, 4, 13} jede Pose (x, y, θ) von q_j mit einem
Vertreter θ ∈ [−1, 5/8] in einem zertifizierten Endbin von j liegt (Bin (i, j, k) bei Auflösung b =
[ib, (i+1)b] × [jb, (j+1)b] × [kb − S, (k+1)b − S]/S, S = 2^16). Folgerung: q_j liegt in der Vereinigung der
Baumboxen (Hüllboxen je Vorzeichen) von j (Abschnitt 3).

**Bemerkungen.**
- (H2) ist genau die Klassenzuordnung der freien Quadrate in d2s Wurzel B0 (q2 → cBL, q9 → sB, q4 und q13 → int) und
  gilt damit in jedem Knoten unter B0 bzw. unter der E1-Musterwurzel mit aufgelösten Klassen.
- Nicht verwendet werden: L_min (keine Kleddamag-Abhängigkeit), Disjunktheit der Kernquadrate untereinander,
  LOCAL-E1, SEMI, STRUT-4, SLIDE-4. Die Kernquadrate werden nur als Hindernisse benutzt.
- Ohne (H2) (reine TF-Methode mit Taschen-Clustern) scheitert der Beweis schon bei ρ = 0,05 (Taschenkomponente von 9 hat
  eine innere Kante; FLOAT). (H2) trennt 2 und 9 von vornherein.
- Die Streckung der E1-Posen von Seite U auf Seite T ändert Zentren um < 5·10⁻¹⁶; die Radien 0,051, 0,07, 0,1005 und
  3,031° enthalten d2s Knotenboxen (E1 ± 0,05, ± 0,1 bzw. ± 3° mit Rundung nach außen: Lage ≤ 4·10⁻⁶ darüber, Winkel
  ≤ 3,0251°) mit Rand.

## Beweis (Pipeline, jede Entscheidung exakt nachgeprüft)

1. **Stufe 1 (Einzelausschluss).** Zellen (x, y, θ) ⊂ [1/2, 17/4]² × [−1, 5/8] (dyadischer Baum bis Stufe 4,
   Zellseite 2⁻⁷). Eine Zelle wird ausgeschlossen, wenn das Quadrat für alle Posen der Zelle das Quadrat
   [0, U_hi + 1/1000]² sicher verlässt oder für alle Posen eines Kernquadrats i in seiner Box
   (x_i ± ρ_p(i), y_i ± ρ_p(i), θ_i ± ρ_a) sicher dessen Inneres schneidet (Einschließungen aus [LE1, Lemma 2.3]/[TF]).
   Jede Pose eines freien Quadrats liegt daher in einer behaltenen Zelle (für jeden Vertreter θ in [−1, 5/8]).
2. **Klassen.** Nach (H2) liegt die Pose von q2 in einer behaltenen Zelle, deren abgeschlossene Zentrumsbox CBL trifft;
   analog q9 (SB) und qA, qB (INT, Label „A", zwei Quadrate). Exakte ganzzahlige Schwellen.
3. **Bins und Bogenkonsistenz.** Bins überdecken die Klassenzellen (Überdeckung exakt geprüft). Ein Bin von a wird
   entfernt, wenn er jeden aktuellen Bin von b sicher schneidet (Oktalbaum-Zeugen). Induktiv liegt jedes Quadrat in
   einem aktuellen Bin seines Labels; für A genügt, dass beide Int-Quadrate in A-Bins liegen (A←9, A←2 entfernen
   A-Bins, die mit jedem 9- bzw. 2-Bin kollidieren; 9←A entfernt 9-Bins, die mit jedem A-Bin kollidieren).
4. **SPLIT und Kapazität.** A-Bins werden nach dem Bin-Zentrum an der schrägen Geraden 16x + 19y > 71, y > 27/20
   geteilt (Teil 4 / Teil 13; jede Teilung ist zulässig). Jeder Teil enthält höchstens ein Int-Quadrat: entweder
   Hülldurchmesser der Zentrumsboxen < 1 (Zentren innerlich disjunkter Einheitsquadrate haben Abstand ≥ 1) oder
   CAP: jeder Bin des Teils schneidet jeden Bin des Teils sicher (Zeugen wie in 3). Alle Vertreter beider
   Int-Quadrate X, Y liegen in A-Bins. Hat X einen Vertreter in Teil 4, so hat Y keinen dort (Kapazität), also liegen
   alle Vertreter von Y in Teil 13, also hat X keinen in Teil 13: alle Vertreter von X liegen in Teil 4 (→ q4), alle von
   Y in Teil 13 (→ q13). Andernfalls symmetrisch.
5. **Beschriftete Bogenkonsistenz** auf {2, 9, 4, 13} wie in 3. Die Endbins sind die Slots. ∎

## 2. Zertifikate und Prüfer

Schicht 1 (`tf/code/slot_class.py`, FLOAT) schlägt nur Entscheidungen vor. Beide Prüfer rechnen jede Entscheidung
selbst nach: Baumregeneration und jeder Ausschluss (A: arb-Stützform nach [LE1, Lemma 2.3]; B: arb-Eckenform mit
6-D-Bisektion und eigenem E1-Lader), Klassenschnitt (exakte ganzzahlige Schwellen, bei B mit eigener Formel),
Bin-Überdeckung, jede Entfernung mit Zeugenüberdeckung (Zählung, Disjunktheit, keine Schachtelung) und jedem
Zeugenpaar, SPLIT (eigene Teilung, exakter Hülldurchmesser; B mit Jarvis-Marsch und Punkt-in-Hülle-Probe), CAP-Schritte
(nur direkt nach SPLIT, ganzer Teil), Gleichheit der Endmengen. Exit 0 genau dann, wenn alles besteht.

| Zertifikat | Radien | Stufe 1 (Ausschlüsse / behalten) | Zeugenpaare | Kapazität | Endbins 2/9/4/13 | A | B |
|---|---|---|---|---|---|---|---|
| r051_a529 | 51/1000; 529/10000 | 257 307 / 2 287 028 | 83 415 896 | Hülle 0,973840 / 0,580706 | 9370 / 13632 / 56091 / 67920 | PASS, Exit 0, 1005 CPU-s | PASS, Exit 0, 2501 CPU-s (alle 83 415 896 Paare, 243 878 Bisektionen) |
| r070_a529_A1024 | 7/100; 529/10000 | 268 937 / 2 738 210 | 23 284 575 (davon CAP 5 369 297) | 4-Teil CAP (Hülle 1,0376), 13-Teil 0,6474 | 13984 / 21463 / 15157 / 16878 | PASS, Exit 0, 322 CPU-s | nicht gelaufen (CPU-Budget) |
| rsq4_a529_A1024 | 0,5,8,16: 51/1000, sonst 201/2000; 529/10000 | 273 479 / 3 110 170 | 21 732 852 | Hülle 0,993263 / 0,804346 | 22141 / 18063 / 10236 / 19703 | PASS, Exit 0, 299 CPU-s | PASS, Exit 0, 750 CPU-s |

Bins: 2 und 4, 13 bei r051 Auflösung 2⁻⁷ (Lage und Winkel in rad), 9 Auflösung 2⁻⁶; bei *_A1024 auch 4 und 13 in 2⁻⁶.
Container-Schranke der Prüfer: [0, U_hi + 1/1000]. Kein L_min.

Hüllen der Endbins (exakt, aus Prüfer A; θ als Vertreter in [−1, 5/8] rad):
- r051: 2 x ∈ [1/2, 103/128], y ∈ [1/2, 79/128], θ ∈ [−21/128, 21/128]; 9 x ∈ [47/32, 2], y ∈ [1/2, 13/16];
  4 x ∈ [95/32, 421/128], y ∈ [121/64, 291/128]; 13 x ∈ [287/128, 331/128], y ∈ [161/128, 205/128].
- rsq4: 2 x ∈ [1/2, 103/128], y ∈ [1/2, 11/16], θ ∈ [−31/128, 33/128]; 9 x ∈ [47/32, 135/64], y ∈ [1/2, 13/16];
  4 x ∈ [47/16, 213/64], y ∈ [29/16, 73/32]; 13 x ∈ [69/32, 85/32], y ∈ [19/16, 107/64]; Winkel von 4 und 13 unbeschränkt.
- Prüfer A lief auf r070 und r051 mit der Vorversion ohne die NK-Schalter und ohne `--small` (reine Zusätze, gleiche
  Prüflogik); B r051, A/B rsq4 und alle NKs mit der Endversion (SHA-256 in `deliver/SHA256SUMS.txt`).

## 3. Slot-Boxen im Baumformat (bnb2 ungebunden und tbnb gebunden)

**Klassenformat (Cloud, `bnb.py`).** Box [x0, x1, y0, y1] (abgeschlossen, Brüche, T-Einheiten), Winkelkette FULL[k0:k1]
mit tan(|θ|/2) ∈ [k0/6000, k1/6000] (k1 = 2486 bedeutet THI = 20711/50000), θ modulo 90° in (−45°, 45°], Vorzeichen
in `signs` (θ = 0 gehört zu beiden).

**Dateien.** `tf/data/slotboxes_<tag>.json`, pro Label j ∈ {2, 9, 4, 13}:
- `hull_boxes`: eine Box je Vorzeichen (Hülle aller Endbins dieses Vorzeichens);
- `boxes`: Bandboxen (k-Bänder der Breite 150, je Band die xy-Hülle), viel enger in (xy, θ) gemeinsam.
Die Überdeckung „jeder zertifizierte Endbin liegt in der Vereinigung der Boxen" (Hüllboxen: in einer Box je Vorzeichen;
Bandboxen: ggf. in aufeinanderfolgenden Bändern) ist unabhängig nachgeprüft
(`tf/code/check_slotboxes.py`, mpmath-Intervalle, eigene Faltung modulo π/2).

**Anwendung im Knoten: `code/apply_slots.py <node.json> <slotboxes.json> <rp> <ra> <prefix> [--boxes merged|hull|auto] [--small 0,5,8,16:51/1000]`.**
- Prüft (H1) exakt (python-flint arb): jede Kernklasse hat n = 1, Box ⊂ E1_i ± ρ_p, alle Winkel der Kette innerhalb ρ_a
  von θ_i modulo π/2. Ungebundenes Format: Kernklassen über ihre Namen q<i>; gebundenes Format: geometrische Zuordnung
  (die B_core-Boxen verschiedener Kernlabels sind disjunkt, weil die E1-Zentren in der Maximumnorm ≥ 0,717 > 2ρ_p
  auseinanderliegen).
- Prüft (H2): übrige Klassen = eine in CBL (n = 1), eine in SB (n = 1), INT-Klassen mit Gesamtvielfachheit 2.
- Ausgabe: Kinder, die den Knoten überdecken. CBL-Klasse ∩ S_2, SB-Klasse ∩ S_9; Int-Paar:
  - eine Klasse mit n = 2 (gebunden): zwei Einzelklassen (Klasse ∩ S_4) und (Klasse ∩ S_13);
  - zwei Einzelklassen a, b: (a ∩ S_4, b ∩ S_13) und (a ∩ S_13, b ∩ S_4); das zweite entfällt, wenn a und b gleich
    sind (Label-Symmetrie der Knotenaussage; so in B0 und allen Knoten, bevor ein freies Quadrat geteilt wurde).
  - `auto`: zusammengeführte Box für 2 und 9 (k0 = 0), je Vorzeichen für 4 und 13 → 4 Kinder.
- Exit 3 (Knoten unverändert), wenn (H1) oder (H2) nicht erfüllt ist.
- Tests: s63 (d2-Geschwister) → 1 bzw. 4 Kinder, identisch mit `make_pslot.py`; gebundene Variante (Int-Klasse n = 2)
  → korrekt geteilt; Negativkontrolle (Kernbox von 0 um 0,02 über B_core hinaus verbreitert) → Exit 3.

**Empfohlene Regel für den 2c-Baum (E1-Gebiet unter B0).** Sobald alle 13 Kernklassen in B_core(0,051; 3,031°) liegen
(auf d2s E1-Pfad ab Schritt 40, also für alle Positions- und Winkelziel-Geschwister), `apply_slots --boxes auto`
anwenden und die freien Quadrate 2, 4, 13 in der g10-Kette halten (nur den Rattler 9 weglassen), d. h. `keep_free` auf
die Slotgröße anheben (0,5 / 60°). Mit B_core(0,07; 3,031°) (r070) schon ab Kern ≤ 0,07, aber mit groben Slots
(Winkel von 4 und 13 dort unbeschränkt).

## 4. Gemessene Kostenwirkung auf d2s lokalem E1-Baum (FLOAT-Baumentscheidungen, Blätter exakt)

Alle Läufe mit d2s Code (Kopie `d2copy/`), gleiche g10-Parameter wie d2 (rounds 10, max_nodes 150). „Beweisbare
Slots" = Slots aus r051 (Prüfer A und B bestanden), angewandt mit `--boxes auto` (4 Kinder: Vorzeichen von
4 und 13), freie Quadrate 2, 4, 13 in der g10-Kette, Rattler 9 weggelassen.

**(a) Direkttest aller 55 anwendbaren Geschwister** (alle offenen Positions- und Winkelziel-Geschwister des E1-Pfads;
ihre 13 Kernklassen liegen in B_core(0,051; 3,031°); die 37 Geschwister der ±0,05-Stufe sind nicht anwendbar):

| Variante | direkt durch g10 geschlossen | Status der Slots |
|---|---|---|
| d2 drop (freie Quadrate voll, weggelassen) | 6 / 55 | – |
| **beweisbare Slots (dieser Satz)** | **9 / 55** (s55 s57 s59 s63 s67 s72 s73 s95 s97) | BEWIESEN mod. VERIFIZIERT-EXAKT |
| d2 slot (E1 ± 0,05 / ± 3°, angenommen) | 14 / 55 | nicht beweisbar (s. u.) |

Alle 36 g10-Blätter der 9 geschlossenen Geschwister: check_chain Exit 0 UND Enthaltensein (L_min 466001/100000) Exit 0
(VERIFIZIERT-EXAKT). Für alle 9 bestätigt `apply_slots` die Anwendbarkeit exakt (arb) und erzeugt genau die 4 getesteten
Kinder. **Damit sind diese 9 Geschwister von d2s E1-Pfad geschlossen: BEWIESEN modulo VERIFIZIERT-EXAKT** (Slotsatz r051
plus g10-Blätter; wie jedes g10-Blatt mit der Kleddamag-Abhängigkeit L_min = 4,66001). Ebenso die Geschwister „6 −y"
und „15 +y" der umgestellten Leiter (Abschnitt 4d) mit rsq4. CPU des Direkttests: 816 s für 55 Geschwister × 4 Kinder.

**(b) Teilbäume mit Deckel 40 Knoten** (d2-Regeln; für pslot `keep_free = (0,5; 60°)`, damit die freien Quadrate in der
Kette bleiben; Blätter / offen / Tiefe / CPU-s):

| Geschwister | drop (ohne Slotsatz) | beweisbare Slots | d2 slot (angenommen, ±0,05/±3°) |
|---|---|---|---|
| s63 (Quadrat 6, y, Positionsziel) | 60 Knoten: 4 / 53 / 55 / 88 (d2) | **geschlossen an der Wurzel: 4 g10-Blätter, 2,5 CPU-s** | 1 Knoten |
| s53 (Quadrat 0, y, Positionsziel) | 4 / 33 / 35 / 75 | 5 / 31 / 34 / 80 | 18 / 5 / 12 (d2); ganz: 309 Knoten |
| s86 (Quadrat 15, Winkel, Achse) | 6 / 29 / 30 / 50 | **14 / 13 / 19 / 98** | 15 / 11 / 19 (d2); ganz: 153 Knoten |
| s90 (Quadrat 3, Winkel, gekippt) | 8 / 25 / 28 / 44 (nur Lemma C) | **17 / 7 / 13 / 104** | 18 / 5 / 14 (d2) |

Lesart: Bei den Winkel-Geschwistern (auch dem gekippten s90 aus G2) verhalten sich die beweisbaren Slots fast wie d2s
angenommene Slots; bei s53 (Positionsziel, Quadrat 0 verschoben) bringen sie im 40-Knoten-Fenster fast nichts.

**(c) Knotenweise Nachschärfung (FLOAT-Prototyp `tf/code/node_slots.py`).** Dieselbe Methode mit den Kernboxen des
Knotens statt B_core, Startmenge = globale Slots (Label vererbt, keine Kapazität nötig): s63 → Quadrat 4 in
0,16 × 0,16 × 24°, Quadrat 2 in 0,05 × 0,016; g10 schließt (auch ohne Nachschärfung). Für s70, s75, s77, s79, s94, s40
(bei d2-slot teils geschlossen) schrumpfen die Slots nur mäßig (4: ≈ 0,23 × 0,25 × 45°) und g10 bleibt offen.
Folgerung: d2s ±0,05/±3° sind enger als alles, was sich aus der Kernlage allein folgern lässt; die freien Quadrate
haben in diesen Knoten echten Spielraum (Hülle über alle Kernlagen der Knotenbox).

**(d) Umgestellte Leiter mit rsq4** (`code/reorder_sibs.py`: in B0 zuerst die Positionen von 0, 5, 8, 16 auf E1 ± 0,05,
dann je eine Platte eines anderen Kernquadrats zwischen E1 ± 0,05 und der B0-Grenze; die übrigen Koordinaten bleiben
bei B0s ±0,1). `apply_slots --small 0,5,8,16:51/1000` bestätigt (H1), (H2) exakt für alle 8 gebauten Geschwister.

| Geschwister | direkt, rsq4-Slots | direkt, drop | 40-Knoten-DFS rsq4 (Blätter/offen/Tiefe) | 40-Knoten-DFS drop |
|---|---|---|---|---|
| 6 −y (Streben-Platte, nach d2 ohne Freie unschließbar) | **geschlossen, 1 exaktes g10-Blatt** | offen (Schranke 4,6228) | – | – |
| 15 +y | geschlossen (1 Blatt, exakt) | geschlossen | – | – |
| 12 −x (Streben-Platte) | offen | offen (4,6228) | 8 / 25 / 30 | 3 / 35 / 36 |
| 1 −y | offen | offen (4,6228) | 6 / 29 / 33 | 2 / 37 / 37 |
| 3 +y, 7 +x, 10 −x, 14 −x | offen | offen | – | – |

Die Endbins von rsq4 sind identisch mit denen des Messlaufs (`rsq4tmp`), die Messung benutzt also genau die
zertifizierten Slots.

**Hochrechnung (VERMUTUNG).** d2 schätzte den Slot-Teil mit angenommenen Slots auf ≈ 150 CPU-h (Spanne 30–700),
davon ~70 % gekippte Winkelplatten, ~25 % ±0,05-Stufe; ohne Slotsatz ≥ ×30 (≥ 5·10³ CPU-h, evtl. nicht abschließbar).
Mit den beweisbaren Slots: Winkelplatten (s86, s90) ≈ d2-slot-Kosten; Positionsziel-Platten zwischen drop und slot
(s53 im Fenster ≈ drop); die ±0,05-Stufe ist mit r051 nicht gedeckt; mit umgestellter Leiter deckt rsq4 etwa 27 der 40 Platten (Stichprobe: 2/8 direkt
zu, DFS-Fenster 2–3-mal mehr Blätter als drop). Grobe Schätzung für den
Slot-Teil pro E1-Bild: ~300–1500 CPU-h statt ≥ 5·10³ (Faktor ≥ 3–15 gegenüber drop), aber nicht die 150 CPU-h der
angenommenen Slots. Die Stichprobe ist klein (6 Teilbäume, 40-Knoten-Fenster; Faktoren daher nur grob).

## 5. Negativkontrollen und Gegenproben

Negativkontrollen der Prüfer (`tf/code/make_nc.py`, `run_nc.sh`, `run_nc_final.sh`; 14 Prüferläufe, alle Exit 1; FAILFAST; für Kontrollen späterer Stufen wird die
Stufe-1-Einzelprüfung übersprungen, die Baumstruktur aber regeneriert; diese Läufe zählen nie als Beweis, PASS ist dort
gesperrt). Erwartet: Exit 1 an der manipulierten Stelle.

| Kontrolle | Manipulation | Prüfer A | Prüfer B |
|---|---|---|---|
| NCS1 (r051) | gröbste nicht ausgeschlossene Zelle mit der E1-Pose von 13 als „von Kern 3 ausgeschlossen" markiert | Exit 1: Ausschlusszeuge nicht verifiziert (Stufe 0) | Exit 1: nicht nachgeprüft (Eckenform) |
| NCAC (r051) | A-Bin mit der E1-Pose von 13 in Schritt 0 (A←9) als entfernt eingetragen, Zeugenliste kopiert | Exit 1: Paar nicht verifiziert | Exit 1: Paar nicht nachgeprüft |
| NCCAP (r051) | Stufe-3-Schritte gelöscht (9-Loch bleibt im Int-Bereich) | Exit 1: Kapazität nicht etabliert (13-Teil Hülle 1,6048) | Exit 1: dito (eigene Hülle 1,6048) |
| NCS1, NCAC, NCCAP (rsq4) | dieselben drei Manipulationen am rsq4-Zertifikat (Auflösung 2⁻⁶ für A) | 3 × Exit 1 an derselben Stelle | 3 × Exit 1 an derselben Stelle |
| NCCAPW (r070) | im CAP-Schritt die Zeugenliste des ersten Bins durch die des entferntesten Bins ersetzt (Zählungen bleiben stimmig) | Exit 1: Paar im CAP-Schritt nicht verifiziert | Exit 1: dito |

Weitere Gegenproben:
- **Slotboxen:** Entfernen der Hüllbox (Vorzeichen +) von 4 → 22 989 unbedeckte Stücke; k1 der Hüllbox (−) von 13 um 30
  gesenkt → 1 774 unbedeckte Stücke; beide Male Exit 1. Originale (r051, rsq4, r070; Hüll- und Bandboxen): 0 unbedeckt.
- **Anwendbarkeit:** Kernbox von 0 um 0,02 über B_core verbreitert → `apply_slots` Exit 3 (nicht anwendbar).
- **Echte Posen (FLOAT):** Zufallswanderung der vier freien Quadrate bei festem (um 1 + 2·10⁻⁴ gestrecktem) E1-Kern,
  2 × 200 000 Vorschläge: jede angenommene Pose liegt in den Slots (2: 34 und 39, 9: 17 521 und 17 091, 4: 248 und 225,
  13: 210 und 187 angenommene Züge; 0 Verletzungen). Die E1-Posen selbst liegen in den Bins.
- **Kapazitätsgrenze (FLOAT, Schicht 1):** ohne Klassenannahme (reine TF-Methode) scheitert der Beweis bei 0,05
  (innere Kante der 9-Komponente); uniform 0,1005: CAP scheitert (779 Bins); Kleinsatz {8, 16}: CAP scheitert (183 Bins).

## 6. Grenzen, offene Punkte, Empfehlungen

**Grenzen.**
- **B_core ±0,1 (d2s Wurzel B0) ist nicht erreicht.** Bei (0,1005; 3,031°) scheitert die Kapazität des 4-Teils:
  Hülldurchmesser 1,112, paarweises CAP lässt 779 von 174 235 Bins übrig (FLOAT, Auflösung 1/64). Zwei weit
  auseinanderliegende Enden des 4-Teils könnten (in der Vereinigung über alle Kernlagen) zwei Quadrate aufnehmen.
  Uniform bis 0,07 geht es (CAP), bei 0,05 schon mit dem Hülldurchmesser (0,97384).
- **Winkel von 4 und 13 sind nur schwach eingeschränkt** (r051: 4 in [13,4°; 73°] mod 90°, 13 in [9,4°; 78°];
  r070: gar nicht). Die Bandboxen zeigen die Kopplung: nahe dem E1-Winkel sind die Slots ~0,3 breit, bei starker Drehung
  schmal. Das liegt an der Methode (Ausschluss je einzelnem Kernquadrat über die ganze Kernbox, Hülle über alle
  Kernlagen), nicht an einem Rechenfehler; die Zufallswanderung um E1 bleibt innerhalb.
- **d2s angenommene Slots ±0,05/±3° sind mit dieser Methode nicht beweisbar**, auch nicht knotenweise (Abschnitt 4c),
  und vermutlich für manche Packungen falsch: SEMIs Kettenmodell ([S4], FLOAT) lässt Quadrat 4 bei Kernabstand 0,03 um
  0,136 an Quadrat 8 entlanggleiten und um bis zu 9° drehen. d2s Slot-Variante war daher zu optimistisch
  (14/55 direkt statt 9/55 beweisbar). Ob die wahren Slots enger als unsere sind, ist OFFEN.
- Die ±0,05-Stufe von d2s Leiter (37 der 92 offenen Geschwister) ist durch r051 nicht gedeckt; mit rsq4 und umgestellter
  Leiter größtenteils (Empfehlung 2), nicht aber die ~13 Platten von 0, 5, 8, 16.

**Empfehlungen für die Cloud (2c, E1-Gebiet).**
1. **Slotsatz anwenden**, sobald alle 13 Kernklassen in B_core(0,051; 3,031°) liegen: `apply_slots --boxes auto`
   (4 Kinder), freie Quadrate 2, 4, 13 in der g10-Kette halten, 9 weglassen. Gemessen: 9/55 Geschwister direkt zu,
   Winkel-Geschwister (auch gekippte, G2) im 40-Knoten-Fenster fast so gut wie mit d2s angenommenen Slots.
2. **Leiter umstellen**: zuerst die Positionen der Quadrate 0, 5, 8, 16 auf E1 ± 0,05 schneiden, dann die übrigen.
   Danach deckt der Satz mit Radien (0,051 für 0, 5, 8, 16; 0,1005 für die anderen 9 Kernquadrate) alle restlichen
   Geschwister der ±0,05-Stufe (in d2s Zählung 27 von 40; Zertifikat rsq4, Prüfer A und B bestanden, Hülle 0,993263 / 0,804346). Nur die ~13 Platten der Quadrate 0, 5, 8, 16 selbst bleiben ohne Slotsatz.
3. **Nicht** die freien Quadrate auf ±0,05/±3° setzen (nicht beweisbar).
4. Für die verbleibenden Positionsziel-Platten (Typ s53) ist ein Blatttyp zweiter Ordnung oder eine gemeinsame
   Kern-und-Frei-Einschränkung nötig (die Einzelausschlüsse der Methode reichen nicht).
5. Knotenweise Slot-Nachschärfung exakt (FLOAT-Prototyp `tf/code/node_slots.py`, gleiche Prüferlogik mit
   Knoten-Kernboxen, Label geerbt, keine Kapazität nötig) lohnt sich nur, wo sie g10 schließen lässt; in unserer
   Stichprobe (s63 und 6 Geschwister) war sie nicht nötig bzw. nicht ausreichend.

## 7. Dateien

- `tf/code/slot_class.py` Schicht 1 (FLOAT-Suche, schreibt `tf/data/cert_bb_<tag>.npz`, `cert_cls_<tag>.npz`);
  `tf/code/fsearch.py`, `combin2.py`, `fslot.py` aus [TF] (Kopien, unverändert).
- `tf/code/check_clsA.py` Prüfer A (arb 128 Bit, Stützform, erste Ordnung; Basis `check_slotA.py` aus [TF]).
- `tf/code/check_clsB.py` Prüfer B (arb, Eckenform mit Bisektion, eigener E1-Lader mit SHA-256, eigene Kombinatorik,
  Morton-Überdeckung, eigene Hülle; Basis `check_slotB.py` aus [TF]; importiert nichts aus A).
- `tf/code/slotboxes.py` Bins → Baumklassen; `tf/code/check_slotboxes.py` unabhängige Überdeckungsprüfung (mpmath).
- `tf/code/make_nc.py`, `tf/code/run_nc.sh` Negativkontrollen; `tf/code/genuine_check.py` Zufallswanderung.
- `code/apply_slots.py` Anwendung im Knoten (ungebunden/gebunden, exakte Anwendbarkeit, `--small` für rsq4).
- `code/g10_refined.py`, `code/census_pslot.sh`, `code/verify_g10_leaves.sh`, `code/reorder_sibs.py`,
  `code/dfs_node.py`, `tf/code/node_slots.py` Messungen; d2-Code-Kopie in `d2copy/` (Läufe unter `d2copy/runs/`).
- `deliver/E1_SLOTS.json` alle Slotboxen im Baumformat mit Satzhypothesen und Prüferstatus.
- Protokolle: `tf/logs/` (Schicht 1, Prüfer, NKs), `STATE.md`, `RESULT.md`; Hashes `deliver/SHA256SUMS.txt`.
- CPU gesamt ≈ 2,76 CPU-h (≈ 9,9·10³ s; davon 6,7·10³ s mit /usr/bin/time protokolliert, Rest aus Messlogs geschätzt).

Quellen: [TF] `phase2/S1/s12b-types/tex/type_forcing_003.tex` (SLOT-CONFINEMENT bis 0,04 ohne Klassenannahme),
[LE1] `phase2/S3/s3-tex/local_e1_v2.tex`, [SEMI] `phase2/S1/s13-semi/tex/semi_e1.tex`, [d2] `phase2/D/d2-e1-region`.
