# grb-bench: Warum ist Gurobi bei unseren LPs schneller, und was davon geht mit HiGHS? (30.09.2026; Abschnitte 1–7 Stand 17:59 laut Dateizeit, Abschnitt 8 siehe dort)

Auftrag nach Änderung durch den Lead: Gurobi nur als Diagnose (kein Produktionseinsatz, Lizenz-Paralleltest und Hochrechnung
entfallen); gesucht sind die Tricks und ihre Übertragung auf HiGHS / unseren Code. Ab 16:45 nur kurze Einzelläufe (nice 19).
Alle Zeiten sind Prozess-CPU unter Last (Mac mit 6 Produktionsworkern + anderen Agenten), Evidenzstufe **NUMERISCH**.
Gültigkeit: Alle Änderungen betreffen nur LP-Löseroptionen bzw. das Auslassen identischer Neulösungen; Ausschlüsse
entscheiden weiter `true_check` + exaktes Zertifikat.

## 1. Kurzfassung

- **Unsere LPs:** 3520 Spalten (3509 Gewichte + Klassenwerte), 1,5–5,8 Tsd. Schnittzeilen, **Dichte 43 % (≈ 1500 NNZ je Zeile)**,
  ganzzahlige Koeffizienten 1..8; Folge von 20–90 warmen Neulösungen nach `addRows`.
- **Gurobi hat keinen einzelnen Parameter-Trick:** alle Ablationen (Presolve, Pricing, NormAdjust, ScaleFlag, PreDual/Dualisierung,
  Sifting, DualReductions, PerturbValue) liegen innerhalb ≈ ±30 % der Gurobi-Grundeinstellung (am schlechtesten Partial Pricing,
  PreDual=1). Der Vorsprung kommt aus
  (a) schneller Kaltlösung, (b) stabilen warmen Neulösungen in entarteten LPs, (c) null Kosten für unveränderte LPs,
  (d) geringeren Fixkosten je Neulösung.
- **Nachtrag (Abschnitt 8):** `simplex_dualize_strategy=1` ist in HiGHS 1.15.1 ohne Presolve nicht verlässlich und fehlt im
  produktionsreifen Patch `patch/lp_tune_cg.diff`; die folgenden Zahlen dieses Abschnitts gelten für die erste Fassung (v1).
- **(a)–(c) lassen sich mit drei HiGHS-Optionen + 10 Zeilen Code nachbilden** (Patch `patch/grb_lp_tune.diff`, Schalter `LP_TUNE`):
  LP-Zeit live **1,5–3,0× (Knoten A, B, C, E), 6,2× (tiefer entarteter Knoten D)**, Knoten-CPU 1,2–1,65× bzw. 3,9×;
  gleiche Entscheidungen an 5/5 Testknoten. Danach ist HiGHS bei A/B/C gleichauf mit Gurobi (LP 1,0–1,3×), bei D/E 1,5–2,1× langsamer.
- (d) sind HiGHS-Interna (DSE-Gewichte, Zeilenmatrix, KKT-Prüfung je `run()`), per Option nicht abschaltbar.
- LP-Anteil an der Knoten-CPU: normaler f10_c3-Knoten **16 %** (perf2: 19,5 %), entartete c=4-Knoten **57–64 %**, LP-lastiger tiefer
  f9_c4-Knoten D **79 %**. Der Gewinn fällt also genau bei den entarteten c=4-Knoten an.

## 2. Methode und Testknoten

- `rec_node.py FAMILIE KNOTEN OUT.pkl`: wertet einen Knoten mit unverändertem Produktionscode (`code/` = Kopie von `code_live2`) in
  einem Sandbox-Laufverzeichnis `run/` aus (Warmzeilen des Elternknotens aus dem Live-Klon kopiert, Bibliothekstests aus) und
  zeichnet jeden HiGHS-Aufruf auf. Schalter: `HIGHS_OPTS`, `HIGHS_WARM_OPTS` (ab 2. Lösung), `SKIP_UNCHANGED`, `LP_BACKEND=gurobi`
  (`grb_live.py`, Gurobi als Ersatz für `highspy.Highs` in der **laufenden** Schnittebenenschleife), `CODE_DIR`.
