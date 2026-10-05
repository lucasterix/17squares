# degen-norm – entartete Knoten (M = need): Renormierung, CG-Tests, Runde-2-Regel (30.09.2026, 16:10–20:45 MESZ)

Basis `F/code_live2/` (= Live-Klon, cmp geprüft), CG-Stand `F/cg/code/` (== live, cmp geprüft für tbnb.py/tbnb_cg.py).
Evidenzstufen: BEWIESEN / VERIFIZIERT-EXAKT / NUMERISCH / VERMUTUNG / OFFEN. Umgebung wie Produktion (`LP_SOLVER=simplex
CHECK_SAFETY=1e-5`, Threads 1, `KLEDDAMAG_SRC=…/4.66001/global_src`), alles `nice -n 15`, ≤ 4 bzw. ab 18:15 ≤ 2 Prozesse.
„kalt“ = Mini-Wurzel aus den Klassen des Knotens ohne Warmzeilen; Wandzeiten auf dem vollen Mac ≈ 1,5–1,8 × CPU.
CPU gesamt **7,0 h** (17 782 s abgeschlossene Läufe laut `time -l` + 7 506 s angehaltene Läufe laut ps).

## 0. Urteile

1. **Ursache, BEWIESEN (§1):** c = 4 und Normierung auf ein Eckstück ⇒ M ≤ need an jedem Knoten. M = need heißt nur „nicht
   ausgeschlossen“ und verdeckt den echten Abstand (f7_c4 r.0.6.4.2: +0,207, §5).
2. **DEGEN_RENORM (Auftrag) – gültigkeitsneutral, allein kaum wirksam, nicht übernehmen.** Tests (a) bitgleich 2/2, (c) 5/5 exakt PASS.
   Am f9_c4-Kopf wächst der Baum mit Renorm wie in der Produktion (nach 60 Auswertungen 81 Knoten/21 offen gegen 85/25). NUMERISCH.
3. **CG (F/cg, `CG_ROUNDS=1 CG_GAP=0.12 CG_GAP_MIN=-0.01`) schließt 7/7 getestete c=4-Köpfe an der Wurzel**, u. a. f9_c4
   r.0.7.7.1.0.4.4.4.4.3.2.0 (Produktion 849 Knoten/266 offen/9,6 h) und f10_c4 r.0.6.6.6.6.2.2.0 (637 Knoten/23,8 h).
   6 Blattzertifikate exakt PASS (Python), f9-Kopf zusätzlich JS PASS → VERIFIZIERT-EXAKT (Vorbehalt rv-cg).
4. **Runde 2:** `cg_r2_min.diff` (nur tbnb_cg.py; `CG_R2_RULE=a`, `CG_R2_DEGTOL` 1e-6, `CG_R2_MAXGAP`), aus = bitgleich.
   Empfehlung `CG_ROUNDS=2 CG_R2_RULE=a CG_R2_MAXGAP=0.03` (je 1 Fall pro Typ, NUMERISCH, §6).
5. **CG-resistente Knoten (f7_c4 r.0.6.4.2):** Punkt-Sites schließen bei dieser Boxgröße nicht in bezahlbaren Runden; keine der
   drei getesteten ersten Teilungen senkt den schlechtesten Kinderabstand (§5). Explosionsrisiko hoch (Schätzung 10³–10⁴ Knoten,
   VERMUTUNG) → Anhalten von f7_c4 bis zu einer besseren Teilungsregel vertretbar.

## 1. Warum M == need (BEWIESEN mit numerisch belegter Voraussetzung)