- `replay.py REC highs|gurobi …`: spielt die aufgezeichnete LP-Folge exakt nach (Zielwerte ≤ 6e-11 rel. gleich, meist bitgleich).
  **Vorsicht Replay-Verzerrung:** die Schnittzeilen wurden an den HiGHS-Ecken erzeugt; jeder Löser/jede Option mit anderer
  Ecke findet sie weniger verletzt (Gurobi-Nachspiel D: 0–20 statt 250–1300 Iterationen je Lösung). Aussagen über warme
  Lösungen daher nur aus **Live-Läufen**; die erste (kalte) Lösung ist im Nachspiel unverzerrt.
- Testknoten (alle feine Kette 1/6000): **A** f10_c3 `r.0.7.7.3.4.2.3.3.1.2.1.2.1` (Teilung, M = 3,0137, need 3);
  **B** f10_c4 `r.0.6.6.6.6.2.2.0.1.2.2.1.0.1.1.1` und **C** `r.0.6.6.6.6.2.2.0.2.4.2.0.0.1` (entartet: M = need = 2 bzw. 4);
  **D** f9_c4 Tiefe 89 aus einer entarteten Kette (Produktion M = need; hier ohne Warmzeilen, da lokal nicht vorhanden, daher andere
  Folge: 88 Schleifen-It., excluded_lp; inzwischen aus den gespiegelten Events verschwunden);
  **E** f10_c4 `r.0.6.6.6.6.2.2.0.2.4.1.1.1.0.1.1.4.0.2` (excluded_lp). A, B, C, E reproduzieren die Produktion **bitgleich**
  (M, Teilung, LP-Iterationen).

## 3. Diagnose

**Gurobi-Log (A):** kalte Lösung: Presolve entfernt 63 Zeilen und 592 Spalten (leere Gewichtsspalten) in 0,83 s, dann Dual-Simplex
1538 It.; warme Lösungen „LP warm-start: use basis“ (kein Presolve), 0,17–0,22 s Fixkosten auch bei 0–1 Iteration;
**unveränderte Modelle: 0,00 s** („Solved in 0 iterations and 0.00 seconds“). Kein Sifting, keine Dualisierung.
HiGHS findet dieselben Presolve-Reduktionen, braucht dafür aber **2,5 s** und danach 2450 It.

**Gurobi-Ablation** (Nachspiel A, Löse-CPU; Grundeinstellung Dual 1 Thread 7,8–8,9 s, HiGHS 17,5 s):
Presolve=0 8,2 (kalt 0,98 s statt 1,75 s) · SimplexPricing Partial 11,0 / SE 8,9 / Devex 9,0 / QuickStart-SE 8,5 · NormAdjust 0/2 8,8/8,5 ·
ScaleFlag=0 7,2 · PreDual=1 10,0 / 0 8,8 · Sifting=2 8,7 · DualReductions=0 8,7 · Method=-1 9,0 · Primal (nur kalt) 7,8 s statt 1,75 s ·
ohne Warmstart (8 Lösungen) 25,4 s statt ≈ 3,3 s. Live D: PerturbValue=0 7,1 s, Presolve=0 7,7 s, Devex 9,2 s (Grund 8,7 s).

**HiGHS-Profil** (macOS `sample`, Nachspiel A, `logs/sample_A_highs.txt`), Anteile an `Highs::run`: exakte DSE-Gewichte je Lösung neu
(`computeDualSteepestEdgeWeights`, 1 BTRAN je Zeile) 26 % · `computeDual`/spaltenweises PRICE 15 % · eigentliche Iterationen 15 % ·
`initialiseForSolve` (Zeilenmatrix neu 12 %, Faktor 7 %) 19 % · KKT/glpsol-Prüfung 8 % · `debugCheckData` 7 % ·
`assessExcessiveObjectiveBoundScaling` 5 % · Skalieren/Entskalieren 5 %. Unveränderte Neulösung: 0,09–0,13 s.

## 4. Trick → Wirkung bei Gurobi → HiGHS-Entsprechung → gemessener Faktor mit HiGHS

| Trick | Wirkung bei Gurobi | HiGHS-Entsprechung | gemessen mit HiGHS |
|---|---|---|---|
| schneller / kein Presolve bei der Kaltlösung | Presolve 0,8 s; ohne Presolve sogar schneller (kalt 0,98 statt 1,75 s) | `presolve=off` | erste Lösung A 6,45→3,73 s (1,7×), B 10,05→7,60 s (1,3×) |
| Kaltlösung mit wenigen Iterationen (A 1266–1538, B 1784–2677 It.; HiGHS 2450/3883) | Dual-Simplex auf primalem Modell | `simplex_dualize_strategy=1` (dualisiert nur ohne Basis, warme Lösungen unberührt) | mit `presolve=off`: erste Lösung **A 2,25 s (2,9×), B 2,26 s (4,4×), C 1,34 s (4,5×)**, 1066–1382 It. |
| stabile warme Neulösungen in entarteten LPs | PerturbValue egal; wenige Pivots je Neulösung (D: 59 im Mittel) | `dual_simplex_cost_perturbation_multiplier=0` **nur ab der 2. Lösung** (kalt ohne Störung: A 6270 statt 1382 It., C einmal Status „Not Set“) | live D: LP 114→24 s (4,7×) allein; A/B/C: Teil der Gesamtwirkung unten |
| unverändertes LP nicht neu lösen | 0,00 s | im Code: `solve()` überspringen, wenn seit der letzten Lösung nichts geändert (bitgleiches Ergebnis) | B/C: 14 von 19–20 Lösungen, je 0,11–0,13 s ⇒ ≈ 7 % der Knoten-CPU; A: 9–15 Lösungen |
| geringe Fixkosten je Neulösung nach `addRows` (0,12–0,2 s) | intern | keine Option (DSE-Neuberechnung, Zeilenmatrix, KKT-Prüfung) | – (HiGHS-Patch nötig) |
| Pricing/Kantengewichte | SE ≈ Devex ≈ QuickStart | `simplex_dual_edge_weight_strategy` Devex/Dantzig | 1,2× / 5,6× **langsamer** |
| Skalierung | ScaleFlag=0 neutral (Koeffizienten 1..8) | `simplex_scale_strategy=0` | neutral (18,7 vs 17,5 s) |
| PRICE-Variante | – | `simplex_price_strategy` 0 / 1 / 2 | 2,2× langsamer / gleich / gleich |
| Dualisierung warm, Permutation, Sifting | PreDual=1 langsamer, Sifting ohne Wirkung | `simplex_dualize_strategy` warm, `simplex_permute_strategy=1` | ohne Wirkung |

**Live-Validierung** (volle Knotenauswertung; LP-CPU / Knoten-CPU in s; „neu“ = Patch bzw. gleichwertige Schalter):

| Knoten | Referenz HiGHS | neu (presolve off + dualize kalt, warm ohne Störung, Skip) | Gurobi dual | LP-Faktor neu | Knoten-Faktor neu | Ergebnis |
|---|---:|---:|---:|---:|---:|---|
| A f10_c3 Teilung | 20,1 / 126,5 | 7,9 / 86,0 | 7,2 / 81,7 | 2,5× | 1,47× (davon Schleife 34 statt 39 It.) | gleich (M, Teilung [6,'x','3/2']) |
| B f10_c4 entartet | 16,0 / 25,0 | 5,4 / 15,2 | 5,5 / 14,8 | 3,0× | 1,64× | gleich (M = 2, [3,'x','1895/1024']) |
| C f10_c4 entartet | 11,2 / 19,5 | 4,8 / 13,4 | 3,7 / 11,8 | 2,3× | 1,46× | gleich (M = 4, gleiche Teilung) |
| D f9_c4 tief entartet | 114,4 / 145,7 | 18,6 / 37,6 | 8,7 / 27,8 | 6,2× | 3,9× | gleich (excluded_lp, M = 3,91176) |
| E f10_c4 excluded | 12,5 / 37,9 | 8,2 / 31,5 | 5,3 / 24,8 | 1,5× | 1,2× | gleich (excluded_lp; M 3,5557 statt 3,5595) |