LP: min c·w − Σ_{k≠0} n_k G_k, Zeilen a(p)·w ≥ G_k, G_0 = 1, c·w ≤ cap, 0 ≤ w ≤ wmax; Ausschluss ⇔ M < need = n_0.
Zählvektor w_c: Gewicht 1/2 auf einem Orbit mit 8 Bildern (Kosten 4; bug-data §2.1) mit (E): jede Platzierung eines Eckstücks
(Box ⊆ [0, 4/5]², beliebiger Winkel) hat Ladung ≥ 1. Bei Σ n_Ecke = 4 und Eck-Normierung ist w_c zulässig, G_k ≥ 1 für Eckstücke,
G_k ≥ 0 sonst ⇒ Zielwert ≤ 4 − (4 − n_0) = n_0. Also **M ≤ need**, unabhängig von den Zeilen. (E) NUMERISCH: das LP konvergiert an all
diesen Knoten mit w_c ohne verletzte Eckzeile (Separation über die volle Kette); exakt nicht geprüft.
Folgen: EARLY_SPLIT/STAGNANT greifen nie, Teilung blind (DEGEN-Regel); CG bepreist an solchen Knoten mit den Dualen des Zählvektors
(nur Eckzeilen) – es setzt Punkte, die die Eckschranke brechen; reicht, wenn die übrigen Klassen fast dicht sind (§3), sonst nicht (§5).

## 2. DEGEN_RENORM (Auftrag) – Patch und Tests

- `patch/degen_renorm.diff` gegen `F/code_live2/tbnb.py`; `patch/degen_renorm_on_cg.diff` gegen `F/cg/code/tbnb.py` (Renorm-LP auf
  dem CG-erweiterten System, lib + `.cg.json` konsistent). Selbsttest: beide Diffs reproduzieren `code/` bzw. `code_cgr/` (`patch/selftest/`).
- Schalter `DEGEN_RENORM` 0 (Standard, bitgleich) | 1 (Normierungsklasse Eckstück) | 2 (jede entartete Stelle). An der Stelle der
  DEGEN-Regel: zweites LP (gleiche Kette/Parameter, Warmstart = alle Platzierungen des ersten LP) normiert auf die größte Klasse außerhalb
  S = {Normierungsklasse, Klassen mit G_k > 1e-3, alle Eckstücke falls Σ n_Ecke = 4}. excluded → `excluded_lp` (lib = diese Gewichte);
  sonst `choose_split_tied` mit dessen Dualen; selbst entartet / gleicher Wert wie beim Elternknoten (gleiche Zielklasse) / Timeout →
  geometrisch wie bisher. `M`, `need` bleiben die des Standard-LP; Feld `renorm` = {cls, idx, need, M, lp_status, it, secs, used …}.
- Zertifizierung braucht nichts Neues: Blattzertifikat normierungsfrei (Σ n_k Γ_k > Budget aus den gespeicherten Gewichten, `width` = Kette
  des Renorm-LP), Teilungen gewöhnliche x/y/t (Replay prüft Kinder exakt).
- **(a) bitgleich**, `run_node.py base|code`: f9_c4 r.0.7.7.6.4.5.4.2.0.4.0 und f7_c4 r.0.6.4.6.6.3.3.4.4.2.1.1 (beide entartet): Ergebnisfelder,
  lib-npy, rows-pkl, LP-Log (ohne Zeiten), mincache MT23/TT14 identisch (CPU 289/259 s bzw. 166/171 s). BESTANDEN.
- **(b) A/B**: am f9_c4-Kopf r.0.7.7.1.0.4.4.4.4.3.2.0 (Lead-Anweisung statt kleinem Teilbaum; Vergleich = Produktion in Dateireihenfolge):
  | nach 60 Auswertungen | Knoten | offen | Tiefe |
  |---|---:|---:|---:|
  | Produktion | 85 | 25 | – |
  | DEGEN_RENORM=1 (`runs/f9h_B`, 1,1 CPU-h) | 81 | 21 | 12 |
  Renorm griff an 15/31 Teilungen (Duale 10, stagnant 1, selbst entartet 4); 16 Teilungen waren mid-normiert entartet (M = need = 3,
  nach Eckteilungen), außerhalb von Modus 1. Renorm-LP 28 % der Knotenzeit. f7_c4-A/B-Paare (27/26 Knoten Produktion) angehalten und
  nach dem CG-Befund nicht fortgesetzt (Köpfe: Renorm-LP +0,049/+0,035, 571/521 s Wand). **(b) an zwei vollständigen Teilbäumen: OFFEN.**