Simplex-Iterationen gesamt (Ref → neu → Gurobi): A 3622→2083→2248, B 4958→2309→3743, C 4612→2423→2897, D 34460→7662→3779,
E 4821→3422→3213. Einzelschritte: nur presolve off + Skip (A) LP 20,1→14,2 s; + dualize (A/B/C/D) 10,1/7,3/4,9/92,3 s;
Störung überall aus (auch kalt): A/B/C LP 27,1/11,5/15,9 s statt 7,9/5,4/4,8 s mit Störung bei der Kaltlösung ⇒ Hybrid nötig.
Spalte „neu“ = Schalter-Variante über `rec_node.py`; der Patch selbst liefert an B, C, E identische Iterationen und Zeilen
(LP 5,4 / 4,7 / 8,4 s); `LP_TUNE=0` an C: bitgleich zur Referenz.

## 5. Empfehlung (gültigkeitsneutral)

**Überholt durch Abschnitt 8** (Patch `patch/lp_tune_cg.diff` auf dem CG-Stand, ohne Dualisierung, mit Sicherheitsnetz).
Erste Fassung: Patch `F/grb/patch/grb_lp_tune.diff` (Dateien in `F/grb/code_tuned/`, 2 Dateien, Schalter `LP_TUNE`, Standard 1; `LP_TUNE=0` = alt):
1. `interval_class_lp.IntervalClassLP.__init__`: `presolve='off'`, `simplex_dualize_strategy=1` (wirkt nur auf die Kaltlösung).
2. `capped_lp.CappedLP.solve` (von `TiedCappedLP` übernommen): nach der ersten Lösung `dual_simplex_cost_perturbation_multiplier=0`;
   Neulösung auslassen, wenn seit der letzten Lösung weder Zeilen, Schranken, Margen noch Kappe geändert wurden (`_dirty`-Flag in
   `add_row/add_rows/set_margin/purge_old/relax`); Schutz: endet eine warme Lösung nicht Optimal, einmal mit Störung wiederholen
   (nie beobachtet). Zeitlimit-/IPM-Rückfall unverändert.
Einführen beim nächsten Wartungsneustart (Mac/Server/Cloud); vorher A/B an ≈ 10–20 weiteren Knoten beider Arten empfohlen
(Risiko: Stillstand warmer Lösungen ohne Störung – bisher nicht beobachtet, abgefangen durch LP-Zeitlimit und Schutz).
Erwartung: entartete c=4-Knoten ≈ 1,5–1,7× Knoten-CPU, LP-lastige tiefe Ketten bis ≈ 4×, normale Knoten ≈ 1,1–1,2×.
**Gurobi-Einsatz danach nicht nötig**; der Rest-Vorsprung (1,0–2,1× LP) steckt in HiGHS-Interna.

## 6. Nebenbefunde

- tbnb läuft unter Python 3.14 (Gurobi-venv, numba 0.67) ohne Änderung (alle Gurobi-Live-Läufe).
- Knoten D (f9_c4, Tiefe 89) ohne die Warmzeilen der Cloud: **excluded_lp mit M = 3,91176 < 4** (HiGHS alle Varianten und Gurobi),
  in der Cloud-Produktion (mit Warmzeilen, evtl. anderer Codestand) dagegen M = 4,000 (entartet) und Teilung nach 14 LP-It.
  Da mehr gültige Zeilen M nur erhöhen können, M = 4 aber über dem durch `true_check` belegten Wert liegt, lohnt ein Blick
  (degen-norm/bug-Stränge): entweder sind Warmzeilen in der Cloud strenger als gültig oder der Codestand weicht ab. VERMUTUNG.
- Unveränderte Neulösungen entstehen v. a. in den sauberen Durchgängen bei Schrittweite 16 (bis zu 15 in Folge).

## 7. Dateien, Befehle, Aufwand

`rec/*.pkl` (Aufzeichnungen), `results.jsonl` (alle Nachspiele mit Einzelwerten), `logs/rec_*.out` (Live-Läufe),
`logs/grb_A_m1.log`, `logs/grb_B_m1.log` (bereinigte Gurobi-Logs), `logs/highs_A_upto3.log`, `logs/sample_A_highs*.txt` (Profile);
Werkzeuge `rec_node.py`, `replay.py`, `grb_live.py`, `live.sh`, `batch.sh`, `summ.py`, `cmp.py`, `rec_stats.py`.
Beispiel: `HIGHS_OPTS="presolve=off simplex_dualize_strategy=1" HIGHS_WARM_OPTS="dual_simplex_cost_perturbation_multiplier=0" SKIP_UNCHANGED=1 ./live.sh tbnb_f10_c4 <Knoten> <Name>`;
`CODE_DIR=$PWD/code_tuned ./live.sh …` (Patch); `./live.sh … <Name> gurobi` (Diagnose).
Rechenaufwand ≈ 0,65 CPU-h, immer 1 Prozess, nice 15/19. Lizenzdatei nicht gelesen oder ausgegeben; Gurobi-Logs ohne Lizenzzeilen.


## 8. Folgeauftrag: LP_TUNE produktionsreif auf dem CG-Stand (30.09.2026, 18:10–20:18 laut `date`)

**Codebasis und Patch.** `F/grb/code_cg_tuned` = Kopie von `F/cg/warmfix/code` (capped_lp.py, interval_class_lp.py bitgleich zum
Live-Stand) + Patch. `patch/lp_tune_cg.diff` (136 Zeilen, nur `capped_lp.py` und `interval_class_lp.py`), SHA-256
`52ae53c3a7c1a59dad48d14cbf48591bfe83e924cde7c4ee317e7a45ccc2349b` (alle Prüfsummen in `patch/lp_tune_cg.sha256`).
`patch -p1` an einer Kopie der beiden Live-Dateien (`patchtest/local_copy`) sauber, Ergebnis bytegleich mit `code_cg_tuned`.
Schalter `LP_TUNE` (Standard 1), `LP_TUNE_WARM_TLIM` (Standard 120 s).

**Inhalt (v2):**
1. Kaltlösung ohne Presolve (`presolve=off`); **keine Dualisierung mehr** (siehe unten).
2. Warme Lösungen ohne Kostenstörung (`dual_simplex_cost_perturbation_multiplier=0` ab der 2. Lösung eines LP-Objekts).
3. Unverändertes LP (keine Zeile, Schranke, Marge, Kappe geändert) wird nicht neu gelöst, **nur wenn die letzte Lösung Optimal war**.
4. Sicherheitsnetz warm (wie gefordert): eigenes Zeitlimit `LP_TUNE_WARM_TLIM`, kumulativ `getRunTime() + …`. Bei jedem
   Status außer Optimal (auch kTimeLimit): Logzeile `LP_TUNE fallback <Status>`, Störung 1.0 für dieses LP-Objekt dauerhaft,
   eine Neulösung ab aktueller Basis mit `LP_TLIM`, danach der bestehende IPM-Rückfall.
5. Sicherheitsnetz kalt (zusätzlich): Endet die Kaltlösung weder Optimal noch im Zeitlimit, gleiche Logzeile, Presolve zurück
   auf Standard, eine Neulösung (dann Ergebnis wie LP_TUNE=0); das Objekt bekommt danach keine LP_TUNE-Warmlösungen.