- **(c)** `code/tbnb_certify.py --partial --verify` auf `test_c/f9h_B_sel` (5 Blätter des Renorm-Baums samt aller Teilungen auf ihren Pfaden,
  drei davon aus Renorm-Dualen): **5/5 PASS** (Überschüsse 7 158 816; 5 386 881; 16 025 609; 24 939 261; 2 193 548 374 – letzteres
  excluded_lib mit gespeicherten Renorm-LP-Gewichten). VERIFIZIERT-EXAKT.

## 3. CG an c=4-Köpfen (Code = Kopie `F/cg/code` → `code_cg/`)

| Kopf | Produktion | CG-Runde 1 | CPU | exakt |
|---|---|---|---:|---|
| f9_c4 r.0.7.7.1.0.4.4.4.4.3.2.0 (kalt) | 849 Kn., 266 offen, 9,6 h | M 4 → 3,823 (213 Orbits) | 387 s | PASS 70 502 612; **JS PASS**, js_match; Zert.-SHA 68efcb86… |
| f7_c4 r.0.6.4.6.6.3.3.4.4.2.1.1 (kalt) | 27 Kn., 0,57 h | 4 → −6,20 (300) | 217 s | PASS 7 069 619 554 |
| f7_c4 r.0.6.4.6.6.3.2.4.4.2.1.0.1.0.1.1.4.0.0 (kalt) | 26 Kn., 0,54 h | 4 → −10,11 (300) | 173 s | PASS 7 939 628 319 |
| f9_c4 r.0.7.7.6.4.5.4.2.0.4 (kalt, +0,014) | 24 Kn., 0,52 h | 4,014 → 3,990 (227) | 758 s | – |
| f10_c4 r.0.6.6.6.6.2.2.0 (Warmzeilen) | 637 Kn., 23,8 h | 4 → 3,963 (300) | 355 s | PASS 29 534 893 |
| f10_c4 r.0.6.6.6.6.1.3.0.2 | 105 Kn., 5,1 h | 4 → 3,920 (297) | 204 s | PASS 67 182 241 |
| f10_c4 r.0.6.6.6.6.2.2.0.2.4.2 | 158 Kn., 4,6 h | 4 → 3,965 (300) | 308 s | PASS 32 222 876 |
Zertifikate `runs/{f9h_CG,f7a_CG,f7b_CG,cert_G1..3}/cert/` (f10: Knoten als Wurzel r, Gewichte/.cg.json 1:1 aus der Einzelauswertung).

## 4. f9_c3-Knoten, an denen Runde 1 in der Produktion scheiterte (CG_ROUNDS=2, kalt)

r…2.4.1.0 und r…2.4.1.1 schließen kalt schon in Runde 1 (M 3,979/3,989; Produktion warm 4,004/4,009 – Pricing hängt am nicht eindeutigen
Dual). r…2.4.1.1.1: Runde 1 M = 4,0045 (Produktion 4,0091), Runde 2 +243 Orbits → M = 3,930, excluded; Runde 2 = 186 CPU-s, Knoten 501 CPU-s.

## 5. CG-resistenter f7_c4-Knoten r.0.6.4.2 (Klassen corner 4, mid 3, int.core.ring 4, int.ring.x0 2, int.ring.x1 4; volle Kette)

- (1) CG_ROUNDS=3: Runde 1/2/3 M_first 3,824/3,898/3,968 → konvergiert jeweils 4,0000; Kandidaten 441/342/215, cov_max 1,433/1,163/1,112;
  CG 63+109+278 CPU-s. (2) CG_POINTS=600: nur 441 Kandidaten (CG_MINDIST 0,03) → 3,814 → 4,0000 (1000 identisch).