**Warum ohne Dualisierung (NUMERISCH, reproduzierbar):** Die erste Fassung (v1, Abschnitt 5) brachte `simplex_dualize_strategy=1`
zusammen mit `presolve=off`. Am CG-Knoten f10_c3 `r.0.7.7.3.4.2.3.3.1.1.1.2.0` liefert HiGHS 1.15.1 damit bei der Kaltlösung
(2315 Zeilen) `HighsStatus.kError`, Modellstatus „Not Set“ und unsinnige Primalwerte (c·w = 8292 statt ≈ 17). Das LP liegt in
`dbg/crash_first_lp.pkl`, die Sonde in `dbg/notset_probe.py`. Mit Presolve oder ohne Dualisierung löst HiGHS dasselbe LP korrekt (M = 3,0032379).
Folgen in v1:
- Ein Lauf endete nach 10 s mit SIGTRAP; vermutlich Heap-Beschädigung.
- Ein Lauf rechnete mit den Müllgewichten weiter. Das Überspringen gab 13-mal den falschen Wert zurück, der Knoten endete mit
  Teilung statt Ausschluss (gültig, aber falsche Richtung).
- Denselben Fehlerstatus gab es schon an C in Abschnitt 4 (Variante ohne Störung auch kalt).

v2 verzichtet deshalb auf die Dualisierung und überspringt nur nach Optimal. Die v1-Läufe stehen in `ab_results.jsonl` als
`T_v1dualize`, die v1-Dateien in `dbg/*.v1_dualize.*`.

**Bitgleichheit LP_TUNE=0:**
- Knoten E mit unverändertem CG-Code (`code_cg_ref`, U) und mit Patch/LP_TUNE=0 (R): identisch (M = 3,559453774225379, 5 LP-Lösungen, 4821 Simplex-Iterationen, = Produktion).
- An allen 8 Produktions-CG-Knoten reproduziert R die Produktion bitgleich: M, cg_M0, Zahl der Extra-Orbits.

**A/B live, CG an** (CG_ROUNDS=1 CG_GAP=0.12 CG_GAP_MIN=-0.01, LP_SOLVER=simplex CHECK_SAFETY=1e-5 THM_LIBS=0, ohne
Argument-Aufzeichnung, `ab_node.py`/`ab_queue.py`, 2 Prozesse, nice 19; CPU in s; R = LP_TUNE=0, T = LP_TUNE=1,
W = LP_TUNE=1 WARM_LEGAL=1):