- (3) Echter Abstand (fein, LP normiert auf int.core.ring, konvergiert 62 It.): **+0,207**; mit den 300 eckbepreisten Orbits aus Runde 1:
  +0,144; CG mit Pricing auf dem renormierten Dual (627 Orbits, CG_MINDIST 0,01): +0,099 nach 49 It. (Zeitgrenze, Wert steigt nur noch),
  1222 CPU-s. Grenzwert des Punkt-LP < 0? OFFEN (jede weitere Runde ≥ 20 CPU-min). Kombi CG → Renorm: +0,071 nach 1 It. (Frühteilung).
- (4) Erste Teilungen, echter Abstand aller Kinder (grob 1/1500, LP normiert auf int.core.ring, konvergiert; Wurzel **+0,2253**):
  | Teilung | Kinder (k = 0 … n) | schlechtestes Kind |
  |---|---|---|
  | A mid x 1197/512 (Produktion) | +0,199 / +0,225 / +0,225 / +0,180 | +0,2253 (unverändert) |
  | B int.ring.x0 x 429/256 (Dual des renorm. LP) | +0,224 / +0,225 / +0,213 | +0,2253 |
  | C Ecke t 1243 | k=0 (alle Ecken t1): **excluded** (−0,101); 2+2: +0,205; alle t0: +0,225 (k = 1, 3 nicht gerechnet) | +0,2253 |
  Das Kind (j, n−j) mit der fraktionalen Elternlösung behält exakt den Elternwert (A1, A2, B1, C4) – keine erste Teilung senkt den
  schlechtesten Abstand; C schließt immerhin den Ast „alle Ecken stark geneigt“ sofort und macht alle Kinder nicht-entartet (Normierung
  wandert auf int.core.ring/int.ring.x1: EARLY_SPLIT/Duale/CG bepreisen dann informativ). NUMERISCH, 1 Knoten.
- Teilbaumschätzung (Produktion 19:00, nur gelesen): 126 Knoten, 49 Ergebnisse, 77 offen, 3,2 h; T0–T3 eck-entartet (0/8 ausgewertete Kinder
  geschlossen), echter Abstand T4 +0,17…+0,23, T5 +0,12…+0,17, Schluss ab T5 (36 %) … T7 (100 %). Bei gleichem Muster bis 300 Knoten auf T4
  mit je 25–60 Nachfahren → 10³–10⁴ Knoten (VERMUTUNG; Kinder k < n ungesehen).

## 6. CG-Runde-2-Regel

- `patch/cg_r2_min.diff` (Produktion; nur tbnb_cg.py, SHA-256 9e3f9a04f5f0cf41db3511ef8f69e5398f17c1178f1f8b4be04b3882d649def8, Code
  `code_cg3/`): `CG_R2_RULE=a` → Runde ≥ 2 entfällt bei |M − need| < `CG_R2_DEGTOL` (1e-6) nach der vorigen Runde, cg_hist
  {step:'stop', reason:'degenerate'}; `CG_R2_MAXGAP` (leer = keine Grenze) → Runde ≥ 2 nur bei M − need ≤ Grenze, {reason:'gap'}.
- Bitgleich bei aus (r.0.6.4.2, CG_ROUNDS=2, gegen F/cg/code): Ergebnisfelder, cg_hist, lib/r.npy (f2ede873…), .cg.json (6751d21f…),
  rows.pkl (b8641f7f…), LP-Log identisch – mit der Endfassung (`runs/f7r0642_R2m_off2`, `cmp_cg.py`). Selbsttests: Regel a an r.0.6.4.2 →
  stop/degenerate, Teilung identisch, CG 68 statt 219–254 CPU-s; MAXGAP=0.03 an f10_c2 r.2.6.5.6.5.2.0.5.2.1.2 (+0,0448) → stop/gap,
  CG 154 statt 317 CPU-s.
- Messungen ohne Regel: f9_c3 r…1.1.1 (+0,0045) Runde 2 schließt (186 CPU-s); f10_c2 (+0,045) Runde 2 → +0,032, schließt nicht (148 CPU-s);
  r.0.6.4.2 entartet → 4,0000, wirkungslos (132–158 CPU-s). Regel b (renormiert bepreiste Runde 2; `patch/cg_r2_rule.diff`, `code_cg2/`):
  an r.0.6.4.2 → 4,0000, 1137 CPU-s → verworfen.