| Knoten | V | Status | cg_M0 → M (bzw. M) | Teilung | Knoten-CPU | LP-CPU | CG-CPU | Fallback | Knoten-/CG-Faktor ggü. R |
|---|---|---|---|---|---:|---:|---:|---:|---|
| f10_c4 `r.0.6.6.6.6.2.3.0.2` | R | excluded_lp | 4.00000 → 3.98758 | – | 229.5 | 85.3 | 220.0 | 0 |  |
|  | T | excluded_lp | 4.00000 → 3.98764 | – | 194.4 | 70.0 | 188.1 | 0 | 1.18× / 1.17× |
|  | W | excluded_lp | 4.00000 → 3.98577 | – | 345.2 | 155.3 | 326.2 | 0 | 0.66× / 0.67× |
| f10_c4 `r.0.6.6.6.6.2.3.0.3.4.0` | R | excluded_lp | 4.00000 → 3.88806 | – | 206.0 | 102.7 | 190.3 | 0 |  |
|  | T | excluded_lp | 4.00000 → 3.88576 | – | 192.7 | 101.3 | 177.1 | 0 | 1.07× / 1.07× |
|  | W | excluded_lp | 3.99953 (ohne CG) | – | 238.4 | 70.3 | – | 0 | 0.86× / – |
| f10_c3 `r.0.7.7.3.4.2.3.3.1.1.1.2.0` | R | excluded_lp | 3.00954 → 2.84853 | – | 256.3 | 60.4 | 132.6 | 0 |  |
|  | T | excluded_lp | 3.00954 → 2.85614 | – | 232.1 | 63.6 | 132.5 | 0 | 1.10× / 1.00× |
| f10_c3 `r.0.7.7.3.4.2.3.2.2.3.1` | R | excluded_lp | 3.00172 → 2.86630 | – | 309.9 | 84.8 | 190.9 | 0 |  |
|  | T | excluded_lp | 3.00172 → 2.86575 | – | 302.1 | 73.1 | 173.9 | 0 | 1.03× / 1.10× |
| f10_c4 `r.0.6.6.6.6.2.3.0.1` | R | excluded_lp | 4.00000 → 3.96514 | – | 263.9 | 88.2 | 249.7 | 0 |  |
|  | T | excluded_lp | 4.00000 → 3.97230 | – | 221.7 | 65.2 | 212.7 | 0 | 1.19× / 1.17× |
|  | W | excluded_lp | 4.00000 → 3.96472 | – | 387.2 | 142.5 | 364.7 | 0 | 0.68× / 0.68× |
| f10_c3 `r.0.7.7.3.4.1.3.1.2.1.2` | R | excluded_lp | 3.01830 → 2.87582 | – | 372.0 | 75.5 | 253.9 | 0 |  |
|  | T | excluded_lp | 3.01830 → 2.87931 | – | 291.9 | 55.9 | 165.4 | 0 | 1.27× / 1.54× |
| f10_c3 `r.0.7.7.3.4.1.3.1.2.0` | R | excluded_lp | 4.00975 → 3.85848 | – | 459.6 | 117.5 | 279.6 | 0 |  |
|  | T | excluded_lp | 4.00975 → 3.85363 | – | 242.2 | 76.9 | 131.2 | 0 | 1.90× / 2.13× |
| f10_c4 `r.0.6.6.6.6.2.2.0.2.1` | R | excluded_lp | 4.00420 → 3.84202 | – | 687.2 | 276.6 | 390.0 | 0 |  |
|  | T | excluded_lp | 4.00420 → 3.83888 | – | 610.6 | 218.8 | 389.3 | 0 | 1.13× / 1.00× |
|  | W | excluded_lp | 4.00377 → 3.86548 | – | 796.5 | 341.4 | 481.7 | 0 | 0.86× / 0.81× |
| A f10_c3 `r.0.7.7.3.4.2.3.3.1.2.1.2.1` | R | excluded_lp | 3.01367 → 2.87889 | – | 327.6 | 90.6 | 206.0 | 0 |  |
|  | T | excluded_lp | 3.01367 → 2.87762 | – | 261.0 | 74.8 | 163.0 | 0 | 1.26× / 1.26× |
| B f10_c4 `r.0.6.6.6.6.2.2.0.1.2.2.1.0.1.1.1` | R | excluded_lp | 2.00000 → 1.88340 | – | 423.8 | 185.4 | 395.4 | 0 |  |
|  | T | excluded_lp | 2.00000 → 1.88593 | – | 285.4 | 126.2 | 264.6 | 0 | 1.48× / 1.49× |
|  | W | excluded_lp | 1.99904 (ohne CG) | – | 147.5 | 39.7 | – | 0 | 2.87× / – |
| C f10_c4 `r.0.6.6.6.6.2.2.0.2.4.2.0.0.1` | R | excluded_lp | 4.00000 → 3.92181 | – | 311.1 | 128.5 | 289.7 | 0 |  |
|  | T | excluded_lp | 4.00000 → 3.92160 | – | 310.4 | 124.5 | 292.0 | 0 | 1.00× / 0.99× |
|  | W | excluded_lp | 3.99979 (ohne CG) | – | 145.6 | 47.3 | – | 0 | 2.14× / – |
| E f10_c4 `r.0.6.6.6.6.2.2.0.2.4.1.1.1.0.1.1.4.0.2` | R | excluded_lp | 3.55945 (ohne CG) | – | 36.8 | 12.8 | – | 0 |  |
|  | T | excluded_lp | 3.55532 (ohne CG) | – | 34.6 | 10.1 | – | 0 | 1.06× / – |