## 7. Empfehlungen

1. CG für alle c=4-Familien (seit 17:43 aktiv) mit `CG_ROUNDS=2 CG_R2_RULE=a CG_R2_MAXGAP=0.03` (cg_r2_min.diff). OFFEN: Fälle mit
   0,011 < gap ≤ 0,03.
2. DEGEN_RENORM nicht übernehmen (Standard 0). Nützlich nur als Messgröße: der renormierte Wert zeigt den echten Abstand eck-entarteter Knoten.
3. Für CG-resistente, eck-entartete Knoten (r.0.6.4.2): Teilungsregel ist der Engpass. Kandidat (VERMUTUNG, 1 Knoten): an eck-entarteten
   Knoten zuerst die Eckklasse in t teilen (schließt den geneigten Ast, macht Kinder informativ); `DEGEN_CORNER_FIRST` liegt ungetestet in
   `code_v2/`. Grundproblem bleibt das Kind (j, n−j) mit der Elternlösung; eine Regel, die den Schnitt so legt, dass keine Seite ganzzahlige
   Dualmasse trägt, wäre der nächste Test.

## 8. Befehle, Dateien

```
PY=/Users/lucas/s17/17squares/research/claude-global-20260928/steps/local/.venv/bin/python3; cd F/degen
nice -n 15 $PY run_node.py base test_a/base_N1 test_a/N1.json test_a/base_N1.json      # (a); ebenso code/ → p0_N1, N2
./runab2.sh f9h_B 1 3 150 $PWD/code t1                                                  # Renorm am f9-Kopf
CG_ROUNDS=1 CG_GAP=0.12 CG_GAP_MIN=-0.01 ./runab2.sh f9h_CG 0 1 150 $PWD/code_cg t1       # CG allein
(cd code_cg && $PY tbnb_certify.py ../runs/f9h_CG --verify --js)                          # exakt + JS
(cd code && $PY tbnb_certify.py ../test_c/f9h_B_sel --partial --verify)                  # (c)
CG_ROUNDS=2 CG_R2_RULE=a CG_GAP=0.12 CG_GAP_MIN=-0.01 ./runab2.sh f7r0642_R2m_a 0 1 1 $PWD/code_cg3 a
$PY cmp_cg.py runs/f7r0642_C2base runs/f7r0642_R2m_off2                                  # Bitgleichheit Runde-2-Patch
./queue_t4.sh …  (DEGEN_RENORM=3 EARLY_SPLIT=1 TB_WIDTHS=1/1500, code_v2)                # (4) Kinderabstände
```
Patches `patch/`: degen_renorm.diff, degen_renorm_on_cg.diff, cg_r2_min.diff (empfohlen), cg_r2_rule.diff (mit Regel b, Experiment).
Code: `code/` (Renorm), `code_cg/` (= F/cg/code), `code_cgr/` (CG + Renorm + warm_legal), `code_cgx/` (Experiment CG auf Renorm-Dual),
`code_cg2/` (Regel a/b), `code_cg3/` (cg_r2_min), `code_v2/` (Modus 3, CORNER_FIRST, ungetestete Varianten), `base/` (= code_live2).
Läufe `runs/` (+ `launch.log`), Tests `test_a/`, `test_c/`, `test_cg10/`, `test4/`; Datenkopien `data/`; Skripte `find_subtrees.py`,
`show_subtree.py`, `abstat.py`, `cmp_cg.py`, `run_node.py`, `runab*.sh`, `queue_*.sh`.

## 9. Folgeauftrag (30.09. 20:50 – 01.10.): CG-resistente, eck-entartete Knoten (f7_c4 r.0.6.4.2)