**Ergebnis:**
- **Entscheidungen R/T gleich: ja, 12/12.** Alle Knoten sind in beiden Varianten `excluded_lp`. M nach CG weicht um ≤ 0,008 ab,
  die Zahl der Extra-Orbits teils auch (z. B. 205 → 234), weil die Duallösung für das Pricing eine andere Ecke ist.
- Fallback-Zeilen: 0 in allen v2-Läufen (auch keine IPM-Rückfälle).
- Faktoren T gegenüber R, alle 12 Knoten: Knoten-CPU 3884 → 3179 s (**1,22×**), LP-CPU 1308 → 1060 s (1,23×), CG-CPU 2798 → 2290 s (**1,22×**).
  Nur die 8 Produktions-CG-Knoten: Knoten 2784 → 2288 s (1,22×), CG 1907 → 1570 s (1,21×). Je Knoten 1,00–1,90×.
- Warum nur ≈ 1,2× in CG-Knoten:
  - Das LP ist in der CG-Runde nur 32–53 % der CG-CPU; der Rest sind Separation und true_check mit dem erweiterten Orbitsystem,
    Pricing und Neuaufbau.
  - Die CG-LPs (bis 12 000 Zeilen) machen echte Iterationen, 200–800 je Lösung nach bis zu 2000 neuen Zeilen.
  - Kaltlösungs- und Entartungseffekte sind daneben klein.
- **W weicht ab, in Richtung früherer Ausschluss:**
  - 3 von 6 Knoten werden ohne CG ausgeschlossen, M knapp unter need: B 1,99904; C 3,99979; `…2.3.0.3.4.0` 3,99953.
    Dort ist W 2,87× (B) bzw. 2,14× (C) schneller als R bzw. 0,86× (mehr Basis-LP-Runden); die Zertifikate brauchen keine Extra-Orbits.
  - An den 3 Knoten, die weiter CG brauchen, ist W langsamer: 0,66×, 0,68×, 0,86×.
  - Summe über die 6 Knoten: 2122 → 2060 s (1,03×). Entscheidungen gleich 6/6.
  - Das bestätigt die Vermutung aus Abschnitt 6 (Knoten D): Warmzeilen mit illegalem Zentrum heben den LP-Wert auf genau need.
- **Last:** An den 8 CG-Knoten lag die Wandzeit bei 0,43–1,86× der Produktionszeit (R 0,70–1,10), die 3×-Grenze wurde nie
  erreicht. Die Produktionszeiten von A/B/C (176/27/21 s) stammen von vor der CG-Einschaltung; mit CG brauchen diese Knoten
  330–460 CPU-s und werden ausgeschlossen statt geteilt.
- **Aufwand Folgeauftrag:** ≈ 2,7 CPU-h (höchstens 2 Prozesse, nice 19), Gurobi nicht benutzt.

**Empfehlung:** `patch/lp_tune_cg.diff` beim nächsten Neustart einspielen (`patch -p1` in steps/local; Standard an, Rückfall `LP_TUNE=0`
bitgleich). Erwartung mit CG: ≈ 1,2× Knoten-CPU, bei entarteten Knoten ohne CG mehr (Abschnitt 4). WARM_LEGAL ist davon
unabhängig zu entscheiden: es spart CG an entarteten Knoten (bis 2,9×), kostet aber dort, wo CG trotzdem nötig bleibt.
Dateien: `ab_results.jsonl`, `logs/ab_*.out`, `logs/ab_queue.log`, `run_cg/<V>/<Familie>/rows/*.log` (mit Fallback-Zählung),
`ab_table.py` (Tabelle), `jobs_v2.txt`.