Alle Messungen grob (1/1500), LP normiert auf int.core.ring (DEGEN_RENORM=3, konvergiert mit EARLY_SPLIT=1), Wurzel **+0,2253**.
Werkzeuge (für fracsplit übernehmbar): `dualcut.py` (Duale je Klasse/Dimension, linke Masse je Schnitt; nur die 4 DREHbilder vertreten
eine Zeile, Spiegelungen bilden θ auf 90° − θ ab), `mkcut.py` (Kinder eines Schnitts mit rationalem Schnitt in der Massenlücke),
`childscreen.py` ((A'): Kind-LPs auf den Elternzeilen ohne Separation), `dualrange.py` ([m_min, m_max] über das Dual-LP; zu langsam, s. u.),
Code `code_fm/` (stasht das Knoten-LP), Daten `test5/` (u. a. `dual_root2.json.all.pkl`: alle 6371 Zeilen mit Dualen).

**Satz (BEWIESEN, einfache LP-Dualität):** Kind (j, n_c − j) einer x/y-Teilung von Klasse c hat genau den Elternwert, wenn IRGENDEINE
optimale Duale des Eltern-LP links die Masse j tragen kann (Kindwert ≤ Elternwert immer; die Duale bleibt im Kind zulässig). Maßgeblich
ist also der Bereich [m_min, m_max] der linken Masse über die ganze optimale Dual-Seite, nicht eine Vertex-Duale.

| Befund | Ergebnis | Stufe |
|---|---|---|
| Vertex-Duale ganzzahlig? | nein: mid 68 Zeilen (max 0,263), int.ring.x0 35, int.ring.x1 68 (max 0,511), int.core.ring 241 (Σ = 4,2253 = M); Schnitte mit Bruchteil ≈ 0,5 in jeder Klasse/Dimension | NUMERISCH |
| (4)-Schnitte trugen schon gebrochene Vertex-Masse | A mid x 1197/512: 1,632; B int.ring.x0 x 429/256: 0,815; C Ecke t 1243: 3,989 – trotzdem behalten A1, A2, B1, C4 exakt den Elternwert → Massenbereich ≥ 1 breit (A ⊇ [1, 2]) | NUMERISCH |
| (A) FRAC_MASS F1 = mid y 75/128 (Vertex links 1,5017), F2 = int.ring.x1 x 1713/512 (3,5022), schlechteste Kinder voll ausgewertet | F1: +0,2252 / +0,2228; F2: +0,2253 / +0,2251 → schlechtestes Kind unverändert (≤ 1e-4) | NUMERISCH |
| (A') Screening (Kind-LP auf Elternzeilen) | F1 +0,104/+0,219/+0,222/+0,108; F2 −0,133/+0,103/+0,197/+0,225/+0,224; A +0,188/+0,2245/+0,2253/+0,152; untere Schranke 0,001–0,03 unter dem wahren Wert (validiert an A, B); 30–125 s je Kind-LP | NUMERISCH |
| [m_min, m_max] direkt (Dual-LP mit Zielwert ≥ M − ε, 6371 × 3509, 8,8 M Nichtnull) | > 20 CPU-min je LP → abgebrochen; nicht praxistauglich | – |
| (B) CG auf dem renormierten Dual, bis Konvergenz, ohne Zeitgrenze | 0,2253 → 0,1240 (+559, 646 CPU-s) → 0,0755 (+347, 1268) → 0,0549 (+265, 1891) → 0,0437 (+237, 2788); 1408 Orbits, RSS 2,84 GB; Differenzen halbieren sich → Grenzwert ≈ +0,03 > 0 (Extrapolation) | NUMERISCH / VERMUTUNG |
| (C') Vererbung: Kind-LP = Basis + Eltern-Orbits | Kindwert ≤ Elternwert im erweiterten System | BEWIESEN |
| Kinder der Produktionsteilung A mit 559 geerbten Orbits (Eltern nach 1 renorm-Runde: +0,1240) | A0 +0,0955 (ohne Erbe +0,1986), A1 +0,1240 (+0,2253), A2 +0,1235 (+0,2253), A3 +0,0939 (+0,1802); aktiv 151–168/559; A2 + 1 CG-Runde (+354): +0,0789 | NUMERISCH |
| Kosten mit Erbe | LP 474–590 CPU-s statt 215–330 (≈ 1,8×), RSS 1,0–1,3 GB (mit CG-Runde 1,7 GB, 1585 CPU-s) | NUMERISCH |
| Mechanik + Zertifikat | f7b-Kopfkind mit den 300 Orbits des Elternblatts: excluded nach 4 It., 10 CPU-s (14/300 aktiv); `tbnb_certify` (CG-Fassung) exakt **PASS** (Überschuss 9 554 901 326, 300 Zusatz-Orbits) | VERIFIZIERT-EXAKT |
| Nicht entarteter CG-Fehlschlag (f10_c2 r.2.6.5.6.5.2.0.5.2.1.2, 2 Runden +0,032, 335 Orbits), beide Kinder, Produktionseinstellungen | ohne Erbe: K0 CG +0,027 → Teilung (197 CPU-s), K1 CG → excluded (186 CPU-s); **mit Erbe: K0 excluded ohne CG-Runde (fein, 532 CPU-s, 63/335 aktiv), K1 excluded ohne CG (grob, 142 CPU-s, 82/335 aktiv)**; K0-Blatt (float-Überschuss nur 5,2e-5) exakt **PASS** (6 297 921, 335 Zusatz-Orbits) | NUMERISCH / VERIFIZIERT-EXAKT |

Deutung: Keine Einzelteilung senkt das schlechteste Kind (die optimale Dual-Seite ist breit); nur die Stärkung der Relaxation (CG) senkt
den Abstand, und ohne Vererbung geht dieser Gewinn an jeder Teilung verloren (Kinder starten wieder bei +0,225). Vererbung erhält ihn
beweisbar; bei nicht entarteten CG-Fehlschlägen schließen die Kinder damit sofort (1/1 Fall, beide Kinder).

## 10. S1 (01.10., 00:15–01:40): CG + Vererbung auf jeder Ebene, Wurzelfälle; Strong Branching an f10_c2 r.0

Server s17: meine schreibenden Schritte wurden vom Berechtigungssystem abgelehnt (keine Umgehung); der Lead hat `path.py` dort selbst
gestartet (6 Wurzelfälle, 8 Worker je Pfad, ROOT_ROUNDS=2), ich lese nur. Mac: `s1/path.py` mit Code `code_s1/` (= Serverstand
/root/s17/local + Vererbung: `s1/up/tbnb.py`, `s1/up/tbnb_cg.py`), grobe Kette, konvergierte LPs (EARLY_SPLIT=10), CG erzwungen (CG_GAP=10),
CG_POINTS=300, Kinder erben die Orbits des Elternknotens + 1 CG-Runde, Produktionsteilung, dem schlechtesten offenen Kind folgen.

**Pfad f10_c2 r.0 (Mac; Produktion: 1068 Knoten, 40 h, harter Pfad 17 Ebenen):**
| Ebene | Knoten | Kinder | sofort geschlossen | offene Lücken (nach 1 CG-Runde) | schlechtestes | CPU |
|---|---|---:|---:|---|---:|---:|
| 0 | r.0 | – | – | M0 +0,441 → R1 +0,259 (300 Orbits) | +0,259 | 344 s |
| 1 | r.0 (a 3/2) | 8 | 3 (Prod. 2; r.0.7 neu) | +0,202 / +0,199 / +0,197 / +0,173 / +0,080 (M0 mit Erbe 0,259/0,256/0,256/0,234/0,128) | +0,202 | 2612 s |
| 2 | r.0.4 (a 2) | 4 | 2 | +0,172 / +0,136 (M0 0,191/0,159) | +0,172 | 840 s |
| 3 | r.0.4.2.0 (int.ring x 601/256) | 5 (2 gerechnet, dann abgebrochen) | 0 von 2 | +0,1632 / +0,1637 (M0 0,1715/0,1722 = Elternwert) | ≈ +0,163 | 933 + 840 s |
Aktiv im Kind-Optimum ~90–300 der 300–864 geerbten Orbits; RSS 1,5–2,9 GB. Schlechtestes Kind je Ebene −0,057, −0,030, −0,009 (nur aus
der CG-Runde des Kindes; die Teilung selbst lässt es beim Elternwert, das Erbe hält M0 ≤ Elternwert) → der Gewinn je Ebene fällt schnell,
der Pfad strebt gegen einen positiven Grenzwert (grob +0,15, VERMUTUNG); Kosten je offenem Knoten steigen (Ebene 3: 840–930 CPU-s).

**Server-Pfade (Lead), Wurzel M0 → R1 → R2 (CPU, RSS):** f10_c1 r.1 +0,341 → +0,168 → +0,115 (1090 s, 3,9 GB); f10_c1 r.6 +0,417 →
+0,304 → +0,258 (2720 s, 4,9 GB); f10_c2 r.2 +0,436 → +0,343 → +0,303 (1780 s, 4,6 GB); f11_c2 r.1 +0,491 → +0,339 → +0,294 (1196 s,
3,9 GB); f9_c3 r.0 +0,499 → +0,371 → +0,323 (1904 s, 4,4 GB); f10_c0 r.3 +0,271 → +0,131 → +0,070 (1250 s, 4,0 GB). Ebene 1 (Stand 01:26,
unvollständig): f10_c0 r.3 4 zu, offen +0,054/+0,054/+0,051 (Wurzel +0,070); f10_c1 r.1 4 zu, offen +0,082/+0,082/+0,079 (+0,115);
f9_c3 r.0 4 zu (inkl. r.0.8, Produktion dort 43 Knoten), offen +0,121; f10_c2 r.2 3 zu, offen +0,109; f11_c2 r.1 2 zu, offen
+0,114/+0,270/+0,278/+0,273 (+0,294); f10_c1 r.6 3 zu, Rest lief noch. Schlechtestes Kind nach Ebene 1: −0,016 … −0,033 gegenüber der
Wurzel nach 2 Runden.

**Strong Branching an f10_c2 r.0 (Zustand nach CG-Runde 1, +0,259):** Screening (Kind-LP auf Elternzeilen + 300 Orbits, ohne Separation,
untere Schranke; je Schnitt die 2 Kinder neben der linken Vertex-Masse) – schlechtestes Kind: a 3/2 +0,2589; a 2 +0,2445; int t 1243
+0,2568; Ecke t 1243 und Ecke x 333/512 je Kind 2 = Elternwert (+0,2590, behält exakt); mid x 1197/512 +0,2554, mid y 333/512 +0,2554,
mid t 1243 +0,2545 (mid-Schnitte: Kinder auf int normiert, nur grob vergleichbar). Bester Kandidat a 2 voll ausgewertet (mit Separation,
Erbe, ohne CG): Kind 7 +0,2238, Kind 6(q) +0,2499 (übrige Kinder nicht gerechnet). → Kein einzelner Schnitt senkt das schlechteste Kind
deutlich (≤ 0,01). NUMERISCH.

**Einschätzung (VERMUTUNG, nach Ebene 3 korrigiert):** CG + Vererbung auf jeder Ebene senkt das schlechteste Kind nur in den ersten Ebenen
spürbar (−0,057, −0,030, dann −0,009); der harte Pfad schließt so NICHT nach 3–5 Ebenen (1 Pfad gemessen). Nutzen bleibt: mehr Kinder
schließen sofort (Ebene 1: 3–4 von 5–8), und knapp gescheiterte CG-Knoten vererben ihre Orbits an Kinder, die dann ohne eigene Runde
schließen (§9, f10_c2-Test). Kosten: 400–930 CPU-s je offenem Knoten, RSS 1,5–5 GB (Orbit-Liste kappen: nur aktive, ~30 %, vererben).
Eine 90-%-Reduktion ist damit nicht belegt; der harte Kern braucht weiterhin geometrische Verfeinerung oder eine stärkere Relaxation als
Punkt-Sites. Empfehlung: CG_INHERIT (gekappt) für CG-Knoten mit kleiner Restlücke; vor Einsatz einen vollständigen kleinen Teilbaum mit
und ohne Vererbung vergleichen.
