# schranke – stärkere Knotenrelaxation für den harten Kern (Schritt 2a/2b, 17squares)

Beginn 01.10.2026, 14:18 MESZ (laut `date`). Arbeitsverzeichnis `F/schranke/`.

Evidenzstufen: BEWIESEN / VERIFIZIERT-EXAKT / NUMERISCH / VERMUTUNG / OFFEN. Alle LP-Werte sind Float-Werte (NUMERISCH).

## 0. Stand und Urteil (01.10.2026, 17:40)

**Kandidat A erreicht das Gate an 5 von 5 Testwurzeln** (Float-LP, NUMERISCH; gefordert waren ≥ 3 von 5 mit δ ≥ 0,1).

Umgesetzt ist A als Spaltengenerierung mit 2-aus-3-Regeln aus Kleddamags System (orientierungsbewusste Cliquen ohne gemeinsamen Punkt) plus exakt bepreisten Punkten. Die Gültigkeit der Regeln ist BEWIESEN (§2.2). **Alle drei f10_c0-Wurzeln sind an der Wurzel ausgeschlossen und exakt geprüft.**

| Wurzel | Grenze Punkt-CG | Lücke vorher | nach PR1 | nach PR2 | nach PR3 | δ = Grenze − beste Lücke | Gate | CPU für A* |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| f10_c0 r.8 | +0,140 | +0,169 | +0,003 | **ausgeschlossen** (≤ −0,055), **exakt PASS** | – | **≥ 0,195** | ✓ | 0,31 h |
| f10_c0 r.13 | +0,080 | +0,182 | +0,057 | **ausgeschlossen** (≤ −0,043), **exakt PASS** | – | **≥ 0,123** | ✓ | 0,41 h |
| f10_c0 r.14 | +0,109 | +0,182 | +0,059 | **ausgeschlossen** (≤ −0,026), **exakt PASS** | – | **≥ 0,135** | ✓ | 0,40 h |
| f10_c1 r.6 | +0,223 | +0,239 | +0,128 | +0,077 | **+0,037** | **0,186** | ✓ | 1,21 h |
| f10_c1 r.9 | +0,234 | +0,253 | +0,168 | +0,093 | **+0,056** | **0,178** | ✓ | 1,70 h |

„Exakt PASS“ heißt: Python-Prüfer (geändert, §3.4) und JS-Prüfer (unverändert) liefern bitgleiche Klassenminima und Überschüsse von 26–55·10⁶ Einheiten.

\* Nur Runden, ohne Rekonstruktion. Die CPU-Zeiten sind durch den parallelen Lauf der Produktions-Instanz um geschätzt 1,5–2× überhöht. Zum Vergleich die Produktion: r.13 hatte 1 721 Knoten und 147 CPU-h, r.14 185 Knoten und 16,6 CPU-h, r.8 154 Knoten und 18,8 CPU-h, jeweils ohne Abschluss.

Kernbefunde:
1. **Die Regeln sind der Hebel.**
   - Kontrolle an r.8: Exakte Punkt-Bepreisung allein kommt auf +0,128, mit Regeln auf +0,003.
   - Die Punkt-Grenze war also kein Gitterartefakt.
   - Je PR-Runde sinkt die Lücke um 0,06–0,17; eine weitere Punkt-Runde hätte ≈ 0,01–0,02 gebracht.
2. **Die Gewinne halten nach der Neu-Separation.**
   - Alle Runden sind über Schrittweite 1 konvergiert.
   - Die obere Schranke aus den vollen Klassenminima trifft M auf 10⁻⁹ (UB = M).
   - Von der Senkung auf festen Zeilen bleiben 40–60 %, wie bei der Punkt-CG.
3. **Drei Wurzeln schließen schon an der Wurzel:** r.8, r.13 und r.14, jeweils nach 2 Runden.
   - Alle drei sind **VERIFIZIERT-EXAKT** im geänderten Python-Prüfer und unabhängig im **unveränderten** JS-Prüfer: Überschüsse 54,6 / 43,0 / 26,4·10⁶, Klassenminima bitgleich.
   - Die Negativkontrollen bestehen. Ohne Regelgewichte schlägt die Prüfung fehl (−1,74·10⁹).
   - Die f10_c1-Wurzeln stehen nach 3 Runden bei +0,037 (r.6) und +0,056 (r.9) und fallen weiter.
4. **Zertifikatspfad:**
   - Der JS-Prüfer liest Zusatz-Regeln schon heute.
   - Python braucht eine Änderung von ≈ 10 Zeilen in `check_orbits`, nämlich Basis-Präfix plus Zusatz-Regeln (Prototyp `tools/verify_classprofile_rules.py`).
   - Der Exporter-Prototyp liegt in `tools/export_rules.py`.
   - Aufwand für die Produktionsreife siehe §5.

**Verbrauch:** ≈ 5,4 CPU-h von 30, Stand 17:40. Davon 5,0 h für Rekonstruktionen, Diagnosen, Screenings und Runden; ≈ 0,4 h für exakte Prüfungen, Negativkontrollen und Tests. Kein eigener Prozess läuft mehr.

### Nachtrag 02.10., 01:45: alle harten f10_c1-Wurzeln an der Wurzel geschlossen

- **f10_c1:** Alle 9 harten Wurzeln r.1 … r.9 sind an der Wurzel ausgeschlossen, keine einzige musste geteilt werden.
  - r.5: PR6, −0,024. In der Produktion war das der größte Baum (6 927 Knoten, 232 CPU-h, nicht geschlossen); hier kostete es 7 LP-Schritte.
  - r.9: PR6, −0,023, Baumzertifikat PASS (Überschuss 8 083 156).
  - r.8: PR5, −0,009.
  - Die exakten Prüfungen von r.5 und r.8 laufen.
  - Mit r.0 aus der Produktion ist damit die ganze Familie f10_c1 im LP geschlossen.
- **Liste (110 Fälle):** 93 sind im LP geschlossen, 91 davon exakt bestätigt (PASS). 17 sind offen:
  - geteilt und mit Kindern in Arbeit: f8_c3 r.0, f8_c4 r.0, f9_c2 r.4;
  - die übrigen sind Wurzeln in späten Runden, z. B. f11_c1 r.6 bei −0,000 mit noch ausstehendem True-Check.
  - Am zähesten sind f10_c3 r.1 und r.2 (+0,21 bzw. +0,20 nach 5–6 Runden).
- **Harter Kern (41):** 28 sind geschlossen, 26 davon schon exakt bestätigt.
  - Geteilt: f11_c2 r.2, f11_c3 r.0, f9_c3 r.0.
  - Zäh: f10_c2 r.4/r.5, f10_c3 r.0 und f9_c3 r.2/f9_c4 r.0 mit +0,12 … +0,15.
- **Prüfungen:** Keine einzige ist bisher gescheitert, weder Blatt noch Baum.
- **Verbrauch:** ≈ 225 von 1000 CPU-h (s17 101,6, s18 108,8, Mac ≈ 14).

### Nachtrag 02.10., 00:05: Zwischenstand

- **Liste (110 Fälle):** 81 sind im LP geschlossen, 44 davon schon vollständig exakt bestätigt (Baumprüfung PASS). Kein Fall ist FAIL.
  - 29 sind offen. Fast alle sind noch Wurzeln mitten in ihren Regel-CG-Runden (Lücken zuletzt +0,03 … +0,30).
  - f8_c4 r.0 (c = 4) ist als erster Listenfall geteilt (Ring/Kern, 10 Kinder).
- **Harter Kern (41 Wurzeln):** 25 sind geschlossen, alle 25 exakt bestätigt.
  - f10_c1 r.5 steht nach PR5 bei +0,001; die Produktion hatte dort 6 927 Knoten.
  - f9_c2 r.0 steht nach PR4 bei +0,002.
  - f11_c2 r.2 ist geteilt (7 Kinder). Die übrigen sind in Runden; f10_c2 r.1/r.4/r.5 noch in der alten Triage.
- **Rechner:**
  - Die 16 Mac-Fälle sind alle fertig; der Mac rechnet jetzt nur Prüfungen und die UI.
  - s17 hat 13 Plätze (seit 00:04).
  - s18 hat 26 Plätze.
- **Verbrauch:** ≈ 160 von 1000 CPU-h (s17 75,6, s18 70,0, Mac ≈ 14).

### Nachtrag 23:15: harter Kern fast geschlossen; Abarbeitung der Liste (§9)

- **f10_c1:** 6 der 9 harten Wurzeln sind an der Wurzel ausgeschlossen: r.1 (PR1), r.2 (PR3), r.3 (PR4), r.4 (PR2), r.6 (PR5) und r.7 (PR4). Das ist NUMERISCH; die exakte Prüfung läuft automatisch.
  - r.9 hat nach PR5 im LP M = 6,99928 < need. Die Float-Gegenprüfung über die vollen Ketten (True-Check) besteht aber noch nicht; PR6 läuft.
  - r.8 steht nach PR4 bei +0,015, r.5 (Produktion: 6 927 Knoten, 232 CPU-h) nach PR4 bei +0,036.
- **f10_c0:** Alle 8 harten Wurzeln sind zu und exakt bestätigt (§7).
- **Weitere Familien**, an der Wurzel zu: f11_c0 r.10 und r.11, f11_c2 r.0, f7_c3 r.0 und r.1, f9_c0 r.11, f7_c2 r.0, f10_c2 r.0.
- **Seit 23:10** laufen alle triagierten harten Wurzeln als Bäume weiter (`tree_driver`, s17), mit Teilung, Vererbung, Umnormierung und exakter Baumprüfung.
  - Die Wurzeln, deren alter Job noch läuft, übernimmt `tools/after_queue.sh` automatisch nach dessen Ende.
- **Liste `verfuegbare_wurzelfaelle.json` (§9):** Bis 23:08 waren 48 der 110 Fälle an der Wurzel ausgeschlossen (s18 38, Mac 10); 12 Bäume waren exakt geschlossen.
- **Verbrauch:** ≈ 115 von 1000 CPU-h (s17 62,5, s18 41,3, Mac ≈ 11).

### Nachtrag 21:20: Fortsetzung auf s17 (Details §7, laufender Stand aller Knoten in §7.7)

- **Alle 6 harten f10_c0-Wurzeln sind an der Wurzel ausgeschlossen und VERIFIZIERT-EXAKT:** r.7, r.8, r.10, r.11, r.13 und r.14.
  - Je 2 PR-Runden genügen.
  - Python- und JS-Prüfer sind bitgleich; die Überschüsse liegen bei 23–58·10⁶ Einheiten.
- **Weitere Schlüsse an der Wurzel** (NUMERISCH, sofern nicht als exakt markiert):
  - f10_c0 r.4 (G?) nach 1 Runde, **exakt PASS**;
  - f10_c0 r.12 (G?) nach 2 Runden;
  - **f10_c1 r.1 (C) nach 1 Runde.** Dort hatte die Produktion mit Punkt-CG 55 Knoten, davon 23 offen, und 4,2 CPU-h;
  - f10_c1 r.4 nach 2 Runden;
  - f7_c2 r.0 (G?) nach 1 Runde;
  - f10_c2 r.0 nach 4 Runden. Diese Wurzel war **frisch**, also ohne jede Produktions-CG gerechnet.
  - Zusammen schließen damit **12 harte Wurzeln an der Wurzel**, 7 davon VERIFIZIERT-EXAKT. Keine exakte Prüfung hat bisher versagt.
- **f10_c1, übrige harte Wurzeln:** r.2 steht nach PR2 bei +0,009, r.3 nach PR2 bei +0,046, r.8 nach PR3 bei +0,044. An r.7, r.6 und r.9 laufen die nächsten Runden; die Zwischenwerte von PR4 an r.6 und r.9 liegen bei etwa +0,01 bzw. +0,02.
- **Tiefen-Test an r.9 und r.6** (je 8 Kinder der Produktionsteilung):
  - Je 5 von 8 Kindern schließen sofort. Exakt bestätigt sind davon bisher r.6.0, r.6.7, r.9.0, r.9.1 und r.9.2.
  - Die 3 mittleren Kinder erben die Elternlücke und stehen nach 1 eigenen Runde bei +0,006…+0,024. r.9.3 ist nach 2 Runden zu.
- **Seit 21:12 in Arbeit (q5):** die 11 offenen Wurzeln mit den größten Produktionsbäumen, frisch gerechnet. Darunter sind f10_c1 r.5 (6 927 Knoten, 232 CPU-h), f10_c3 r.0 (1 494 Knoten), f11_c2 r.3 (1 022 Knoten) und f9_c0 r.11 (520 Knoten).
- **Verbrauch:** ≈ 33 von 300 CPU-h (Stand 20:45; s17 24,6 h, Mac ≈ 7,6 h). Der Wächter auf s17 stoppt neue Jobs bei 255 CPU-h.

## 1. Aufbau

- **Code:** `code/` ist eine Kopie von `s17_save/20261001/restore/fork/ab/code_adapt/*.py` und `verify_box*.js`. Die md5-Summen der Kernmodule sind identisch (`logs/md5_*.txt`).
- **Daten:** `data/tbnb_f10_c{0,1}/` mit lib, rows, root.json und den Knoten- und Ergebniszeilen der 5 Testwurzeln. f10_c1 stammt aus `prod_mac`; die Dateien wurden nur kopiert.
- **Umgebung** (`env.sh`): `LP_SOLVER=simplex CHECK_SAFETY=1e-5 LP_TUNE=1`, alle Threads 1, `TB_WIDTHS=1/1500`. `PYTHONPYCACHEPREFIX` und `NUMBA_CACHE_DIR` liegen unter `F/schranke`, damit nichts in fremde Ordner geschrieben wird.
- **Betrieb:** `nice -n 15`, höchstens 1 schwerer und 1 leichter Prozess, `/usr/bin/time -l`.

**Testwurzeln.** Lücke = M − need mit need = int 7, Kette 1/1500. Die Grenze ist die Extrapolation der Punkt-CG nach ANALYSE §1.2 (VERMUTUNG).

| Wurzel | Klassen | M_prod | Lücke | Grenze | Gate: Lücke ≤ |
|---|---|---:|---:|---:|---:|
| f10_c0 r.8 | int7 mid6 hugL1 hugR3 | 7,168560 | +0,169 | +0,140 | +0,040 |
| f10_c0 r.13 | int7 mid6 hugL3 hugR1 | 7,182238 | +0,182 | +0,080 | −0,020 |
| f10_c0 r.14 | int7 mid6 hugL4 | 7,182178 | +0,182 | +0,109 | +0,009 |
| f10_c1 r.6 | int7 mid6 corner1 hugL1 hugR2 | 7,239472 | +0,239 | +0,223 | +0,123 |
| f10_c1 r.9 | int7 mid6 corner1 hugL3 | 7,253198 | +0,253 | +0,234 | +0,134 |

## 2. Kandidat A: orientierungsbewusste Cliquen als Kleddamag-Regeln

### 2.1 Idee

Die Kerne eines Quadrats überlappen sich paarweise, ohne gemeinsamen Punkt. Solche Cliquen können Punkt-Sites nicht abschneiden. Kleddamags System kennt dafür aber schon zwei Regeltypen (`bounds/4.66001/METHOD.md`, `PROOF.md`):

- **Intersecting-Regel.** Gegeben sind Sites S und Gewinnmengen W₁, …, W_m ⊆ S, die sich paarweise schneiden. Die Regel feuert auf einem Kern, der ein ganzes W_a enthält. Budget 1 je Bild.
- **Gewichtete Schwelle.** Gegeben sind ganzzahlige Gewichte a_s > 0 und eine Schwelle k. Die Regel feuert, wenn Σ_{s ∈ Kern} a_s ≥ k. Budget ⌊Σ a_s / k⌋ je Bild.

Die Kerne, auf denen eine Intersecting-Regel feuert, bilden eine Clique ohne gemeinsamen Punkt. Ein Beispiel ist 2-aus-3: Drei paarweise überlappende Lagen mit je zwei von drei Sites tragen unter den Punkt-Sites bis zu 3/2, unter der Regel höchstens 1.

**Kandidat A heißt hier also Regel-Spaltengenerierung.** Aus der Dualpackung werden neue Regel-Bahnen dieser Typen bepreist und als LP-Spalten ergänzt. Ein neuer Site-Typ ist nicht nötig.

### 2.2 Gültigkeit – BEWIESEN

Behauptung: Für jede Packung und jede Regel-Bahn O gilt Σ_i a_O(Kern_i) ≤ |O| · Budget.

1. Die strikten Kerne einer Packung sind paarweise disjunkte abgeschlossene Mengen. Jeder Kern liegt strikt im Inneren seines Quadrats, und die Quadrate haben disjunktes Inneres (Kleddamag, PROOF.md). Also liegt jede Site in höchstens einem Kern.
2. **Intersecting-Regel, ein Bild:** Angenommen, zwei verschiedene Kerne K, K' feuern. Dann gilt W_a ⊆ K und W_b ⊆ K'. Da W_a ∩ W_b ≠ ∅, liegt eine Site in K ∩ K'. Das widerspricht Punkt 1. Also feuert höchstens ein Kern; das Budget ist 1.
3. **Gewichtete Schwelle, ein Bild:** Jeder feuernde Kern enthält Sites mit Gewichtssumme ≥ k. Nach Punkt 1 sind diese Site-Mengen paarweise disjunkt. Also feuern höchstens ⌊Σa/k⌋ Kerne.
4. **Bahn:** Die Bahn ist die Summe über ihre |O| Bilder. Jedes Bild hält sein Budget, die Summe also |O| · Budget.
5. **LP-Argument:** Ändert sich nicht. Für eine Packung mit Profil n_k gilt
   Σ_k n_k Γ_k ≤ Σ_i a(Kern_i)·w ≤ Σ_O w_O |O| Budget_O = M.

   Ein exakt geprüftes Σ n_k Γ_k > M schließt die Packung also aus. Die Regel-Bahnen gehen wie die Basisregeln des 4,66001-Zertifikats ein.
6. **Voraussetzungen der Implementierung:** k und a_s sind ganzzahlig, die Sites einer Regel verschieden, die Regel ist monoton, und die Bahn ist ein vollständiges, exaktes D4-Bild ohne Duplikate. Das entspricht Kleddamags `exact_general.expand`, an dem jede neue Bahn geprüft wird.

### 2.3 Einordnung der Stärke (VERMUTUNG, keine Beweisaussage)

- Jede Mischung echter Kern-Packungen ist für alle Level-1-Regeln dual zulässig. Das ist eine Untergrenze dessen, was Regeln erreichen können.
- Praktisch erreichbar sind nur lokale Regeln mit wenigen Sites. Das sind Schnitte vom Rang 1 über Site-Disjunktheit; ihre Hülle ist im Allgemeinen echt schwächer als die konvexe Hülle der Packungen.
- Level-1 legt nur die Mittelwerte E[n_k] fest. Mischungen von Packungen mit schwankenden Zählprofilen bleiben zulässig. Das kann erst Level-2 (Kandidat C) ausschließen.
- Erfahrung bisher:
  - Global brachten Dreiecks- und Linienregeln ≈ 0,02 je Runde (cloud_REPORT, Befund C).
  - X-027 (s(11)) fand ein Plateau trotz 2 566 Atom-Bahnen.
  - Beides geschah an fast zulässigen Seiten. Ob das an den harten Knoten auch so ist, misst der Pilot.

### 2.4 Vorbefund aus der Planung (NUMERISCH, f10_c2 r.0 nach CG-Runde 1)

Grundlage ist `degen/s1/sb/dual_root.json.all.pkl` mit 420 Stützzeilen, D4-symmetrisiert 3 360 Lagen.

- **Überdeckung:** cov_max 1,10 bei h = 0,01, 1,15 bei h = 0,002 und 1,35 bei h = 0,001. Die Fläche mit Überdeckung > 1,05 beträgt nur 0,17 %.
- **Splitter:** 12 % der Konfliktmasse haben eine Eindringtiefe < 0,01.
- **Cliquen:** Alle 300 gierigen Cliquen haben keinen gemeinsamen inneren Punkt. Ihre Masse liegt im Median bei 1,38, maximal bei 1,51.
- **2-aus-3-Tripel:** Das beste feuert auf Masse 1,232, gegenüber einer Punkt-Überdeckung von 1,136 bei h = 0,004. 1 347 von 1 496 Ankern haben ein Tripel > 1,05.

## 3. Ergebnisse

### 3.1 Rekonstruktion (Schritt 1)

**Verfahren** (`tools/restore_root.py`):
- Orbitsystem aus Basis + `lib/<id>.cg.json`, Gewichte `lib/<id>.npy`.
- Alle Zeilen aus `rows/<id>.pkl` gehen an jede Klasse und Drehung, die sie enthält.
- Ein Simplex-Solve, ohne Separation.
- Dazu ein IPM-Solve ohne Crossover für die zentrale Duale.
- UB = (c·w − Σ_{k≥1} n_k Γ_k)/Γ_0 mit den vollen Klassenminima zum Simplex-w. Das ist nur eine lose obere Schranke, weil das optimale w nicht eindeutig ist.

| Wurzel | M_prod | M rekonstruiert | Δ | λ (Kappe) | Zeilen | Stütze (Vertex / zentral) | CPU | RSS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| f10_c0 r.8 | 7,1685597 | 7,1685597 | 2·10⁻¹³ | 0 | 14 269 | 521 / 4 360 | 439 s (davon IPM ≈ 360 s) | 3,1 GB |
| f10_c1 r.9 | 7,2531980 | 7,2531980 | 2·10⁻¹² | 0 | 22 623 | 647 / 3 850 | 952 s (davon IPM ≈ 670 s) | 3,7 GB |
| f10_c0 r.13 | 7,1822376 | 7,1822376 | 1·10⁻¹² | 0 | 15 746 | 508 / – | 157 s | 1,1 GB |
| f10_c0 r.14 | 7,1821776 | 7,1821776 | 1·10⁻⁹ | 0 | 16 597 | 542 / – | 208 s | 1,5 GB |
| f10_c1 r.6 | 7,2394719 | 7,2394719 | 4·10⁻¹¹ | 0 | 20 513 | 696 / – | 311 s | 2,3 GB |

NUMERISCH. Die Akzeptanz |Δ| ≤ 10⁻⁴ ist erfüllt. Die Kappe ist nicht bindend (c·w = 120 bei Dual 0, `binding` = False); 6 Gewichte liegen an wmax, ebenfalls ohne Bindung. Log: `logs/restore_f10_c0_r.8.log`.

### 3.2 A0: Diagnose der Dualpackung (Schritt 2)

**Werkzeug:** `tools/dualdiag.py` mit `tools/geomlib.py`. Die Duale wird D4-symmetrisiert; Kerne mit Halbseite b am Mittelwinkel. NUMERISCH.

| Kennzahl | f10_c0 r.8 (Vertex) | f10_c1 r.9 (Vertex) |
|---|---|---|
| Stützzeilen / symmetrisierte Lagen | 521 / 4 168 | 647 / 5 176 |
| Splitter: Konfliktmasse mit Eindringtiefe < 0,002 / < 0,01 / < 0,05 | 3,0 % / 7,5 % / 15,5 % | 2,7 % / 7,7 % / 15,7 % |
| Masse, die nur als Einheitsquadrat überlappt, nicht als Kern | 0,17 % (vernachlässigbar) | 0,66 % |
| Punkt-Tiefe (Gitter 0,01 / 0,004 / 0,002 / 0,001 / verfeinert 10⁻⁴) | 1,088 / 1,157 / 1,158 / 1,216 / 1,216 | 1,070 / 1,173 / 1,196 / 1,198 / 1,215 |
| Cliquen, ε = 0: max / Median / Anteil > 1,05 / ohne gemeinsamen Punkt | 1,590 / 1,437 / 95 % / 300 von 300 | 1,429 / 1,392 / 100 % / 300 von 300 |
| Cliquen, ε = 10⁻³ | 1,565 / 1,364 / 87 % / 300 von 300 | 1,358 / 1,326 / 97 % / 300 von 300 |
| Cliquen, ε = 5·10⁻³ | 1,330 / 1,231 / 81 % / 300 von 300 | 1,289 / 1,139 / 68 % / 300 von 300 |
| Cliquen, ε = 10⁻² | 1,292 / 1,162 / 84 % / 300 von 300 | 1,280 / 1,116 / 68 % / 300 von 300 |
| 2-aus-3-Tripel: beste Masse / Anker > 1,05 / Anker > 1,15 | **1,282** / 1 119 / 399 (von 1 500, inkl. D4-Bilder) | **1,260** / 998 / 326 |
| Bestes Tripel (Sites) | (1,142; 0,998), (0,998; 0,534), (0,998; 1,142), nahe der Ecke zwischen hugL und Innen | (1,230; 0,990), (1,286; 0,690), (1,342; 0,922) |

Lesart:
- Die Produktions-Bepreisung (Gitter 0,01) sieht nur 1,09. Die exakte Punkt-Tiefe ist 1,22.
- Gierige Cliquen ohne gemeinsamen Punkt tragen im Median 1,44, auch bei 10⁻² geschrumpften Kernen noch 1,16. Der Nicht-Helly-Überschuss ist also robust und liegt nicht nur in Splittern.
- 2-aus-3-Regeln mit drei Sites erfassen davon bis zu 1,28, gegenüber 1,22 für den besten Punkt.

Masse nach Wandabstand d und Neigung (Nebenprodukt für B), Neigungsklassen in 5°-Schritten von 0 bis 45°:

| d | 0–5 | 5–10 | 10–15 | 15–20 | 20–25 | 25–30 | 30–35 | 35–40 | 40–45 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| < 0,8 (Rahmen) | 5,87 | 0,80 | 0,59 | 0,74 | 0,38 | 0,65 | 0,38 | 0,41 | 0,17 |
| 0,8–1,5 (Ring) | 1,36 | 0,49 | 0,05 | 0,13 | 0 | 0,10 | 0,16 | 0,75 | 0,95 |
| ≥ 1,5 (Kern) | 0,90 | 0,29 | 0,25 | 0,12 | 0,27 | 0,16 | 0,23 | 0,48 | 0,47 |

### 3.3 A1: Pilot der Spaltengenerierung (Schritt 3)

**Werkzeug:** `tools/rulecg.py`, eine Runde je Prozess, Zustand als pkl. Varianten:
- **G:** Produktions-Pricing, Gitter 0,01.
- **P:** exakte Punkte. Gitter 10⁻³, lokal 10⁻⁴, robuste Lage.
- **PR:** 300 exakte Punkte plus bis zu 300 2-aus-3-Regeln (Tripelsuche mit lokaler Verbesserung).

Jede Variante prüft die reduzierten Kosten mit `row_sparse` des neuen Systems. Jede Regel-Bahn durchläuft Kleddamags `expand()` exakt; die Prüfung hat bisher alle Bahnen ohne Fehler bestanden.

**Unit-Test** (`tools/test_rules.py`, VERIFIZIERT im Float-Sinn): 25 zufällige Regel-Bahnen (Masken, Schwellen, (2,1,1,1) ≥ 3) passieren `expand()`. An 4 000 Zufallslagen, davon 3 891 mit feuernder Regel, stimmen `row`, `row_sparse`, eine Brute-Force-Feuerlogik und die direkte Möbius-Boxen-Auswertung des Sweeps überein: 0 Abweichungen.

**Screening.** `M_first` ist der Wert nach einem Solve auf festen Zeilen (Stütze + 25 %) und damit eine untere Schranke für das konvergierte M der Runde. NUMERISCH.

| Wurzel | Variante | neue Spalten | `M_first` | Lücke | CPU |
|---|---|---|---:|---:|---:|
| f10_c0 r.8 (Ausgang 7,16856, +0,169) | G | 244 Punkte (cov_max 1,088) | 7,1083 | +0,108 | 21 s |
| | P | 454 Punkte (Tiefe ≤ 1,2165) | 6,9917 | −0,008 | 33 s |
| | PR | 300 Punkte + 140 Regeln (beste Masse 1,4375, rc ≥ −3,50) | 6,7670 | **−0,233** | 61 s |

Zum Vergleich die Produktion an r.8: Von der Senkung auf festen Zeilen blieben nach der Separation 57 % (R1) bzw. 50 % (R2). Ob die Regel-Senkung ähnlich hält, zeigt erst die volle Runde.

| Wurzel | Variante | neue Spalten | `M_first` | Lücke |
|---|---|---|---:|---:|
| f10_c1 r.9 (Ausgang 7,25320, +0,253) | G | 200 Punkte (rc ≥ −0,56) | 7,2223 | +0,222 |
| | P | 414 Punkte | 7,1334 | +0,133 |
| | PR | 300 Punkte + 138 Regeln (rc ≥ −2,21) | 7,0174 | **+0,017** |

**Volle Runden.** Separation bis zur Konvergenz mit `run_capped` (Schrittweiten 16/4/1, keine verletzte Zeile mehr). NUMERISCH. In zeitlicher Reihenfolge:

| Wurzel | Runde | Lücke vorher | `M_first` | **M konvergiert** | **Lücke** | aktive neue Spalten | Zeilen | It. | CPU | RSS |
|---|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| f10_c0 r.8 | PR1 | +0,169 | 6,7670 | **7,002695** | **+0,0027** | 54 Punkte, 55 Regeln | 10 265 | 105 | 511 s | 1,7 GB |
| f10_c0 r.8 | P1 (Kontrolle) | +0,169 | 6,9917 | 7,128125 | +0,128 | 166 Punkte | 10 560 | 130 | 1 219 s* | 1,8 GB |
| f10_c1 r.9 | PR1 | +0,253 | 7,0174 | 7,167821 | +0,168 | 76 Punkte, 66 Regeln | 12 023 | 149 | 1 992 s* | 2,1 GB |
| f10_c0 r.13 | PR1 | +0,182 | 6,8022 | 7,057308 | +0,057 | 67 Punkte, 51 Regeln | 11 001 | 103 | 823 s* | 1,6 GB |
| f10_c0 r.14 | PR1 | +0,182 | 6,8703 | 7,059206 | +0,059 | 61 Punkte, 63 Regeln | 11 375 | 120 | 857 s* | 1,8 GB |
| f10_c1 r.9 | PR2 | +0,168 | 6,9903 | 7,092880 | +0,093 | 106 Punkte, 65 neue Regeln (126 aktiv) | 12 553 | 156 | 2 358 s* | 2,1 GB |
| f10_c0 r.14 | PR2 | +0,059 | 6,8059 | **excluded** (LP 6,93652; UB 6,97355) | **≤ −0,026** | 78 Punkte, 62 neue Regeln (108 aktiv) | 9 096 | 44 | 595 s* | 1,5 GB |
| f10_c1 r.6 | PR1 | +0,239 | 6,9725 | 7,127868 | +0,128 | 77 Punkte, 62 Regeln | 10 959 | 131 | 1 426 s* | 2,1 GB |
| f10_c0 r.13 | PR2 | +0,057 | 6,7452 | **excluded** (LP 6,92510; UB 6,95685) | **≤ −0,043** | 74 Punkte, 59 neue Regeln (112 aktiv) | 9 373 | 49 | 679 s* | 1,6 GB |
| f10_c1 r.6 | PR2 | +0,128 | 7,0165 | 7,077343 | +0,077 | 104 Punkte, 58 neue Regeln (116 aktiv) | 10 927 | 120 | 1 275 s* | 2,5 GB |
| f10_c0 r.8 | PR2 | +0,003 | 6,8050 | **excluded** (LP 6,92426; UB 6,94526) | **≤ −0,055** | 300 Punkte, 139 Regeln angeboten (101 aktiv) | 8 283 | 44 | 590 s* | 1,4 GB |
| f10_c1 r.6 | PR3 | +0,077 | 6,9674 | 7,036519 | **+0,037** | 141 Regeln angeboten (164 aktiv insgesamt) | 11 132 | 127 | 1 663 s* | 2,1 GB |
| f10_c1 r.9 | PR3 | +0,093 | 6,9984 | 7,056290 | **+0,056** | 156 Regeln angeboten (172 aktiv insgesamt) | 11 301 | 132 | 1 766 s* | 2,3 GB |

\* Die CPU-Zeit ist überhöht: Ab etwa 15:00 rechnete die Produktions-Instanz (`F/v4`) mit mehreren Workern auf demselben Mac.

**„excluded“:** `run_capped` meldet den Ausschluss nach seiner Float-Prüfung über die vollen Ketten: Σ nₖΓₖ / c·w − 1 > `CHECK_SAFETY` = 10⁻⁵. Die relativen Überschüsse betragen +2,2·10⁻⁴ (r.14), +3,6·10⁻⁴ (r.13) und +4,6·10⁻⁴ (r.8). Unabhängig davon liegt UB aus den vollen Klassenminima jeweils unter need = 7. Exakt bestätigt sind alle drei in §3.4.

**Damit schließen alle drei f10_c0-Testwurzeln (r.8, r.13, r.14) nach 2 PR-Runden an der Wurzel.** In der Produktion hatten sie 154, 1 721 bzw. 185 Knoten mit 84, 305 bzw. 105 offenen; zusammen 182 CPU-h, ohne Abschluss.

Befunde an r.8 (PR1 gegen P1):
- Von der Senkung auf festen Zeilen (0,402) hält nach der Separation 41 % (0,166). Der Gewinn ist kein Artefakt fehlender Zeilen.
- Konvergenz ist belegt: Die vollen Klassenminima zum End-w ergeben Γ₀ = 1,000000 und UB = M = 7,002695. Das LP ist also über alle Platzierungen der Kette 1/1500 optimal (Float).
- Die Kontrolle P1 mit nur exakten Punkten endet bei +0,128, nahe der Punkt-Grenze +0,140. Die Regeln bringen 0,125 zusätzlich.

**Verlauf der f10_c1-Wurzeln.** Lücke je Runde, Senkung in Klammern:

| Wurzel | vorher | PR1 | PR2 | PR3 | extrapolierter Grenzwert der Regel-CG (Formel aus ANALYSE §1.2) |
|---|---:|---:|---:|---:|---|
| r.6 | +0,239 | +0,128 (0,111) | +0,077 (0,051) | +0,037 (0,041) | q = 0,79, kaum abnehmend; Extrapolation ≈ −0,12, unzuverlässig (VERMUTUNG) |
| r.9 | +0,253 | +0,168 (0,085) | +0,093 (0,075) | +0,056 (0,037) | q = 0,49, Grenzwert ≈ **+0,021** (VERMUTUNG) |

Lesart: Auch die f10_c1-Wurzeln landen nach 3 Runden bei +0,04 bzw. +0,06, bei weiter fallender Tendenz. Das ist der Bereich, den die „neue Methode“ (CG oben + Vererbung) laut ANALYSE §1.2 billig schließt: Grenzen ≤ +0,023 schlossen dort mit 1–31 Knoten. Für den Übertrag auf Regel-CG ist das eine VERMUTUNG.

### 3.4 Exakte Prüfung der Wurzel-Ausschlüsse mit Regel-Bahnen (Prototyp des Zertifikatspfads)

**Werkzeuge** (neue Dateien in `tools/`; der kopierte Produktionscode in `code/` bleibt unverändert):

- **`export_rules.py`:** schreibt das Klassenprofil-Zertifikat im Format von `run_classprofile.export`.
  - Punkt-Bahnen: Basis-Präfix, dann die Produktions-CG-Punkte, dann die neuen Punkte, dann die Regel-Sites mit Gewicht 0.
  - Regel-Bahnen: Basis-Regeln, dann die Zusatz-Regeln. Ihre `sets` sind Site-Indizes in der Reihenfolge von `expand`, dazu `threshold`, `coefficients` bzw. `winning_masks` und das Gewicht ⌊w·10⁹⌋.
  - Klassen und Ketten wie `tbnb_certify.leaf_spec`, Kette 1/1500, 622 Intervalle je Klasse.
- **`verify_classprofile_rules.py`:** eine Kopie von `verify_classprofile.py` mit einer einzigen Änderung in `check_orbits`.
  - Bisher: Regel-Bahnen = Basis. Neu: exaktes Basis-Präfix plus `extra_threshold_orbits` = R Zusatz-Regeln mit ganzzahligen Gewichten ≥ 0.
  - Struktur und Budget der Zusatz-Regeln prüft wie bei der Basis Kleddamags `expand()`: vollständige D4-Bahn, vorhandene verschiedene Sites, absteigende Koeffizienten, k ≤ Σa, paarweise schneidende Masken.
  - Die Budget-Neuberechnung in `check_orbits` war schon generisch.
- **JS-Nachrechnung:** `code/verify_box.js` **unverändert**. Die Eingabe trägt zusätzlich `normalized_target` = `target`, wie bei `tbnb_certify`. Der JS-Prüfer liest alle Punkt- und Regel-Bahnen generisch.

**Ergebnisse** (Zustände nach PR2):

| Wurzel | Zertifikat (SHA-256) | Zusatz-Punkt-Bahnen (davon Regel-Sites) | Zusatz-Regeln (Gewicht > 0) | Budget M | Python exakt | Überschuss | JS exakt | `js_match` | Zeit Py / JS |
|---|---|---:|---:|---:|---|---:|---|---|---:|
| f10_c0 r.8 | `certs/f10_c0_r.8_PR2_cert.json` (62c0b92f…) | 1 698 (530) | 279 (101) | 119 999 997 368 | **PASS** | **54 638 459** | **PASS** | True | 155 s / – |
| f10_c0 r.13 | `certs/f10_c0_r.13_PR2_cert.json` (c2ddee2e…) | 1 757 (557) | 301 (112) | 119 999 997 376 | **PASS** | **43 010 435** | **PASS** | True | 144 s / – |
| f10_c0 r.14 | `certs/f10_c0_r.14_PR2_cert.json` (8f7850fe…) | 1 788 (588) | 292 (108) | 119 999 997 420 | **PASS** | **26 350 860** | **PASS** | True | 145 s / 329 s |

Klassenminima Γ in 10⁻⁹-Einheiten, Python und JS bitgleich:

| Wurzel | int | weitere Klassen | mid |
|---|---:|---|---:|
| r.8 | 998 142 630 | hugL 26 843 578 963, hugR 26 876 121 680 | 932 615 569 |
| r.13 | 996 878 116 | hugL 26 862 510 309, hugR 26 870 680 400 | 934 441 612 |
| r.14 | 996 330 916 | hugL 26 870 615 408 | 928 261 706 |

**Negativkontrollen** (`tools/neg_controls.py`, Python-Prüfer, am r.14-Zertifikat):

| Veränderung | erwartet | Ergebnis |
|---|---|---|
| Budget − 1 | abgelehnt | abgelehnt: `budget recomputation` |
| eine Regel mit disjunkten Gewinnmasken {s₀}, {s₁} | abgelehnt | abgelehnt: `invalid intersecting rule` (expand) |
| ein Bild einer Regel-Bahn entfernt | abgelehnt | abgelehnt: `incomplete trigger orbit` |
| eine Site eines Bildes verschoben | abgelehnt | abgelehnt: `incomplete trigger orbit` |
| alle Zusatz-Regelgewichte 0, Budget neu gerechnet | FAIL (Regeln nötig) | **FAIL**, Überschuss −1 744 532 840 |
| Original | PASS | PASS, Überschuss 26 350 860 |

Ohne die Regel-Bahnen fehlen dem Zertifikat also ≈ 1,74 Ladungseinheiten; mit ihnen bleiben +0,026.

**Stufe:** VERIFIZIERT-EXAKT in zwei unabhängigen Implementierungen, und zwar für die Aussage, dass die Wurzelfälle f10_c0 r.8, r.13 und r.14 keine Packung enthalten. Vorbehalte:
- Der Python-Prüfer ist geändert (oben beschrieben, ≈ 10 Zeilen). Er braucht ein unabhängiges Review.
- Der JS-Prüfer ist unverändert. Er prüft die Bahnen eigenständig (Vollständigkeit, Masken, Koeffizienten, Budget), aber ohne Abgleich mit dem Basis-Zertifikat. Das tut nur Python.
- Dass die Wurzelfälle die Familie f10_c0 überdecken (Eckzonen-Regel), prüft wie bisher `tbnb_certify` beim Baum-Replay.
- Die Zertifikate sind bisher Einzeldateien unter `certs/`, noch nicht im Format der Produktionsbäume.

## 4. Kandidaten B, C und D

A erreicht das Gate deutlich. Nach dem Auftrag („C erst, wenn A und B unter der Messlatte bleiben“) habe ich B, C und D deshalb nicht weiter gerechnet.

- **B (Zähl-Lemmas mit Winkel):** nicht gerechnet.
  - Vorbereitet ist das Werkzeug `tools/lemma_lp.py`. Ein 2-Klassen-LP prüft damit „höchstens k Quadrate in Region X“ global; zertifiziert würde wie bei TT14.
  - Die Dualmassen nach Wandabstand × Neigung stehen in §3.2 (r.8). Eine auffällige Häufung, die ein Lemma nahelegt, ist dort nicht zu sehen.
  - Ein Gewinn wäre nur über die Ganzzahligkeit der Zählung möglich (Rundung im Sinne von Chvátal–Gomory). Das bleibt eine Reserve für Knoten, an denen auch Regel-CG stagniert. VERMUTUNG.
- **C (Level-2, Paarmerkmale):** nur als Entwurf.
  - Level-1-Regeln fixieren nur die Mittelwerte E[n_k]. Mischungen von Packungen mit schwankenden Zählprofilen bleiben deshalb dual zulässig.
  - Zweite Momente (E[n_k²] = n_k²) könnten solche Mischungen ausschließen.
  - Das wäre der nächste Hebel, falls Regel-CG tiefer im Baum stagniert (Muster „Kind behält Elternwert“).
  - Aufwand groß: Paarvariablen bzw. Paarladungen, eine Sweep-Erweiterung auf Paare und ein neues Zertifikatsformat. Geschätzt Wochen. Derzeit nicht nötig.
- **D (geometrisches Voll-Orakel an flachen Knoten):** nicht nötig.

## 5. Empfehlung und Aufwand

**Empfehlung:** Regel-Spaltengenerierung (2-aus-3-Regeln plus exakt bepreiste Punkte) als Standard-Knotenrelaxation für den harten Kern übernehmen und das Zertifikat entsprechend erweitern. Begründung, NUMERISCH an 5 von 5 Testwurzeln:
- δ ≥ 0,12 überall.
- Alle drei f10_c0-Wurzeln schließen nach 2 Runden an der Wurzel und sind exakt bestätigt (Python + JS).
- Die f10_c1-Wurzeln stehen nach 3 Runden bei +0,037 und +0,056.

**Bestätigung aus der Fortsetzung auf s17** (§7, Stand 21:15):
- **An der Wurzel geschlossen haben bisher 12 harte Wurzeln**, jeweils nach 1–4 Regel-CG-Runden:
  - alle 6 harten f10_c0-Wurzeln sowie f10_c0 r.4 und r.12;
  - f10_c1 r.1 und r.4;
  - f7_c2 r.0;
  - f10_c2 r.0, gerechnet ganz ohne Produktions-CG.
  - 7 davon sind VERIFIZIERT-EXAKT, die übrigen werden automatisch geprüft. Bisher hat keine exakte Prüfung versagt.
- **Zum Vergleich die Produktion mit Punkt-CG:**
  - An f10_c1 r.1 hatte sie 55 Knoten und 4,2 CPU-h ohne Abschluss. Regel-CG schließt dort nach 1 Runde mit 0,49 CPU-h.
  - An r.8, r.13 und r.14 hatte sie zusammen über 180 CPU-h ohne Abschluss. Regel-CG schließt dort mit je ≈ 0,3–0,5 CPU-h.
- **Tiefe:** Je 5 von 8 Kindern schließen sofort mit vererbten Bahnen. Die mittleren Kinder stehen nach 1 Runde bei +0,006…+0,024, r.9.3 ist nach 2 Runden zu. Damit ist Risiko 1 („Übertragung in die Tiefe“) für r.6 und r.9 weitgehend ausgeräumt (NUMERISCH).
- **Grenzen:**
  - Frische Wurzeln mit großer Ausgangslücke wie f10_c2 r.2 und r.3 werden langsamer (Rundengewinn zuletzt 0,02–0,05) und müssen wohl geteilt werden.
  - Ob c = 4-Familien ohne renormiertes Pricing schließen, prüft Warteschlange q2 (f6_c4, f7_c4, f9_c4).
  - Die Wurzeln mit den größten Produktionsbäumen (f10_c1 r.5: 6 927 Knoten, 232 CPU-h; f10_c3 r.0; f11_c2 r.3; f9_c0 r.11 u. a.) laufen seit 21:12 in Warteschlange q5.

**Bausteine und Aufwand** (VERMUTUNG, gestützt auf die Prototypen in `tools/`):

| Baustein | Inhalt | Prototyp | Aufwand |
|---|---|---|---|
| Pricing | exakte Punkte (Gitter 10⁻³ → 10⁻⁴, robuste Lage) und 2-aus-3-Tripel mit lokaler Verbesserung; ≈ 20–60 s je Runde | `tools/pricing.py`, `geomlib.py` | 0,5 Tage (in `tbnb_cg` einhängen) |
| Orbitsystem mit Regeln | `ext_system` um `kind='thr'`-Bahnen erweitern; Sites auf das 1/D-Gitter, exakte D4-Bahnen, `expand()`-Prüfung | `tools/sysbuild.py`, `rule_orbits.py` | 0,5 Tage |
| Bibliotheksformat | `cg.json` → „tbnb-cg-2“ mit Regel-Bahnen; `cg_cert.check_doc`, `lib_system`, Vererbung (`INHERIT_ACTIVE` nur aktive Regeln) | – | 0,5–1 Tag |
| Export und Prüfer | `run_classprofile.export`/`tbnb_certify` um Regeln erweitern; `verify_classprofile.check_orbits`: Basis-Präfix plus Zusatz-Regeln (≈ 10 Zeilen); `verify_box.js` **unverändert** | `tools/export_rules.py`, `tools/verify_classprofile_rules.py`; an r.8, r.13 und r.14 PASS (Python = JS bitgleich), Negativkontrollen bestanden | 0,5 Tage plus ein unabhängiges Review der Prüferänderung |
| Tests | Bitgleichheit mit Regeln aus; A/B an einem harten Teilbaum mit Vererbung; alle Blätter exakt prüfen | – | 1 Tag plus ≈ 5–10 CPU-h |

**Zusammen ≈ 3–4 Arbeitstage.**

**Vorgeschlagener nächster Rechenschritt** (Stand 17:40, inzwischen ausgeführt, siehe §7): Triage aller 13 harten f10-Wurzeln mit 2–3 PR-Runden (≈ 0,3–1,2 CPU-h je Wurzel unter Last, also ≈ 10–15 CPU-h). Zu erwarten sind viele Schlüsse an der Wurzel, der Rest mit Lücke ≲ 0,1. Diesen Bereich schließt die „neue Methode“ mit Vererbung laut ANALYSE billig (VERMUTUNG).

**Nächster Schritt für die Produktion** (Stand 21:15): Die Bausteine oben einbauen. Danach die offenen Wurzeln mit Regel-CG an der Wurzel (bis ≈ 4 Runden) und Vererbung in die Kinder fahren, statt sie mit Punkt-CG zu teilen. Jeder Ausschluss wird mit Python- und JS-Prüfer bestätigt.

**Risiken und offene Punkte:**
1. **Übertragung in die Tiefe:** Ob Regel-CG plus Vererbung auch Kinder so schnell schließt, war OFFEN. Nachtrag 21:15: An r.6 und r.9 schließen je 5 von 8 Kindern sofort, die mittleren nach 1–2 Runden (§7.2, §7.3; NUMERISCH). OFFEN bleibt der Einbau in den Produktionstreiber, also Vererbung über mehrere Ebenen und `INHERIT_ACTIVE` mit Regeln.
2. **Andere Familien:** Familien mit c = 4 (Normierung gesättigt, M = need) brauchen zusätzlich das renormierte Pricing (degen). Dass Regeln dort helfen, ist nicht getestet.
3. **Exakte Ränder:** Die Float-Überschüsse der Ausschlüsse liegen bei relativ 2,2–4,6·10⁻⁴; exakt blieben 26–55·10⁶ Einheiten übrig. Das ist ausreichend, aber knapp. Die Produktionsschwelle `CHECK_SAFETY` = 10⁻⁵ hat sich bewährt.
4. **Prüferänderung:** Sie ist klein, braucht aber ein unabhängiges Review. Der JS-Prüfer ist bereits eine unabhängige zweite Implementierung und unverändert.
5. **Pricing:** Bisher nur 2-aus-3-Vorlagen, ≈ 135–155 Regeln je Runde. Weitere Vorlagen (3-aus-5, (2,1,1,1) ≥ 3, Intersecting-Familien) sind ungetestet; sie könnten die Zahl der Runden weiter senken.
6. **Speicher und CPU:** 1,4–2,5 GB RSS je Lauf, 10–40 min CPU je Runde unter Last. Das ist pro Knoten teurer als Punkt-CG, aber die Bäume werden viel kleiner.

## 6. Dateien (alle unter `F/schranke/`)

- **`tools/`:**
  - `restore_root.py` (Rekonstruktion), `dualdiag.py` und `geomlib.py` (A0-Diagnose);
  - `pricing.py` (exakte Punkte, 2-aus-3-Tripel), `rule_orbits.py` (exakte Regel-Bahnen, `expand()`-Prüfung), `sysbuild.py` (Orbitsystem mit Regeln), `rulecg.py` (eine CG-Runde: G/P/PR, Screening, RSS-Wächter);
  - `test_rules.py` (Unit-Test), `export_rules.py`, `verify_classprofile_rules.py`, `neg_controls.py`;
  - `lemma_lp.py` (B, vorbereitet), `screen_root.sh`;
  - ab §7: `child_init.py` (Kinder mit Vererbung, I0), `fresh_root.py` (Basis-LP ohne Produktions-CG), `triage*.sh`, `children*.sh`, `rounds_b.sh` (Ketten; `*_b.sh` = Bash für s17), `cert_batch.sh`, `auto_cert.sh`/`auto_cert2.sh` (automatische exakte Prüfung), `budget_guard.sh` (CPU-Budget auf s17);
  - UI (§8): `ui_export.py` (Laufverzeichnisse, Ledger, `driver.log`), `ui_status.py` und `ui_status_loop.sh` (laufende Jobs), `ui_sync.sh` (Abgleich mit s17).
- **`ui/`:** Kopie der Familien-UI (Port 8818) mit den Ergänzungen aus §8.
- **`ui_runs/schranke/`:** Ergebnisse im UI-Format.
- **`logs_s17/`:** Kopien der s17-Logs.
- **`state/`:** Zustände `<fam>_<id>_{s0,PR1,PR2,PR3,P1}.pkl` mit Zeilen, Dualen, Gewichten, Punkt- und Regel-Bahnen (nativ, exakt).
- **`runs/`:** `diag_*.json`.
- **`logs/`:** alle Läufe, mit `/usr/bin/time -l`.
- **`certs/`:** Zertifikate, Python- und JS-Ergebnisse.
- **`code/`:** unveränderte Kopie von `code_adapt`.
- **`data/`:** Kopien der Testwurzeln.

## 7. Fortsetzung ab 17:50: Triage der übrigen harten Wurzeln und Tiefen-Test

**Fragen:**
1. Schließen auch die übrigen 8 harten f10-Wurzeln mit Regel-CG an der Wurzel oder nahe daran?
2. Wenn eine Wurzel nicht an der Wurzel schließt: Schließen ihre Kinder mit vererbten Bahnen schnell? Das ist das Risiko „Übertragung in die Tiefe“ aus §5.

**Werkzeuge:**
- `tools/triage.sh`: je Wurzel Rekonstruktion, dann PR1–PR3, Abbruch bei Ausschluss.
- `tools/children.sh` mit `tools/child_init.py`:
  - Die Kinder bildet die Produktionsregel `tbnb.split_children_tied`.
  - Die aktiven Punkt- und Regel-Bahnen des Elternknotens werden vererbt (wie `INHERIT_ACTIVE`).
  - Die Elternzeilen werden auf die Kindklassen abgebildet, dann wird bis zur Konvergenz separiert (I0, nur Vererbung).
  - Offene Kinder bekommen bis zu 2 PR-Runden.

### 7.0 Rechner ab 19:00: s17

Ab 19:00 hast du mir s17 (46.225.114.164, Alias `s17`) allein zugewiesen, mit einem Budget von bis zu 300 CPU-h.

- **Host-Key:** Der Server war neu aufgesetzt und hatte deshalb einen neuen Host-Key. Du hast den Fingerprint SHA256:bjqHpJGVwuIxxZlpCuFNcwsrOtZELKa+eVdQWWBgIJk bestätigt; ich habe danach nur den alten `known_hosts`-Eintrag ersetzt.
- **Ausstattung:** 16 Kerne, 61 GB RAM, Ubuntu 26.04.
- **Installiert, mit deiner Freigabe:** python3-venv, python3-pip und nodejs (v22) aus dem Ubuntu-Archiv. In `/root/schranke/.venv` dieselben Paketversionen wie auf dem Mac: numpy 2.5.3, scipy 1.18.1, numba 0.67.0, llvmlite 0.49.0, highspy 1.15.1; nur Python ist 3.14 statt 3.12.
- **Kopiert:** Code, Werkzeuge, Daten, Zustände, Zertifikate und Kleddamags `global_src` plus `certificate.json` (SHA-256 280af3d4…, identisch) nach `/root/schranke`.
- **Reproduktion auf s17:**
  - Unit-Test identisch (Budget 272; 3 891 feuernd; 0 Abweichungen).
  - r.8 rekonstruiert mit M = 7,168559685895, Abweichung zur Produktion 6,6·10⁻¹²; 105 s CPU.
  - r.14-Zertifikat exakt: Python PASS und JS PASS mit Überschuss 26 350 860, Klassenminima identisch.
- **Betrieb:**
  - Job-Warteschlangen über `xargs -P`, Skripte `tools/*_b.sh` (Bash).
  - Bis zu 14 + 4 Ketten parallel, `nice -n 5`, RSS-Wächter bei 4,5 GB je Prozess.
  - Die Mac-Läufe habe ich beendet (eigene PIDs); der Mac rechnet für diese Arbeit nicht mehr.

### 7.1 Triage der übrigen harten Wurzeln (Stand 21:15; laufend aktuell in §7.7)

Je Wurzel wird zuerst rekonstruiert, dann folgen bis zu 3 PR-Runden (f10_c0) bzw. 4 (f10_c1), mit Abbruch bei Ausschluss. „Punkt-CG“ ist die letzte Lücke der Produktion. NUMERISCH; Zertifikate in §7.4.

| Wurzel | need | Punkt-CG | PR1 | PR2 | PR3 | Stand | CPU (Runden) |
|---|---:|---:|---:|---:|---:|---|---:|
| f10_c0 r.7 | 7 | +0,112 | +0,001 | **ausgeschlossen**, −0,078 (UB 6,942) | – | **zu, exakt PASS** (Überschuss 58 330 819) | 0,79 h |
| f10_c0 r.10 | 7 | +0,126 | +0,031 | **ausgeschlossen**, −0,064 (UB 6,965) | – | **zu, exakt PASS** (35 415 909) | 0,78 h |
| f10_c0 r.11 | 7 | +0,180 | +0,057 | **ausgeschlossen**, −0,050 (UB 6,977) | – | **zu, exakt PASS** (23 052 777) | 0,68 h |
| f10_c0 r.4 (G?) | 7 | +0,110 | **ausgeschlossen**, −0,027 (UB 6,975) | – | – | **zu, exakt PASS** (24 568 964) | 0,25 h |
| f10_c0 r.12 (G?) | 7 | +0,129 | +0,019 | **ausgeschlossen**, −0,072 (UB 6,955) | – | zu; exakte Prüfung ausstehend | 0,74 h |
| f10_c1 r.1 (C) | 8 | +0,075 | **ausgeschlossen**, −0,047 (UB 7,976) | – | – | zu; exakte Prüfung ausstehend | 0,49 h |
| f10_c1 r.2 | 7 | +0,170 | +0,069 | +0,009 | läuft | offen | 1,08 h |
| f10_c1 r.3 | 7 | +0,208 | +0,108 | +0,046 | läuft | offen | 0,84 h |
| f10_c1 r.4 | 8 | +0,123 | +0,003 | **ausgeschlossen**, −0,041 (UB 7,974) | – | zu; exakte Prüfung ausstehend | 1,03 h |
| f10_c1 r.7 | 7 | +0,220 | +0,111 | läuft | | offen | 0,72 h |
| f10_c1 r.8 | 7 | +0,251 | +0,162 | +0,082 | +0,044 | offen; PR4 läuft | 1,94 h |
| f10_c1 r.6 (§7.3) | 7 | +0,239 | +0,128 | +0,077 | +0,037 | PR4 läuft (Zwischenwert +0,010) | 1,21 h (Mac) |
| f10_c1 r.9 (§7.2) | 7 | +0,253 | +0,168 | +0,093 | +0,056 | PR4 läuft (Zwischenwert +0,019) | 1,70 h (Mac) |
| f7_c2 r.0 (G?) | 10 | +0,069 | **ausgeschlossen**, −0,044 (UB 9,978) | – | – | zu; exakte Prüfung ausstehend | 0,45 h |

Befunde:
- **Alle 6 harten f10_c0-Wurzeln schließen an der Wurzel**, jeweils nach 2 PR-Runden: r.7, r.8, r.10, r.11, r.13 und r.14. Die Produktion hatte dort zusammen über 200 CPU-h ohne Abschluss gerechnet.
- In f10_c1 senkt PR1 die Lücke überall um 0,10–0,12, so wie an r.6 und r.9. f10_c1 r.4 steht nach PR1 bei +0,003.
- Die UB aus den vollen Klassenminima trifft M in allen konvergierten Runden auf ≤ 10⁻⁸.
- **Alle 4 Wurzeln der Warteschlange q4 schließen an der Wurzel**, 3 davon schon nach 1 PR-Runde. Darunter ist f10_c1 r.1, an der die Produktion mit Punkt-CG 55 Knoten offen hatte (Grenze +0,071).
- **Ab 20:16 zusätzlich in Arbeit** (Warteschlange q4, bis zu 4 PR-Runden, RSS-Grenze 8 GB). Das sind die übrigen offenen Wurzeln der Klassen C und G? außerhalb der Endspiele:
  - f10_c1 r.1 (C): need 8. In der Produktion `v4 testset` stand die Lücke nach 4 Runden bei +0,075, die Grenze bei +0,071; 55 Knoten, davon 24 offen.
  - f10_c0 r.4 und r.12 (G?): Lücke +0,110 bzw. +0,129; Daten aus `s17_save`.
  - f7_c2 r.0 (G?): need 10, Lücke nach 3 Runden +0,069.
  - Die Produktionsdaten (lib, rows, Knoten- und Ergebniszeilen) habe ich nach `data/` kopiert und nur gelesen.

### 7.2 Tiefen-Test an f10_c1 r.9

Grundlage ist der Zustand nach PR3 (Lücke +0,056). Geteilt wird wie in der Produktion an der Wurzel: Ring/Kern-Teilung der int-Klasse bei R = 3/2, `split` = (0, a, 3/2). Kind k hat k int-Quadrate im Ring [4/5, T−4/5] × [4/5, 3/2] und 7 − k im Kern [3/2, T−3/2]². need ist die größte Klassenzahl. NUMERISCH; I0 heißt: nur vererbte Bahnen, bis zur Konvergenz separiert.

| Kind | Klassen (Ring/Kern), need | vererbt (Punkte/Regeln) | I0: Status, Lücke (UB) | PR1 | PR2 | CPU |
|---|---|---|---|---|---|---:|
| r.9.7 | ring 7, core 0; 7 | 431 / 172 | **excluded**, −0,248 (UB 6,847, Überschuss 1,3·10⁻³) | – | – | 339 s (Mac) |
| r.9.6 | ring 6, core 1; 6 (mid) | 431 / 172 | not_excluded, +0,014 (UB = M) | **excluded**, −0,027 (UB 5,994, Überschuss 4,6·10⁻⁵) | – | 1 482 + 719 s (Mac) |
| r.9.5 | ring 5, core 2; 6 | 431 / 172 | not_excluded, +0,050 (UB = M) | +0,014 (UB = M) | läuft | 1 984 + 1 527 s |
| r.9.4 | ring 4, core 3; 6 | 431 / 172 | not_excluded, +0,059 (UB = M) | +0,024 (UB = M) | läuft | 1 126 + 1 717 s |
| r.9.3 | ring 3, core 4; 6 | 431 / 172 | not_excluded, +0,056 (UB = M) | +0,017 (UB = M) | läuft | 1 766 + 1 585 s |
| r.9.2 | ring 2, core 5; 6 | 431 / 172 | **excluded**, −0,075 (UB 5,948, Überschuss 2,4·10⁻³) | – | – | 1 197 s |
| r.9.1 | ring 1, core 6; 6 | 431 / 172 | **excluded**, −9,13 (UB 2,086) | – | – | 489 s |
| r.9.0 | ring 0, core 7; 7 | 431 / 172 | **excluded**, −1,436 (UB 5,761) | – | – | 176 s |

- r.9.3 brach im ersten Versuch am RSS-Wächter ab (4,79 GB > 4,5 GB). Mit einer Grenze von 8 GB lief es durch; die maximale RSS war 5,1 GB.

### 7.3 Tiefen-Test an f10_c1 r.6

Grundlage ist der Zustand nach PR3 (Lücke +0,037). Teilung wie bei r.9: (0, a, 3/2). NUMERISCH, gerechnet auf s17.

| Kind | Klassen (Ring/Kern), need | vererbt (Punkte/Regeln) | I0: Status, Lücke (UB) | PR1 | PR2 | CPU |
|---|---|---|---|---|---|---:|
| r.6.7 | ring 7, core 0; 7 | 405 / 164 | **excluded**, −0,270 (UB 6,802) | – | – | 374 s |
| r.6.6 | ring 6, core 1; 6 | 405 / 164 | **excluded**, −0,005 (UB 5,995, Überschuss 4,1·10⁻⁵) | – | – | 1 429 s |
| r.6.5 | ring 5, core 2; 6 | 405 / 164 | not_excluded, +0,031 (UB = M) | **+0,006** (UB = M) | läuft | 1 576 + 1 681 s |
| r.6.4 | ring 4, core 3; 6 | 405 / 164 | not_excluded, +0,039 (UB = M) | +0,015 (UB = M) | läuft | 923 + 1 995 s |
| r.6.3 | ring 3, core 4; 6 | 405 / 164 | not_excluded, +0,035 (UB = M) | läuft | | 1 722 s |
| r.6.2 | ring 2, core 5; 6 | 405 / 164 | **excluded**, −0,079 (UB 5,945, Überschuss 4,6·10⁻⁴) | – | – | 1 078 s |
| r.6.1 | ring 1, core 6; 6 | 405 / 164 | **excluded**, −9,48 (UB 1,078) | – | – | 531 s |
| r.6.0 | ring 0, core 7; 7 | 405 / 164 | **excluded**, −1,544 (UB 6,013) | – | – | 158 s |

Befunde des Tiefen-Tests (NUMERISCH, Stand 20:45):
- **Je 5 von 8 Kindern schließen sofort:** bei r.6 alle fünf mit vererbten Bahnen allein (I0), bei r.9 vier mit I0 und r.9.6 nach 1 PR-Runde. Die Randfälle k = 0, 1 und 7 (fast alles im Kern bzw. alles im Ring) fallen weit unter need (−0,25 bis −9,5). k = 2 und k = 6 schließen knapper (−0,005 bis −0,079).
- **Die drei mittleren Kinder** (Ring 3–5) erben die Lücke des Elternknotens fast unverändert: +0,031…+0,039 bei r.6, +0,050…+0,059 bei r.9. Das passt zum BEWIESENEN Befund, dass Kinder den Elternwert behalten.
  - Sie brauchen eigene Runden. Die erste Runde senkt die Lücke um 0,025–0,039: r.6.5 auf +0,006, r.6.4 auf +0,015, r.9.5 auf +0,014, r.9.3 auf +0,017, r.9.4 auf +0,024. Die zweite Runde läuft bei allen fünf.
- Parallel laufen an beiden Wurzeln die Runden PR4–PR6. Schließt die Wurzel selbst, sind die Kinder überflüssig.

### 7.4 Exakte Prüfungen (Stand 20:45; laufend aktuell in §7.7)

Weg wie in §3.4: Export mit Regel-Bahnen, dann der geänderte Python-Prüfer, dann der **unveränderte** JS-Prüfer, dann der Abgleich. „bitgleich“ heißt: Status, Überschuss, alle Klassenminima und der SHA-256 der Eingabe stimmen überein.

| Zustand | Profil | Python | JS | Überschuss (Einheiten) | Stufe |
|---|---|---|---|---:|---|
| f10_c0 r.8 PR2 | int7 mid6 hugL1 hugR3 | PASS | PASS, bitgleich | 54 638 459 | VERIFIZIERT-EXAKT |
| f10_c0 r.13 PR2 | int7 mid6 hugL3 hugR1 | PASS | PASS, bitgleich | 43 010 435 | VERIFIZIERT-EXAKT |
| f10_c0 r.14 PR2 | int7 mid6 hugL4 | PASS | PASS, bitgleich | 26 350 860 | VERIFIZIERT-EXAKT |
| f10_c1 r.6.7 I0 | [1, 1, 2, 6, 7] | PASS | PASS, bitgleich | 196 064 350 | VERIFIZIERT-EXAKT |
| f10_c1 r.9.0 I0 | [1, 3, 6, 7] | PASS | PASS, bitgleich | 1 196 402 180 | VERIFIZIERT-EXAKT |
| f10_c1 r.9.1 I0 | [1, 3, 6, 1, 6] | PASS | PASS, bitgleich | 3 730 090 353 | VERIFIZIERT-EXAKT |
| f10_c0 r.7 PR2 | [7, 1, 2, 7] | PASS | PASS, bitgleich | 58 330 819 | VERIFIZIERT-EXAKT |
| f10_c0 r.10 PR2 | [7, 2, 1, 7] | PASS | PASS, bitgleich | 35 415 909 | VERIFIZIERT-EXAKT |
| f10_c0 r.11 PR2 | [7, 2, 2, 6] | PASS | PASS, bitgleich | 23 052 777 | VERIFIZIERT-EXAKT |
| f10_c1 r.6.0 I0 | [1, 1, 2, 6, 7] | PASS | PASS, bitgleich | 895 266 987 | VERIFIZIERT-EXAKT |
| f10_c1 r.9.2 I0 | [1, 3, 6, 2, 5] | PASS | PASS, bitgleich | 52 476 372 | VERIFIZIERT-EXAKT |
| f10_c1 r.6.1, r.6.2, r.9.6 | | PASS | läuft | | Python exakt; JS offen |
| f10_c1 r.6.6, r.9.7; f10_c0 r.4; f10_c1 r.4; f10_c2 r.0 | | läuft bzw. in Warteschlange | | | NUMERISCH bis zur Prüfung |

- Seit 20:09 prüft `tools/auto_cert2.sh` bis zu 3 Zustände parallel. Eine Sperre `certs/<Zustand>.lock` verhindert doppelte Läufe. Der serielle `auto_cert.sh` beendet nach seiner laufenden Liste (`STOP_AUTOCERT`).
- Gültigkeit der Kinder-Zertifikate: Ein Kind-Zertifikat schließt nur sein Kind. Eine Wurzel gilt erst als zu, wenn alle Kinder exakt geschlossen sind und die Teilung selbst die Produktionsregel `split_children_tied` ist. Das ist für r.6 und r.9 noch OFFEN.

### 7.5 Stichprobe in anderen Familien (frisch, ohne Produktions-CG)

`FRESH=1`: Die Wurzel wird ohne die Punkt-CG der Produktion aufgebaut (`tools/fresh_root.py`, nur Basis-LP), danach kommen bis zu 4 PR-Runden. Damit lässt sich prüfen, ob Regel-CG auch dort trägt, wo noch keine Produktions-CG gelaufen ist. NUMERISCH.

| Wurzel | need | Basis-LP | PR1 | PR2 | PR3 | PR4 | CPU (Runden) |
|---|---:|---:|---:|---:|---:|---:|---:|
| f10_c2 r.0 | 8 | +0,441 | +0,160 | +0,079 | +0,034 | **ausgeschlossen**, −0,009 (UB 7,991) | 1,29 h |
| f10_c2 r.2 | 7 | +0,436 | +0,330 | +0,186 | +0,135 | +0,114 | 1,12 h |
| f10_c2 r.3 | 7 | +0,514 | +0,326 | +0,218 | +0,170 | läuft | 0,86 h |
| f11_c2 r.2 | 7 | +0,459 | +0,296 | läuft | | | 0,13 h |

- f10_c2 r.0 schließt **ohne jede Produktions-CG** nach 4 PR-Runden an der Wurzel. Die Produktion stand dort mit Punkt-CG bei M = 8,258, also +0,258.
- f10_c2 r.2 verlangsamt sich deutlich: Die Gewinne der Runden sind 0,106, 0,144, 0,051 und 0,021. Die Lücke ist noch +0,114; die Wurzel wird wohl geteilt werden müssen (VERMUTUNG).
- f11_c2 r.1 läuft; in der Warteschlange stehen f11_c3 r.0, f9_c3 r.0/r.2, f9_c4 r.0, f7_c3 r.0, f7_c4 r.0, f6_c4 r.0 und f9_c2 r.0.

**Ab 21:12: die größten Produktionsbäume** (Warteschlange q5; frisch, bis zu 5 PR-Runden, RSS-Grenze 8 GB, 5 parallel). Ausgewählt sind die offenen U-Wurzeln mit den meisten Produktionsknoten außerhalb der Endspiele, soweit sie nicht schon in q2 stehen:

| Wurzel | Klassen | Produktion: Knoten (offen), CPU-h | Lücke der Produktion an der Wurzel |
|---|---|---|---:|
| f10_c1 r.5 | int 7, corner 1, hugL 1, hugR 1, mid 7 | 6 927 (175), 232 | +0,251 |
| f10_c3 r.0 | int 7, corner 3, mid 7 | 1 494 (43), 65 | +0,276 |
| f11_c2 r.3 | int 6, corner 2, hugL 1, mid 8 | 1 022 (30), 36 | +0,102 |
| f9_c0 r.11 | int 8, hugL 2, hugR 2, mid 5 | 520 (82), 30 | +0,099 |
| f11_c0 r.11 / r.10 | int 6, hugL 2, hugR 2 bzw. 1, mid 7 bzw. 8 | 96 (68) bzw. 68 (46), ≈ 1 | +0,402 / +0,386 |
| f7_c3 r.1 | int 10, corner 3, hugR 1, mid 3 | 75 (42), 2,7 | +0,239 |
| f11_c2 r.0 | int 6, corner 2, mid 9 | 49 (21), 0,6 | +0,088 |
| f10_c2 r.1 / r.4 / r.5 | int 7, corner 2, … | 33 / 25 / 25, je ≈ 0,2 | +0,27 … +0,33 |

- In der q2-Warteschlange stehen bereits f9_c3 r.0 (1 507 Knoten), f9_c4 r.0 (1 572), f7_c4 r.0 (2 104), f6_c4 r.0 (784) und f7_c3 r.0 (499).
- Die Daten (Knoten- und Ergebniszeilen, Warmzeilen, `root.json`) kopiert `tools/make_fresh_data.py` aus den Produktionsverzeichnissen, nur lesend: `prod_mac` für f10_c1, der local-results-Klon für f10_c3, f9_c0 und f11_c0, `s17_save` für f11_c2, f7_c3 und f10_c2.
- Die Produktionswerte stammen aus der UI (Stand 21:10).

### 7.6 Verbrauch und Wächter

- **Stand 20:11:** s17 hat 16,6 CPU-h verbraucht (user + nice + system aus `/proc/stat` seit Boot, einschließlich Installation), der Mac ≈ 7,5 CPU-h. Zusammen sind das ≈ 24 von 300 CPU-h.
- **Stand 20:41:** s17 24,6 CPU-h, Mac ≈ 7,6 CPU-h, zusammen ≈ 33 von 300 CPU-h. s17 ist mit Last 25 auf 16 Kernen überbucht; die Jobs laufen dadurch langsamer (CPU ≈ 55 % der Wandzeit), der Durchsatz bleibt gleich.
- **Hinweis zu /tmp:** Um 20:43 hatte ich versehentlich zwei kleine Größenlisten unter `/tmp/claude-501/` angelegt. Ich habe sie sofort gelöscht; Hilfsdateien liegen jetzt in `F/schranke/tmp/`.
- Auf s17 läuft `tools/budget_guard.sh` mit einer Grenze von 255 CPU-h:
  - Er protokolliert alle 5 Minuten nach `logs/budget_guard.log`.
  - An der Grenze legt er `STOP_QUEUES` an und beendet die beiden eigenen xargs-Warteschlangen (PIDs 5210 und 6291, eingetragen in `pids_queues.txt`).
  - Laufende Jobs rechnen danach zu Ende, höchstens ≈ 1 h bei 16 Kernen. Damit bleibt der Gesamtverbrauch unter 300 CPU-h.

<!-- AUTO-STAND:BEGIN (tools/result_tables.py, nicht von Hand ändern) -->

### 7.7 Gesamtübersicht (automatisch erzeugt, Stand 04.10.2026, 18:10)

Erzeugt von `tools/result_tables.py` aus `state/`, `certs/` und dem Laufstatus. Lücke = M − need im Float-LP (NUMERISCH). „exakt PASS/PASS“: geänderter Python-Prüfer und unveränderter JS-Prüfer bitgleich (VERIFIZIERT-EXAKT), in Klammern der exakte Überschuss in Einheiten. CPU: Prozess-CPU aller Schritte am Knoten (Rekonstruktion bzw. Basis-LP und Runden, aus den RESULT-Zeilen der Logs, sonst Wandzeit), ohne Prüfungen.

**Summe:** 0 Knoten ausgeschlossen, davon 0 exakt bestätigt; 0 offen; 0,0 CPU-h in den Knoten.

| Familie | Knoten | Klassen | need | Start | Runden (Lücke danach) | Stand | exakt | CPU |
|---|---|---|---:|---:|---|---|---|---:|

<!-- AUTO-STAND:END -->

## 8. Ablage der Ergebnisse im Format der Familien-UI (ab 19:35)

Auf deinen Wunsch liegen alle Ergebnisse auch im Format der UI von http://127.0.0.1:8817 (`F/v4/ui/server.py`):

- **`tools/ui_export.py`** schreibt aus den Zuständen in `state/` je Familie ein tbnb-Laufverzeichnis `ui_runs/schranke/tbnb_<fam>/` mit `root.json` (Produktions-`root.json` inklusive `case_rule.profile`) und `events.jsonl`.
  - Knoten: `r` und `r.k` mit Klassen; Kinder `r.k.j` nach der Produktionsteilung Ring/Kern.
  - Ergebnisse: `status` (`excluded_lp` | `split`), `M`, `need`, `cg_gaps`, `cg_limit`/`cg_q`, `cg_rounds`, `lp_status`, `cpu`, `width`, `split`.
  - `cg_gaps` beginnt mit der Produktionsfolge der Punkt-CG und endet mit den Lücken nach meinen Regel-CG-Runden. Dazu kommen `method`, `prod_gaps` und `schranke_rounds` mit den Einzelwerten je Runde (`M_first`, UB, Regeln, Punkte, CPU).
  - Nicht ausgeschlossene Knoten tragen `split` = (0, a, 3/2) und offene Kinder. Die UI zeigt sie deshalb korrekt als „offen“ und nicht als „zu“.
- **Zertifikate:** `ui_runs/schranke/ledger.jsonl` mit Einträgen `cert` (Python exakt) und `js` (JS exakt), wie `v4/ledger.jsonl`.
- **Anzeige:** Die UI auf 8817 liest nur ihre fest eingetragenen Quellen. `F/v4` gehört der Produktions-Instanz; dort ändere ich nichts.
  - Ich habe deshalb eine Kopie der UI auf **http://127.0.0.1:8818** gestartet (`ui/server.py`, Diff zum Original: 3 Stellen). Sie liest alle bisherigen Quellen und zusätzlich `F/schranke/ui_runs/*/*` samt Ledger.
  - Für 8817 reicht dieselbe Ergänzung von 3 Zeilen in `F/v4/ui/server.py`; das wäre Sache der Produktions-Instanz.
- **Automatik:**
  - Auf dem Mac holt `tools/ui_sync.sh` alle 10 Minuten Zustände, Zertifikate und Logs von s17 und erzeugt `ui_runs` neu.
  - Auf s17 prüft `tools/auto_cert.sh` alle 10 Minuten neue Ausschlüsse exakt (`cert_batch.sh`: Export, Python, JS, Abgleich).
  - Stopp über die Dateien `STOP_UISYNC` bzw. `STOP_AUTOCERT`.
- **Darstellung** (ab 19:50, nur in der Kopie auf 8818): Wurzelfälle, die meine Quelle schließt, erscheinen im Familienraster grün **genetzt** (Kreuzschraffur mit grünem Rand) statt vollgrün.
  - Dazu gehören ein Legendeneintrag „zu durch Regel-CG (F/schranke)“, die Markierung „Regel-CG“ in der Fallliste, genetzte Statuspunkte für ausgeschlossene Knoten in Bäumen aus meiner Quelle und in der Summenzeile die Zahl der so geschlossenen Fälle.
  - Umsetzung: In `ui/server.py` liefert `overview()` je Wurzelfall `schr` und `schr_closed`, `tree()` liefert `schr`. In `ui/index.html` kommen die CSS-Klassen `.net` und `.netbadge` dazu.
- **Laufende Arbeit sichtbar** (ab 20:05, nur in der Kopie auf 8818):
  - Auf dem Mac liest `tools/ui_status_loop.sh` jede Minute per `ssh s17 ps` die laufenden Prozesse aus. `tools/ui_status.py` ordnet sie Knoten zu und schreibt `ui_runs/schranke/status.json`.
    - Die Zuordnung: `rulecg.py` → „Regel-CG PRk“; `child_init.py` → „Kind I0 (vererbte Bahnen)“; `restore_root.py` → „Rekonstruktion“; `fresh_root.py` → „Basis-LP (frisch)“; Export und Prüfer → „Zertifizierung“.
  - `ui/server.py` übernimmt diese Einträge in „Läuft gerade“, solange `status.json` jünger als 3 Minuten ist.
    - Der Treiber heißt dort „schranke (s17)“, mit Zahl der Jobs und freiem Speicher.
    - Die Kacheln der betroffenen Wurzelfälle pulsieren orange wie bei der Produktion.
    - Die Tabelle zeigt je Job den Knoten, den Schritt und die Laufzeit; darunter steht die laufende Zertifizierung.
  - `tools/ui_export.py` schreibt zusätzlich `ui_runs/schranke/driver.log` mit je einer `RES`-Zeile pro Runde und einer `CERT`-Zeile pro exakter Prüfung. Die UI zeigt das unter „Letzte Ergebnisse“.
  - Die Knoten-Links sind in der Kopie im Dunkelmodus hell gefärbt (`--link`), weil sie vorher kaum lesbar waren.
  - Stopp über die Datei `STOP_UISTATUS`.
- **Korrektur 20:20 (Darstellung offener Kinder):**
  - Fehler: Nicht ausgeschlossene Kinder wie r.9.3–r.9.5 bekamen bis dahin eine Ergebniszeile `split` ohne Enkel. Die UI zählt aber jeden Knoten mit Ergebniszeile als erledigt. Dadurch erschienen f10_c1 r.6 und r.9 etwa 20 Minuten lang fälschlich als „zu“ und genetzt.
  - Behebung: Solche Kinder stehen jetzt ohne Ergebniszeile in `events.jsonl` und zählen damit in jeder UI-Fassung als offen. Ihr Zwischenstand (M, Lücke, Schritte, CPU) steht im Knotenfeld `schranke`.
  - Die Kopie auf 8818 zeigt diesen Zwischenstand im Baum als „offen (Zwischenstand Regel-CG)“ mit Lücke und in der Knotenansicht.
  - Ebenfalls korrigiert: Die CPU je Runde wird jetzt aus `t_price + t_first + t_lp` bzw. aus der RESULT-Zeile des Kind-Logs übernommen; vorher fehlte sie in der UI.

## 9. Abarbeitung von `v4/docs/verfuegbare_wurzelfaelle.json` (ab 21:37)

**Auftrag (21:37):** die 110 Wurzelfälle der Liste abarbeiten. Laut Liste sind alle offen, unvermessen (U), keine Endspiele und liegen außerhalb meiner bisherigen Pipeline.
- Dafür stehen zur Verfügung: der ganze Mac, ein zweiter Server 204.168.253.23 (im Folgenden **s18**) und s17.
- Das Budget ist auf 1000 CPU-h erhöht.

### 9.1 Vorgehen

- **s18:** 32 Kerne, 122 GB RAM, Ubuntu 26.04.1.
  - Eingerichtet wie s17: python3-venv, python3-pip und nodejs aus dem Ubuntu-Archiv, dazu dieselben Paketversionen im venv.
  - Den Host-Key habe ich beim ersten Kontakt übernommen: ED25519, SHA256:87DL5zw0JMGyDrQjvXf3SKetmYhZxe2Fs+/vfLOoOGw.
  - Reproduktion: Der Unit-Test ist identisch (Budget 272, 3 891 feuernd, 0 Abweichungen). r.8 wird mit M = 7,168559685895 rekonstruiert, Abweichung 6,6·10⁻¹² wie auf s17.
- **Daten:** `tools/prep_list.py` nimmt je Wurzelfall die Quelle, die die UI anzeigt. `make_fresh_data.py` kopiert daraus nur lesend die Knoten- und Ergebniszeilen, die Warmzeilen und `root.json`.
  - 106 von 110 Fällen hatten Daten.
  - Für f8_c3 (3 Fälle) und f8_c4 (1 Fall) gab es keine. Dort habe ich `root.json` mit dem unveränderten `code/make_tied_roots.py` erzeugt; das Ergebnis ist bytegleich mit `v4/runs/rootgen`.
- **Baumtreiber `tools/tree_driver.py`**, einer je Wurzelfall. Die Produktionsregeln folgen `tbnb._evaluate`; neu ist nur die Spaltengenerierung mit Regeln.
  - **Vorprüfung** (`tools/node_ops.py`):
    - „empty“ exakt mit `bnb_certify.empty_class`;
    - Quadrant-Reduktion „q“ wie `tbnb.quadrant_split`;
    - sonst ein LP.
  - **LP:** An der Wurzel das Basis-LP (`fresh_root`). Sonst `tools/node_init.py` (I0) mit den aktiven Punkt- und Regel-Bahnen und den Zeilen des nächsten Vorfahren mit LP.
  - **Regel-CG-Runden:**
    - an der Wurzel bis zu 6; ab Runde 2 Abbruch, wenn eine Runde weniger als 0,015 bringt;
    - sonst bis zu 3; Abbruch, wenn eine Runde weniger als 0,01 bringt.
    - **Seit 02.10., 00:10 an der Wurzel bis zu 10 Runden.** Anlass war f8_c4 r.0: Die 6. Runde brachte noch 0,025, die Lücke lag bei +0,006, und die Grenze erzwang eine Teilung in 10 Kinder. Eine weitere Wurzelrunde kostet ≈ 20–40 CPU-min, eine Teilung ein Vielfaches.
    - Die Stagnationsregel ist unverändert. Alle Treiber auf s17 und s18 wurden dafür neu gestartet (Fortsetzung, ohne Doppelrechnung).
    - **Seit 01:15 zusätzlich:** Eine Runde mit Gewinn unter der Schwelle beendet die Runden nicht, wenn die Restlücke kleiner als das 1,5-Fache dieses Gewinns ist. Bei geometrischer Abnahme schließt der Knoten dann voraussichtlich in 1–2 Runden.
      - Anlass: Mehrere Wurzeln wurden mit Restlücken von +0,013 bzw. +0,024 in 7–10 Kinder geteilt, obwohl die letzte Runde noch etwa so viel gebracht hatte.
  - **Teilung** wie in der Produktion: `annulus_split`; bei degeneriertem oder stagnierendem M `geometric_split`; sonst `choose_split_tied` mit der fraktionalen Dualmasse.
  - **Gleichzeitigkeit:** bis zu 4 Knoten je Baum (s18) bzw. 3 (s17, Mac). Die Rechenplätze je Rechner werden per Dateisperre vergeben: s18 28, s17 vorerst 4 (steigt, wenn die alten Warteschlangen leer sind), Mac 5.
  - Vorhandene Zustände werden übernommen; ein Abbruch kostet daher nur den laufenden Schritt.
  - **Fehler und Behebung (02.10., 00:40):**
    - Fehler: Die Prüfung „läuft dieser Schritt schon?“ (`tree_driver.inflight`) verglich bei der Knoten-Initialisierung nur Skript und Familie, nicht den Knoten. Parallel initialisierte Kinder derselben Familie warteten deshalb aufeinander und meldeten danach „node_init ohne Ergebnis“.
    - Betroffen waren 4 Kinder auf s17 (f11_c2 r.2.0/r.2.1, f8_c4 r.0.1/r.0.8.0). Es wurde nichts falsch gerechnet und nichts doppelt, die Knoten standen nur auf „Fehler“.
    - Behebung: Der Schlüssel ist jetzt knotengenau (`step_key`: Skript + Knoten-Id bzw. Eingangszustand). Liefert ein abgewarteter Schritt kein Ergebnis, rechnet der Treiber ihn selbst. Fehlerhafte Knoten werden beim Neustart höchstens zweimal erneut versucht.
    - Alle Treiber wurden neu gestartet; die 4 Kinder rechnen wieder.
- **Exakte Prüfung:**
  - Blätter prüft `auto_cert2.sh` auf dem jeweiligen Rechner (Export, Python, JS). Neu ist, dass auch an der Wurzel im Basis-LP ausgeschlossene Zustände (`s0`) geprüft werden.
  - Bäume prüft `tools/tree_certify.py`. Erst wenn alle folgenden Prüfungen bestehen, zählt ein Wurzelfall als **exakt geschlossen** (PASS):
    - `tbnb_certify.replay`, unverändert und exakt: Fallliste gegen die Regel, jede Teilung exakt;
    - leere Blätter exakt;
    - für jedes ausgeschlossene Blatt Python- und JS-PASS mit bitgleichen Klassenminima;
    - die Klassen des Blattzertifikats stimmen exakt mit den Knotenklassen überein.
- **Welche Prüfprogramme gelten?** (Nachtrag 22:30, auf deine Frage)
  - Unverändert sind:
    - der Produktions-Python-Prüfer `code/verify_classprofile.py`, md5-gleich mit `v4/code/verify_classprofile.py`;
    - der JS-Prüfer `verify_box.js`;
    - `tbnb_certify.replay` für die Baumstruktur.
  - Für Blätter **mit Regel-Bahnen** braucht Python die geänderte Kopie `tools/verify_classprofile_rules.py` (26 Diff-Zeilen).
    - Geändert ist nur `check_orbits`: Es nimmt nach dem exakten Basis-Präfix weitere Schwellen-Bahnen an, mit ganzzahligen Gewichten ≥ 0.
    - Deren Gültigkeit prüft derselbe Aufruf von Kleddamags `expand()`, den auch das Original auf alle Regeln anwendet. Die Budget-Nachrechnung ist identisch.
    - Jedes dieser Blätter geht zusätzlich durch den unveränderten JS-Prüfer. Python und JS müssen bitgleich übereinstimmen.
    - Die Python-Änderung braucht vor einer Übernahme in die Produktion ein unabhängiges Review (§5).
  - Für Blätter **ohne Zusatz-Regeln** läuft ab jetzt automatisch auch der unveränderte Produktionsprüfer (`certs/<…>_verify_orig.json`); `tree_certify` zählt sie als `orig_python_pass`.
    - Erster Fall: f6_c2 r.2, im Basis-LP ausgeschlossen. Original-Prüfer PASS, Überschuss 9 432 511.
  - Die Punkt-CG ist nicht weggefallen. Jede Runde „PR“ fügt exakt bepreiste Punkt-Bahnen (bis 300) **und** 2-aus-3-Regeln (bis 300) hinzu.
    - Ersetzt ist nur die Gitter-Bepreisung der Produktion (h ≈ 0,01) durch die exakte.
    - Die Regeln braucht es, weil Punkte allein an den harten Wurzeln sättigen. An r.8 kam die Kontrolle nur mit Punkten auf +0,128, mit Regeln auf +0,003 (§3.3).
- **Budget:** Die Wächter auf s17 (400 CPU-h) und s18 (450 CPU-h) legen `STOP_TREES` und `STOP_QUEUES` an. Den Mac-Verbrauch zähle ich über die Logs mit.
- **Verteilung:**
  - s18: 76 Fälle (f7_c1, f7_c2, f7_c3, f8_c0, f8_c1, f8_c2, f9_c0, f9_c1, f9_c2, f11_c0);
  - s17: 18 Fälle (f8_c3, f8_c4, f9_c3, f10_c3, f11_c1, f11_c2);
  - Mac: 16 Fälle (f6_c1, f6_c2, f6_c3, f7_c0).
  - **Umverteilung 23:40:** s17 war mit 7 Plätzen neben den harten Wurzeln der Engpass. 9 seiner Fälle, die noch keinen laufenden Schritt hatten, liefen ab dann auf s18: f10_c3 r.2, f11_c1 r.1/r.2/r.3/r.5/r.7/r.8, f9_c3 r.1, f11_c2 r.5.
    - Auf s17 habe ich ihre Treiber beendet (eigene PIDs) und die Baumdateien gelöscht.
    - Drei vorhandene Basis-LP-Zustände (s0) habe ich nach s18 kopiert.
  - **Ab 02:30: geteilte Bäume von s17 nach s18.** s17 ist mit 7 geteilten Bäumen (je bis zu 3 Kinder parallel) ausgelastet; s18 hat etwa 10 freie Kerne.
    - `tools/migrate_tree.sh` erledigt das je Baum: Treiber auf s17 beenden; warten, bis kein Schritt des Baums mehr läuft; Baumdatei, Zustände und Logs kopieren; auf s17 austragen; auf s18 mit bis zu 6 Kindern parallel fortsetzen.
    - Als Erstes zieht f10_c2 r.2 um.
- **Anzeige:** Die UI-Kopie auf 8818 zeigt die Bäume in voller Tiefe. Laufende Schritte erscheinen für alle drei Rechner, mit dem Rechner in eckigen Klammern. Das Baumzertifikat steht in der Spalte „Zertifikat“, sobald ein Baum PASS ist.

### 9.3 Umnormierung entarteter Knoten (SAT_FIX, eingeschaltet 22:45)

**Auftrag (22:30, deine Vorlage):** Exakt entartete Knoten werden umnormiert statt blind geteilt. Alles andere bleibt bitgleich.

**Problem:**
- Sitzt die Normierungsklasse an ihrer Zählgrenze, ist ein Zählvektor immer zulässig. Das betrifft Eckstücke bei Eckenzahl 4 und Hug-Stücke bei voll belegten Eckzonen.
- Dann gilt M ≤ need unabhängig von den Spalten (degen §1, BEWIESEN). Lücke und Duale sind blind; Punkt- und Regel-Spalten helfen nicht.
- Vorher wurde ein solcher Knoten nach `DEGEN_TOL` geometrisch geteilt.

**Umsetzung:**
- **`tools/renorm.py`:**
  - `sat_target`, `is_corner` und `norm_key` sind wörtlich aus `v4/code/v4rules.py` und `v4/code/tbnb.py` übernommen. Beide Dateien habe ich nur gelesen (md5 d634e9a2… und e8769f34…).
  - Das zweite LP nutzt dasselbe Spaltensystem (Basis plus die Punkt- und Regel-Bahnen des Zustands), dieselben Zeilen, dieselbe Kette und dieselbe Kappe. Die Zielklasse ist LP-Klasse 0; gelöst wird bis zur Konvergenz.
  - Übernommen wird es nur bei excluded oder not_excluded. Sonst bleibt der alte Zustand.
  - Neuer Zustand `state/<fam>_<id>_N0.pkl`, in dem beide Normierungen stehen.
- **`tools/tree_driver.py`:**
  - Ist ein Knoten nach seinem LP-Schritt (s0 oder I0) nicht ausgeschlossen und gilt |M − need| < 10⁻⁶, kommt die Umnormierung.
  - Danach laufen die PR-Runden auf N0, also auf informativen Dualen. Es folgt der Ausschluss oder die Teilung mit `choose_split_tied` auf den umnormierten Dualen.
- **`tools/node_ops.py`:**
  - Nach einer Umnormierung wird geometrisch nur noch geteilt, wenn auch das umnormierte LP exakt entartet ist (10⁻⁶).
  - Der STAGNANT-Vergleich entfällt, wenn der Knoten oder sein Elternknoten umnormiert ist und sich ihre Normierungsklassen unterscheiden. Das ist die Regel aus v4.
  - Bei Knoten ohne Umnormierung ist alles unverändert.
- **Anzeige:** Die UI zeigt am Knoten „Renorm lp“; das Ergebnisfeld `renorm` enthält Klasse, M und need vorher und nachher. `auto_cert2.sh` prüft auch N0-Zustände.
- **Gültigkeit unverändert:** Ausgeschlossen wird nur über den True-Check und das normierungsfreie Blattzertifikat. `tree_certify` prüft jede Teilung und jedes Blatt exakt.

**A/B-Test** am Kopf aus `v4/runs/testset_h3/f10_c0_head`, dort Wurzel r (= r.13.5.1.0.5.3.5), gerechnet auf s18:

| Schritt | Normierung | M | Lücke | CPU |
|---|---|---:|---:|---:|
| Basis-LP (A, altes Verhalten) | hugL (n = 3) | 3,000000 | −9·10⁻¹⁶: exakt entartet, blind | 14 s |
| Umnormierung (B) | int.ring.x0.t0 (n = 3), gesättigt {hugL, hugR} | 3,27824 | **+0,278** | 303 s |
| B + 1 Regel-CG-Runde (300 Punkte, 149 Regeln) | int.ring.x0.t0 | 3,06637 | **+0,066** | 454 s |
| B + 2. Runde | int.ring.x0.t0 | 2,95794 | **ausgeschlossen**, −0,042 (UB 2,967) | 598 s |

- Zielklasse, gesättigte Gruppe und Normierungsschlüssel (`fd53ce7a9c359c7f`) stimmen mit deinem v4-Lauf überein.
- Dort lag die Lücke bei +0,024 bzw. +0,015 nach CG, allerdings mit den geerbten Spalten. Hier startet der Kopf nur mit den Basisspalten.
- **Der Kopf schließt nach der Umnormierung und 2 Runden an seiner Wurzel**, mit zusammen 0,38 CPU-h (NUMERISCH; die exakte Prüfung macht `auto_cert2` auf s18).
  - Zum Vergleich v4 mit SAT_FIX: 9 Knoten, 5,3 CPU-h.
  - Die Produktion ohne Fix: 1 440 Knoten, 116,6 CPU-h, 147 offen.
- Der Testanteil (Basis-LP, Umnormierung, 1 Runde) lag bei ≈ 0,2 CPU-h, also unter der Grenze von 2 CPU-h. Die zweite Runde kam zur Information dazu.

**Einschalten (22:45):**
- Alle Treiber auf s18, s17 und dem Mac wurden mit dem neuen Code neu gestartet und setzen bei ihren Zwischenständen fort.
- Noch laufende Schritte der alten Treiber werden nicht doppelt gerechnet (`tree_driver.inflight` wartet auf sie).
- `tools/slot_ramp.py` gibt die Plätze erst frei, wenn diese verwaisten Schritte fertig sind.
- Die laufenden Wurzel-Runden blieben unberührt.

### 9.4 Neue Planung für die restlichen Wurzelfälle der übrigen Familien (Auftrag 02.10., ≈ 10:25)

**Bestand laut UI (10:26):**
- 190 Wurzelfälle sind zu.
- 3 sind Burns-Fälle (§10).
- 16 sind offen, alle in meinen Bäumen: f9_c2 r.3, f9_c3 r.0/r.1/r.2, f9_c4 r.0, f10_c2 r.2/r.3/r.4/r.5, f10_c3 r.0/r.1/r.2, f11_c2 r.2/r.4/r.5, f11_c3 r.0. Alle haben Eckquadrate (c ≥ 2).
- Außerhalb meiner Bäume ist kein Wurzelfall mehr offen.
- Die 16 Bäume haben zusammen ≈ 230 CPU-h verbraucht. Ihre Wurzellücken stehen nach 10 Runden bei +0,09 … +0,19; in den Bäumen sind ≈ 400 Knoten offen.

**Befunde:**
1. **Programmfehler** `rulecg.py`: Endete ein LP am Iterations- oder Zeitbudget (Status `budget`), hatte der Zustand mehr Zeilen als Duale, und die nächste Runde brach mit einem Indexfehler ab.
   - Betroffen war die Wurzel f9_c2 r.3 (nach PR9 bei +0,006).
   - Behebung wie in tbnb: Zeilen ohne Dual nur per Zufallsauswahl. Die Wurzel rechnet wieder.
2. **Wo die Rechenzeit verpufft** (Auswertung aller ≈ 1 100 Kindknoten aller Bäume, NUMERISCH):

   | Lücke nach I0 | geschlossen (nach Runden) | geteilt |
   |---|---:|---:|
   | < 0 | 40 (+ 436 sofort) | 107 |
   | 0 … 0,02 | 132 | 216 |
   | 0,02 … 0,05 | 26 | 51 |
   | 0,05 … 0,08 | 3 | 35 |
   | 0,08 … 0,12 | 1 | 24 |
   | > 0,12 | 0 | 20 |

   Ab einer Startlücke von 0,05 schlossen die Runden 4 von 83 Knoten, im Mittel nach 1,8 Runden.

**Maßnahmen (seit 10:28):**
- Kindknoten mit Startlücke ≥ 0,05 werden sofort geteilt (`NODE_MAXGAP`). Wurzeln und Knoten mit kleinerer Lücke rechnen ihre Runden wie bisher.
- Je Baum laufen bis zu 6 Knoten parallel (vorher 3–4). Die Knotengrenze liegt bei 5 000 (vorher 400).
- Plätze: s17 15 (vorher 13), s18 24.
- Alle 16 Treiber sind neu gestartet und setzen bei den Zwischenständen fort; nichts wird doppelt gerechnet.
- **Budget (Korrektur 10:31):** Verbraucht sind ≈ 650 von 1000 CPU-h (s17 242,6, s18 372,5, Mac ≈ 35); die früher genannten ≈ 480 waren der Stand von 06:45. Es bleiben ≈ 350 CPU-h.
  - Wächter: s18 von 450 auf 540 angehoben, s17 bleibt bei 400. Die Summe der Server bleibt damit bei 940, zusammen mit dem Mac unter 1000.
  - Verteilung: Burns Stufe 2 (≈ 10 h) und die exakten Prüfungen haben Vorrang.
  - Bei den 16 Bäumen gehen die Plätze zuerst an die mit kleiner Front, die bald ganz schließen: f9_c2 r.3 (Wurzel bei +0,006), f10_c2 r.3/r.4/r.5, f11_c3 r.0.
  - Bäume, deren Front weiter wächst statt zu schrumpfen, halte ich an, bevor das Budget endet. Hochrechnung bei Faktor 2 auf die offenen Knoten: ≈ 175 CPU-h für alle 16 (VERMUTUNG).
- **Alle Kerne (Auftrag 10:34):**
  - Die Drosselung der großen Bäume ist aufgehoben; alle Bäume rechnen wieder mit bis zu 6 Knoten parallel.
  - Plätze: s17 16 (ansteigend über `slot_ramp`), s18 26. Dazu kommen die Prüfprozesse (s17 3, s18 10), alle Kerne sind ausgelastet.
  - Der Mac bleibt bei 4 Plätzen, weil fremde Lean- und Python-Jobs ihn schon auslasten (Last ≈ 95).
- **Vorfall s17 (10:35):** 48 Rechenschritte liefen auf 16 Kernen, frei waren nur noch 3 GB RAM.
  - Ursache: Meine `restart_some.sh`-Neustarts hatten keine Platz-Rampe. Die verwaisten Schritte der beendeten Treiber rechneten weiter, und die neuen Treiber starteten zusätzliche.
  - Maßnahme: Alle eigenen Schritte unter 15 Minuten Laufzeit beendet (43; verloren ≈ 5–8 CPU-h). Danach alle 49 s17-Treiber mit Rampe neu gestartet; die betroffenen Knoten werden erneut versucht.
  - Künftig starte ich Treiber nur noch mit Rampe neu.
- **Nachtrag zur Ablage:** Um 10:28 hat die automatische Tabellen-Erneuerung (`result_tables.py`) diesen Abschnitt beim Zurückschreiben überschrieben. Sie hatte RESULT.md vor meiner Änderung gelesen und danach geschrieben. Jetzt nehmen sie und alle Hand-Änderungen dieselbe Dateisperre (`RESULT.md.lock`, `tools/result_edit.py`); der Abschnitt ist neu geschrieben.

### 9.5 Fokus auf die 16 Nicht-Burns-Wurzeln: Betrieb, Einzelanalyse, neue Rundenpolitik (02.10., ab 11:43)

**Auftrag:** Fokus auf die offenen Wurzeln außerhalb von Burns, Probleme wie den Stillstand von f9_c2 r.3 selbst erkennen; Wurzeln, die nach großem Aufwand nicht schließen, einzeln analysieren (Beispiel f10_c3 r.2); dieselbe Prüfung für alle Wurzeln.

**Betrieb (11:43–12:11):**
- s17: Die 116 Burns-Treiber BAND/OUT sind angehalten (115 Treiber, 9 laufende Schritte beendet). Mein Beendigungsmuster war zu breit und traf auch zwei kurze `node_init`-Schritte von f10_c3 r.1. Diese werden wiederholt; verloren sind Minuten.
- **Platzregler** `tools/slot_gov.py` je Rechner (ersetzt `slot_ramp.py`):
  - zählt alle Rechenschritte samt verwaister und der Prüfläufe;
  - lässt höchstens so viele laufen, wie es Kerne gibt (s17 16, s18 31);
  - bedient zuerst die Prio-Plätze der Wurzelbäume; Burns erhält auf s18 mindestens 4 Plätze;
  - Speicherschutz: keine neuen Schritte bei weniger als 6 GB (s17) bzw. 8 GB (s18) freiem RAM.
  - Erster Entwurf: Der Regler hielt freie Sperren selbst fest. Er verlor jeden Wettlauf gegen die wartenden Treiber-Threads.
  - Jetzt: Steuerung über Fenster (`NSLOTS`/`NPRIO`), dazu ein Einfriermodus für Treiber-Neustarts.
  - Zwei Neustarts auf s17 liefen noch mit dem alten Regler und starteten 16 bzw. 14 Schritte zu viel. Diese habe ich nach weniger als 2 Minuten Laufzeit beendet (zusammen < 1 CPU-h); sie werden nach 5 Minuten wiederholt.
- **Baumtreiber:**
  - Fehlerknoten werden noch im Lauf wiederholt (nach 5 Minuten, höchstens 2-mal).
  - Die Zahl der Prio-Plätze kommt aus `slots/NPRIO`.
- **Wächter** `tools/root_watch.py` (je Rechner alle 10 Minuten):
  - startet tote Treiber neu;
  - meldet Fehler ohne weitere Wiederholung, Knoten ohne Teilung, Schritte über der Zeitschwelle, Stillstand > 3 h, Divergenz, Speichermangel und je 25 CPU-h Aufwand ohne Schluss.
- s18: Prüfläufe mit 4 statt 10 parallelen Jobs; die 5 Wurzeltreiber haben jetzt 30 Prio-Plätze.

**Einzelanalyse f10_c3 r.2** (`tools/tree_analyze.py`, Stand 12:00, alle Werte NUMERISCH):
- **Aufbau:**
  - Klassen: int 7, corner 3, hugL 1, mid 6.
  - Wurzel nach 6 Runden bei +0,187. Danach Ringteilung der 7 int-Quadrate in 8 Kinder; 3 schlossen sofort.
  - r.2.3, r.2.4, r.2.5 (je ≈ +0,18) wurden nochmals ringgeteilt: Die meisten Kinder fielen sofort weg (bis −146), je ein schweres Kind blieb.
  - r.2.6 → r.2.6.0 (Quadrant-Reduktion): I0 +0,119, nach 3 Runden +0,0485.
  - Teilbaum r.2.6.0.1: 218 Knoten, 29 offen.
- **Konvergenz:** gegeben. Die größte Endlücke je Tiefe fällt stetig: 0,049 (Tiefe 3), 0,039, 0,034, 0,029, 0,025, 0,020, 0,016, 0,014, 0,010 (Tiefe 11). Tiefe 12 ist ganz ausgeschlossen. Pro Ebene verliert die Lücke ≈ 0,006–0,009.
- **Teilungen:** Eine Median-Teilung erzeugt im Mittel 3,4 Kinder: 37 % schließen sofort, 16 % nach Runden, 31 % werden weiter geteilt, 16 % sind offen.
- **Aufwand:** 34 CPU-h für 210 ausgewertete Knoten, im Mittel 9,7 min je Knoten (I0 3,3 min, Runde 6–11 min).
- **Rest:** 4 flache Knoten sind noch unbewertet: r.2.3.4, r.2.4.3, r.2.5.2 und r.2.7, Elternlücke 0,175–0,193. Dazu 5 Geschwister r.2.6.0.2…6 bei Elternlücke 0,049. Sie bestimmen den Restaufwand.

**Rundenpolitik: Fehler in meiner Maßnahme von 10:28** (Auswertung aller 16 Bäume, NUMERISCH):
- Die Regel `NODE_MAXGAP` (Kindknoten ab Startlücke 0,05 sofort teilen) stützte sich auf das falsche Maß. Gezählt hatte ich, wie oft Runden einen Knoten *schließen*. Entscheidend ist aber, wie stark sie die *Lücke senken*, denn die Teilbaumgröße wächst exponentiell mit der Lücke.
- Anpassung an 89 vollständig aufgelöste Teilbäume: ln(Größe) ≈ 1,52 + 42,3 · Lücke. Das ist etwa Faktor 1,5 je 0,01; für Lücken über 0,05 ist es nur eine Extrapolation.

  | Startlücke | Knoten mit Runden | durch Runden geschlossen | Gewinn 1. Runde | Gewinn der letzten Runde vor der Teilung |
  |---|---:|---:|---:|---:|
  | 0 … 0,01 | 113 | 65 % | 0,0029 | 0,0024 |
  | 0,01 … 0,02 | 59 | 34 % | 0,0085 | 0,0045 |
  | 0,02 … 0,03 | 46 | 28 % | 0,0088 | 0,0056 |
  | 0,03 … 0,05 | 34 | 18 % | 0,010 | 0,007 |
  | 0,05 … 0,10 | 49 | 4 von 49 | 0,0115 | Gesamtgewinn im Mittel 0,022 |
  | 0,10 … 0,15 | 14 | 0 | 0,011 | Gesamtgewinn im Mittel 0,020 |

- Eine Runde kostet 6–11 CPU-min. Eine Teilungsebene kostet 3,4 Kinder × ≈ 10 min und senkt die Lücke nur um ≈ 0,007.
- Beispiel: f10_c3 r.2.6.0 sank in 3 Runden von +0,119 auf +0,0485. Ohne diese Runden wäre der Teilbaum nach der Anpassung etwa 20-mal größer (VERMUTUNG).
- **Neu seit 12:11:**
  - Kindknoten rechnen weitere Runden, solange die erwartete Einsparung S(g) · (1 − e^(−42,3 · 0,6 · Gewinn)) die Kosten der letzten Runde in Knoten-Äquivalenten (CPU / 10 min) übersteigt (`--adaptive`, `worth_round`). Das entspricht bei Lücke 0,01 etwa 0,004 Mindestgewinn, bei 0,05 etwa 0,001.
  - Höchstens 10 Runden je Knoten. Die Sofort-Teilung ist abgeschaltet (`--node_maxgap 1.0`).
  - Knoten bis Tiefe 4 werden zuerst gerechnet (`--shallow_first 4`), damit die flachen schweren Knoten früh bewertet sind.
  - Wurzeln (Tiefe 1) bleiben unverändert.
  - Bisher betroffen waren 11 Knoten (f10_c2 r.4: 7, r.5: 3, r.3: 1), die seit 10:28 ohne Runden geteilt wurden.

**Prüfung aller 16 Wurzeln** (`tools/roots_report.py`, Stand 12:08):
- Keine Stagnation: In keinem Baum haben die letzten 3 Vorfahren eines offenen Knotens zusammen weniger als 0,006 verloren.
- Damit kein Hinweis auf eine echte Packung; auch der Kettenbeobachter (§11) hat nicht angeschlagen.
- Der „Rest“ ist eine grobe Schätzung (VERMUTUNG): Teilbaum-Anpassung auf die erwartete Startlücke der offenen Knoten. Über Lücke 0,05 ist sie extrapoliert und eher zu hoch, weil Ring- und Quadrantteilungen dort viele Kinder sofort schließen.

  | Wurzel | Wurzellücke | Knoten | offen | CPU-h (Logs) | Tiefe bis | größte erwartete offene Lücke | Rest ≈ Knoten |
  |---|---:|---:|---:|---:|---:|---|---:|
  | f9_c2 r.3 | +0,006 | 11 | 6 | 7,6 | 3 | −0,006 | 27 |
  | f11_c3 r.0 | +0,024 | 50 | 6 | 10,9 | 6 | +0,012 | 40 |
  | f11_c2 r.2 | +0,095 | 66 | 25 | 11,6 | 7 | +0,018 | 170 |
  | f10_c2 r.2 | +0,057 | 155 | 38 | 51,3 | 9 | +0,009 | 190 |
  | f10_c2 r.3 | +0,071 | 24 | 5 | 11,1 | 4 | +0,073 | 220 |
  | f11_c2 r.5 | +0,101 | 137 | 44 | 36,2 | 10 | +0,047 | 770 |
  | f11_c2 r.4 | +0,104 | 56 | 29 | 9,6 | 6 | +0,092 | 1 070 |
  | f9_c3 r.0 | +0,093 | 76 | 37 | 17,5 | 9 | +0,082 | 1 120 |
  | f9_c3 r.1 | +0,076 | 147 | 57 | 33,3 | 12 | +0,058 | 1 230 |
  | f9_c3 r.2 | +0,100 | 49 | 23 | 10,2 | 6 | +0,091 | 1 840 |
  | f10_c2 r.4 | +0,112 | 90 | 46 | 17,6 | 6 | +0,102 | 2 060 |
  | f10_c3 r.0 | +0,130 | 63 | 35 | 13,1 | 6 | +0,119 | 2 660 |
  | f10_c2 r.5 | +0,119 | 30 | 10 | 7,6 | 4 | +0,113 | 2 720 |
  | f9_c4 r.0 | +0,120 | 74 | 35 | 8,9 | 7 | +0,114 | 4 750 |
  | f10_c3 r.1 | +0,178 | 80 | 41 | 8,4 | 7 | +0,173 | (20 700) |
  | f10_c3 r.2 | +0,187 | 255 | 38 | 34,1 | 12 | +0,181 | (28 000) |

- **Folgerungen:**
  - Die schweren Wurzeln haben eine gemeinsame Ursache: flache, noch unbewertete Kinder mit großer Lücke. Bei den f10_c3-Wurzeln ist das das jeweils schwere Kind der Ringteilungen.
  - Die neue Rundenpolitik setzt genau dort an. Die Restwerte in Klammern sind reine Extrapolation; belastbar werden sie erst, wenn diese Knoten bewertet sind.
  - Lastausgleich ab 12:11: Die drei schweren Bäume f10_c3 r.1, f9_c4 r.0 und f10_c2 r.5 ziehen von s17 (16 Kerne) nach s18 (31 Kerne) um, sobald ihre laufenden Schritte fertig sind (`tools/migrate_root.sh`).
  - Danach liegen je 8 Bäume auf s17 und s18.


**Nachtrag 13:22:**
- Die drei Umzüge nach s18 sind fertig. Sie laufen nun bei den Zwischenständen weiter: f10_c3 r.1 mit 69 Zuständen, f9_c4 r.0 mit 69, f10_c2 r.5 mit 28.
- Je 8 Wurzelbäume liegen jetzt auf s17 und s18. Die Orphan-Schritte der Neustarts sind abgebaut; s17 hat Last ≈ 18 auf 16 Kernen, s18 ≈ 34 auf 32.
- Zwei der vier „harten“ flachen Knoten fielen schon bei I0 weg: f10_c3 r.2.7 bei −0,203 und r.1.7 bei −0,199. Die Hochrechnung für Lücken über 0,05 war also, wie erwartet, zu pessimistisch.
- Die übrigen harten Knoten gewinnen je Runde 0,006–0,015; eine Runde kostet 10–25 min LP-Zeit (NUMERISCH):

  | Knoten | I0 | PR1 | PR2 |
  |---|---:|---:|---:|
  | f10_c3 r.2.3.4 | +0,159 | +0,144 | +0,133 |
  | f10_c3 r.2.4.3 | +0,184 | +0,176 | +0,168 |
  | f10_c3 r.1.3.4 | +0,152 | +0,146 | +0,138 |
  | f10_c3 r.1.4.3 | +0,177 | +0,171 | +0,166 |

- Nach dem Teilbaum-Modell spart jede dieser Runden Hunderte Knoten. Deshalb sind jetzt bis zu 20 Runden je Knoten erlaubt (`--node_rounds 20`, alle 16 Treiber mit Einfrieren neu gestartet); die Kosten-Nutzen-Regel bricht weiterhin ab, wenn die Gewinne zu klein werden.
- f9_c2 r.3: Die Wurzel kam in 9 Runden von +0,481 auf +0,006. Von den Kindern sind 6 ausgeschlossen, r.3.4 (+0,004) und r.3.6 (+0,002) rechnen Runden.
- r.3.5: Das I0-LP läuft am Zeitbudget (Simplex-Zeitgrenze 1 200 s, dann IPM; 27 570 Zeilen aus der großen PR9-Wurzel). Es endet spätestens nach 2 h am Budget, der Wächter hat es als langen Schritt gemeldet.

**Nachtrag 13:28 – Fast-Packung in den harten Knoten von f10_c3 r.1/r.2:**
- Methode: e3-Zensus (`tools/census_node.py`, 40 s je Knoten) auf den zehn härtesten flachen Knoten aller Bäume.
- **Ergebnis:** In allen sechs harten Knoten von f10_c3 r.1 und r.2 (r.2.3.4, r.2.4.3, r.2.5.2, r.1.3.4, r.1.4.3, r.1.5) liegt dieselbe Konfiguration.
  - Seite L = 4,703488, also **L − T = 0,0280**.
  - VERIFIZIERT-EXAKT mit `nearpack.exact_verify` in Bruchrechnung: Klassenzugehörigkeit (Box und Neigung), Wände, disjunkte Innere.
  - Das ist eine exakte obere Schranke für das kleinste L dieser Knoten. Kein Gegenbeispiel, denn L > T.
- **Herkunft:** eine verformte Burns-Konfiguration der Saat f11_c3 (Burns-Schatten: L − T = 0,0023; 6 Innen-, 3 Eck-, 8 Seitenquadrate).
  - Ein Seitenquadrat liegt in der Innenklasse (f10_c3: int 7, mid 6, hugL 1, corner 3).
  - Lagen weichen ≤ 0,06 ab, Neigungen um 5,2°.
- **Deutung:** Die Burns-Familie reicht über die Klassengrenze in f10_c3 r.1 und r.2 hinein. Das erklärt die zähen Lücken von 0,13–0,18 an diesen Knoten (VERMUTUNG).
- **Übrige harte Knoten:** Dort liegen die nächsten gefundenen Konfigurationen weiter weg (FLOAT-Suche, exakt geprüft):

  | Knoten | L − T |
  |---|---:|
  | f10_c3 r.0.5 | 0,076 |
  | f9_c4 r.0.5.3.1 | 0,086 |
  | f10_c2 r.5.4.3 | 0,102 |
  | f10_c2 r.4.4.3 | 0,102 |

- **Kettenbeobachter** (verdächtige Ketten der 16 Bäume, 102 Knoten): Mindestwerte von L − T

  | Baum | min L − T |
  |---|---:|
  | f11_c3 r.0 | 0,033 |
  | f11_c2 r.2 | 0,067 |
  | f11_c2 r.4 | 0,081 |
  | f10_c2 r.2 | 0,102 |
  | f10_c3 r.2 | 0,152 |
  | f9_c3 r.1 | 0,179 |

  Kein Alarm.
- **Pilot ab 13:27:** In f10_c3 r.2.5.2 wird das Fenster um das Mitglied ausgefräst (`--carve r.2.5.2`; `member_step` und `carve_step` wie in den Burns-Ästen, ohne SEMI/g10-Blätter).
  - Jeder Schnitt ist eine gewöhnliche gebundene Teilung.
  - Erster Schnitt: Eckklasse x = 0,487, 4 Kinder.
  - Vergleich: r.2.4.3 und r.2.3.4 rechnen ohne Fräsen weiter (adaptive Runden).

**Nachtrag 14:03 – Betrieb:**
- **Veralteter Treiber:** f10_c2 r.2 auf s18 lief noch mit dem Treiber von 02:30 (ohne `--prio`).
  - Ursache: `restart_some.sh` beendet die PID aus `pids_trees.txt`. Für diesen Baum stand dort eine falsche. Der neue Treiber kam deshalb nicht an die Baumsperre und endete sofort.
  - Folge: Ohne Prio-Plätze bekam der Baum nur das allgemeine Fenster (Burns-Anteil) und rechnete seit 13:17 keinen Schritt mehr.
  - Behebung: 14:00 ersetzt.
  - Neu im Wächter: Er vergleicht die Optionen jedes laufenden Treibers mit `data/root_trees.json` und ersetzt abweichende Treiber selbst (Einfrieren, eindeutig zugeordnete PID, Neustart). Alle 16 Treiber stimmen jetzt mit der Konfiguration überein.
- **Fräs-Pilot r.2.5.2:**
  - 13:39: Zensus L − T = 0,028; erster Schnitt [Ecke, x, 0,487], Fensterkind 0 von 4.
  - Zweiter Schnitt [Ecke, x, 0,810], Fensterkind 1 von 2.
  - Die weiteren Kinder warteten auf freie Worker des Baums, weil lange Rundenfolgen ihn auslasten. Deshalb bekommen f10_c3 r.1 und r.2 ab 14:02 10 statt 6 parallele Knoten.

**Nachtrag 14:53 – f9_c2 r.3 („geht nicht zu“, Hinweis des Nutzers):**
- **Stand:** Die Wurzel kam in 9 Runden von +0,481 auf +0,006; ihre letzte Runde (PR9) endete am Zeitbudget.
  - 9 von 10 Kindern sind ausgeschlossen: r.3.0–r.3.3, r.3.7.0 und r.3.8 schon bei I0, r.3.4 und r.3.6 nach je einer Runde.
  - Offen ist nur **r.3.5** (int.ring 5, int.core 3).
- **Ursache:**
  - node_init übernimmt alle Platzierungen des Vorfahren als Warmzeilen, hier 26 868 aus dem am Budget gestoppten PR9.
  - Für r.3.5 lief jede Simplex-Lösung ins 1 200-s-Limit und wich auf IPM aus. In 2:55 h (10 150 CPU-s) kamen nur 4 Schnittebenen-Iterationen zustande.
  - Ergebnis: Status `budget` bei +0,0063, nicht konvergiert. Danach wartete der Knoten auf einen Platz für die nächste Runde aus diesem Zustand.
  - Zum Vergleich: Die Geschwister r.3.4 und r.3.6 brauchten mit denselben Zeilen 58 Iterationen in 76 min.
- **Maßnahme:**
  - Neue Option `node_init --warm support`: Warmzeilen sind nur die Stützzeilen des Vorfahren (Dual > 10⁻⁶·max) plus 10 % zufällige übrige. Fehlende Zeilen holen die Schnittebenen nach.
  - Treiberoption `--warm`, für f9_c2 r.3 gesetzt.
  - Der alte I0-Zustand liegt als `state/f9_c2_r.3.5_I0_budget.pkl` daneben.
  - Neues I0 seit 14:52, außerhalb der Platzvergabe vorgezogen (s18 hat 32 Kerne bei Kappe 31). Der Treiber wartet auf diesen Schritt.
- **Betrieb:**
  - Bei diesem Neustart startete der Wächter parallel einen Treiber mit der alten Konfiguration. Die Baumsperre wies ihn ab, er endete von selbst.
  - Neu: `slots/WATCH_PAUSE` lässt den Wächter bei manuellen Eingriffen nur beobachten.

**Nachtrag 15:29 – schlanker Warmstart für alle Bäume:**
- **f9_c2 r.3.5:** Mit `--warm support` (5 228 statt 26 868 Warmzeilen) ist das I0 nach 57 Iterationen in 21 min konvergiert, bei 1,5 statt 6,9 GB. Vorher kam es in 2:55 h nur auf 4 Iterationen.
  - Lücke +0,00637 (M = UB = 6,006373). Seit 15:15 rechnet die Runde PR1.
  - Neue Treiberoption `--urgent 1`: ein eigener Dringlichkeitsplatz außerhalb der Fenster, für Bäume kurz vor dem Schluss.
- **A/B-Test** an drei fertigen Knoten von f10_c3 r.2 (Ausgaben mit Zusatz `_AB`, danach nach `tmp/ab/` verschoben; NUMERISCH):

  | Knoten | Warmzeilen | CPU | RSS | M |
  |---|---|---|---|---|
  | r.2.4 | 22 560 → 4 077 | 998 → 562 s | 4,1 → 1,3 GB | 6,197218 gleich |
  | r.2.5 | 22 560 → 4 077 | 1 143 → 697 s | 4,2 → 1,5 GB | 6,187879 gleich |
  | r.2.6.0.1.0.4.2.2 | 3 726 → 780 | 142 → 103 s | 1,0 → 1,0 GB | 4,020284 gleich |

  - Das konvergierte LP-Optimum hängt nicht von den Warmzeilen ab, wie zu erwarten. Die Schnittebenen holen fehlende Zeilen nach.
  - Ab 15:29 gilt `--warm support` für alle 16 Bäume; die Wächter ersetzen die Treiber selbst.
- **Fräs-Pilot:** Der Teilbaum r.2.5.2 hat Vorrang (`--prefer r.2.5.2`, Treiber 15:15 ersetzt). Der erste Schnitt trennte nur leere Bereiche ab (3 von 4 Kindern `empty`).

**Nachtrag 16:49 – Worker auf die Wurzeln ohne Einzelanalyse, Kachelfarben, Mac-Interpreter:**
- **Ränge** (`data/root_tiers.json`):
  - **Worker:** 13 Wurzeln, die voraussichtlich ohne Einzelanalyse schließen. Sie haben die Prio-Plätze; auf s18 rechnen sie mit 10 statt 6 parallelen Knoten.
  - **Einzelanalyse:** f10_c3 r.1, f10_c3 r.2, f9_c4 r.0. Sie haben keine Prio-Plätze mehr, sondern je einen eigenen festen Platz (`--urgent 1`, je Baum; die s18-Kappe sinkt dafür auf 28) und 4 parallele Knoten.
  - **Burns:** f10_c4 r.0, f11_c3 r.1, r.2 laufen in ihrer Pipeline mit Restkapazität.
- **Lastausgleich:** f10_c2 r.4 und f9_c3 r.2 ziehen von s17 nach s18 um. Danach liegen 6 Bäume auf s17 (16 Kerne) und 10 auf s18 (32 Kerne).
- **Wächter:**
  - Er ersetzt Treiber mit geänderter Konfiguration selbst.
  - Fehler: Er hatte solche Ersetzungen als Neustart-Schleife gezählt und f10_c3 r.2 um 16:42 nicht wieder gestartet. Jetzt zählt nur noch der Neustart abgestürzter Treiber; der Baum läuft wieder.
- **Kacheln** (UI-Kopie 8818), nur für offene Wurzelfälle:
  - blau gestreift: Worker;
  - rot mit „!“: Einzelanalyse;
  - lila gepunktet: Burns.
  - Dazu Legende, Tooltip mit Begründung und Spalte „Rang“ in der Familientabelle.
  - Geschlossene bleiben grün (genetzt = durch Regel-CG).
- **Mac:** Seit ≈ 16:43 beendet macOS den uv-Interpreter CPython 3.12.13 (ad-hoc signiert, Basis der Mac-venv) bei jedem Start mit SIGKILL (Exit 137). Das gilt auch mit leerer Umgebung und außerhalb der Sandbox; schon laufende Prozesse sind nicht betroffen. uv-CPython 3.13 und Homebrew-Python 3.14 starten normal.
  - **Folgen:** Die Mac-Bäume f10_c4 r.0.3 und r.0.5 (Burns-Wurzel, Nicht-Burns-Äste) scheiterten ab 16:45 an `node_init`; ich habe sie angehalten.
  - Auf dem Mac stehen auch `ui_sync` (Baumprüfung, Export, RESULT-Tabellen) und der Kettenbeobachter, weil sie numpy brauchen.
  - Die UI-Kopie und die Statusschleife laufen mit Homebrew-Python 3.14 (nur Standardbibliothek).
  - Die Server sind nicht betroffen.
  - Sicherheitseinstellungen des Mac ändere ich nicht.
- **f9_c2 r.3:** Im Baum geschlossen (r.3.5 um 16:08 in PR1 ausgeschlossen, −0,0011). Die exakten Prüfungen der 9 Blätter laufen auf s18 (vorgezogen).
- **f9_c4 r.0, Einzelanalyse:** siehe Teilungsprobe (läuft seit 16:48, `tools/split_probe.py`).

**Nachtrag 17:44:**
- **f9_c2 r.3 ist zu.** `tree_certify` PASS: 11 Knoten, alle 9 Blätter exakt (Python-Prüfer und JS-Prüfer), Baumstruktur per `tbnb_certify.replay` (VERIFIZIERT-EXAKT).
  - Weg dorthin: Die Wurzel kam in 9 Runden auf +0,006. r.3.5 erhielt ein neues I0 mit Stützzeilen-Warmstart und wurde dann in PR1 bei −0,0011 ausgeschlossen.
- **f11_c3 r.0** ist im Baum zu (50 Knoten, 34 Blätter, 13 CPU-h). 11 Blätter sind exakt geprüft, die übrigen 23 laufen seit 17:43 vorgezogen auf s17.
- **Mac-Abgleich auf s18 verlegt** (`tools/ui_sync_remote.sh`, ab 16:54):
  - Spiegel `/root/schranke/agg`: code, tools und data als Verweise, state und certs zuerst als harte Links, danach vom Mac nachgezogen.
  - `tree_certify --all`, `ui_export`, `result_tables` und jeder dritte Lauf `chain_watch` rechnen dort.
  - Zurück zum Mac gehen: UI-Daten, Baumzertifikate, Logs und die AUTO-Blöcke von RESULT.md (`tools/merge_auto.py`, unter der Sperre).
  - Erste Läufe 17:03, 17:16, 17:29: 625 Bäume PASS.
- **Mac-venv ohne Download nicht ersetzbar:** Im uv-Cache liegen keine Pakete für CPython 3.13, und einen anderen 3.12-Build gibt es nicht. Laut Nutzer zeigt macOS keine Meldung.
- **Sperren auf s17:** 202 Sperrverzeichnisse gehören zu fertigen Jobs (Ergebnis vorhanden), keine ist verwaist ohne Ergebnis.

**Nachtrag 18:05 – Einzelanalysen f9_c4 r.0 (laufend) und f9_c3 r.1 (Auftrag des Nutzers):**
- **f9_c4 r.0** (int 8, corner 4, mid 5; Wurzel nach 6 Runden +0,120):
  - **Aufbau:** Ringteilung von int; die schweren Kinder sind r.0.4 (Ring 4 / Kern 4), r.0.5 (5/3) und r.0.6 (6/2).
    - r.0.4 konvergiert normal (0,120 → 0,077 → … → 0,034 → 0).
    - r.0.5.3 und r.0.6.2 (Kern ganz im Kernring) sättigen bei 0,07–0,11: Die Runden bringen dort nur noch 0,002–0,004.
  - **Diagnose am Knoten r.0.5.3.1** (NUMERISCH):
    - Das LP ist konvergiert (M gleich der oberen Schranke aus den Klassenminima), die Kappe bindet nicht.
    - Punktüberdeckung des Duals 1,01, beste 2-aus-3-Regel 1,03–1,06: Das Pricing ist erschöpft.
    - Neue Spalten senken die Schranke vor der Neu-Separation bis 0,073, nach ihr bleiben 0,001–0,004.
    - **Fraktionale Packung** (`tools/frac_analyze.py`): Die 5,11 mid-Quadrate liegen zu 2,97 achsennah an der Wand (y ≈ 0,50) und zu 2,07 bei 30–45° Neigung (y ≈ 0,70). Kernring- und Ringquadrate liegen überwiegend bei 30–45°. Das LP mischt also achsennahe und stark geneigte Lagen.
    - Nächste exakt geprüfte Konfiguration: L − T = 0,086, also keine Fast-Packung.
  - **Teilungsprobe** (`tools/split_probe.py`, Startlücke der Kinder; entartete Kinder umnormiert mit `tools/probe_renorm.py`; Eltern +0,111):

    | Kandidat | Kinder (Startlücke) |
    |---|---|
    | Neigung mid | 0,043; 0,089; 0,099; 0,099; 0,079 (umnormiert auf int.ring.x1); −0,018 |
    | Neigung Kernring | 0,087; 0,111; 0,099; 0,004 |
    | Neigung Ring | 0,082; 0,112; 0,117; 0,106; 0,085 |
    | x-Lage mid | Rand 0,097 und 0,091, Mitte entartet |

    Keine einzelne Teilung senkt die Startlücke stark; die beste gewinnt 0,01–0,03.
  - **Runden-Probe** (`tools/probe_rounds.py`, ab 18:05): je 2 Runden auf den Kindern der mid- und der Ring-Neigungsteilung.
  - **Frage:** Werden die Runden nach der Teilung wieder produktiv? In f9_c3 r.1 ist das so (s. u.).
- **f9_c3 r.1** (int 8, corner 3, hugR 1, mid 5; Wurzel +0,076; 219 Knoten, 109 offen, 52 CPU-h):
  - **Kein Stillstand:** Die tiefen Ketten konvergieren (0,076 → … → 0,009 in Tiefe 12) und schließen.
  - **Breite Front:** Die 13 schweren Knoten in Tiefe 4 (0,043–0,066 nach 3–4 Runden) wurden nach der Neigung der mid-Quadrate geteilt (Kettenschritt 621). Das ergibt 78 unbewertete Knoten in Tiefe 5.
  - **Wirkung bei r.1.5.3.0** (0,051): Die Kinder starten bei 0,038–0,046; zwei entartete Kinder stehen nach Umnormierung auf den Kernring bei 0,036 und 0,039 (Teilbäume mit 29 bzw. 41 Knoten). Danach werden die Runden wieder produktiv: r.1.5.3.0.1 sank von 0,038 über 0,023 und 0,012 auf 0,006.
  - **Gleiches Muster wie f9_c4 r.0:** mid zu 2,78 achsennah und zu gut 2 bei 18–54°; nächste Konfigurationen L − T = 0,096–0,100 (exakt geprüft).
  - **Einordnung:** Worker-Baum, breit, aber konvergent. Grob 1 500–3 000 Restknoten (VERMUTUNG). Ob eine andere Teilung hilft, klärt die Probe an f9_c4 r.0.

**Nachtrag 18:08 – Neigungs-Mischung in allen offenen Bäumen** (`tools/tilt_survey.py` auf dem s18-Spiegel, je Baum die 4 härtesten Knoten; NUMERISCH):
- **Gemeinsames Muster:** In allen 14 offenen Bäumen ist die Klasse mit der stärksten Mischung die der Wandquadrate (mid).
  - Die fraktionale Packung legt 2,0–2,9 von ihnen bei ≥ 20° Kippung ab, den Rest achsennah (< 12°; Kippung = min(θ, 90° − θ)).
  - Zwischen 12° und 20° liegt kaum Masse (0,0–0,9).
  - Zweitstärkste Mischung meist im Ring- oder Innenbereich (1–2,3 Quadrate).
- **Bisherige Wirkung der Teilungen** (Median über alle Kinder; Start = I0 minus Endlücke der Eltern, entartete Kinder ausgenommen):

  | Baum | Neigung (t): Start | t: 1. Runde | Lage (x): Start | x: 1. Runde |
  |---|---:|---:|---:|---:|
  | f9_c4 r.0 | −0,034 | **0,052** | −0,0004 | 0,003 |
  | f9_c3 r.1 | −0,013 | 0,013 | −0,007 | 0,008 |
  | f9_c3 r.2 | −0,020 | 0,009 | −0,002 | 0,006 |
  | f10_c2 r.4 | −0,026 | 0,010 | −0,005 | 0,009 |
  | f10_c2 r.5 | −0,026 | – | −0,002 | 0,013 |
  | f11_c2 r.2 | −0,017 | 0,005 | ≈ 0 | 0,004 |
  | f11_c2 r.4 | −0,019 | 0,006 | −0,002 | 0,006 |
  | f11_c2 r.5 | −0,007 | 0,007 | −0,004 | 0,008 |
  | f10_c3 r.0 | ≈ 0 | 0,009 | −0,001 | 0,011 |
  | f10_c3 r.1 | −0,009 | 0,009 | −0,003 | 0,008 |
  | f10_c3 r.2 | −0,009 | 0,005 | −0,011 | 0,005 |

  Ringteilungen (a) bleiben auf den oberen Ebenen am stärksten (Start −0,08 bis −0,35).
- **Einordnung (VERMUTUNG):** Eine Teilung nach der Neigung der Wandquadrate dürfte am meisten bringen in f9_c4 r.0, f9_c3 r.0/r.1/r.2, f10_c2 r.4/r.5 und f11_c2 r.2/r.4. In f10_c3 r.1/r.2 bleibt die Fast-Packung (L − T = 0,028) das Hauptproblem.
- **Vorschlag:** Regel „Neigung zuerst“ für die Median-Teilung. Wenn keine Ring- oder Quadrantteilung greift und die mid-Klasse mindestens 1 Quadrat achsennah und mindestens 1 geneigt trägt, wird nach ihrer Neigung geteilt. Entscheidung nach der Runden-Probe an f9_c4 r.0.5.3.1 (läuft seit 18:05).

**Nachtrag 18:54 – Wandquadrate: parallele Ansätze; Mac-Interpreter wieder in Ordnung:**
- **Mac:** Laut Nutzer läuft das Mac-Python wieder; um 18:52 geprüft (numpy, highspy und numba laden).
  - Die Mac-Bäume f10_c4 r.0.3/r.0.5 laufen wieder (18:52), mit der aktuellen Politik: adaptive Runden, Warmstart mit Stützzeilen, flache Knoten zuerst.
  - Vorher habe ich 35 bzw. 38 Knoten zurückgesetzt, deren Fehler oder Wiederholungen vom Ausfall stammten (Sicherung `state/tree_*.json.vor_reset_*`).
  - Der Abgleich bleibt auf s18.
- **Runden-Probe** (Kinder der mid-Neigungsteilung von f9_c4 r.0.5.3.1; Eltern 0,0015–0,002 je Runde): p0.0 0,043 → −0,030 (zu); p0.5 schon bei I0 zu (−0,018); p0.1 0,089 → 0,055; p0.2 0,099 → 0,093; p0.3 0,099 → 0,098. Teils produktiv, teils nicht; die zweite Runde läuft.
- **Parallele Ansätze gegen die Mischung der Wandquadrate** (Auftrag des Nutzers), alle im geprüften Rahmen (Blätter nur mit exaktem LP-Zertifikat):
  1. **Neigung zuerst** (`node_ops --tilt_first`, Treiber `--tilt_first`):
     - Teilung nach der Neigung der stärksten Mischungsklasse, Schnitt bei 16°.
     - Stillstand (zwei Runden < 0,004 bei Lücke ≥ 0,05) führt zur Teilung statt zu weiteren Runden.
     - `tools/resplit.py` nimmt Teilungen ohne bewertete Kinder zurück (35 Kandidaten in 11 Bäumen).
     - Fertig, noch nicht eingeschaltet.
  2. **Andere Normierung** (`tools/norm_probe.py`, `renorm.py --target`): dasselbe LP mit jeder anderen Klasse als Zielklasse. Ein Ausschluss unter irgendeiner Normierung ist gültig, denn das Blattzertifikat ist normierungsfrei (wie SAT_FIX). Probe an f9_c4 r.0.5.3.1 und r.0.5.3.3 seit 18:53.
  3. **Wandplätze:** Teilung der Wandquadrate nach Lage (x) mit anschließender Neigung. In der Teilungsprobe ist mid-x enthalten (Ränder 0,091/0,097, Mitte entartet); die Umnormierung der entarteten Kinder steht noch aus.
  4. **Mehr Spalten je Runde:** eine Runde mit 900 Punkten und 900 Regeln (dreifaches Budget) an f9_c4 r.0.5.3.2 seit 18:53. Vergleich: 0,0015 je Runde mit dem normalen Budget.

**Nachtrag 19:44 – Strukturanalyse der gestockten Knoten (voller Fokus, Auftrag des Nutzers):**
- **Normierung und Spaltenzahl:** Andere Normierungsklassen bringen nichts. In f9_c4 r.0.5.3.1/r.0.5.3.3 liegt die Lücke für alle Klassen bei 0,098–0,101, mit mid bei 0,110–0,113.
- **Runden nach Teilung:** Zwei Runden nach der mid-Neigungsteilung bzw. der Ring-Neigungsteilung bringen nur einen Teil der Kinder voran (0,089 → 0,046; 0,082 → 0,045), andere bleiben bei 0,09–0,11 stehen.
- **Paarklasse** (zwei Wandquadrate an derselben Wand, Schubfachprinzip): kein Gewinn. Γ_Paar = 2,000, das billigste disjunkte Paar sind zwei achsenparallele Wandquadrate bei x = 1,50 und 3,15; das kommt auch in echten Packungen vor.
- **Bild** `analysis/f9c4_r.0.5.3.1_frac.png` (`tools/frac_plot.py`, eigene Umgebung `.venv_ana` mit matplotlib 3.11.2 auf Wunsch des Nutzers; die venv im Live-Klon bleibt unberührt):
  - Die nächste echte Konfiguration (L − T = 0,086) besteht aus 9 achsenparallelen Rand-Quadraten (4 Ecken, 5 Wand) und 8 Innenquadraten bei 44–45°.
  - Das LP legt gut 2 der 5 Wandquadrate bei 35–43° in die Wandmitte.
- **Gegenprobe im gestockten Kind p0.3** (3 Wandquadrate < 11,8°, 2 ≥ 11,8°; Lücke 0,097 nach 2 Runden): Seine nächste echte Konfiguration ist praktisch dieselbe (L − T = 0,0862). Nur die beiden Quadrate der lockeren rechten Wand sind um 12,3° und 13,3° gedreht; es sind Wackler.
- **Folgerung:** Geneigte Wandquadrate sind nicht künstlich.
  - Das LP ist schwach, wenn eine Klasse ein breites Neigungsband hat ([11,8°, 45°]). Bei schmalem Band ([0°, 11,8°]: Kind p0.5 sofort bei I0 zu) ist es scharf, bei gleichem geometrischem Abstand.
  - Hypothese (VERMUTUNG): Die Schwäche der Relaxation liegt in der Mischung über breite Neigungsbänder. Eine Zerlegung in schmale Bänder, ausgerichtet an der Struktur echter Beinahe-Packungen (Rand achsennah, Innen bei ≈ 44°), macht das LP scharf.
- **Test seit 19:43** an p0.3: Wandquadrate [11,8°, 45°] werden bei 20° geteilt, Ring- und Kernringquadrate bei 35°, jeweils mit Start-LP, Umnormierung und 2 Runden (`tmp/sb2`).

**Nachtrag 20:21 – Neigungsband-Zerlegung: Befund und erster Einsatz:**
- **Band-Probe an p0.3** (f9_c4 r.0.5.3.1 → mid-Neigung bei 11,8°: 3 Wandquadrate < 11,8°, 2 ≥ 11,8°; Lücke 0,097 nach 2 Runden). Umnormierte Startlücken der Kinder (NUMERISCH):

  | Teilung | Kind | Startlücke |
  |---|---|---:|
  | 2 geneigte Wandquadrate, Schnitt bei 20° | beide in [11,8°, 20°] (enthält die echte Wackler-Konfiguration) | **0,015** |
  | | eines in [11,8°, 20°], eines in [20°, 45°] | 0,088 |
  | | beide in [20°, 45°] | 0,097 |
  | Kernring (3), Schnitt bei 35° | alle < 35° | **0,009** |
  | | alle > 35° | 0,073 |
  | | gemischt | 0,089–0,098 |
  | Ring (4), Schnitt bei 35° | alle > 35° / alle < 35° | 0,069 / 0,079 |
  | | gemischt | 0,096–0,104 |

- **Befund:** Das LP wird scharf, wenn die maßgeblichen Klassen auf schmale Neigungsbänder (≈ 8°) beschränkt sind. Breite Bänder (≥ 20°) lassen die fraktionale Mischung zu, und die Lücke bleibt bei ≈ 0,1.
  - Ein schmales Band allein reicht nicht, solange andere Klassen breite Bänder behalten: Innen [35°, 45°] ergibt nur 0,073.
  - Zugleich bestätigt: Ein schmales Band schließt auch Bereiche mit echten Konfigurationen in der Nähe. Das Kind mit den Wacklern bei 12–13° hat L − T = 0,086 und fällt auf 0,015.
- **Neue Struktur – Neigungsband-Zerlegung** (`node_ops --tilt_first`, Bandregel):
  - Schrittweise Teilung nach der Neigung an Grenzen, die zur Gestalt echter Beinahe-Packungen passen: 11,8°, 20°, 28°, 36°, 41° (Bänder ≤ 8,2°).
  - Jeweils die Klasse und Grenze mit der stärksten Trennung der fraktionalen Masse (min(unten, oben) ≥ 1 Quadrat).
  - Dazu die Stillstandsregel: zwei Runden < 0,004 bei Lücke ≥ 0,05 → teilen.
  - Jede Teilung ist eine gewöhnliche gebundene Teilung (i, 't', k), mit `tbnb_certify.replay` und den Blattprüfern unverändert zertifizierbar.
- **Weitere Verbesserungen:**
  - Normierung bei Gleichstand nie auf die gesättigte Eckklasse (4 Ecken), denn das erzeugte unnötig entartete Start-LPs (`node_init`, seit 19:51).
  - Schon gerechnete spätere Runden werden vor den Abbruchregeln weiterverwendet.
- **Erster Einsatz seit 20:20 in f9_c4 r.0** (Testbaum, wieder mit Prio-Plätzen, 8 parallel):
  - `tools/resplit.py` hat 2 Teilungen ohne bewertete Kinder zurückgenommen (r.0.6.2, r.0.4.4.1).
  - Die gestockten Knoten r.0.5.3.3 und r.0.5.3.4 wurden sofort nach der Neigung der Wandquadrate geteilt.

**Nachtrag 20:47 – Band-Zerlegung in allen offenen Bäumen:**
- **Runden der Band-Kinder** (NUMERISCH):
  - beide geneigten Wandquadrate in [11,8°, 20°] (Wackler-Konfiguration): +0,015 → **−0,016 nach einer Runde, ausgeschlossen**;
  - Ring komplett > 35°: 0,069 → 0,045;
  - breites Wand-Band [20°, 45°]: 0,097 → 0,096 bzw. 0,088 → 0,084, kaum Fortschritt.
  - Probe zur Unterteilung von [20°, 45°] bei 28° bzw. 36° seit 20:45 (`tmp/sb3`).
- **Ausgerollt 20:46–20:47** (`tools/rollout_tilt.sh` je Rechner: Wächter-Pause und Einfrieren, Treiber anhalten, `tools/resplit.py`, Neustart mit `--tilt_first`):
  - Alle 14 offenen Bäume rechnen mit der Bandregel und der Stillstandsregel.
  - 42 Median-Teilungen ohne bewertete Kinder zurückgenommen (f11_c2 r.5: 11, r.4: 8, r.2: 5; f9_c3 r.0: 5; f10_c3 r.2: 4; f10_c3 r.0: 3; f9_c3 r.1: 3; je 1 in f10_c2 r.2, f10_c3 r.1, f9_c3 r.2).
  - Die Treiber teilen diese Knoten neu, sofern eine Klasse über eine Bandgrenze mischt (≥ 1 Quadrat je Seite), sonst wie bisher.

**Nachtrag 20:55 – Ansatz 4 (mehr Spalten je Runde):** Eine Runde mit 900 Punkten und 900 Regeln an f9_c4 r.0.5.3.2 brachte 0,1086 → 0,1059 (Gewinn 0,0027; Schranke direkt nach dem Hinzufügen der Spalten 0,0969; 549 neue Punkte, 100 neue Regeln, davon 174/21 aktiv) bei 4 319 CPU-s. Eine normale Runde bringt 0,0015 in ≈ 1 800 CPU-s; mehr Spalten lohnen sich also nicht.
- **Bilanz der parallelen Ansätze** (NUMERISCH):

  | Ansatz | Ergebnis |
  |---|---|
  | andere Normierung | kein Gewinn |
  | Paarklasse an der Wand | kein Gewinn |
  | mehr Spalten je Runde | kein Gewinn je CPU |
  | Wandplätze nach Lage | kein Gewinn |
  | **Neigungsband-Zerlegung** | **wirkt** |

**Nachtrag 21:49 – Band-Kinder nach 2 Runden; zweite Beinahe-Familie** (alles NUMERISCH, Konfigurationen exakt geprüft):
- **Kinder von p0.3** (Eltern 0,097):
  - Wand bei 20°: [11,8°, 20°] zu; gemischt 0,080; [20°, 45°] 0,095.
  - Ring bei 35°: alle > 35° 0,036; alle < 35° 0,068; gemischt 0,086–0,096.
  - Kernring bei 35°: alle < 35° zu; alle > 35° 0,066; gemischt 0,085–0,095.
- **Zensus der breiten Wand-Kinder:**
  - Beide Wandquadrate in [20°, 45°]: L − T = **0,074**, mit zwei Wandquadraten bei 41° und Innenquadraten bei 36–41°. Das ist eine zweite Familie: Der gekippte Block berührt zwei Wände.
  - Eines in [11,8°, 20°], eines in [20°, 45°]: L − T = 0,088.
- **Unterband-Probe von [20°, 45°]** (Start-LP; Eltern 0,096):
  - Schnitt 28°: beide in [20°, 28°] 0,041; gemischt 0,093; beide in [28°, 45°] 0,096.
  - Schnitt 36°: 0,087–0,096.
- **Befund:** Das LP wird nur scharf, wenn alle Klassen, die eine Beinahe-Familie tragen, in schmalen Bändern um deren Neigungen liegen. Dann schließt das Kind auch mit einer echten Konfiguration bei L − T = 0,086 darin (Fall p0.2). Einzelne Schnitte senken die Lücke nur, wenn sie künstliche Bereiche abtrennen.
- **Bäume:** 29 Band-Teilungen, 182 Kinder, erst 7 bewertet. Die Messung der Gesamtwirkung folgt.

**Nachtrag 22:21 – Schmale Band-Profile um Beinahe-Familien schließen bei I0, exakt geprüft:**
- **Profil-Kind** (`tools/profile_child.py`): Die echte Konfiguration des e3-Zensus wird den Knotenklassen zugeordnet (sb3 `subnode.match`). Dann wird jede Klasse in die Neigungsbänder ihrer Quadrate zerlegt; Grenzen 11,8°, 20°, 28°, 36°, 41°. Das Ergebnis ist ein gültiger Teilknoten (Kette gewöhnlicher Neigungsteilungen), der die Konfiguration enthält.
- **Ergebnisse** (Start-LP mit Stützzeilen-Warmstart):

  | Profil | echte Konfiguration darin | Startlücke | CPU | exakte Blattprüfung |
  |---|---:|---:|---:|---|
  | f9_c4 r.0.5.3.1, Familie 1 (Rahmen achsenparallel, Block 41–45°) | L − T = 0,086 | **−0,164, ausgeschlossen** | 77 s | **PY PASS, JS PASS** (12 s) |
  | **f10_c3 r.2.4.3, Burns-artig** | **L − T = 0,028** | **−0,008, ausgeschlossen** | 633 s | **PY PASS, JS PASS** (35 s) |
  | f9_c4 p0.3.p0.0, Familie 2 (Block an zwei Wänden) | L − T = 0,074 | +0,040 nach Umnormierung (Eltern 0,095) | – | Runden laufen |

  - Prüfung mit `cert_batch.sh`: Export, `verify_classprofile_rules` (Python), `verify_box.js` (unverändert), Abgleich `js_match`.
  - Zertifikate unter `certs/f10_c3_Bprof_I0_*` und `certs/f9_c4_F1prof_I0_*` auf s18.
- **Befund (VERIFIZIERT-EXAKT für diese beiden Profil-Knoten):** Die Relaxation ist nicht grundsätzlich zu schwach. Sie scheitert an der fraktionalen Mischung über breite Neigungsbänder. Sind alle Klassen auf schmale Bänder um die echten Neigungen beschränkt, schließt ein gewöhnliches LP-Zertifikat die Umgebung einer Beinahe-Packung sofort aus. Das gilt sogar 0,028 über T, im Burns-artigen Fall ohne SEMI-Burns.
- **Folgerung für die Bäume:**
  - Neue Treiberoption `--band_fast` (`node_ops tiltcheck`): Solange eine Klasse über eine Bandgrenze mischt, wird nach dem Start-LP sofort weiter nach Band geteilt, ohne Runden. Runden gibt es erst bei schmalen Bändern.
  - Seit 22:16 in allen 14 offenen Bäumen, zusammen mit `--tilt_first` und der Stillstandsregel.
  - Offen: die Zahl der nötigen Band-Kombinationen je harten Knoten; die Messung läuft.

**Nachtrag 23:03 – Profile Familie 2 und Burns; Messung in den Bäumen; Regelreihenfolge:**
- **Profil Familie 2** (f9_c4, L − T = 0,074; Umnormierung auf mid.t0): 0,0396 → 0,0264 → 0,0161 → 0,0094 in drei Runden, also gleichmäßig zum Ausschluss (NUMERISCH).
- **Profil echter Burns-Knoten** (f11_c3 aus einem Burns-Ast; Mitglied L − T = 0,0031; tiefer Knoten mit fast nur Einzelklassen):
  - Das Start-LP ist entartet (Normierung auf die Ecken, n = 3); die Umnormierung auf int.q.t1 (n = 1) bleibt bei 0,0000, ebenso alle drei Runden.
  - Bei Einzelklassen in kleinen Boxen ist jede Normierung blind, denn ein Quadrat passt immer.
  - Für die Burns-Wurzeln ist die Band-Zerlegung allein daher nicht der Weg; dort bleibt SEMI-Burns. Für die übrigen Wurzeln ohne Burns ist das unerheblich: Ihre harten Knoten haben große Klassen.
- **Bäume nach dem Schnellmodus** (Stand 23:02; `tools/band_effect.py`):
  - Band-Teilungen: 126, Kinder 730, davon 51 bewertet und 13 zu; Startverbesserung im Median −0,017.
  - Median-Teilungen zum Vergleich: −0,0048.
- **Korrektur 23:03:**
  - Die Stagnationsregel (geometrische Teilung, wenn M ≈ M der Eltern) stand vor der Bandregel und teilte Band-Kinder nach Lage (18 Fälle).
  - Die Bandregel kommt jetzt zuerst. `node_ops` läuft je Teilung als eigener Prozess, das wirkt sofort.

**Nachtrag 23:42 – Welche Verengung schließt einen harten Knoten? Gewichte übertragen, Überdeckung, Normierung:**
- **Profil-Varianten an f9_c4 r.0.5.3.1** (Lücke +0,110; Familie 1, L − T = 0,086; `tools/profile_variants.py`, alle I0, NUMERISCH):

  | verengt (auf die Bänder der Beinahe-Packung) | I0 |
  |---|---:|
  | nur die 8 Innenquadrate (int*, 41–45°) | −0,084 ausgeschlossen |
  | nur die 5 Wandquadrate (mid, 0–11,8°) | −0,023 ausgeschlossen |
  | Rahmen (corner, mid; 0–11,8°) | −0,023 ausgeschlossen |
  | alle Klassen, ein Schnitt bei 20° | −0,028 ausgeschlossen |
  | alle Klassen, ein Schnitt bei 36° | −0,011 ausgeschlossen |
  | alle Klassen, Schnitte 11,8° und 36° | −0,093 ausgeschlossen |
  | Rahmen, Schnitt 20° statt 11,8° | +0,014 offen |

  Für Familie 1 genügt also eine einzige, zusammenhängend verengte Klassengruppe.
- **Dasselbe an f10_c3 r.2.4.3** (Lücke +0,184; verformte Burns-Konfiguration, L − T = 0,028):
  - Nur das volle Profil schließt (−0,0078, exakt geprüft, siehe 22:21).
  - Teilverengungen bleiben offen: Innenquadrate +0,020, Schnitte 11,8/36° +0,047, Schnitt 36° +0,078, Schnitt 20° +0,093, Rahmen +0,103, Wand +0,106.
  - Der Burns-nahe Kern braucht volle Bandschärfe.
- **Gewichte übertragen** (`tools/count_cover.py`, NUMERISCH):
  - Prüft, ob die Gewichte w eines Profil-LP auch andere Zählvektoren schließen (Quadrate je Klasse und Band, Bänder 0/11,8/36/41/45°).
  - Das w von F1prof schließt 105 von 5 488 000 Zählvektoren, das w von Bprof 40 von 4 704 000. Das w des Elternknotens schließt keinen.
  - Profil-LPs sind also scharf auf genau ihren Zählvektor abgestimmt. Ein w deckt nur die unmittelbare Nachbarschaft.
- **Überdeckung durch Festhalten eines Quadrats** (`tools/cover_probe.py`):
  - Die Knoten der Form „mindestens ein Quadrat der Klasse außerhalb des Bands“ wären gültig. Ihr Blattzertifikat ist wegen der Monotonie der Minima zugleich ein gewöhnliches Blattzertifikat aller entsprechenden Zählkinder (BEWIESEN, elementar).
  - Sie ändern das LP aber nicht: Alle 8 Varianten standen nach 5 Iterationen bei +0,110 wie der Elternknoten. Abgebrochen; Weg verworfen.
  - Ein einzelnes festgehaltenes Quadrat nimmt dem LP nichts, solange die übrigen Quadrate mischen können.
- **Wohin die Rechenzeit geht** (letzte 4 h, beide Rechner, 139 CPU-h):
  - Runden (PR), die nicht ausschließen: 53–60 %, je ≈ 27–32 CPU-min.
  - I0 ohne Ausschluss: 17–20 %; I0 mit Ausschluss: 10–13 %.
  - Gewinn je Runde im Median 0,005–0,010, fast unabhängig von der Lücke.
- **Normierung ab 23:29 nie auf einer Eckklasse**, solange eine andere Klasse existiert (`tools/node_init.py`).
  - Bisher entartete jedes Normieren auf `corner` (auch bei 3 Ecken) und kostete ein zweites LP (Umnormierung).
  - Betroffen waren f9_c3 r.1 mit 76 von 224 Knoten und f10_c3 r.2 mit 73 von 409.
  - Gültigkeit unberührt, weil das Blattzertifikat normierungsfrei ist.
- **Läuft:**
  - (a) „Bänder zuerst“ an der Wurzel f9_c4 r.0: 12 Zählkinder bei 20° bzw. 11,8/36° direkt an der Wurzel. Frage: Schließen Zählkinder schon oben, bevor Lage-Teilungen die Band-Zerlegung in jedem Ast wiederholen?
  - (b) Kern-Probe am härtesten Knoten jedes Baums: Zensus und 5 Verengungsvarianten.

**Nachtrag 23:53 – Auftrag: Durchbruch am harten Kern, höchstens 40 CPU-h je Wurzel; Produktion angehalten, „Bänder zuerst“ an allen 14 Wurzeln:**
- **Produktion angehalten** (Auftrag 02.10. ≈ 23:47; nur eigene Prozesse, explizite PIDs, `tools/stop_production.py`):
  - s18: 153 Baumtreiber (7 Wurzelbäume, 146 Burns-Stufe-2-Teilbäume) und 35 laufende Schritte; s17: 5 Treiber, 15 Schritte; Mac: 2 Burns-Treiber und 4 Schritte.
  - Kommandozeilen zum Wiederanlauf: `stopped_20261002_214925.txt` (s18), `stopped_20261002_214933.txt` (s17), `stopped_mac_*.txt`.
  - Alle 16 Einträge von `data/root_trees.json` tragen `paused`; der Wächter startet sie nicht neu (`tools/root_watch.py`).
  - Die Bäume behalten ihren Stand. Zertifikatsläufe, Regler und Wächter laufen weiter.
  - **Versehen:** Mein Filter (Argumente unter `S/state/`) traf auch 6 Kern-Proben, deren Startzustand dort liegt. Sie werden nachgerechnet.
- **Befund an der Wurzel f9_c4 r.0** (Lücke +0,120 nach 6 Runden; Zählkinder direkt an der Wurzel, I0, NUMERISCH):
  - Profil F1 mit den Schnitten 11,8/36° ist ausgeschlossen mit −0,097.
  - Alle Quadrate achsennah: −0,534. 5 Wandquadrate gekippt: um −0,12.
  - Zählkinder bei 20°: F1 ≈ 0,0; die übrigen +0,03 … +0,05 (F2 ≈ +0,10).
  - Eine Zerlegung nach Bändern gleich an der Wurzel senkt die Lücke also von 0,12 auf typisch 0,04. Die Lage-Teilungen danach arbeiten mit schärferen LPs.
- **Neu: „Bänder zuerst“** (`tools/tree_driver.py --grid 20`, `tools/bf_launch.sh`; eigener Zustand in `S/bf`; Code, Daten und Regler-Fenster gemeinsam):
  - Die Wurzel wird ohne LP über alle Klassen außer den Ecken bei 20° in Zählkinder zerlegt. Das ist eine Kette gewöhnlicher gebundener Neigungsteilungen; `tbnb_certify.replay` prüft sie unverändert.
  - Danach geht es normal weiter: Bandregel mit Schnellmodus, Runden, Lage-Teilungen.
  - Läuft seit 23:47–23:50 für alle 14 offenen Nicht-Burns-Wurzeln: 9 auf s18, 5 auf s17.
  - Zählblätter je Wurzel: f9_c4 r.0 54, f10_c3 r.2 112, f10_c2 r.4 ≈ 158, f11_c2 r.4 ≈ 168.
- **Läuft außerdem:** Probe mit klassenabhängigen Schnitten an der Wurzel f9_c4 r.0 (Wand bei 11,8°, Innen bei 36°/41°).

**Nachtrag 00:30 – „Bänder zuerst“ mit familiengerechten Schnitten; LP-Kosten; Gewichte übertragen:**
- **Schnitte:** Wand und hug bei 11,8°, Innen bei 36°, Ecken ungeteilt (`--grid mid:11.8,hug:11.8,int:36`). Seit 23:56 laufen die 14 Bäume in `S/bf2`; das 20°-Gitter ist verworfen und liegt in `S/bf_g20`.
- **Begründung** (Zählkinder direkt an der Wurzel, I0, NUMERISCH):

  | Wurzel (Startlücke) | Kind | Lücke |
  |---|---|---:|
  | f9_c4 r.0 (+0,120) | alle Innenquadrate ≥ 41°, Wand frei | **−0,054 zu** |
  | f9_c4 r.0 | Wand < 11,8° und Innen ≥ 36° | **−0,097 zu** |
  | f9_c4 r.0 | Wand < 11,8°, Innen 4 unter / 4 über 36° | +0,0065 |
  | f9_c4 r.0 | Innen ≥ 36°, Wand frei | ≈ −0,001 |
  | f9_c4 r.0 | Innen geteilt bei 41° mit j = 1 / 2 / 4 / 8 Quadraten darunter | +0,016 / +0,059 / +0,123 / +0,116 |
  | f9_c4 r.0 | nur die Wand geteilt (Innen frei) | +0,10 bis +0,12 |
  | f10_c3 r.2 (+0,187) | Wand und hug achsennah, Innen ≥ 36° | **−0,033 zu** |
  | f10_c3 r.2 | Burns-nahes Profil mit Schnitten 36° / 41° | +0,052 / −0,0004 |
  | f10_c3 r.2 | Innen ≥ 41° bzw. ≥ 36° allein | +0,036 / +0,087 |

  Erst die Kombination aus Innen- und Wandband schließt. Ein Gitter nur über die Innenklasse lässt die meisten Kinder nahe an der Wurzellücke.
- **Erste Gitterblätter (bf2), I0:**
  - ausgeschlossen: f10_c2 r.3: −0,303; f11_c2 r.2: −0,048 und −0,042; f11_c2 r.4: −0,073; f10_c2 r.2: −0,135;
  - laufend: f9_c3 r.1 bei −0,09 bis −0,17, f10_c3 r.1/r.2 bei +0,02 bis +0,05.
- **Wo der Aufwand steckt:** Ein LP an einem Wurzelkind braucht 100–375 Iterationen und 4–22 CPU-min, weil das Schnittebenenverfahren lange ausläuft. Gemessen am selben Kind (RM_A_i36):

  | Variante | Iterationen | CPU |
  |---|---:|---:|
  | Standard, Schrittweiten 16/4/1 | 104 | 258 s |
  | Schrittweiten 4/1 | 64 | 279 s |
  | Schrittweiten 8/1 | 74 | 303 s |
  | Warmstart aus Geschwister | 94 | 197 s |
  | frühe Robustheits-Marge | – | wirkungslos, verworfen |

- **Neu `EARLY_OPEN`** (`code/capped_lp.py`, nur im Start-LP über `tools/node_init.py`, in bf2 auf 0,02):
  - Neue Zeilen heben M nur an (Schnittebenen, solange nichts gelöscht wird). Ein Knoten mit M ≥ need + 0,02 ist mit diesen Spalten also nicht ausschließbar, und das LP endet früh. Die Lücke ist dann eine untere Schranke.
  - Der Ausschluss bleibt unberührt.
- **Neu: Gewichte übertragen** (`tools/wcheck.py`, Nebenprozess `tools/wtransfer_agent.py` je Rechner):
  - Ausstehende Knoten werden gegen die Gewichte bereits ausgeschlossener Knoten desselben Baums geprüft: Zähl-Abstand ≤ 4, Float-Blattkriterium wie `true_check`, etwa 8–11 s statt etwa 10 min LP.
  - Bei Erfolg wird der Zustand mit den Klassen des Knotens als dessen I0 geschrieben. Der Treiber übernimmt ihn, die exakte Prüfung entscheidet wie bei jedem Blatt.
  - Erste Probe: f10_c2 r.3.0.1.7 (hug achsennah statt gekippt) mit den Gewichten von r.3.0.0.7, Überschuss +0,0017 (relativ). Fern- und Nachbarversuche mit Abstand 4 scheiterten bisher.

**Nachtrag 00:55 – Erste Gitterblätter exakt geprüft; Gewichtsübertragung bestätigt; SMT-Kappe:**
- **Exakte Prüfung** (cert_batch: Python- und JS-Prüfer PASS, js_match; VERIFIZIERT-EXAKT):
  - f10_c2 r.3: r.3.0.0.7, r.3.0.0.6; f11_c2 r.2: r.2.0.0.2, r.2.0.0.1; f11_c2 r.4: r.4.0.0.0.0; f10_c2 r.2: r.2.0.0.5.
  - Übertragene Gewichte: f10_c2 r.3.0.1.7 (Quelle r.3.0.0.7, Float-Überschuss +0,0017) und f10_c2 r.2.0.1.6 (Quelle r.2.0.0.5, Float-Überschuss nur +0,00008, exakt PASS).
- **Stand 00:51:**
  - f10_c2 r.2: alle 10 bisher bewerteten Gitterblätter zu (−0,09 … −0,23). Es waren die Blätter mit allen 7 Innenquadraten ≥ 36°; die Blätter mit Innenquadraten unter 36° laufen.
  - f9_c3 r.1: 6 zu (−0,07 … −0,16). f9_c3 r.0: 3 zu, dazu 2 übertragen. f11_c2 r.2: 6 zu, 3 davon übertragen. f9_c4 r.0: r.0.0.1 zu (−0,008).
  - Batch-Übertragung (`tools/wtransfer_agent.py` v2): je Quelle ein Systemaufbau, Minima je Klassenstück einmal, alle offenen Knoten in 15–20 s. Treffer bisher nur bei unmittelbaren Nachbarn (Abstand 2–4).
- **SMT:** s18 hat 16 physische Kerne (32 Threads), s17 8 (16).
  - Bei Vollbelegung kostet jedes LP etwa das 1,6-Fache an CPU-Zeit. Zusätzlich lag die Last nach den Treiber-Neustarts durch weiterlaufende Schritte bei 46 bzw. 32.
  - Weil das Ziel in CPU-h je Wurzel gemessen wird, ist die Reglerkappe seit 00:51 auf 20 (s18) und 10 (s17) gesenkt (`slots/GOV_CAP`).

**Nachtrag 01:27 – Adaptives Gitter für die Wurzeln mit hug-Klassen (S/bf3):**
- **Befund an der Wurzel f10_c2 r.3** (Lücke +0,071; I0, NUMERISCH):
  - Innen ≥ 36° und Wand < 11,8° mit hug frei: ausgeschlossen −0,286 (241 CPU-s, 49 Iterationen).
  - Nur Innen ≥ 36°, Rest frei: zuletzt −0,105 (Probe abgebrochen).
  - Innen mit 1 bzw. 2 Quadraten unter 36°: −0,009 bzw. +0,045 (Zwischenstände).
  - Das volle Gitter (Innen × hug × Wand, 128 Blätter) zerlegt also weit feiner als nötig. Die Blätter mit allen Innenquadraten ≥ 36° hätten ein einziges LP gebraucht statt 16. Weniger Klassen machen jedes LP zudem billiger.
- **Umstellung 01:26** für f10_c2 r.2/r.3/r.4/r.5 und f11_c2 r.2/r.4/r.5:
  - `S/bf3`, Gitter nur über die Innenklasse bei 36°.
  - Weiter verfeinert wird nur dort, wo das LP nicht schließt (Ringteilung, Bandregel, Runden).
  - Optionen: `--sib_warm`, `EARLY_OPEN` 0,02, `BF_MINGAP` 0,012 (unter 0,012 zuerst Runden statt Teilung).
- Die übrigen 7 Wurzeln (f9_c4 r.0, f10_c3 r.0/r.1/r.2, f9_c3 r.0/r.1/r.2) laufen weiter im vollen Gitter (`S/bf2`).
- Die bf2-Bäume der 7 umgestellten Wurzeln sind angehalten (`tools/stop_bf.py`). Ihr Stand bleibt in `S/bf2`, z. B. f10_c2 r.3 mit 16 ausgeschlossenen Blättern bei 10,6 CPU-h.

**Nachtrag 02:20 – Messungen an „Bänder zuerst“; Profil eines Start-LP; offene Teile:**
- **f10_c2 r.3 in bf3:** Das Gitterkind „alle 7 Innenquadrate ≥ 36°“ ist bei I0 ausgeschlossen (−0,095), mit einem einzigen LP. bf2 hatte denselben Bereich in 16 Blätter zerlegt.
- **Offene Teile:** Kinder mit j ≥ 1 Innenquadraten unter 36° liegen bei +0,02 … +0,12.
  - Je Teilung (Ring oder Band) sinkt die Lücke im Median nur um 0,019 bzw. 0,005 … 0,012, bei 4–8 Kindern (`tools/split_gain.py`; 68 Ringteilungen, 23 Gitterteilungen).
  - Der Zensus findet dort keine echten Beinahe-Packungen: f10_c2 r.3 mit j = 2 L − T = 0,142, mit j = 3 0,213. Die Lücke ist also reine LP-Schwäche durch Mischen in breiten Klassen.
- **Profil eines Start-LP** (cProfile, f10_c2-Blatt mit EARLY_OPEN, 10 Iterationen, 105 s Hauptthread):
  - HiGHS 57 s (11 Lösungen), Separation etwa 10 s.
  - Die abschließende UB-Statistik kostete 26 s, also etwa ein Viertel. Sie ist seit 02:08 abgeschaltet (`NODE_UB=1` schaltet sie ein); sie wird nur in der UI angezeigt.
  - Das scheinbare `time.sleep` (138 s) ist der RSS-Wächter-Faden; er kostet keine CPU.
- **LP-Größe:** Von 3 509 Basis-Bahnen sind an der Wurzel 277 aktiv (am Blatt 215); dazu 894 von 3 151 CG-Spalten. Ein Beschneiden inaktiver Basis-Spalten könnte HiGHS beschleunigen, ist aber noch nicht umgesetzt.
- **Laufende Entscheidungstests:**
  - (a) 4 Regel-CG-Runden an zwei offenen Teilen von f10_c2 r.3 (j = 2, 3): Schließen Runden schneller als Teilungen?
  - (b) Wurzelrunden PR8–PR11 für f10_c2 r.2 (nach PR7 noch Gewinne von 0,014 je Runde): Lohnt es, die Wurzel selbst weiter zu verschärfen, bevor zerlegt wird?

**Nachtrag 03:00 – Entscheidungstests; Bündelung auf die aussichtsreichsten Wurzeln:**
- **Runden an offenen Teilen** (f10_c2 r.3.2 mit j = 2, r.3.3 mit j = 3):
  - PR1 kam nach 120 Iterationen nur auf +0,042 bzw. +0,060. Das I0 war bei +0,039 bzw. +0,067 früh beendet, Gewinn also etwa 0,003. Runden sind hier schwach.
  - Die Ringteilung von r.3.2 dagegen: 5 bewertete Kinder, davon 3 sofort zu (−0,311, −0,007, −0,053), 2 offen (+0,026, +0,046).
  - Über alle Bäume senkt die Ringteilung die Lücke im Median um 0,036 (Quartile −0,109 / −0,003, 136 Teilungen), 17 von 64 bewerteten Kindern sofort zu.
- **Wurzelrunden f10_c2 r.2:** PR8 lag bei Iteration 55 auf +0,047 gegenüber +0,057 nach PR7. Etwa 0,01 je Runde bei rund 1 CPU-h.
- **Beschnittene Basis-Spalten** (`NODE_PRUNE_BASE=1`, nur die 277 an der Quelle aktiven von 3 509), am Blatt f10_c2 r.3.0:
  - etwa 2,5-mal schneller je Iteration (5 s statt 16 s);
  - aber schwächer: M nach 95 Iterationen 6,950 statt 6,905 nach 100.
  - Nicht eingeschaltet.
- **Profilkind im offenen Teil j = 2** (Zensus L − T = 0,142):
  - ausgeschlossen mit −0,084 (677 CPU-s);
  - seine Gewichte decken aber nur 0,6 % des feinen Zählgitters dieses Teils ab (5 090 von 891 000 Zählvektoren).
  - Eine Abdeckung durch wenige Gewichte trägt also nicht.
- **Bündelung 02:59** auf die Wurzeln mit den kleinsten offenen Lücken: f10_c2 r.3, f11_c2 r.2, f9_c3 r.0 (s17) sowie f10_c2 r.2, f9_c3 r.1, f9_c3 r.2 (s18), dazu f10_c3 r.1/r.2 (bf4).
- **Angehalten** (Treiber beendet, laufende Schritte rechnen zu Ende): f9_c4 r.0, f10_c3 r.0, f10_c2 r.4/r.5, f11_c2 r.4/r.5.

**Nachtrag 03:40 – Ehrliches Zwischenergebnis (an den Nutzer 03:37); Teilungsvergleich an f10_c2 r.3.2:**
- **Gesamtstand:**
  - Noch keine Wurzel vollständig geschlossen; das Ziel „≤ 40 CPU-h je Wurzel“ ist bisher nicht erreicht.
  - 123 Blattzertifikate exakt PASS, 0 FAIL (VERIFIZIERT-EXAKT), darunter Blätter mit übertragenen Gewichten.
- **Beste Kandidaten** (CPU-h inklusive Wurzel-LP / geschlossene Blätter / offene Knoten):

  | Wurzel | Variante | CPU-h | zu | offen |
  |---|---|---:|---:|---:|
  | f10_c2 r.2 | bf3 | 9,5 | 34 | 61 |
  | f11_c2 r.2 | bf3 | 3,0 | 9 | 52 |
  | f10_c2 r.3 | bf3 | 9,1 | 6 | 41 |
  | f9_c3 r.0 | bf2 | 5,3 | 8 | 78 |

  Ob eine davon unter 40 CPU-h schließt, ist offen (VERMUTUNG: möglich bei etwa 25–40 CPU-h).
- **Teilungsvergleich am offenen Knoten f10_c2 r.3.2** (Lücke etwa +0,04; I0 mit EARLY_OPEN, NUMERISCH):
  - Ringteilung: 5 Kinder, davon 3 sofort zu (−0,311 / −0,007 / −0,053), offen +0,026 / +0,046.
  - Wand bei 11,8°: 7 von 8 bewertet, 1 zu (−0,072), sonst +0,020 … +0,045.
  - Innen-unten bei 20°: bisher +0,038 / +0,045.
  - Die Ringteilung ist dort deutlich besser. Die Regelreihenfolge (Ring vor Band) bleibt.

**Nachtrag 04:00 – Server-Abschaltung vorbereitet (Auftrag 03.10. ≈ 03:48):**
- **Alle eigenen Prozesse beendet** (03:50, `tools/shutdown_mine.py`, explizite PIDs; Kriterium: Arbeitsverzeichnis unter `/root/schranke` und unsere Werkzeuge). Prozesse anderer Sessions sind unberührt.
  - s18: 12 Schleifen, Regler und Proben (budget_guard, slot_gov, root_watch_loop, auto_cert2, bf_cert_loop, wtransfer_agent, Wurzelrunde PR9 von f10_c2 r.2); 5 Baumtreiber (bf2 f9_c3 r.1/r.2, bf3 f10_c2 r.2, bf4 f10_c3 r.1/r.2); 46 Rechenschritte und Prüfungen.
  - s17: 9 Schleifen; 3 Treiber (bf3 f10_c2 r.3, f11_c2 r.2; bf2 f9_c3 r.0); 20 Schritte.
  - Mac: `tools/ui_sync_remote.sh` beendet. UI-Server 8818 und Status-Schleife laufen weiter (lokal).
- **Gesichert nach `archive_servers/s18` (3,2 GB) und `archive_servers/s17` (1,6 GB):**
  - state, certs, logs, tmp (alle Proben), bf, bf_g20, bf2, bf3, bf4, data;
  - die Stopp-Protokolle `stopped_*.txt` mit den Kommandozeilen aller angehaltenen Treiber.
  - bf-Bäume s18: bf2 9 Bäume / 262 Zustände / 51 exakte Prüfungen; bf3 4 / 230 / 18; bf4 2 / 87 / 4.
  - bf-Bäume s17: bf2 5 / 109 / 51; bf3 3 / 114 / 19.
- **Wiederanlauf:** Die bf-Bäume lassen sich in ihrem Verzeichnis mit `tools/bf_restart.sh FAM RID PAR GRID` fortsetzen (Zustand und Zertifikate bleiben gültig). Die Haupt- und Burns-Bäume stehen mit `paused` in `data/root_trees.json` und mit ihren Kommandozeilen in `stopped_*.txt`.
- **Endstand vor der Abschaltung:**
  - Keine Wurzel geschlossen.
  - Bei den 4 aussichtsreichsten Wurzeln wuchs die Zahl offener Knoten noch: f10_c2 r.2 87 offen bei 9,5 CPU-h; f11_c2 r.2 57 offen; f10_c2 r.3 47 offen; f9_c3 r.0 78 offen.
  - Alle 123 bis dahin geprüften Blattzertifikate exakt PASS.
- **Ab jetzt:** Arbeit an neuen Schranken auf dem Mac (10 Kerne, stark fremdbelegt), zuerst analytisch und mit kleinen Rechnungen.

**Nachtrag 05:56 – Neue Schranke „Wandschatten“ (Mac, Details `SCHRANKEN.md` §3a):**
- **Warmstart und Geschwister-LP verworfen** (NUMERISCH, f10_c2 r.3.2.1 bzw. r.3.2):
  - Mit allen Elternzeilen −0,0074 nach 2 486 CPU-s, mit Stützzeilen −0,0074 nach 2 205 CPU-s; der Baum brauchte 2 016 CPU-s.
  - Geschwister im selben LP sind je Kind etwa so teuer wie Einzel-LPs (170–620 CPU-s).
  - Billigere Knoten allein bringen also keinen Durchbruch.
- **Idee:** Ein Quadrat p nahe einer Wand macht Punkte zwischen sich und der Wand unerreichbar. Kein Einheitsquadrat im Behälter kann sie überdecken, ohne p zu überlappen, etwa die Keile unter gekippten Wandquadraten oder einen Spalt unter 1 vor der Wand. Das Punkt-LP überdeckt diese Punkte fraktional mit p-überlappenden Lagen; in jeder echten Packung sind sie leer.
- **Strahl-Schatten CSh(p)**, gültig und BEWIESEN (elementar, `SCHRANKEN.md` §3a):
  - Definition: Schattenpunkte s, deren Strahl in fester Richtung (innere Normale der nächsten Wand) p trifft, wobei die ganze Strecke bis p im Schatten liegt.
  - Satz: In jeder Packung liegt jede Site in höchstens einem Kern oder einem CSh.
  - Folge: Die Zeilen dürfen die Schatten-Sites mitzählen: a'(p) = a(p) + CSh(p).
  - Der Schatten allein ist nicht disjunkt. Taschen zwischen zwei Wandquadraten liegen im Schatten beider (NUMERISCH, stabil bei 3 600 Winkeln); deshalb die Strahlbedingung.
- **Entscheidungstest** (NUMERISCH; Schatten numerisch mit 72 Winkeln plus den kritischen Lagen 0° und Kantenlage von p, Abweichung zu 720 Winkeln 0,3 %; Separation Basis-Sweep plus Wandstichproben):

  | Knoten | ohne Schatten | mit Strahl-Schatten |
  |---|---:|---:|
  | f10_c2 r.3.2 (j = 2) | +0,039 (I0, früh beendet); +0,050 nach 25 Stichproben-Iterationen | feste Zeilen −0,103; nach 7 Iterationen mit voller Separation −0,0150 (läuft, Zuwachs < 0,001 je Iteration) |
  | f10_c2 r.3 (Wurzel, PR7) | +0,071 | +0,018 nach 3 schwachen Iterationen (abgebrochen) |

  - Gewinn je Knoten etwa 0,05–0,065. r.3.2 schließt damit voraussichtlich ohne Teilung; im Baum brauchte r.3.2 eine Ringteilung mit 5 Kindern, 2 davon offen.
  - Die Schattenmasse tragen vor allem gekippte Innenquadrate mit Wandabstand 0,4–0,7 (Spalt unter 1), dazu achsparallele Innenlagen mit Spalt 0,999 und gekippte Wandquadrate.
- **Exakter Weg** (OFFEN, Prototyp `tools/shadow/shadow_cert.py` zertifiziert Schattenregionen über Stützhalbebenen × Winkelintervalle; etwa 10 ms je Region):
  - Bevorzugt als neue Regelart „Schattenregel“: Gewinnmengen {s}, W_1, …, W_r. Sie feuert, wenn der Kern s oder ein W_i enthält; Budget 1.
  - Die Gültigkeit wird je W_i geometrisch zertifiziert: s ∈ CSh'(conv W_i).
  - Klassenminima rechnen dann die vorhandenen Möbius-Boxen exakt. Neu im Prüfer ist nur die geometrische Gültigkeitsprüfung statt „Masken schneiden sich paarweise“.

**Nachtrag 06:49 – Wandschatten: weitere Knoten, Grenzen der Stichproben-Separation, Box-Bibliothek:**
- **Weitere Messungen** (NUMERISCH; Schatten numerisch über den ganzen Behälter, Feld A; Separation Basis-Sweep plus Zufallslagen in Wandnähe):

  | Knoten | ohne Schatten | mit Schatten |
  |---|---:|---:|
  | f10_c2 r.3.2 (j = 2) | ≥ +0,050 | −0,0007 nach 26 Iterationen, stieg noch um etwa 0,0003 je Iteration (abgebrochen) |
  | f10_c2 r.2 (Wurzel, PR7) | +0,057 | feste Zeilen −0,0099; +0,0064 nach 2 Iterationen (läuft) |
  | f10_c3 r.2.4.3 (Burns-nah, PR5) | +0,149 | feste Zeilen +0,085; +0,113 nach 5 Iterationen (läuft) |
  | f10_c2 r.3.2 mit 4 Strahlfeldern statt 1 | – | feste Zeilen −0,110 statt −0,103; Mehrgewinn klein, abgebrochen |

  - Gewinn je Knoten etwa 0,035–0,065, am kleinsten am Burns-nahen Knoten.
  - Die Stichproben-Separation konvergiert langsam und nie sauber, weil Zufallslagen immer neue kleine Verletzungen finden. Für Bäume ist sie zu teuer (≈ 1 CPU-h je Knoten).
- **Daraus folgt die Box-Bibliothek** (`SCHRANKEN.md` §3b): Schatten als zusätzliche Rechtecke im vorhandenen Sweep. Dann laufen Zeilen, exakte Separation und Float-Prüfung über dieselbe Funktion, und der exakte Prüfer braucht nur zusätzliche Rechtecke.
  - **Wandtabelle** (`tools/shadow/wall_table.py`, läuft): Behälter Halbebene, gültig für jede Lage entlang der Wand; je Kippung (0,5°), Spalt (0,01) und Spalte ξ (0,01) die Untergrenze y* der Strahl-Schatten-Spalte.
    - Gegen den numerischen Schatten im ganzen Behälter: 85 % der Treffer, weil die Halbebene nahe Ecken vorsichtig ist; 2 von 27 413 Treffern zu viel (Randfälle); 130-mal schneller.
  - **Boxen** (`wall_boxes.py`): je (Kippung, Höhenklasse 0,01) im Mittel 23 Rechtecke, 97,5 % der Tabellenfläche.
  - **Zertifizierung** (`wall_boxes_cert.py`, Gleitkomma mit Rändern): Probe 3 859 von 4 130 Boxen bestätigt (93 % der Fläche), etwa 15 ms je Box.
  - **Einbau:** `tools/shadow/shadow_sys.py` ergänzt `GenFS.boxes` (Sweep) und `row_sparse` (Zeilen). Eingeschaltet wird das mit `SHADOW_LIB` in `tools/sysbuild.py` und `tools/node_init.py`; der Zustand trägt dann `meta['shadow_lib']`.
  - Damit laufen node_init, rulecg, run_capped und true_check unverändert mit Schatten. Baumverzeichnis `sh1/` (eigene Plätze, 3 Slots).
- **Exakter Prüfer** (OFFEN, Entwurf): `exact_box.geometry_box` bekommt die Bibliotheks-Rechtecke je Kettenintervall exakt rational, nach innen gerundet. Dazu kommt eine Prüfung der Bibliothek in Intervallarithmetik (numba mit nach außen gerundeten Schranken), einmal für alle Zertifikate.

**Nachtrag 07:16 – Wandschatten: Eck-Bibliothek statt Wand-Bibliothek; Endwerte der numerischen Schattenläufe:**
- **Endwerte mit numerischem Schatten im echten Behälter** (Stichproben-Separation, NUMERISCH):
  - f10_c2 r.2 (Wurzel): +0,0127 nach 9 Iterationen, ohne Schatten +0,057.
  - f10_c3 r.2.4.3 (Burns-nah): +0,1186, ohne Schatten +0,149.
  - Gewinn also 0,044 bzw. 0,030.
- **Die Wand-Bibliothek (eine Wand, Halbebene) trägt nicht.**
  - An den Stützlagen von f10_c2 r.3.2 liefert sie keinen einzigen Schattentreffer; der numerische Schatten liefert Σ μ·Schatten = 0,32.
  - Ein node_init-Lauf mit ihr blieb auf dem Wert ohne Schatten: 7,0432 nach 5 Iterationen.
  - Grund: Die tragenden Schatten sind Eck-Schatten gekippter Innenquadrate, etwa (3,308; 3,337; 44°) mit 0,42. Dafür braucht es beide Wände.
- **Neu: Eck-Bibliothek** (`tools/shadow/corner_table.py`, `corner_merge.py`, `shadow_sys2.py`; Rechnung läuft, 4 Prozesse):
  - Kanonische Lagen im Fundamentalbereich F = {c_y ≤ c_x ≤ L/2} im echten Behälter; Kippung [0°, 90°) in 0,5°-Schritten; Mittelpunktgitter 0,02. Je (Kippung, Site) Boxen, vorsichtig erodiert und am Rand von F beschnitten (keine Doppelzählung der D4-Bilder).
  - Sites über Koordinaten zugeordnet; Sites ohne Eintrag bekommen keinen Schatten.
  - Gerechnet für das Site-System von f10_c2 r.3.2: Basis-Sites plus 496 CG-Bahnen.
  - Zertifizierung je Box: `corner_cert.py` (certify_box im echten Behälter); offen.
  - Umschaltung über `SHADOW_KIND=corner` in `sysbuild`/`node_init`. Baumumgebung `sh1/env.sh`, Start `tools/sh_launch.sh`.

**Nachtrag 08:39 – Wandschatten: Der Gewinn war ein Artefakt der Separation. Die robuste Fassung bringt nichts:**
- **Eck-Bibliothek fertig** (`corner_f10c2.pkl`):
  - 197 117 Einträge (Kippung, Site) mit 1,87 Mio. Boxen.
  - Keine Doppelzählung über D4-Bilder und keine Fehltreffer gegenüber dem numerischen Schatten (je 120 Lagen geprüft).
- **LP mit Bibliotheks-Schatten und exakter Separation (Sweep), NUMERISCH:**

  | Knoten | ohne Schatten | mit Schatten |
  |---|---:|---:|
  | f10_c2 r.3.2 | +0,039 nach 10 It. | +0,0457 nach 10 It. (EARLY_OPEN), kein Gewinn |
  | f10_c3 Burns-Profil (voll) | −0,0078 | −0,00775, identisch |
  | f10_c3 Burns, nur Innen verengt | +0,020 | +0,030 nach 10 It. (EARLY_OPEN) |

- **Ursache** (NUMERISCH, `tmp/shadow/fragile.py`, `perturb_check.py`):
  - Die tragenden Lagen der fraktionalen Packung liegen genau an Kontaktschwellen. Beispiel: ein 44°-Innenquadrat nahe der Ecke liegt so, dass ein Eckquadrat gerade noch neben ihm Platz hätte.
  - Der Schatten springt dort: 490 Sites bei c_x + c_y ≤ 2,70, etwa 30 Sites ab 2,72.
  - Ein Hauch weiter hat dieselbe Lage denselben Basiswert und keinen Schatten. Das Klassenminimum ändert sich also nicht.
  - Die Stichproben-Separation des numerischen Schatten-LP hat diese Nachbarlagen verfehlt. Im gespeicherten Burns-Lauf liegen leicht gestörte zulässige Lagen bis −0,048 je Quadrat unter G (int.ring, n = 4).
  - Die früher gemeldeten Gewinne 0,03–0,065 (Nachträge 05:56, 06:49, 07:16) waren deshalb zu optimistisch. Mit vollständiger Separation bleibt praktisch nichts.
- **Zusätzlich gefunden und behoben:** Der numerische Kern (`shadow_nb`) wertete Berührung als Überlappung. Bei Spalt genau 1 galt dadurch der ganze Streifen als Schatten. Jetzt zählt Berührung als erlaubt.
- **Was bleibt** (BEWIESEN bzw. NUMERISCH):
  - Der Satz über Strahl-Schatten gilt und ist exakt prüfbar (`shadow_cert.certify_box`).
  - In echten Beinahe-Packungen ist etwa die Hälfte der Verschwendung Strahl-Schatten (39–52 %).
  - Das LP umgeht ihn aber über Kontaktlagen: Einquadrat-Schatten belasten nur Plätze, die *kein* Quadrat nutzen kann, nicht Plätze, die eins nutzen *könnte*, aber nicht nutzt.
  - Die fraktionale Lösung ist eine Mischung kontaktgesättigter Teilkonfigurationen. Was die echte Packung unmöglich macht, ist ihre gemeinsame Unverträglichkeit (Zählung, Ganzzahligkeit), also eine Information zweiter Ordnung.
- **Weg verworfen** in dieser Form: keine Bäume mit Schatten.

**Nachtrag 08:46 – Neue Strategie: Runden an der Wurzel statt Teilen (Messung aus den archivierten Bäumen):**
- **Teilen ist teuer** (f10_c2 r.2, Baum bf3, 240 Knoten, Stand der Abschaltung; NUMERISCH):
  - Die mittlere Lücke geteilter Knoten sinkt je Ebene nur um etwa 0,01, bei 5–8 Kindern je Teilung: Tiefe 2 +0,055, Tiefe 3 +0,045, Tiefe 4 +0,034, Tiefe 8–10 +0,020.
  - Bis Lücke < 0 bräuchte es etwa 6 Ebenen, also 10³–10⁴ Knoten. Das ist mit keinem Rechner in 40 CPU-h zu schaffen.
- **Runden an der Wurzel sind billiger.** Regel-CG an f10_c2 r.2:

  | Runde | Lücke | CPU auf s18 |
  |---|---:|---:|
  | PR5 | +0,095 | – |
  | PR6 | +0,071 | – |
  | PR7 | +0,057 | 55 min |
  | PR8 | +0,0467 | 65 min (archiviert) |
  | PR9 | auf dem Weg nach etwa +0,036 (Iteration 45, bei der Abschaltung abgebrochen) | – |

  - Gewinn also etwa 0,01 je Runde zu den Kosten *eines* Knotens. Eine Teilungsebene bringt dasselbe zu den Kosten von 5–8 Knoten.
  - Bei gleichbleibendem Gewinn schlösse die Wurzel nach etwa 5 weiteren Runden (PR13), gesamt ≈ 12 CPU-h (VERMUTUNG).
- **Läuft seit 08:45 auf dem Mac** (`tmp/root_rr_mac/run.sh`, je 1 Prozess; Zwischenstand in `tmp/root_rr_mac/summary.txt`):
  - f10_c2 r.2: PR9 bis PR20 ab PR8 (Zustand aus dem s18-Archiv);
  - f10_c2 r.3: PR8 bis PR20 ab PR7.
  - Ein Ausschluss an der Wurzel wäre ein gewöhnliches Regel-Blatt, also exakt prüfbar mit dem vorhandenen Pfad (export_rules, Python- und JS-Prüfer).

**Nachtrag 09:45 – Sättigung verstanden; billigere Runden; Prüfungen f9_c2 r.4/r.5:**
- **f9_c2 r.4 und r.5:** Beide Bäume sind im LP vollständig zu, es fehlten nur exakte Blattprüfungen (15 bzw. 6 Blätter). Alle 21 Zustände liegen lokal; die Prüfung (Export → Python → JS, unverändert) läuft seit 08:56 auf dem Mac in 2 Spuren (`tmp/cert_f9c2/`).
- **Die Wurzelrunden verlieren zwei Drittel jedes Gewinns.** Ausgewertet sind alle archivierten PR-Runden (`tmp/rr_hist/root_rounds.txt`), NUMERISCH.
  - Von der Senkung auf festen Zeilen bleibt nach der Neu-Separation nur etwa ein Drittel; das LP weicht auf Nachbarlagen aus.
  - Hochgerechnete Grenzwerte (VERMUTUNG): f10_c2 r.2 etwa +0,02 … −0,01, f9_c3 r.1 etwa +0,06, f10_c3 r.2 etwa +0,17. Runden allein schließen also die meisten Wurzeln nicht.
- **Kein lokaler Hebel übrig** (NUMERISCH, f10_c2 r.2 PR8; Einzelheiten in SCHRANKEN.md §5):
  - Allgemeine Regeln auf 4–6 Sites (alle maximalen Schnittfamilien) fangen höchstens 1,071 Masse statt 1,054.
  - Die Ganzzahligkeit entlang von Geraden ist nicht verletzt (höchstens 3,77 Quadrate mit Sehne ≥ 1, Grenze 4).
  - **Bepreisung v2** (600 + 600 Spalten, f11_c2 r.2 PR7): 0,0948 → 0,0773 mit 1 407 CPU-s. Je CPU-Sekunde ist das gleich viel wie v1.
- **Teilungen sind oft entartet** (302 archivierte Teilungen, `tools/split_study.py`):
  - Meist behält mindestens ein Kind genau die Elternlücke. Das schlechteste Kind gewinnt im Median 0,000 (x-Teilung) bzw. 0,004 (Neigung).
  - Ursache: Die optimale Dualfläche ist in der Teilungsrichtung breit.
  - Prüfung mit `tools/face_range.py` (Breite der fast-optimalen Fläche je Kandidatenschnitt) läuft.
- **Runden billiger** (`rulecg.py`, `RR_POOL=1`):
  - Das LP enthält nur aktive und neue Spalten; alte Spalten mit negativen reduzierten Kosten werden nachgeladen (Pool-Schließung nach dem ersten Lösen und am Rundenende).
  - An f10_c2 r.2 ist M_first identisch zum vollen System (7,016396), mit 2 037 statt 7 556 Spalten.
  - Je Iteration etwa 40 s statt 100–160 s unter gleicher Last.
  - Die schnelle Kette (Pool, Zeilen-Purge, früher Rundenabbruch) läuft an f10_c2 r.2 ab PR8 (`tmp/rr_fast/`). Export und Prüfer sind unverändert; inaktive Spalten tragen Gewicht 0.

**Nachtrag 10:30 – Schnelle Wurzelrunden gemessen; frischer Baum f10_c2 r.2 gestartet; erste Blätter f9_c2 r.4 exakt:**
- **f9_c2 r.4:** 2 der 15 fehlenden Blätter sind exakt geprüft (r.4.5.3.1.0 und r.4.5.3.1.1: Python PASS, JS PASS, Abgleich gleich; VERIFIZIERT-EXAKT).
  - Jedes Blatt braucht unter der Last ~1 h Wandzeit.
  - Die Reihenfolge ist umgestellt: zuerst die 6 Blätter von r.5 (`tmp/cert_f9c2/laneA|B`), damit eine ganze Wurzel früher zu ist.
- **Schnelle Runden** (`tmp/rr_fast/`; Pool, Zeilen-Purge, früher Abbruch), f10_c2 r.2, NUMERISCH:

  | Runde | Lücke | CPU | Bemerkung |
  |---|---:|---:|---|
  | PR8 (normal, s18) | +0,0467 | 3 931 s | Vergleich |
  | PR9 normal (Mac) | bei It. 35 M = 7,03587 | 2 268 s bis dahin | abgebrochen |
  | PR9f | +0,0357 | 907 s | gleiche Lücke wie normal, 2,5-mal billiger |
  | PR10f | +0,0308 | 1 963 s | davon etwa die Hälfte für 3 Pool-Neustarts (jetzt auf 1 begrenzt) |

  - Der Gewinn je Runde fällt (0,011 → 0,005); die Wurzel nähert sich ihrer Grenze erster Ordnung.
- **Pool im Knoten** (`NODE_POOL=1`, `tools/pool_lp.py`), am Produktionsblatt f10_c2 r.2.4.3.2.1.2.0 auf dem Mac, beide Varianten gleichzeitig:
  - ohne Pool: ausgeschlossen −0,00890, 84 Iterationen, 682 CPU-s, 1,04 GB;
  - mit Pool: ausgeschlossen −0,00837, 71 Iterationen, 486 CPU-s, 0,41 GB.
- **Diagnosen** (NUMERISCH; Einzelheiten in SCHRANKEN.md §5):
  - Das LP weicht neuen Punkt-Sites nur um ~0,002 aus. Trotzdem ist der gesamte Überdeckungs-Überschuss winzig (∫ max(0, Tiefe − 1) = 0,0005).
  - Die Lücke ist also echte fraktionale Raumausnutzung, keine Überlappung. Erste-Ordnung-Schranken stoßen an eine Grenze; Teilungen sind nötig.
- **Frischer Baum f10_c2 r.2** in `ft1/` (`tools/ft_launch.sh`):
  - Wurzel = s0 + PR1–PR10 (PR9/PR10 aus der schnellen Kette); weitere Wurzelrunden, solange sie ≥ 0,004 bringen, dann Teilung wie in der Produktion.
  - Pool in Knoten und Runden; Budget 40 CPU-h für den Baum, zusätzlich zu den Wurzelrunden (bisher ≈ 4,2 h auf s18 und 0,8 h auf dem Mac).
  - Gestartet 10:29.
- **Parallel:** schnelle Ketten für f10_c2 r.3 und f9_c3 r.1 (ab PR7, nice 10); Bündel-Bepreisung an f10_c2 r.2 (PR11c) als Vergleich zur Baumrunde PR11.

**Nachtrag 11:43 – Durchbruch-Kandidat: Spaltenbibliothek aus allen vorhandenen Zuständen:**
- **Beobachtung:** Alle Familien nutzen dieselbe Basis (`tbnb.init_worker`: `kopt.scaled_system(LF)`, unabhängig vom Rundir) und dasselbe native Gitter.
  - Jede Punkt- oder Regel-Bahn aus irgendeinem Zustand ist deshalb eine gültige Spalte für jedes andere LP.
  - Gültigkeit: Die Spalte ist eine Kleddamag-Regel; Kerne einer Packung sind disjunkt. Das gilt unabhängig von Klassen und Wurzel.
- **Bibliotheken** (`tools/lib_build.py`, nur im Quellzustand aktive Spalten):
  - f10_c2: 1 802 Zustände, 27 007 Punkt-Bahnen, 18 739 Regeln;
  - alle Familien: 11 749 Zustände, 166 533 Punkt-Bahnen, 121 528 Regeln.
- **Import in eine Runde** (`rulecg.py`, `RR_IMPORT`):
  - Ein geometrischer Vorfilter mit der symmetrisierten Dualen lässt nur Spalten mit Tiefe bzw. Feuermasse > Budget·(1+λ) durch.
  - Danach die gewöhnliche rc-Prüfung auf den Stützzeilen.
- **Test an f10_c2 r.3** (Eingang PR7, Lücke +0,0708; erstes LP auf festen Zeilen, NUMERISCH):

  | Spalten | M_first − need |
  |---|---:|
  | normale Bepreisung (PR8f) | +0,036 |
  | + Import aus dem Zustand f10_c2 r.2 PR10f | −0,028 |
  | + Import aus der f10_c2-Bibliothek (8 000 Punkte, 6 000 Regeln behalten) | **−0,140** |

  - Das sind Werte vor der Neu-Separation; erfahrungsgemäß bleibt davon ein Teil.
  - Volle Runde mit Import aus r.2 bei Iteration 10: +0,020 (normale Runde an derselben Stelle: +0,055).
- **Läuft:**
  - Runden mit Bibliotheks-Import für f10_c2 r.3 (`tmp/rr_lib/`, je Runde höchstens 3 000 Punkte und 2 000 Regeln).
  - Baum f10_c2 r.2 (`ft1`) mit Bibliotheks-Import und Teilungs-Vorprüfung (Neustart 11:41).
  - Familienbibliotheken für f9_c3, f11_c2, f9_c4 und f10_c3.
- **Zur Kostenfrage:** Die Bibliothek nutzt nur schon vorhandene Rechnungen. Gezählt wird die CPU der Runden und Knoten des Schließwegs; die Herkunft der Spalten wird je Wurzel ausgewiesen.
- **Teilungs-Vorprüfung** (`tools/split_choice.py`, Kinder-LPs auf festen Elternzeilen):
  - An zwei Produktionsknoten war die gewählte x-Teilung der mid-Quadrate entartet: alle Kinder blieben bei der Elternlücke.
  - Die Vorprüfung findet jeweils eine Neigungsteilung einer Innenklasse mit besserem schlechtestem Kind.
  - Nachgeprüft an f10_c2 r.2.4.3.1.4: Ein Kind ist bei I0 ausgeschlossen (−0,0015), eines liegt bei +0,0114. Die Produktionsteilung lieferte 5 Kinder bei +0,011 … +0,012. Ein moderater Gewinn.

**Nachtrag 12:13 – Erste Runde mit Bibliotheks-Import an fünf Wurzeln (NUMERISCH, laufend):**

| Wurzel | Lücke vorher | erstes LP (fest) | Zwischenstand der Runde |
|---|---:|---:|---|
| f10_c2 r.2 (Baum ft1, PR12) | +0,0246 | −0,085 | It. 15: −0,032; True-Check-Überschuss −0,0033 → −0,0015 → −0,0009 |
| f10_c2 r.3 (PR8L) | +0,0708 | −0,113 | It. 10: −0,033 |
| f11_c2 r.2 (PR8L) | +0,0773 | −0,073 | It. 15: −0,002 |
| f9_c3 r.0 (PR7L) | +0,0932 | −0,051 | It. 10: +0,006 |
| f9_c3 r.1 (PR10L) | +0,0637 | −0,034 | It. 20: +0,017 |

- Die Zwischenwerte steigen mit der Neu-Separation noch.
- Ein Ausschluss zählt erst mit positivem True-Check (Float) und danach exakter Prüfung: Verdichtung (`tools/compact_state.py`, Spalten mit Gewicht 0 weg) und der unveränderte Prüfweg (`tools/cert_root.sh` → `cert_batch.sh`).
- **Gestartet 12:13:** f11_c2 r.5, f9_c3 r.2, f10_c2 r.4 mit ihren Familienbibliotheken.
- Familienbibliotheken (nur aktive Spalten):

  | Familie | Zustände | Punkt-Bahnen | Regeln |
  |---|---:|---:|---:|
  | f9_c3 | 1 443 | 20 775 | 15 621 |
  | f11_c2 | 1 336 | 23 663 | 16 410 |
  | f9_c4 | 441 | 7 345 | 4 420 |
  | f10_c3 | 2 102 | 27 018 | 20 282 |

**Nachtrag 12:47 – f9_c2 r.5 exakt geschlossen (VERIFIZIERT-EXAKT):**
- Baumzertifikat `certs/tree_f9_c2_r.5_cert.json`: **PASS**.
  - 24 Knoten, 17 Blätter, alle 17 exakt (Python-Prüfer PASS, unveränderter JS-Prüfer PASS, Abgleich gleich).
  - Baumstruktur nachgespielt mit `tbnb_certify.replay` (unverändert); kleinster Überschuss 1 400 363.
- Die letzten 6 Blätter (r.5.5.3.0–r.5.5.3.5) sind heute auf dem Mac geprüft, je 6–30 min CPU.
- **CPU:**
  - Baum 15,6 CPU-h (Produktion, s18);
  - Prüfung der 6 Blätter auf dem Mac ≈ 2,6 CPU-h;
  - die übrigen 11 Blattprüfungen liefen früher auf s18.
  - Damit liegt die Wurzel unter 40 CPU-h.
- **f9_c2 r.4:** 4 der 15 fehlenden Blätter sind exakt geprüft; die übrigen 11 laufen in 2 Spuren.

**Nachtrag 14:23 – Bibliotheks-Runden: Stand und ein Engpass (NUMERISCH):**
- **Lücke nach Bibliotheks-Runden:**

  | Wurzel | vorher | nach Runden mit Import |
  |---|---:|---|
  | f11_c2 r.2 | +0,0773 | PR8L +0,0067; PR9L läuft (It. 40: −0,003) |
  | f11_c2 r.4 | +0,1039 | PR8L +0,0562 → PR9L +0,0463 → PR10L +0,0384 |
  | f10_c2 r.4 | +0,1122 | PR8L +0,0592 → PR9L +0,0529 |
  | f10_c2 r.2 | +0,0246 | PR12: It. 45 −0,019 |
  | f10_c2 r.3 | +0,0708 | PR8L: It. 45 −0,011 |
  | f9_c3 r.0 | +0,0932 | PR7L: It. 35 +0,024 |

  - Die erste Runde bringt das Meiste; danach etwa 0,01 je Runde.
  - Die Läufe unter 0 konvergieren zäh (Iteration 100–350 s bei Last 20–45).
- **Engpass: fehlende Spalten während der Neu-Separation.**
  - Am Rundenende von f10_c2 r.2 PR12 fehlten 3 060 alte Spalten mit stark negativen reduzierten Kosten (bis −14). Das LP lief also mit zu wenigen Spalten, und sein Wert lag zu hoch.
  - Neu (`RR_REFRESH_IT`): Die Runde läuft in Abschnitten. Nach jedem Abschnitt werden die reduzierten Kosten aller Spalten der Runde unter der aktuellen Dualen geprüft, fehlende nachgeladen und das LP mit allen Zeilen neu aufgebaut. Test an f11_c2 r.2 läuft.
- **Betriebsfehler (meiner):** Pausieren mit SIGSTOP lässt die Wanduhr-Zeitgrenzen von HiGHS ablaufen. f9_c3 r.1 PR10L brach dadurch mit `LPTimeout` ab, ohne Zustand.
  - Wird ab PR9f neu gerechnet.
  - Künftig wird Vorrang nur noch über `renice` gesteuert, nicht über Pausieren.

**Nachtrag 15:26 – Auffrischung während der Runde wirkt; Stand der Wurzeln (NUMERISCH):**
- **Test an f11_c2 r.2** (PR9T ab PR8L, `RR_REFRESH_IT=8`, Verkleinerung nach dem ersten Lösen):
  - Das auf 664 Spalten verkleinerte LP stieg in 5 Iterationen auf M = 7,208, weil ihm Spalten fehlten.
  - Die erste Auffrischung lud 2 213 Spalten nach (rc bis −4,78); M fiel auf 6,986.
  - Spätere Auffrischungen laden immer weniger nach (+162 bei It. 24).
- **Folgerung:** Die bisherigen Bibliotheks-Runden ohne Auffrischung haben ihre LP-Werte **überschätzt**; die tatsächlichen Werte liegen niedriger. Alle Ketten laufen jetzt mit Auffrischung (`tmp/rr_lib/run.sh`, Baum `ft1`).
- **Zwischenstände** (fertige Runden: Lücke am Rundenende; laufende Runden: Iteration):

  | Wurzel | vorher (normale CG) | Bibliotheks-Runden |
  |---|---:|---|
  | f10_c2 r.2 | +0,0246 | PR12 mit Auffrischung: It. 16 −0,034 (läuft) |
  | f10_c2 r.3 | +0,0708 | PR8L neu mit Auffrischung: It. 5 −0,026 (läuft) |
  | f11_c2 r.2 | +0,0773 | PR8L +0,0067; PR9T: It. 29 −0,005 (läuft) |
  | f11_c2 r.4 | +0,1039 | +0,0562 → +0,0463 → +0,0384 → +0,0287; PR12L läuft |
  | f11_c2 r.5 | +0,1008 | PR9L +0,0501; PR10L läuft |
  | f10_c2 r.4 | +0,1122 | +0,0592 → +0,0529; PR11L läuft |
  | f9_c3 r.1 | +0,0637 | PR10L läuft (It. 5 +0,014) |
  | f9_c3 r.2 | +0,0999 | PR8L läuft (It. 0 +0,027) |
  | f9_c3 r.0 | +0,0932 | neu in der Warteschlange (alter Lauf in IPM festgefahren) |

- **Warteschlange:** f10_c2 r.5, f9_c4 r.0 (Bibliothek f9_c3+f9_c4), f10_c3 r.0–r.2 (Bibliothek f10_c3+f10_c2+f11_c3), f9_c3 r.0.
- **f9_c2 r.4:** 10 der 15 fehlenden Blätter exakt geprüft, 5 laufen.

**Nachtrag 16:43 – f9_c2 r.4 exakt geschlossen (VERIFIZIERT-EXAKT):**
- Baumzertifikat `certs/tree_f9_c2_r.4_cert.json`: **PASS**.
  - 50 Knoten, 33 Blätter, alle exakt (Python-Prüfer PASS, unveränderter JS-Prüfer PASS, Abgleich gleich).
  - Baumstruktur nachgespielt mit `tbnb_certify.replay`; kleinster Überschuss 2 041 743.
- Die 15 heute fehlenden Blätter sind auf dem Mac geprüft.
- **CPU:** Baum 28,2 CPU-h (Produktion, s18); die Mac-Prüfungen der 21 Blätter von r.4 und r.5 zusammen ≈ 10 CPU-h (user). Damit liegt die Wurzel unter 40 CPU-h.
- **Damit sind heute f9_c2 r.4 und r.5 geschlossen.** Von 16 unvollständigen Wurzelfällen bleiben 14 offen; sie laufen mit Bibliotheks-Runden.

**Nachtrag 20:12 – Bibliotheks-Ketten mit Auffrischung (NUMERISCH, laufend):**

| Wurzel | vorher | Verlauf der Runden (Lücke am Rundenende) | laufende Runde |
|---|---:|---|---|
| f10_c2 r.2 | +0,0246 | PR12 −0,0215 (Budget) | PR13L: −0,031 bei It. ~13 |
| f10_c2 r.3 | +0,0708 | PR8L neu gestartet (Zeilenfilter) | PR8L: −0,025 |
| f10_c2 r.4 | +0,1122 | +0,0592 → +0,0529 → … → PR11L +0,0100 | PR12L: −0,009 |
| f11_c2 r.2 | +0,0773 | +0,0067 → −0,0055 (PR9T, Budget) → −0,0055 (PR10L, Budget) | PR11L: −0,015 (erstes LP) |
| f11_c2 r.4 | +0,1039 | +0,056 → +0,046 → +0,038 → +0,029 → +0,017 | PR13L flach bei +0,011 |
| f11_c2 r.5 | +0,1008 | +0,050 → +0,024 | PR11L flach bei +0,014 |

- Vier Wurzeln liegen in der laufenden Runde unter der Grenze. Ein Ausschluss braucht die volle Konvergenz mit positivem True-Check, danach die exakte Prüfung.
- Die Runden laufen wegen der Last (25–40, auch durch andere Prozesse) langsam, 1–3 min je Iteration.
- Warteschlange danach: f9_c3 r.0/r.1/r.2, f10_c2 r.5, f9_c4 r.0, f10_c3 r.0–r.2.

**Nachtrag 22:55 – f11_c2 r.2 an der Wurzel exakt geschlossen (VERIFIZIERT-EXAKT):**
- **Runde PR11L** (Regel-CG, Bibliothek `tmp/lib/f11_c2_active.pkl`, Auffrischung alle 8 It.):
  - voll konvergiert (Schrittweite 1, keine verletzte Zeile), M = 6,99701 < need 7, Lücke −0,0030;
  - Float-True-Check Überschuss +2,5·10⁻⁵ (NUMERISCH).
- **Exakte Prüfung** (`tools/cert_root.sh`):
  - Verdichtung auf die Spalten mit Gewicht > 0: 2 912 → 258 Punkt-Bahnen, 2 305 → 857 Regeln; Basis-Präfix unverändert;
  - danach der unveränderte Prüfweg Export → Python → JS → Abgleich;
  - Python-Prüfer **PASS**: Σ n·Γ = 120 002 983 863 > Budget 119 999 995 440, Überschuss 2 988 423 Einheiten, Profil [6, 2, 2, 7], 499 s;
  - JS-Prüfer **PASS** (1 393 s), Abgleich gleich;
  - Zertifikat `certs/f11_c2_r.2_PR11L_cert.json` (SHA-256 73e6ee5a…).
- **Baumzertifikat** `certs/tree_f11_c2_r.2_cert.json`: **PASS** (1 Knoten, 1 Blatt, exakt; `tools/tree_certify.py` unverändert).
  - Die Baumdatei schreibt neu `tools/root_tree.py` (Knotenart `root_chain`, Runden und CPU aus den Runden-Logs).
  - Der frühere Teilungsbaum (148 Knoten, 17,3 CPU-h, nicht geschlossen) ist nach `state/tree_f11_c2_r.2.json.vor_wurzelschluss_2240` gesichert; seine Knoten zählen nicht mehr in der Summe.
- **CPU der Wurzelkette: 9,17 CPU-h**, dazu die Prüfung ≈ 0,5 CPU-h.
  - Die Kette: s0, PR1–PR7 (Produktion bzw. Mac), PR8L, die abgebrochene PR9L (1,06 h), PR9T, PR10L (3,08 h), PR11L (1,76 h).
  - Ehrlich: Die Bibliothek enthält Spalten aus ≈ 1 350 vorhandenen f11_c2-Zuständen (Wurzelrunden und Baumknoten, auch des alten r.2-Baums); deren Erzeugung ist nicht eingerechnet.
  - Mit dem alten r.2-Baum (17,3 CPU-h) sind es ≈ 27 CPU-h, also unter 40.
- **Stand: 138 von 151 Wurzelfällen exakt geschlossen, 13 offen.**
- **Laufend** (NUMERISCH, 22:55):

| Wurzel | Runde | M | Stand |
|---|---|---:|---|
| f10_c2 r.2 | PR13L | 6,98659 | Schrittweite 16 ohne Verletzung, Feinschritte folgen |
| f10_c2 r.3 | PR8L | 6,99552 | It. 35, 88 verletzte Zeilen |
| f10_c2 r.4 | PR12L | 7,00138 | It. 60, steigt noch |
| f11_c2 r.4 | PR15L | 6,99942 | It. 45 |
| f11_c2 r.5 | PR13L | 7,00105 | It. 40 |
| f9_c3 r.1 | PR10L | 8,03068 (need 8) | It. 10, globale Bibliothek; vorher +0,0637 |

- Die globale Bibliothek ist um 22:35 neu gebaut: 11 782 Zustände, 167 057 Punkt-Bahnen, 121 963 Regeln.
  - Die nächsten Runden übernehmen sie automatisch.
- Die Warteschlange (MAXRUN 6) startet nach f9_c3 r.1: f9_c3 r.0/r.2, f10_c2 r.5, f9_c4 r.0, f10_c3 r.0–r.2.

**Nachtrag 00:01 (04.10.) – f10_c2 r.2 an der Wurzel exakt geschlossen (VERIFIZIERT-EXAKT); Fehler im Zeilen-Purge behoben:**
- **f10_c2 r.2, Runde PR13L** (Bibliothek `f10_c2_active`, Auffrischung):
  - voll konvergiert, M = 6,98661 < need 7, Lücke −0,0134; Float-True-Check Überschuss +1,2·10⁻⁴ (NUMERISCH);
  - exakte Prüfung (automatisch, `tmp/rr_lib/autocert.sh` → `tools/cert_root.sh`): Verdichtung 3 361 → 330 Punkt-Bahnen, 2 632 → 839 Regeln;
  - Python-Prüfer **PASS**: Σ n·Γ = 120 014 698 834 > Budget 119 999 995 112, Überschuss 14 703 722, Profil [7, 2, 2, 6], 648 s;
  - JS-Prüfer **PASS** (2 095 s), Abgleich gleich;
  - Baumzertifikat `certs/tree_f10_c2_r.2_cert.json` **PASS** (1 Knoten, 1 Blatt). Der alte Teilungsbaum (215 Knoten, 18,7 CPU-h) liegt in `state/tree_f10_c2_r.2.json.vor_wurzelschluss_2356`.
- **CPU f10_c2 r.2:** Wurzelkette 12,23 CPU-h, alle Runden-Logs des Falls mitgezählt, auch abgebrochene Varianten (PR13L_alt, PR13L_alt2) und Versuche (PR9f–PR12c).
  - Mit dem alten Baum sind es ≈ 30,9 CPU-h, also unter 40.
  - Die Bibliothek stammt aus vorhandenen Zuständen; deren Erzeugung ist nicht eingerechnet.
- **Stand: 139 von 151 Wurzelfällen exakt geschlossen, 12 offen.**
- **Messung LP-Größe** (`tools/lp_speed.py` am konvergierten f11_c2 r.2 PR11L, NUMERISCH):
  - Von 13 295 Zeilen sind nur 2 692 straff (Schlupf < 10⁻⁶), 1 170 haben ein Dual > 0; fast alle übrigen liegen mit Schlupf < 0,01 knapp darüber.
  - Das LP nur aus den straffen Zeilen hat dasselbe M (6,997010).
  - Kaltes Lösen 9,5 s statt 232 s, warmes Nachlösen nach +150 Zeilen 5–17 s statt 31–78 s CPU.
  - Der bisherige Purge (Schlupf > 2 % von max(1, G) über 15 Lösungen) greift fast nie; die LPs wachsen auf 13 000–15 000 Zeilen, 1–5 min je Iteration.
- **Fehler gefunden und behoben** (`code/capped_lp.py`, `purge_old`):
  - Nach dem Löschen von Zeilen gehörten die Duale des letzten Solves (`lp.mu`, `lp.rowval`) nicht mehr zu `lp.placements` (Indexverschiebung).
  - Der A/B-Test mit scharfem Purge brach daran ab (IndexError in der Auffrischung).
  - In der Produktion, wo der alte Purge selten löscht, konnte das still die Spaltenwahl und den Zeilenfilter der Auffrischung verfälschen. Die Gültigkeit ist unberührt: Ausschlüsse entscheiden True-Check und exakte Prüfung.
  - Jetzt werden `mu` und `rowval` mit denselben Zeilen gekürzt.
- **Neu für künftige Runden** (per Umgebung, Standard unverändert):
  - `PURGE_SLACK`/`PURGE_AGE` (Schwelle und Alter des Purge);
  - `CHECK_BELOW` (periodische Float-Prüfung schon nahe der Grenze);
  - `RR_STOP_FILE` (laufende Runde sauber beenden, Zustand bleibt).
  - Der A/B-Test des scharfen Purge (f11_c2 r.2, PR10L → PR11Q, `tmp/rr_purge/`) läuft.

**Nachtrag 01:28 – Schärferer Zeilen-Purge: A/B-Test und Folgerung (NUMERISCH):**
- **Test:** dieselbe Runde wie f11_c2 r.2 PR11L (Eingang PR10L), mit `PURGE_SLACK=1e-4 PURGE_AGE=3 RR_ROW_SLACK=1e-4 RR_POOL_PASSES=0`, Ausgabe `tmp/rr_purge/`.
  - Die Bibliotheksdatei war inzwischen neu gebaut; die Spalten unterscheiden sich daher leicht. Ein exakter Vergleich ist es nicht.
- **Startphase:** 268 s statt 1 076 s, weil die Pool-Schließungsläufe entfallen; die Auffrischung holt fehlende Spalten ohnehin.
- **Je Iteration in Schrittweite 16:** ≈ 19 s statt ≈ 46 s CPU; das LP hat 1 300–3 000 statt 5 700–15 000 Zeilen.
  - Dafür mehr Iterationen: Stillstand erst bei It. 169 statt 108, weil gelöschte, fast straffe Zeilen als kleine Verletzungen wiederkehren.
- **Fehlschlag in den Feinstufen:**
  - Schrittweite 1 endete im Stillstand mit Restverletzung 1,3·10⁻⁴.
  - Der True-Check scheiterte deshalb bei M = 6,99884 < 7; die Runde lief mit Auffrischung weiter.
  - Abgebrochen nach 4 801 s CPU (user+sys). Die Originalrunde war bei 6 348 s sauber ausgeschlossen.
- **Folgerung, umgesetzt um 01:28 in `code/capped_lp.py`:** Mit `PURGE_SLACK` wird nur in der gröbsten Schrittweite gelöscht. In den Feinstufen bleiben alle Zeilen, damit die Konvergenz sauber endet wie bisher.
- **Produktion mit den neuen Einstellungen:** f9_c3 r.1 PR12L brauchte 1 042 s CPU für −0,0125 (+0,0258 → +0,0133). Die Vorrunde PR11L mit alten Einstellungen brauchte 3 963 s für −0,0064.
  - Weite Runden, die flach enden, profitieren am meisten.
- **Weitere Ergebnisse:**
  - f9_c3 r.0 PR7L (erste Runde mit globaler Bibliothek, alte Einstellungen): +0,0932 → +0,0460;
  - f9_c3 r.1 PR10L/PR11L: +0,0637 → +0,0322 → +0,0258;
  - f10_c2 r.4 PR12L: Wandzeit-Budget bei Lücke −0,0009 (LP mit 15 000 Zeilen, Last ≈ 20). PR13L läuft mit den neuen Einstellungen und liegt bei −0,014; die periodische Prüfung nähert sich null (Überschuss −0,0005).
- **Panne:** `run.sh` war 00:33–00:44 nicht ausführbar (x-Bit fehlte nach dem Tausch); f10_c2 r.4 startete deshalb erst um 00:44. Sonst ohne Folgen.

**Nachtrag 02:24 – Rundenendwerte sind nur untere Schranken; Spaltenverlust zwischen Runden behoben (NUMERISCH):**
- **Messung** (`tools/converge_state.py`: alle Spalten und Zeilen des Zustands, Separation bis zum Stillstand in Schrittweite 16, ohne Purge):
  - Der gespeicherte Zustand von f9_c3 r.1 PR13L konvergiert gegen M ≈ 8,029 (Lücke ≈ +0,029; bei It. 60: 8,02795).
  - Gemeldet wurde +0,0080: der Wert direkt nach der letzten Auffrischung, also eine untere Schranke weit vor der Konvergenz.
  - Seit dem Rundenende mit Auffrischung (03.10.) gilt das für alle gemeldeten Lücken von Runden, die mit not_excluded enden.
  - Ausschlüsse sind davon nicht betroffen: Sie verlangen Konvergenz, True-Check und exakte Prüfung.
- **Rückschritt mit den Einstellungen von 00:33:** Die Flach-Werte von f9_c3 r.1 (M beim Abbruch, vergleichbarer) stiegen von 8,0217 (PR12L) über 8,0283 auf 8,043 / 8,040 / 8,041 (PR14L–PR16L).
- **Ursache 1:** Der scharfe Zeilenfilter bei der Auffrischung (`RR_ROW_SLACK=1e-4`) baut das LP mit ≈ 1 500 Zeilen neu auf. Die Runde endet direkt danach mit unreifem w.
- **Ursache 2:** Das Verdichten am nächsten Rundenstart (`RR_COMPACT`) behält nur Spalten mit w > 0.
  - Im Zustand PR13L haben nur 313 Spalten w > 0, aber 374 Spalten mit w = 0 haben rc < 0 und 1 367 haben rc < 0,02 unter den gespeicherten Dualen.
  - Diese gingen verloren. Die Bibliothek kann sie nicht zurückbringen, sie enthält nur aktive Spalten.
- **Korrekturen** (`run.sh` ab 02:06 bzw. 02:23; laufende Ketten wechseln nach ihrer laufenden Runde über `stopchain` und `tmp/rr_lib/chain_switch.sh`):
  - Zeilenfilter der Auffrischung wieder 0,05;
  - `PURGE_AGE=6` statt 3, ein Pool-Schließungslauf;
  - neu `RR_COMPACT_RC=0.05` (`tools/rulecg.py`): Beim Verdichten bleiben auch Spalten mit w = 0 und rc < 0,05. Test PR13L: 3 090 → 1 438 Punkte und 2 340 → 1 205 Regeln statt nur der aktiven.
  - Purge in der Schleife bleibt (nur Schrittweite 16, Schwelle 10⁻⁴).
- **Import-Kappen:** A/B an f9_c3 r.0 (PR9L 3 000/2 000 gegen PR9X 8 000/6 000) läuft.
- **f10_c2 r.4 PR13L** (Einstellungen von 00:44): M 6,99448 bei It. 115, periodische Prüfung Überschuss −0,00005, also kurz vor positiv.

**Nachtrag 02:56 – Rundensteuerung nachgeschärft (NUMERISCH):**
- **f9_c3 r.1 mit den korrigierten Einstellungen** (PR18L, `RR_COMPACT_RC`, Zeilenfilter 0,05): Flach-Wert 8,0244 bei 950 s CPU.
  - Vorher lag der konvergierte Wert bei ≈ 8,0287 (PR13L); in PR14L–PR16L war es Rückschritt auf ≥ 8,040.
- **Import-Kappen, A/B an f9_c3 r.0** (gleicher Eingang PR8L, gleicher Code):
  - 3 000/2 000 Spalten (PR9L): Flach-Wert 8,0392, 1 338 s CPU;
  - 8 000/6 000 (PR9X, `tmp/rr_caps/`): Flach-Wert 8,0178 beim ersten Flach-Abbruch, nach weiteren Auffrischungen 8,0095; etwa dreifache CPU; läuft noch.
  - Die größeren Kappen bringen in einer Runde so viel wie mehrere normale Runden.
- **Folge in `run.sh`** (neue Runden; f9_c3 r.0/r.1 wechseln nach ihrer laufenden Runde): Die Kappen richten sich nach der Lücke des Eingangs (`tools/state_gap.py`, Flach-Wert): über 0,01 werden 8 000/6 000 Spalten importiert, sonst 3 000/2 000.
- **Ehrlichere Rundenzeilen:** `summary.txt` zeigt jetzt neben der gemeldeten Lücke den Flach-Wert (`flach`), also M vor der letzten Auffrischung.
- **Vorsicht bei den Spalten „gap" in summary.txt:** Für Runden mit not_excluded sind es untere Schranken. Beispiele für Flach-Werte:
  - f9_c3 r.0 PR11L +0,0260 (gemeldet +0,0148);
  - f11_c2 r.4 PR15L +0,0008 (gemeldet −0,0009);
  - f10_c2 r.3 PR8L −0,0022 (gemeldet −0,0073).

**Nachtrag 03:54 – f10_c2 r.4 an der Wurzel exakt geschlossen (VERIFIZIERT-EXAKT); f10_c2 r.3 ausgeschlossen, Prüfung läuft:**
- **f10_c2 r.4, Runde PR13L** (globale Bibliothek, Einstellungen von 00:44):
  - Ausschluss über die periodische Float-Prüfung (`CHECK_BELOW`) bei M = 6,99487, Lücke −0,0051, It. 228, 6 684 s CPU; Float-Überschuss +1,9·10⁻⁵;
  - Verdichtung 3 467 → 188 Punkte, 3 110 → 968 Regeln;
  - Python-Prüfer **PASS**: Σ n·Γ = 120 002 309 163 > Budget 119 999 995 052, Überschuss 2 314 111, Profil [7, 2, 1, 1, 6], 817 s;
  - JS-Prüfer **PASS** (2 022 s), Abgleich gleich;
  - Baumzertifikat `certs/tree_f10_c2_r.4_cert.json` **PASS** (1 Knoten, 1 Blatt). Der alte Baum (209 Knoten, 26,4 CPU-h) liegt in `state/tree_f10_c2_r.4.json.vor_wurzelschluss_0350`.
- **CPU f10_c2 r.4:** Wurzelkette 10,90 CPU-h, alle Runden-Logs mitgezählt (auch PR12L mit Budget 3,55 h und der abgebrochene Start von PR13L).
  - Mit dem alten Baum sind es ≈ 37,3 CPU-h, also knapp unter 40.
- **f10_c2 r.3, Runde PR9L** (Einstellungen von 01:51): ausgeschlossen, Lücke −0,0201, 5 078 s CPU; die exakte Prüfung folgt automatisch.
- **f11_c2 r.5:**
  - PR13L mit alten Einstellungen hing in Simplex-Zeitgrenzen mit IPM-Rückfall (15 600 Zeilen, > 20 min je Iteration) und wurde um 03:32 nach 4,73 CPU-h abgebrochen; mitgezählt.
  - Neustart ab PR12L mit den aktuellen Einstellungen.
- **Stand: 140 von 151 Wurzelfällen exakt geschlossen, 11 offen.**

**Nachtrag 04:31 – f10_c2 r.3 an der Wurzel exakt geschlossen (VERIFIZIERT-EXAKT); große Importe wirken:**
- **f10_c2 r.3, Runde PR9L** (Einstellungen von 01:51):
  - M = 6,97994, Lücke −0,0201, 5 078 s CPU; Float-Überschuss +3,4·10⁻⁴;
  - Python-Prüfer **PASS**: Σ n·Γ = 16 127 314 373 > Budget 16 121 902 572, Überschuss 5 411 801, Profil [7, 2, 1, 7], 755 s;
  - JS-Prüfer **PASS** (1 159 s), Abgleich gleich;
  - Baumzertifikat **PASS** (1 Knoten). Der alte Baum (90 Knoten, 13,3 CPU-h) liegt in `state/tree_f10_c2_r.3.json.vor_wurzelschluss_0428`.
- **CPU f10_c2 r.3:** Wurzelkette 18,52 CPU-h, mit allen Varianten und der 4,85-h-Runde PR8L mit alten Einstellungen. Mit dem alten Baum ≈ 31,9 CPU-h.
- **Stand: 141 von 151 Wurzelfällen exakt geschlossen, 10 offen.**
- **Große Importe (8 000/6 000) in der ersten Bibliotheksrunde** (NUMERISCH, Flach-Werte bzw. laufend):
  - f9_c3 r.2: +0,0999 → +0,0349;
  - f10_c2 r.5: +0,1188 → M ≈ 6,997–7,010 in der laufenden Runde;
  - f9_c4 r.0: +0,1196 → ≈ +0,058.
  - f9_c3 r.0 und r.1 liegen in ihren laufenden Runden unter der Grenze (M ≈ 7,976 bzw. 7,983, need 8).
- **Nachteil:** Die erste Auffrischung holte bis zu +12 000 Spalten ins LP, die Iterationen dauerten dann 70–280 s.
  - Neu `RR_REFRESH_MAXADD=3000` (`tools/rulecg.py`, `run.sh` ab 04:17): höchstens die 3 000 Spalten mit kleinstem rc je Auffrischung.
  - Die laufenden Ketten stellen nach ihrer Runde um.
- **CPU-Bilanz der offenen Fälle** (Wurzelkette ohne laufende Runde, dazu der alte Baum):

| Fall | Kette | alter Baum | Summe |
|---|---:|---:|---:|
| f9_c3 r.0 | 6,4 h | 24,2 h | 30,6 h |
| f9_c3 r.1 | 8,8 h | 30,8 h | 39,5 h |
| f9_c3 r.2 | 4,5 h | 19,5 h | 24,0 h |
| f9_c4 r.0 | 1,6 h | 19,8 h | 21,4 h |
| f10_c2 r.5 | 3,0 h | 27,2 h | 30,3 h |
| f10_c3 r.0 | 3,1 h | 23,0 h | 26,0 h |
| f10_c3 r.1 | 2,2 h | 20,7 h | 22,9 h |
| f10_c3 r.2 | 2,3 h | 24,8 h | 27,1 h |
| f11_c2 r.4 | 8,8 h | 20,6 h | 29,5 h |
| f11_c2 r.5 | 10,1 h | 25,7 h | 35,8 h |

  - Rechnet man die alten Bäume mit, liegt f9_c3 r.1 schon an der Grenze von 40 h. Die Ketten allein liegen überall weit darunter.

**Nachtrag 05:53 – f11_c2 r.4 an der Wurzel exakt geschlossen (VERIFIZIERT-EXAKT):**
- **f11_c2 r.4, Runde PR16L** (Einstellungen von 01:42):
  - voll konvergiert, M = 6,99913, Lücke −0,0009, It. 264, 8 925 s CPU; Float-Überschuss +1,7·10⁻⁵;
  - Verdichtung 3 424 → 154 Punkte, 3 056 → 1 054 Regeln;
  - Python-Prüfer **PASS**: Σ n·Γ = 120 001 980 108 > Budget 119 999 994 912, Überschuss 1 985 196, Profil [6, 2, 1, 1, 7], 880 s;
  - JS-Prüfer **PASS** (2 456 s), Abgleich gleich;
  - Baumzertifikat **PASS** (1 Knoten). Der alte Baum (210 Knoten, 20,6 CPU-h) liegt in `state/tree_f11_c2_r.4.json.vor_wurzelschluss_0548`.
- **CPU f11_c2 r.4:** Wurzelkette 11,37 CPU-h; mit dem alten Baum ≈ 32,0 CPU-h.
- **Stand: 142 von 151 Wurzelfällen exakt geschlossen, 9 offen:** f9_c3 r.0/r.1/r.2, f9_c4 r.0, f10_c2 r.5, f10_c3 r.0/r.1/r.2, f11_c2 r.5.
- **Rundensteuerung:** Die Auffrischungen füllten das LP schrittweise auf 9 000–13 000 Spalten (je 3 000), Iterationen 150–380 s.
  - Seit 05:44 fallen bei jeder Auffrischung alle Spalten mit w = 0 und rc > 0,05 aus dem LP (`RR_DROP_RC=0.05` statt 0,3).
  - Sie bleiben in der Auffrischungsmenge und im Zustand (`RR_COMPACT_RC`). Die Ketten stellen nach ihrer laufenden Runde um.

**Nachtrag 07:29 – Verlauf der offenen Fälle, Rundensteuerung (NUMERISCH):**
- **Flach-Werte der letzten Runden** (Lücke vor der letzten Auffrischung):

| Fall | Verlauf | CPU der Runde |
|---|---|---:|
| f9_c3 r.2 | PR8L +0,0349 → PR9L +0,0152 | 5 047 s |
| f10_c3 r.0 | PR7 +0,1305 → PR8L +0,0662 | 5 612 s |
| f9_c4 r.0 | PR7L +0,0742 → PR8L +0,0479 | 6 531 s |
| f9_c3 r.0 | PR12L +0,0138 → PR13L **−0,0059** | 11 719 s |

  - f9_c3 r.0 PR13L lag schon unter der Grenze, lief aber ins Wandzeit-Budget (14 000 s; Last ≈ 20, Iterationen bis 6 min). PR14L setzt fort.
- **Ursache der langsamen Runden** (Profil mit `sample`): fast nur HiGHS-Dualsimplex. Die LPs hatten 9 000–13 000 Spalten. Die Zustände wuchsen bis 27 700 Spalten; davon hatten 17 000 rc < 0,05 und wurden mitgenommen.
- **Korrekturen** (`run.sh`; Ketten wechseln nach ihrer Runde):
  - `RR_DROP_RC=0.05` (Spalten mit w = 0 und rc > 0,05 fallen bei jeder Auffrischung aus dem LP);
  - `RR_COMPACT_MAX=3000` (beim Verdichten höchstens 3 000 Spalten mit w = 0, die mit kleinstem rc);
  - Wandzeit-Budget je Runde 20 000 s.
- **Stand: 142 von 151 exakt geschlossen.** Die 9 offenen Fälle laufen; f10_c3 r.1/r.2 warten auf einen freien Platz (7 parallel).

**Nachtrag 09:41 – Verlauf der offenen Fälle (NUMERISCH, Flach-Werte):**

| Fall | Verlauf (Flach-Wert = Lücke vor der letzten Auffrischung) |
|---|---|
| f9_c3 r.0 | PR13L −0,0059 (Budget); PR14L läuft bei M ≈ 7,989, periodische Prüfung −0,0055 |
| f9_c3 r.1 | PR20L +0,0010 (Budget), PR21L +0,0028; Import schrumpft (17 609/9 793) |
| f9_c3 r.2 | PR9L +0,0152; PR10L läuft |
| f9_c4 r.0 | +0,0742 → +0,0479 → +0,0465; Import schrumpft (7 456/2 869) |
| f10_c2 r.5 | PR9L −0,0151 (Budget); PR10L läuft |
| f10_c3 r.0 | +0,1305 → +0,0662; PR9L läuft |
| f10_c3 r.1 | +0,1778 → +0,1025 (PR7L, 2 643 s) |
| f10_c3 r.2 | wartet auf einen Platz |
| f11_c2 r.5 | PR13L −0,0118 (Budget); PR14L läuft |

- Drei Runden mit alten Einstellungen liefen unter der Grenze ins Wandzeit-Budget (14 000 s). Die neuen Runden haben 20 000 s.
- Nahe der Grenze ist die Bibliothek ausgeschöpft.
  - Neu in `run.sh`: Bei Flach-Lücke < 0,01 bepreist jede Runde 800 + 800 statt 300 + 300 eigene Punkt- und Regel-Bahnen.
  - `EARLY_MARGIN` greift schon ab M < need − 0,003 (Marge für die periodische Prüfung).
- Für Fälle, die knapp über der Grenze stehen bleiben (f9_c3 r.1, f9_c4 r.0), ist der nächste Schritt eine Teilung an der Wurzel mit Bibliotheksimport in den Knoten (`ft_<fam>`, Baumtreiber).

**Nachtrag 11:29 – f9_c3 r.1: Wechsel von der Wurzelkette zum Teilungsbaum (NUMERISCH):**
- Die Wurzelkette steht knapp über der Grenze still: Flach-Werte PR20L +0,0010, PR21L +0,0028, PR22L +0,0027, auch mit 800 + 800 eigenen Spalten je Runde. Nahe der Grenze ist die Bibliothek ausgeschöpft.
- **Baum in `ft_f9_c3/`:**
  - Wurzelzustand ist PR22L (`tools/ft_seed.py`), Einstellungen wie `run.sh`; Baumtreiber unverändert (`tools/ft_launch.sh`, 2 parallel, Budget 20 CPU-h).
  - Erste Teilung wie in der Produktion: Ring [0, a, 3/2] in 9 Kinder.
  - r.1.0 ist bei der Startauswertung ausgeschlossen (Lücke −2,35).
- **Prüfung der Blätter:** neue Schleife `tools/ft_certloop.sh`. Sie ruft je ausgeschlossenem Blatt `tools/cert_root.sh` auf (Verdichtung, unveränderter Prüfweg Python → JS → Abgleich, Zertifikate in `ft_f9_c3/certs`), danach `tools/tree_certify.py` mit S = `ft_f9_c3`.
- **CPU f9_c3 r.1 bisher:** Wurzelkette 14,4 CPU-h (27 Runden-Logs mit Budget-Runden und Abbrüchen), dazu der alte Baum 30,8 CPU-h. Der neue Baum kommt hinzu.

**Nachtrag 12:25 – Lastverteilung; Baum f9_c3 r.1 ohne Band-Schnell (NUMERISCH):**
- **Last 25–28 auf 10 Kernen** (8 Ketten, Baum, Prüfungen, dazu Prozesse der Parallel-Session).
  - Ausschlussrunden konvergieren so nicht mehr im Wandzeit-Budget: f9_c3 r.0 PR13L/PR14L endeten zweimal knapp unter der Grenze (Flach-Werte −0,0059 / −0,0028).
  - Deshalb sind die weiten Ketten über Stopp-Datei pausiert; Zustände gesichert, Fortsetzung später. Letzte Flach-Werte:
    - f9_c4 r.0 PR12L +0,0350 (vorher +0,047 … +0,060; erste Runde mit 800 + 800 eigenen Spalten);
    - f10_c3 r.0 PR10L +0,0639;
    - f10_c3 r.1 PR9L +0,0675;
    - f10_c3 r.2 PR7L +0,1047 (erste Bibliotheksrunde; vorher +0,1870).
- **Weiter laufen:** f10_c2 r.5, f11_c2 r.5, f9_c3 r.0, f9_c3 r.2 und der Baum f9_c3 r.1.
- **Baum f9_c3 r.1:**
  - Die Produktionsoption „Band-Schnell“ teilte Kinder sofort ohne Runden. So blieben sie ohne Bibliotheksimport, und ihre Lücken stiegen bis +0,077 (Wurzel +0,0025); 38 Knoten, 20 offen.
  - Seit 12:12 läuft der Treiber ohne `--band_fast` (`BAND_FAST=0` in `tools/ft_launch.sh`); neue Kinder rechnen zuerst Runden mit Import.
  - Verworfene laufende Auswertungen: 15 CPU-min, mitgezählt.
  - Blätter exakt geprüft: r.1.0, r.1.1, r.1.2, r.1.3, r.1.8 (alle 5 bisherigen Blätter Python PASS, JS PASS, Abgleich gleich).

**Nachtrag 13:50 – f10_c2 r.5 an der Wurzel exakt geschlossen (VERIFIZIERT-EXAKT):**
- **f10_c2 r.5, Runde PR10L** (globale Bibliothek, aktuelle Einstellungen bis auf `RR_LP_MAXCOLS`):
  - Ausschluss über die periodische Float-Prüfung bei M = 6,98926, Lücke −0,0107, It. 221, 8 295 s CPU; Float-Überschuss +8,7·10⁻⁵;
  - Verdichtung 5 057 → 210 Punkte, 3 818 → 1 010 Regeln;
  - Python-Prüfer **PASS**: Σ n·Γ = 120 010 386 973 > Budget 119 999 995 000, Überschuss 10 391 973, Profil [7, 2, 2, 6], 690 s;
  - JS-Prüfer **PASS** (1 959 s), Abgleich gleich;
  - Baumzertifikat **PASS** (1 Knoten). Der alte Baum (178 Knoten, 27,2 CPU-h) liegt in `state/tree_f10_c2_r.5.json.vor_wurzelschluss_1345`.
- **Verlauf f10_c2 r.5:** PR7 +0,1188 → PR8L (große Importe) Flach-Wert +0,0126 → PR9L −0,0151 (Budget) → PR10L ausgeschlossen.
- **CPU f10_c2 r.5:** Wurzelkette 9,69 CPU-h; mit dem alten Baum ≈ 36,9 CPU-h, also unter 40.
- **Stand: 143 von 151 Wurzelfällen exakt geschlossen, 8 offen.**
  - In Arbeit: f9_c3 r.0, f9_c3 r.2, f11_c2 r.5 (Ketten), f9_c3 r.1 (Baum: 20 Blätter, 14 exakt geprüft, 5 Knoten offen), f9_c4 r.0 (Kette).
  - Pausiert: f10_c3 r.0/r.1/r.2.

**Nachtrag 14:44 – Bäume für Fälle knapp über der Grenze; Priorität (NUMERISCH):**
- **Baum f9_c3 r.1** (`ft_f9_c3`): 38 Knoten, 21 Blätter, davon 20 exakt geprüft (Python PASS, JS PASS, Abgleich gleich). Offen sind noch 4 Knoten unter r.1.5.3. Bisher 2,4 CPU-h für den Baum, dazu die Blattprüfungen.
- **Baum f9_c3 r.2** (`ft_f9_c3r2`, eigenes Verzeichnis wegen eigener Platz-Sperren):
  - Die Kette pendelte knapp über der Grenze: Flach-Werte PR10L +0,0048, PR11L +0,0108, PR12L +0,0104.
  - Seit 14:44 läuft ein Baum ab PR12L (`tools/ft_from_chain.sh`: Kette über stopchain beenden, Wurzel säen, Treiber ohne `--band_fast`, Blattprüfschleife).
  - Erste Teilung: Ring in 9 Kinder; r.2.0 sofort ausgeschlossen.
- **Last:**
  - Die Parallel-Session hat zeitweise etwa 10 Prozesse mit Normalpriorität (Last bis 65).
  - Neue Runden laufen deshalb mit Normalpriorität (`NICE=0`) und 40 000 s Wandzeit-Budget; f11_c2 r.5 PR15L wurde dafür neu gestartet (8 CPU-min verworfen, mitgezählt).
  - Die Blattprüfschleifen laufen mit höchstens 2 gleichzeitigen Prüfungen.
- **f9_c4 r.0** ist pausiert. Flach-Werte der letzten fünf Runden: +0,048, +0,060, +0,056, +0,035, +0,056, also kein Fortschritt. Später als Baum.
- **f10_c3 r.0/r.1** laufen wieder (ab PR10L bzw. PR9L); f10_c3 r.2 bleibt pausiert.

**Nachtrag 15:53 – f9_c3 r.0 an der Wurzel exakt geschlossen (VERIFIZIERT-EXAKT):**
- **f9_c3 r.0, Runde PR15L:**
  - voll konvergiert (Stufen 16, 4, 1), M = 7,99978 < need 8, Lücke −0,0002, It. 232, 8 448 s CPU; Float-Überschuss +5,7·10⁻⁵;
  - Python-Prüfer **PASS**: Σ n·Γ = 16 053 719 029 > Budget 16 052 811 156, Überschuss 907 873, Profil [8, 3, 6], 649 s;
  - JS-Prüfer **PASS** (1 301 s), Abgleich gleich;
  - Baumzertifikat **PASS** (1 Knoten). Der alte Baum (178 Knoten, 24,2 CPU-h) liegt in `state/tree_f9_c3_r.0.json.vor_wurzelschluss_1548`.
- **Verlauf f9_c3 r.0:**
  - PR6 +0,0932 → PR7L (globale Bibliothek) +0,046 → PR8L–PR12L Flach-Werte +0,034 … +0,014;
  - PR13L −0,0059 und PR14L −0,0028, beide im Wandzeit-Budget gestoppt;
  - PR15L ausgeschlossen.
- **CPU f9_c3 r.0:** Wurzelkette 14,69 CPU-h, mit den beiden Budget-Runden; mit dem alten Baum ≈ 38,9 CPU-h, knapp unter 40.
- **Stand: 144 von 151 Wurzelfällen exakt geschlossen, 7 offen:** f9_c3 r.1 und r.2 (Bäume), f9_c4 r.0 (pausiert), f10_c3 r.0/r.1/r.2, f11_c2 r.5.

**Nachtrag 18:11 – f11_c2 r.5 an der Wurzel exakt geschlossen (VERIFIZIERT-EXAKT):**
- **f11_c2 r.5, Runde PR15L** (Normalpriorität, 40 000 s Budget):
  - voll konvergiert, M = 6,99888, Lücke −0,0011, It. 207, 5 489 s CPU; Float-Überschuss +1,4·10⁻⁵;
  - Python-Prüfer **PASS**: Σ n·Γ = 120 001 732 367 > Budget 119 999 994 988, Überschuss 1 737 379, Profil [6, 2, 2, 7], 2 359 s;
  - JS-Prüfer **PASS** (3 678 s), Abgleich gleich;
  - Baumzertifikat **PASS** (1 Knoten). Der alte Baum (288 Knoten, 25,7 CPU-h) liegt in `state/tree_f11_c2_r.5.json.vor_wurzelschluss_1808`.
- **CPU f11_c2 r.5:** Wurzelkette 18,80 CPU-h. Darin stecken die abgebrochene PR13L mit alten Einstellungen (4,73 h, IPM-Rückfälle) und zwei Budget-Runden.
  - **Mit dem alten Baum sind es ≈ 44,5 CPU-h, also über 40.** Die Kette allein liegt darunter.
- **Stand: 145 von 151 Wurzelfällen exakt geschlossen, 6 offen:**
  - f9_c3 r.1 (Baum: 21 Blätter exakt, 4 Knoten offen);
  - f9_c3 r.2 (Baum);
  - f9_c4 r.0 (Baum);
  - f10_c3 r.0 (Kette, Flach-Wert +0,036), f10_c3 r.1 (+0,078), f10_c3 r.2 (+0,093).

**Nachtrag 20:05 – Stand der 6 offenen Fälle (NUMERISCH):**
- **Bäume** (`ft_*`, Blattprüfung laufend; Übernahme automatisch über `tools/ft_autmerge.sh` → `tools/ft_merge.sh`, sobald der Baum exakt PASS ist):

| Fall | Knoten | Blätter (exakt) | offen |
|---|---:|---:|---:|
| f9_c3 r.1 | 42 | 21 (21) | 7 |
| f9_c3 r.2 | 26 | 11 (11) | 7 |
| f9_c4 r.0 | 23 | 6 (5) | 8 |

  - Zähe Knoten knapp über ihrer Grenze rechnen mehrere Runden und werden dann weiter geteilt.
- **Ketten:**
  - f10_c3 r.0 kommt voran: PR10L +0,064 → PR11L +0,036; PR12L läuft.
  - f10_c3 r.1 und r.2 stagnieren: Flach-Werte +0,0775 / +0,0786 / +0,0780 bzw. +0,0932 / +0,0849 / +0,0823. Beide sind seit 20:05 pausiert und kommen später als Bäume dran.
- Alle Ausschlüsse an Wurzel und Blättern laufen weiter nur über True-Check + exaktes Regel-Blattzertifikat (Python-Prüfer, unveränderter JS-Prüfer, Abgleich) und den unveränderten Baumprüfer.

**Nachtrag 21:45 – Übernahme durch eine neue Sitzung; keine CPU-Grenze mehr; s17 neu eingerichtet; Bäume f10_c3 r.1/r.2:**
- **Übernahme:** Die bisherige Sitzung ist seit 21:05 beendet. Die Automatik lief ohne Unterbrechung weiter: Bäume `ft_f9_c3`, `ft_f9_c3r2` und `ft_f9_c4` auf dem Mac, Kette f10_c3 r.0 (`tmp/rr_lib/run.sh`, PR13L), Blattprüfschleifen, `ft_autmerge.sh` und `autocert.sh`.
- **Auftrag (21:20):** keine CPU-Grenze mehr; s17 (46.225.114.164) steht wieder zur Verfügung und war neu aufzusetzen.
- **s17 neu eingerichtet:**
  - Host-Key ED25519 SHA256:TWKcqd6+TzA77nCPzMaNJPgIjvueRCaXylk2o12mNsQ, von dir bestätigt. Ersetzt wurde nur der Eintrag für 46.225.114.164 in `known_hosts` (Sicherung `known_hosts.old`).
  - Ubuntu 26.04.1, 16 Threads, 61 GB RAM. Aus dem Ubuntu-Archiv: python3-venv, python3-pip, nodejs (v22.22.1), rsync.
  - venv `/root/schranke/.venv` (Python 3.14.4) mit denselben Versionen wie auf dem Mac: numpy 2.5.3, scipy 1.18.1, numba 0.67.0, llvmlite 0.49.0, highspy 1.15.1; dazu python-flint 0.9.0 und mpmath 1.3.0.
  - **Gleiche Pfade wie auf dem Mac:** F/schranke liegt auf s17 unter demselben Pfad. Ebenso der venv-Pfad aus `env.sh` (Verweis auf `/root/schranke/.venv`) und Kleddamags `global_src` mit `certificate.json` (SHA-256 280af3d4…, identisch). Skripte, `env.sh` und Baumdateien mit absoluten Pfaden laufen dort unverändert, Ergebnisse kommen 1:1 zurück.
  - Kopiert: code, tools, data, `env.sh`, die Bibliotheken `tmp/lib/all_active.pkl` und `f10_c3*`, die Wurzelzustände s0 sowie die letzten Kettenzustände von f10_c3 r.1/r.2.
  - **Reproduktion:** Unit-Test identisch (Budget 272, 3 891 feuernd, 0 Abweichungen). Rekonstruktion r.8: M = 7,168559685895, Abweichung zur Produktion 6,6·10⁻¹², wie bei der ersten Einrichtung. Das r.14-Zertifikat besteht den Python-Prüfer und den unveränderten JS-Prüfer, beide mit Überschuss 26 350 860 und denselben Klassenminima wie am 01.10. (VERIFIZIERT-EXAKT).
  - Neue globale Bibliothek (21:34, `tmp/lib/rebuild_all.sh` jetzt auch mit `ft_f9_c3r2` und den neuen f10_c3-Bäumen): 11 992 Zustände, 167 978 Punkt-Bahnen, 123 057 Regeln. Auf s17 atomar ersetzt; laufende Runden behalten die alte Datei, neue Runden laden die neue.
- **Bäume f10_c3 r.1 und r.2 auf s17** (`ft_f10_c3r1`, `ft_f10_c3r2`). Sie arbeiten wie `ft_f9_c3`: gewöhnliche Teilungen, Bibliotheksimport in jeder Runde, Blätter exakt geprüft.
  - Wurzel ist der letzte Kettenzustand: r.1 PR14L (Flach-Wert +0,078), r.2 PR11L (+0,094).
  - Je 7 Knoten parallel, keine CPU-Grenze. Die Blattprüfung läuft auf s17 (`ft_certloop.sh`, 2 parallel).
  - Erste Teilung wie in der Produktion (Ring, 8 Kinder): r.1.0, r.1.1, r.2.0 und r.2.1 sind bei I0 sofort ausgeschlossen.
  - Kein „Bänder zuerst“ an der Wurzel: Im Archiv (bf4, ohne Bibliothek) lagen die Gitterblätter von f10_c3 r.1/r.2 bei I0 im Median bei +0,137 bzw. +0,142. Nur 2 von 34 bzw. 39 schlossen.
  - Rückabgleich: `tools/s17_sync.sh` holt alle 10 min state, certs und logs auf den Mac. `tools/ft_autmerge.sh` übernimmt einen Baum, sobald er exakt PASS ist.
- **CPU-Grenze der Mac-Bäume aufgehoben:** `tools/ft_unbudget.sh` wartet auf das Ende jedes Treibers. Endet er an seinem Budget von 20 CPU-h, startet er mit denselben Optionen ohne Grenze neu. Am Budget läuft kein Schritt mehr, so bleiben keine verwaisten Schritte.

**Nachtrag 22:00 – Durchsicht aller laufenden Bäume; Umverteilung Mac → s17; Wächter wie früher:**
- **Befund (21:47–21:55, NUMERISCH):**
  - s17 war nicht ausgelastet: 6 Rechenschritte auf 16 Threads. Die f10_c3-Bäume hatten nach den Ringteilungen nur je 3 offene Knoten (r.1: 5 von 8 Ringkindern bei I0 zu, r.2 ebenso).
  - Auf dem Mac warteten dagegen 36 Knoten, weil jeder Baum dort nur 2 parallel rechnete (f9_c3 r.1: 8, f9_c3 r.2: 12, f9_c4 r.0: 16).
  - Die harten f10_c3-Knoten sind dieselben wie im alten Baum (r.2.4.3, r.2.5.2, r.1.4, r.1.5; Burns-artige Beinahe-Packung, L − T = 0,028). Mit Bibliotheksimport gewinnen sie je Runde 0,01 … 0,04 (r.1.3: +0,129 → +0,077 → +0,055; r.2.4.3: +0,110 → +0,100).
  - f9_c4 r.0.5.3.1: Runde PR4 meldete +0,068 nach +0,023 in PR3. Der Wert +0,023 war nur eine untere Schranke aus dem vorzeitigen Rundenende. Der Knoten wurde danach geteilt (y, 2 Kinder).
  - f9_c3 r.1.5.3.3: PR5 läuft seit 4,6 h mit M = 4,9982 < need 5. Die Float-Prüfung pendelt aber um einen Überschuss von 0 (±3·10⁻⁵), der Ausschluss besteht daher nicht. Schon r.1.5.3.4 (−0,0002) und f9_c4 r.0.5.3.0 (−0,0000) wurden aus diesem Grund geteilt (5 bzw. 6 Kinder).
  - Kette f10_c3 r.0: Flach-Werte PR11L +0,0360, PR12L +0,0276, PR13L +0,0296, also der erste Rundenschritt ohne Fortschritt. PR14L läuft seit 21:47.
- **Nachsteuerung:**
  - **f9_c4 r.0 nach s17** (21:50): Treiber auf dem Mac beendet. Verworfen wurden die laufende Runde r.0.5.3.2 PR3 nach 17 min und ein I0-Start nach 30 s, zusammen etwa 0,3 CPU-h. Dann den ganzen Baum kopiert; auf s17 läuft er jetzt mit 6 Knoten parallel, ohne CPU-Grenze, Blattprüfung auf s17. Die Übernahme auf dem Mac bleibt bei `ft_autmerge.sh`, der Rückabgleich holt jetzt auch `ft_f9_c4`.
  - **s17-Plätze:** `ft_f10_c3r1` und `ft_f10_c3r2` je 5 (`slots/NSLOTS`), f9_c4 6, zusammen 16.
  - **f9_c3 r.1 und r.2 auf dem Mac** (21:51): Treiber mit 3 statt 2 parallelen Knoten und ohne CPU-Grenze neu gestartet. Laufende Schritte werden abgewartet (`inflight`), nichts doppelt gerechnet. Die Budget-Wächter `ft_unbudget.sh` sind damit überflüssig und haben sich beendet.
  - **Kette f10_c3 r.0:** läuft weiter. Bringt PR14L keinen Fortschritt (Flach-Wert ≥ +0,028), folgt der Wechsel zum Teilungsbaum wie bei f9_c3 r.1/r.2 und f9_c4 r.0.
- **Treiberkorrektur (22:19, `tools/tree_driver.py`, Sicherung `.bak_2210`):** Endet eine Runde mit Lücke < 0, aber ohne bestandenen True-Check, folgt bisher sofort die Teilung. Grund: `worth_round` kennt nur positive Lücken; |Lücke| < 0,001 zählt außerdem als entartet und wird geometrisch geteilt.
  - Auszählung aller archivierten Bäume: 344 von 3 756 Teilungen betrafen Knoten mit Lücke < 0. 299 davon lagen in (−0,0005, 0), meist echt entartet (gesättigte Normierung, Burns-Äste); 45 lagen zwischen −0,003 und −0,0005.
  - Neu: Bei Lücke < −10⁻⁴ ohne Ausschluss folgen bis zu 2 weitere Runden statt der Teilung (`NEG_MIN`, `NEG_ROUNDS`). Echte Entartung bleibt beim alten Weg.
  - Alle 5 Baumtreiber wurden neu gestartet (Mac und s17, gleiche Optionen); laufende Schritte werden abgewartet. Die Gültigkeit ist unberührt: Ausschluss nur über True-Check und exakte Prüfung.
- **Wächter wie in der alten Sitzung** (`tools/wait_event.py`, ersetzt `wait_event.sh`; nur lesend; Bäume aus `tmp/watch_trees.txt`, Mac und s17):
  - meldet Wurzelschluss oder Baumübernahme, Ende einer Kettenrunde, neue FEHLER-Zeilen, eine geänderte Zahl laufender Baumtreiber, Schritte über 4 h und Baum-Logs ohne neue Zeile seit 3 h (wie früher `root_watch.py`);
  - spätestens alle 45 min ein Lagebericht für die regelmäßige Durchsicht. Die alte Sitzung hat am 04.10. im Median alle 42 min nachgesteuert.
  - Weiter laufen wie bisher: `autocert.sh` (60 s), die Blattprüfschleifen (120 s), `ft_autmerge.sh` (120 s), `auto_cert2.sh` (5 min), `ui_status_loop_hb.sh` (60 s), dazu `s17_sync.sh` (10 min).

**Nachtrag 22:55 – Entartete Runden in f9_c4 (NUMERISCH):**
- **Befund:**
  - Im Ast f9_c4 r.0.5.3.0 (corner 4, mid 5, int.ring 5, int.core.ring.y1 3) endet die erste Bibliotheksrunde mit M = need exakt, obwohl das Start-LP informativ war (+0,03 … +0,25).
  - Beispiel r.0.5.3.0 PR1: Das erste LP lag bei 4,83; danach blieb M über 13 Auffrischungen bei 5,00000 und lief in die Iterationsgrenze von 400 (1 050 CPU-s ohne Wirkung).
  - r.0.5.3.0.1 bekam danach eine zweite solche Runde. Grund: Die Lücke +3·10⁻¹³ galt als „fast zu“.
  - Eine erzwungene Normierung auf int.ring.x1 (n = 4) liefert ebenfalls exakt need (Lücke 10⁻⁹, `tmp/sat_probe/`); die automatische Umnormierung findet keine Zielklasse, weil alle Klassen G_j > 10⁻³ tragen.
- **Deutung (VERMUTUNG):**
  - Das Dual des LP ist eine fraktionale Packung. M = need in zwei Normierungen heißt: Die Relaxation findet eine Mischung von Lagen, die alle Klassenzahlen genau erfüllt.
  - Das passt zu den bekannten Beinahe-Packungen dieses Asts (L − T = 0,074 bzw. 0,086, §9.5): Ihre Überlappungen weichen den Punkt-Sites aus. Lokalisieren durch Teilen bleibt der Weg.
  - Im alten f9_c4-Baum ohne Bibliothek war nur 1 von 205 Knoten so entartet.
- **Korrekturen** (nur Suche; Sicherungen `*.bak_2300`):
  - `tools/rulecg.py`: Steht M bei 2 Auffrischungen in Folge exakt auf need (`SAT_TOL` 10⁻⁶), endet die Runde (`RR_DEGEN_STOP`).
  - `tools/tree_driver.py`: Nach einer exakt entarteten Runde folgt keine weitere Runde, sondern gleich die Teilung (geometrisch).
  - f9_c4-Treiber auf s17 neu gestartet (22:52), die wirkungslose Runde r.0.5.3.0.1 PR2 nach 18 min beendet. r.0.5.3.0.1 und r.0.5.3.0.2 wurden sofort geteilt (je 6 Kinder, x).
  - Panne beim Neustart: `pgrep -f` traf auch die eigene Fern-Shell. Der Treiber stand dadurch etwa 2 min still; die Rechenschritte liefen weiter, verloren ging nichts.

**Nachtrag 23:20 – Einzelfallanalyse aller 6 offenen Wurzeln; wirkungslose Achsenschnitte gefunden und behoben:**
- **e3-Zensus der harten Knoten** (FLOAT-Suche, beste Konfiguration exakt geprüft; `tmp/census_0410/summary.txt`):
  - f10_c3 r.1.4.3, r.1.5.2, r.2.4.3 und r.2.5.2: L − T = 0,02796. Das ist dieselbe Burns-artige Beinahe-Packung wie im alten Baum.
  - f9_c4 r.0.5.3.2: 0,085 (Familie 1). f9_c4 r.0.5.3.0, r.0.5.3.0.0 und r.0.5.3.0.1.0: 0,215 / 0,252 / 0,234. f10_c3 r.0 (Wurzel): 0,076.
- **Befund Achsenschnitte (BEWIESEN, elementar):**
  - Gebundene Klassen verlangen nur, dass jedes Quadrat irgendein D4-Bild im Klassenstück hat. Die Streifenstücke Wand (mid, x ∈ [6/5, T−6/5]), Ring (int.ring, x ∈ [4/5, T−4/5]) und Kernring sind unter x ↦ T − x symmetrisch.
  - Ein Schnitt bei x = T/2 lässt dann jedem Quadrat ein Bild in beiden Hälften. Jedes Kind enthält also alle Packungen des Knotens; die Kinder sind Kopien.
  - Für symmetrische Quadrate verhindert das schon `tbnb.quadrant_split` (Kommentar im Produktionscode), für Streifen nicht.
  - `tbnb.geometric_split` schneidet in der Mitte des Bereichs, bei Streifen also genau an der Achse (1197/512 ≈ T/2).
  - In den laufenden Bäumen schnitten alle 5 entarteten Teilungen dort: f9_c4 r.0.5.3.0 mit drei Folgeebenen (29 Kopien) und f9_c3 r.1.5.3.4 (5 Kopien). Die Teilungs-Vorprüfung hat nie an der Achse geschnitten. Die Gültigkeit ist nicht berührt (jede Teilung überdeckt den Knoten), wohl aber der Aufwand: entartete Teilbäume wuchsen ohne Fortschritt.
- **Korrektur `tools/node_ops.py`** (Sicherung `.bak_2330`):
  - Entartete Knoten werden zuerst nach der Bandregel (`tilt_first`, fraktionale Packung) geteilt, sonst mit `geometric_split_sym`: wie die Produktionsregel, aber ohne x/y-Schnitte an der Achse symmetrischer Stücke. Dasselbe gilt für die Stagnations-Teilung.
  - Alle Teilungen bleiben gewöhnliche gebundene Teilungen, `tbnb_certify.replay` unverändert.
  - Probe auf den alten Zuständen: alle drei entarteten f9_c4-Knoten bekommen Neigungsteilungen (int.ring bei 28° bzw. 36°).
- **Rücknahme** (`tools/resplit_axis.py`, `tools/reset_subtree.py`; Treiber dabei angehalten, Baum gesichert):
  - f9_c3 r.1.5.3.4: 5 unbewertete Kopien entfernt. Der Knoten (Lücke −0,0002) rechnet jetzt eine weitere Runde statt der Teilung.
  - f9_c4 r.0.5.3.0: 30 Nachfahren entfernt, 4 laufende Kopie-Schritte beendet. Neu geteilt nach Neigung von int.ring bei 28°, 6 Kinder.
  - **Fehler dabei (meiner):** Die neuen Kinder tragen dieselben Kennungen wie die entfernten (r.0.5.3.0.0 …). Der Treiber übernahm für r.0.5.3.0.0 sofort den alten I0-Zustand mit anderen Klassen. Ein falscher Beweis war ausgeschlossen, denn `tree_certify` vergleicht die Klassen jedes Blattzertifikats exakt mit dem Knoten.
  - Behoben nach 2 min: Treiber angehalten, Teilbaum mit `reset_subtree.py` erneut zurückgesetzt, 37 Dateien der alten Kennungen nach `state/stale_211107` bzw. `logs/stale_211107` verschoben (auf s17 und in der Mac-Kopie). Die neuen Kinder rechnen frisch, r.0.5.3.0.0 mit den Klassen int.ring.t15. `resplit_axis.py` räumt jetzt immer mit weg.
- **Weitere Schritte:**
  - f9_c3 r.2 zieht schonend nach s17 um (`tools/ft_migrate_s17.sh`: STOP_TREES, laufende Schritte rechnen zu Ende, dann Kopie und Start mit 4 Plätzen).
  - s17-Plätze: f10_c3 r.1 4, r.2 6, f9_c4 4, f9_c3 r.2 4.
  - Kette f10_c3 r.0 steht auf einem Plateau (+0,028 / +0,030 / ≈ +0,025). Nach PR14L folgt automatisch der Teilungsbaum `ft_f10_c3r0` auf dem Mac (`ft_from_chain.sh`, 3 parallel, ohne CPU-Grenze).

**Nachtrag 23:50 – Profil-Probe an f10_c3 r.2.4.3; frühere Bandteilung; Kette f10_c3 r.0 → Baum (NUMERISCH):**
- **Probe** (Start-LPs aus dem Zustand r.2.4.3 PR5 mit Bibliotheksspalten, Eltern-Flach-Wert +0,085; `tmp/profile_probe/`):

  | Kind | Start-LP |
  |---|---:|
  | Profil-Kind (alle Klassen in den Bändern der Beinahe-Packung, L − T = 0,028: Rahmen 0–11,8°, 1 Wandquadrat und alle Innenquadrate 41–45°) | **ausgeschlossen, −0,0118** (156 CPU-s) |
  | Bandregel (Wand bei 11,8°): alle 6 Wandquadrate achsennah | **ausgeschlossen, −0,0113** |
  | alle 6 geneigt | +0,0052 |
  | 5 achsennah, 1 geneigt (Profil der Beinahe-Packung) | ≥ +0,056 (früh beendet) |
  | 4 achsennah, 2 geneigt | ≥ +0,086 (früh beendet) |

  - Eine einzelne Bandteilung schließt sofort ein Kind und bringt ein zweites fast auf null. Am Elternknoten bringen Runden dagegen nur etwa 0,005 je Runde (35 CPU-min, steigend).
  - Das bestätigt den Befund vom 02.10.: Nach Bandteilungen werden Runden wieder produktiv.
- **Folge:** In den drei f10_c3-Bäumen gilt Stillstand jetzt schon bei zwei Runden mit weniger als 0,006 Gewinn (`STALL_GAIN`, vorher 0,004; nur Knoten mit Lücke ≥ 0,05). Die Treiber wurden neu gestartet (23:44).
- **Kette f10_c3 r.0:** PR14L endete bei Flach-Wert +0,0307, nach +0,0296 in PR13L. Damit ist das Plateau bestätigt. Seit 23:32 läuft der Teilungsbaum `ft_f10_c3r0` auf dem Mac (Ring, 8 Kinder; bis zum Umzug von f9_c3 r.2 nur 2 Plätze).
- **Fehler (meiner), 23:44:** In `geometric_split_sym` fehlte der Import von `tbnb`. Der erste Knoten auf dem geometrischen Pfad (f9_c4 r.0.5.3.0.1.4) brach ab; die Probe hatte nur den Bandregel-Pfad getroffen. Behoben 23:48, der geometrische Pfad wurde an diesem Knoten getestet (Neigung der Eckklasse statt des Achsenschnitts). Der Knoten wird vom Treiber wiederholt.

**Nachtrag 01:20 (05.10.) – Durchsicht; Blattprüfungen der s17-Bäume auch auf dem Mac (NUMERISCH):**

| Wurzel | Rechner | Knoten | Blätter zu (JS geprüft) | offen | größte offene Lücke |
|---|---|---:|---:|---:|---:|
| f9_c3 r.1 | Mac | 50 | 28 (28) | 6 | +0,007 |
| f9_c3 r.2 | s17 | 46 | 22 (19) | 11 | +0,016 |
| f9_c4 r.0 | s17 | 131 | 53 (20) | 44 | +0,043 |
| f10_c3 r.0 | Mac | 22 | 4 (4) | 9 | – (frisch) |
| f10_c3 r.1 | s17 | 44 | 14 (14) | 14 | +0,076 (r.1.4.3) |
| f10_c3 r.2 | s17 | 56 | 15 (15) | 22 | +0,080 (Kinder von r.2.4.3, um 22:24 nach Stillstand geteilt) |

- Die Stillstandsregel mit 0,006 hat r.2.4.3 nach PR6 geteilt (Gewinne 0,0009 und 0,0045).
- **Prüfrückstand:** s17 ist mit Last 24 auf 16 Threads ausgelastet und prüft höchstens 3 Blätter gleichzeitig. Bei f9_c4 warten 33 ausgeschlossene Blätter, der Mac hat freie Kerne (Last 8).
- Neu: `tools/remote_cert.sh`. Der Mac prüft Blätter der s17-Bäume, die in der zurückgeholten Baumdatei ausgeschlossen sind; Prüfweg unverändert (`cert_root.sh`).
  - Jedes Blatt wird vorher auf s17 beansprucht (dieselbe Marke `tmp/certstart_<b>`, die `ft_certloop.sh` überspringt). Die Zertifikate gehen per rsync nach s17 zurück, `tree_certify` auf s17 zählt sie.
  - Höchstens 2 gleichzeitig. Warten Blätter der Mac-Bäume, startet keine Fremdprüfung, denn deren Prüfschleifen zählen alle Prüfprozesse des Rechners.

**Nachtrag 01:25 (05.10.) – Rückblick je Wurzel: Was hätte besser laufen können? (NUMERISCH; Auswertung der Kettenzeilen in `tmp/rr_lib/summary.txt` sowie der Baum- und Rundenlogs)**

*Kettenphase* (Runde „ohne Fortschritt“: Flach-Wert weniger als 0,005 unter dem bisher besten):

| Wurzel | Runden | CPU-h | ohne Fortschritt | Ursache |
|---|---:|---:|---|---|
| f9_c3 r.1 | 13 | 9,6 | 8 Runden, 4,0 h | PR14L–PR17L fielen von +0,008 auf +0,038 zurück (Spaltenverlust beim Verdichten, behoben 04.10. 02:19); PR20L–PR22L fest bei +0,001 … +0,003 |
| f9_c3 r.2 | 5 | 7,9 | 2 Runden, 2,7 h | Pendeln um +0,010 |
| f9_c4 r.0 | 9 | 6,8 | 5 Runden, 3,4 h | +0,035 … +0,060 ohne Fortschritt |
| f10_c3 r.0 | 7 | 10,9 | 5 Runden, 6,3 h | 2 Budget-Runden (Pausieren unter Last), dann Plateau bei +0,03 |
| f10_c3 r.1 | 8 | 5,4 | 5 Runden, 2,9 h | Plateau bei +0,078 |
| f10_c3 r.2 | 5 | 2,9 | 2 Runden, 1,1 h | Plateau bei +0,08 … +0,09 |

- Zusammen etwa 20 CPU-h in Ketten nach dem Stillstand. Mit der festen Regel „zwei Runden ohne 0,005 Fortschritt → Teilungsbaum“ wären die Ketten früher umgestellt worden.
- Dazu kommen die alten Teilungsbäume aus der Zeit vor der Bibliothek (20–31 CPU-h je Wurzel). Sie waren mit der Bibliothek ab 03.10. 11:43 überholt.

*Teilungsbäume* (Stand 01:20):

| Wurzel | CPU-h (Logs) | Runden | Runden mit Gewinn < 0,003 | Teilungen „probe“: Kinder, sofort zu | Ringteilungen: Kinder, sofort zu |
|---|---:|---:|---|---|---|
| f9_c3 r.1 | 21,7 | 26 | 6 (4,5 h) | 23, 6 | 18, 13 |
| f9_c3 r.2 | 16,0 | 24 | 1 (0,4 h) | 28, 6 | 13, 8 |
| f9_c4 r.0 | 18,5 | 68 | 12 (3,4 h), dazu 13 exakt entartete | 30, 1 | 16, 10 |
| f10_c3 r.0 | 3,8 | 7 | 1 (0,4 h) | – | 15, 4 |
| f10_c3 r.1 | 9,0 | 26 | 4 (1,8 h) | 13, 0 | 20, 13 |
| f10_c3 r.2 | 13,1 | 33 | 10 (2,8 h) | 25, 1 | 20, 13 |

- Runden tragen 80–95 % der Rechenzeit, Start-LPs (I0) nur 5–15 %.
- **Ringteilungen sind sehr wirksam:** 61 von 102 Kindern sofort zu, Start im Median 0,13–0,29 unter dem Elternwert.
- **Die Teilungs-Vorprüfung („probe“) ist fast wirkungslos:** 14 von 119 Kindern sofort zu; die Kinder starten im Median dort, wo der Elternknoten endete (+0,0004 … +0,03).
  - Ursache 1 (Maß): Rang ist der Gewinn des schlechtesten Kindes auf festen Elternzeilen. Teilungen, die große Teile sofort lösen und ein schweres Kind übrig lassen, fallen dadurch zurück.
  - Ursache 2 (Kandidaten): nur Median-Schnitte der fraktionalen Masse, keine Bandgrenzen; geprüft werden nur Kinder nahe der fraktionalen Anzahl.
  - Beispiel f10_c3 r.2.4.3: Die Probe wählte die Wand bei ≈ 1,4° (Gewinn des schlechtesten Kindes 0,0065). Die Bandteilung bei 11,8° aus der Profil-Probe schloss dagegen ein Kind sofort (−0,011) und brachte ein zweites auf +0,005.
- **Runden mit kleinem Gewinn:** Die Abbruchregeln arbeiten mit der gemeldeten Lücke. Endet eine Runde direkt nach einer Auffrischung, ist das nur eine untere Schranke; der Gewinn wird dann teils über-, teils unterschätzt.
- **Entartete Teilungen und Achsenschnitte** (behoben 23:30): kosteten f9_c4 etwa 30 Kopie-Knoten und 13 wirkungslose Runden (≈ 3–4 CPU-h).
- **Folgerungen:** Teilungswahl um Bandkandidaten und ein besseres Maß erweitern (Vergleich an r.2.4.3, sobald die Kinder der Probe-Teilung gerechnet sind); Gewinne für die Rundenentscheidung aus dem Flach-Wert, wenn die Runde direkt nach einer Auffrischung endete.

**Nachtrag 01:30 (05.10.) – Durchsicht aller laufenden Rechnungen: Teilungswahl verbessert, 5 schlechte Teilungen zurückgenommen:**
- **Befund 1 – Neigungsschnitte am Rand (NUMERISCH):**
  - Die Vorprüfung schneidet am Median der fraktionalen Neigungsmasse. Weil viel Masse bei genau 0° liegt, landeten Schnitte bei 0,1° (f9_c4 r.0.5.3.2, Wand), 0,2° (f10_c3 r.2.5.2.1, Ring) und 1,4° (f10_c3 r.2.4.3, Wand).
  - Solche Schnitte trennen exakt achsparallele von minimal gekippten Lagen; das Kind mit der minimal gekippten Lage ist praktisch der Elternknoten.
  - Auf festen Zeilen zeigen sie scheinbar Gewinn (0,006–0,018), weil die Zeilen bei genau 0° nur einem Kind zufallen. Nach der Neu-Separation ist der Gewinn weg.
- **Befund 2 – Kopie-Kinder (BEWIESEN, elementar; gilt für jede Schnittposition, nicht nur an der Achse):**
  - Bei jedem x/y-Schnitt eines symmetrischen Stücks (lo + hi = T) enthält die größere Seite ein ganzes Fundamentalgebiet. Das Kind mit allen Quadraten dort enthält alle Packungen des Knotens.
  - Empirisch (122 solche Teilungen in allen Bäumen): Kopie-Kinder von Eltern mit Lücke ≈ 0 schließen oft beim frischen Start-LP (andere Spaltenwahl), Kopie-Kinder von Eltern mit großer Lücke bleiben so schwer wie diese (f10_c3 r.0.3.4: Eltern +0,149, Kopie +0,140). Solche Teilungen sind reiner Mehraufwand.
- **Befund 3 – Maß der Vorprüfung:** Es zählt nur der Gewinn des schlechtesten Kindes auf festen Zeilen. Teilungen, die große Teile sofort schließen und ein schweres Kind übrig lassen, verlieren dabei. Beispiel r.2.4.3: Wand 11,8° schließt ein Kind sofort und bringt eines auf +0,005.
- **Korrekturen** (Teilungen bleiben gewöhnliche gebundene Teilungen, `tbnb_certify.replay` unverändert; Sicherungen `*.bak_0200`):
  - `tools/split_choice.py` (`PROBE_CAND_V2=1`): keine x/y-Kandidaten auf symmetrischen Achsen. Neigungskandidaten an den Bandgrenzen 11,8/20/28/36/41° mit fraktionaler Masse ≥ 0,5 auf beiden Seiten; den Median nur mit ≥ 3° Abstand zu den Bereichsrändern. An r.2.4.3 fallen damit die Schnitte bei 1,3–1,6° und alle x-Schnitte der Streifen weg.
  - `tools/node_ops.py`: Die Bandregel (`tilt_first`) kommt vor der Vorprüfung (`TILT_BEFORE_PROBE=1`). Ein Median-Schnitt x/y auf einem symmetrischen Stück wird durch die Bandregel bzw. `geometric_split_sym` ersetzt.
  - Beide Dateien gelten ab sofort für jede neue Teilungsentscheidung (eigener Prozess je Entscheidung).
- **Rücknahme** (`reset_subtree.py`, nur Teilungen mit lauter ungerechneten Kindern, Treiber kurz angehalten):
  - f10_c3 r.2: r.2.4.3 (Wand 1,4°, 7 Kinder), neu geteilt als Wand 11,8° (7 Kinder); r.2.5.2.1 (Ring 0,2°, 2 Kinder).
  - f9_c4: r.0.5.3.2 (Wand 0,1°, 6 Kinder); r.0.5.3.1.0 und r.0.5.3.1.1 (x-Schnitte des Kernring-Streifens, je 2 Kinder mit Kopie).
- **Geprüft und belassen:** Teilungen an sinnvollen Schnitten (Ring 11,1°/16,2°/14,9°/39,6°, Kernring y 1,78), die Ring- und Quadrantenteilungen sowie alle Knoten mit schon gerechneten Kindern.

**Nachtrag 01:50 (05.10.) – Laufende Prüfung aller Knoten; Vorrang für fast fertige Wurzeln:**
- **Prüfer** (`tools/tree_audit.py`, über `tools/audit_all.sh` auf beiden Rechnern mit aktuellen Daten; nur lesend). Er meldet je Baum:
  - Front und Prüfrückstand;
  - UNDO: Teilungen mit lauter ungerechneten Kindern und wirkungslosem Schnitt (x/y eines symmetrischen Stücks oder Neigungsschnitt < 3° vom Bereichsrand);
  - STALL: zwei Runden zusammen < 0,004 bei Lücke ≥ 0,01;
  - NEG: Lücke < 0 ohne Ausschluss.
- **Rücknahme-Werkzeug** `tools/undo_nodes.sh FTDIR FAM RID NID …` (auf dem Rechner des Baums): prüft, dass alle Nachfahren ungerechnet sind, hält den Treiber an (Parallelität aus seiner Kommandozeile), beendet laufende Schritte der Nachfahren, ruft `reset_subtree.py` auf und startet den Treiber mit derselben Parallelität neu.
- **Ablauf ab jetzt:** Durchsicht spätestens alle 30 min (Wächter) mit dem Prüfer. UNDO-Kandidaten werden zurückgenommen, gestockte Knoten geprüft, die Platzverteilung nachgeführt.
- **Vorrang:** f9_c3 r.1 (Mac) rechnet mit 5 statt 3 Knoten parallel, f9_c3 r.2 (s17) mit 6 statt 4. Beide Wurzeln stehen kurz vor dem Schluss (7 bzw. 11 offene Knoten mit kleinen Lücken). Die Fremdprüfungen auf dem Mac laufen mit 1 statt 2, denn der f9_c4-Rückstand zählt erst am Ende dieses Baums.
- **Prüferstand 01:45:** keine UNDO-Kandidaten mehr (alle schlechten Teilungen sind zurückgenommen).
  - f10_c3 r.2.5.2.1 gestockt bei +0,011; nach der Rücknahme teilt der Treiber ihn neu.
  - f9_c4: Der Teilbaum r.0.5.3.0 (93 Knoten, 40 zu) bleibt über bis zu 10 Ebenen exakt entartet und schließt erst bei kleinen Kästen. Nächste echte Konfiguration dort: L − T = 0,21–0,25.

**Nachtrag 02:10 (05.10.) – Ursache der exakten Entartung in f9_c4 geprüft (NUMERISCH):**
- **Bestand:** 23 Knoten im Baum f9_c4 enden exakt bei M = need. Alle haben die Kappendual 0, genau 6 Gewichte an der Obergrenze w = 2 und eine Eckklasse mit Γ ≈ 26,2.
- **Probe** am Zustand r.0.5.3.0.1 PR1 (LP mit allen Zeilen nachgebaut): M = 5,000000 bei Kappe 120 / Grenze 2; ebenso bei Kappe 360 / Grenze 6 und bei Kappe 1 080 / Grenze 18.
  - Das LP ist skaleninvariant; Kappe und Gewichtsgrenze fixieren nur den Maßstab und halten M nicht fest.
  - Zusammen mit der erzwungenen Umnormierung (ebenfalls exakt need) heißt das: Die Relaxation lässt dort eine fraktionale Packung zu, die alle Klassenzahlen genau erfüllt. Weitere Spalten ändern daran nichts.
- **Folgerung:** Nur das Verengen der Klassen hilft, vor allem der Neigungsintervalle; das hebt die Klassenminima an. Genau das tun seit 23:30 die Neigungsteilungen an entarteten Knoten (`degenerate-tilt`, sonst `geometric_split_sym` mit der größten Ausdehnung, meist t).
  - Im Teilbaum r.0.5.3.0 schließen die Blätter in Tiefe 10–12 (bis −0,084).

**Nachtrag 02:37 (05.10.) – Durchsicht: Konvergenz je Baum (NUMERISCH; Prüfer ohne UNDO-Kandidaten):**

| Wurzel | offen | Lücken der offenen Knoten | geschlossen je Tiefe (zu/ausgewertet) |
|---|---:|---|---|
| f9_c3 r.1 | 12 | 11 in [0; 0,01), 1 < 0 | Tiefe 4: 17/18, Tiefe 6: 4/6 |
| f9_c3 r.2 | 12 | 8 in [0; 0,01), 4 in [0,01; 0,03) | Tiefe 8: 6/6 |
| f10_c3 r.0 | 12 | 3 in [0; 0,01), 7 in [0,01; 0,03), 2 ohne Wert | Tiefe 4: 3/3 |
| f9_c4 r.0 | 53 | 9 < 0, 29 in [0; 0,01), 12 in [0,01; 0,06), 3 ≥ 0,06 | Tiefe 9–13 (entarteter Ast): 41 von 53 zu |
| f10_c3 r.1 | 28 | 25 in [0,03; 0,06) | Tiefe 4: 9/13 |
| f10_c3 r.2 | 33 | 7 in [0; 0,01), 11 in [0,01; 0,03), 9 in [0,03; 0,06), 6 ≥ 0,06 | Tiefe 4: 13/18 |

- Alle Bäume laufen zusammen. f9_c3 r.1 und r.2 stehen kurz vor dem Schluss; f10_c3 r.1/r.2 (Kinder der Knoten mit Beinahe-Packung) und f9_c4 (großer entarteter Ast, 42 ungeprüfte Blätter) sind die langen Strecken.
- **Plan:** Schließen f9_c3 r.1 bzw. r.2, gehen ihre Plätze an f10_c3 r.1/r.2 und f9_c4. f10_c3 r.1 zieht dann auf den Mac (`ft_migrate_s17.sh` sinngemäß in umgekehrter Richtung).

**Nachtrag 02:58 (05.10.) – Warum f10_c2 schneller und billiger schloss; Management verbessert (NUMERISCH):**
- **f10_c2 r.2/r.3/r.4/r.5, f11_c2 r.2/r.4/r.5 und f9_c3 r.0** schlossen an der Wurzel. Bibliotheksketten mit 9–19 CPU-h und genau einer Prüfung von etwa einer Stunde: Python 8–40 min, JS 20–60 min.
- **Die 6 offenen Wurzeln laufen als Teilungsbäume.** Jeder Knoten braucht ein Start-LP und Runden, jedes Blatt eine eigene Prüfung. Gemessen: Python im Median 1–5 min, JS 9–16 min, zusammen 10–20 CPU-min je Blatt.
  - Bisher 36 CPU-h nur für Blattprüfungen: f9_c3 r.1 10,3 h, f9_c3 r.2 11 h, f9_c4 6,2 h und 42 weitere offen.
- **Teil 1, echte Schwierigkeit:** Nächste echte Konfiguration bei f10_c2 ≥ 0,102 über T. Bei den offenen Wurzeln: f10_c3 r.1/r.2 0,028, f9_c4 0,074–0,086, f10_c3 r.0 0,076. Deren Ketten blieben bei +0,03 … +0,09 stehen; dort sind Bäume nötig.
- **Teil 2, Management:**
  - (a) f9_c3 r.1/r.2 (nächste Konfiguration 0,096–0,100, wie die an der Wurzel geschlossene f9_c3 r.0) wurden zu früh zu Bäumen gemacht.
    - r.1 verlor 4 Kettenrunden durch den Verdichtungsfehler und wurde nach drei Runden bei +0,001 … +0,003 umgestellt. f9_c3 r.0 brauchte nach der Nullgrenze noch drei Runden, davon zwei am Budget.
    - Die Bäume kosteten seither 21,7 bzw. 16 CPU-h plus 10–11 CPU-h Prüfungen, ohne Schluss.
  - (b) s17 lief mit bis zu 25–29 Prozessen auf 8 Kernen mit je 2 Threads. Unter voller SMT-Last kostet jedes LP etwa 1,6-fache CPU (Messung 03.10. 00:55), dazu kommt die Zeitscheibenteilung.
  - (c) Die Bäume teilten zu früh. Das Kostenmodell rechnete mit 10 CPU-min je Knoten; die Blattprüfung fehlte darin. Knoten bei +0,002 wurden in 5–7 Kinder geteilt.
  - (d) Baumrunden waren schwächer als die erfolgreichen Ketten: 300/300 eigene Spalten statt 800/800, Import fest 3 000/2 000 statt 8 000/6 000 bei Lücke > 0,01.
  - (e) Prüfungen des weit entfernten f9_c4 konkurrierten mit denen der fast fertigen Bäume.
- **Umgesetzt** (`tools/tree_driver.py`, Sicherung `.bak_0300`; alle 6 Treiber neu, `tools/restart_driver.sh`):
  - Baumrunden wie die Ketten: `TREE_NPTS`/`TREE_NRULES` 800, Import-Kappen 8 000/6 000 bei Eingangslücke > 0,01, sonst 3 000/2 000. Die Kappen gehen je Aufruf als Umgebung an `rulecg.py`, threadsicher.
  - Kostenmodell: Knoten-Äquivalent 1 500 s statt 600 s (`NODE_S`, Blattprüfung mitgerechnet).
  - Bei Lücke < 0,005 wird weiter gerundet, solange eine Runde > 0,0005 bringt (`NEAR_GAP`, `NEAR_MINGAP`).
  - s17 auf etwa 16 Prozesse: Plätze f9_c3 r.2 5, f9_c4 3, f10_c3 r.1 3, f10_c3 r.2 3, dazu höchstens 3 Prüfungen.
  - Die f9_c4-Prüfschleife auf s17 ist pausiert, bis die fast fertigen Bäume durch sind. f9_c4-Blätter prüft der Mac bei freier Kapazität (`remote_cert.sh`).
- **Regel für künftige Fälle:** Ketten mit Flach-Wert < 0,01 nicht in Bäume umstellen, sondern weiterrechnen (auch Runden am Budget unter null), wie bei f9_c3 r.0. Umstellen nur bei Stillstand deutlich über null.

**Nachtrag 03:06 (05.10.) – Was die acht Wurzelschlüsse vom 03./04.10. gemeinsam haben; übernommen:**

| Schluss | Runde | Lücke | erstes LP | It. | CPU | Import (Spalten vor Filter) | Bibliotheksstand |
|---|---|---:|---:|---:|---:|---|---|
| f11_c2 r.2 | PR11L | −0,0030 | −0,0148 | 138 | 6 348 s | f11_c2_active (2 983/1 442) | 03.10. 21:03 |
| f10_c2 r.2 | PR13L | −0,0134 | −0,0462 | 186 | 10 067 s | f10_c2_active (4 745/4 220) | 03.10. 21:03 |
| f10_c2 r.4 | PR13L | −0,0051 | −0,0402 | 228 | 6 684 s | all_active (23 282/18 357) | 04.10. 02:14 |
| f10_c2 r.3 | PR9L | −0,0201 | −0,0645 | 151 | 5 078 s | all_active (45 695/34 701) | 04.10. 02:14 |
| f11_c2 r.4 | PR16L | −0,0009 | −0,0174 | 264 | 8 925 s | all_active (25 690/17 007) | 04.10. 02:14 |
| f10_c2 r.5 | PR10L | −0,0107 | −0,0589 | 221 | 8 295 s | all_active (15 275/11 286) | 04.10. 05:30 |
| f9_c3 r.0 | PR15L | −0,0002 | −0,0558 | 232 | 8 448 s | all_active (21 755/10 047) | 04.10. 05:30 |
| f11_c2 r.5 | PR15L | −0,0011 | −0,0485 | 207 | 5 489 s | all_active (8 344/5 985) | 04.10. 05:30 |

- Alle an der Wurzel, mit großen Importen aus einer Bibliothek, die damals alle 3–4 h neu gebaut wurde. Danach wurde sie 16 h nicht neu gebaut (05:30 → 21:34). In dieser Zeit liefen die Bäume f9_c3 r.1/r.2 und f9_c4 sowie die f10_c3-Ketten nur mit dem alten Bestand; Spalten aus neuen Knoten erreichten keine andere Wurzel.
- Überschüsse 0,9–14,7 Mio. Einheiten (relativ 10⁻⁵ … 10⁻⁴); alle bestanden exakt auf Anhieb. `CHECK_SAFETY` 10⁻⁵ reicht.
- **Übernommen:**
  - (1) `tools/lib_loop.sh` baut die globale Bibliothek alle 2 h neu, mit allen Baumverzeichnissen beider Rechner (`ft_f10_c3r0` neu in `rebuild_all.sh`), und kopiert sie atomar nach s17. Erster Neubau läuft.
  - (2) Wurzelketten für f9_c3 r.1 (ab PR22L, Flach-Wert +0,003) und f9_c3 r.2 (ab PR12L, +0,010), parallel zu ihren Bäumen, mit der frischen Bibliothek (`tmp/rr_lib/start_root_chains.sh`, startet nach dem Neubau). Schließt eine Wurzel so, genügt ein Zertifikat; der Baum wird dann angehalten.
  - Dafür auf dem Mac vorübergehend f9_c3 r.1 mit 4 und f10_c3 r.0 mit 2 Plätzen.
- Schon gleich eingestellt: `CHECK_BELOW` 0,0005, `EARLY_MARGIN` 0,003, 40 000 s Rundenbudget, seit 02:58 auch Bepreisung 800/800 und Import 8 000/6 000 in den Bäumen.

**Nachtrag 03:10 (05.10.) – Bibliothek neu, Wurzelketten f9_c3 r.1/r.2 gestartet; entartete f9_c4-Knoten zuerst nach Ecken-Neigung teilen:**
- Bibliothek 03:09: 12 444 Zustände (+452 seit 21:34), 169 019 Punkt-Bahnen, 124 819 Regeln; 03:10 atomar auf s17. Wurzelketten f9_c3 r.1 (ab PR22L, Runden PR23L–PR30L) und r.2 (ab PR12L, PR13L–PR20L) laufen seit 03:10 auf dem Mac.
- **Befund f9_c4** (Teilbaum r.0.5.3.0, nur exakt entartete Eltern; Kinder sofort zu bzw. wieder entartet):

  | Teilung | sofort zu | wieder entartet |
  |---|---:|---:|
  | Ecken-Neigung (23° bzw. 12°) | 31 | 3 |
  | Wand-Neigung 12° | 7 | 2 |
  | Kern-Neigung 20–41° | 16 | 6 |
  | Ring-Neigung 28–41° | 1 | 11 |

  - Die Eckklasse mit 4 Ecken ist gesättigt; erst das Verengen ihrer Neigung nimmt dem LP die freie Ladung. Die Bandregel hatte bei entarteten Knoten meist den Ring gewählt, dort wirkt die Teilung kaum.
- **Korrektur** `tools/node_ops.py` (Sicherung `.bak_0315`): Entartete Knoten mit einer Eckklasse, deren Neigungsbereich ≥ 4° ist, werden zuerst nach der Ecken-Neigung geteilt (`DEGEN_CORNER_FIRST=1`). Schnitt an der Bandgrenze nahe der Bereichsmitte, sonst in der Mitte. Gewöhnliche gebundene Teilung.
  - Test an r.0.5.3.0: Ecken bei 20°, 5 Kinder.
- **Rücknahme** (`undo_nodes.sh`, Kinder ungerechnet): r.0.5.3.0.1.3.1.4 (Ring-Neigung, 5 Kinder) und r.0.5.3.0.1.3.1.3.2 (Kernring-Neigung, 4 Kinder).

**Nachtrag 03:27 (05.10.) – f9_c3 r.1/r.2 nur noch über Wurzelketten; Variante D ohne Spaltenkappen; Mac-Last (NUMERISCH):**
- **Bäume angehalten (03:12):** `ft_f9_c3` (r.1, Mac) und `ft_f9_c3r2` (r.2, s17), über STOP_TREES; Treiber, Schritte und Prüfschleifen sind beendet. Der Stand bleibt erhalten:
  - r.1: 31 Blätter, davon 30 exakt geprüft, 9 Knoten offen;
  - r.2: 28 Blätter, davon 26 exakt geprüft, 16 Knoten offen.
- **Befund aus den Runden-Logs:** Die besten Runden beider Fälle liefen vor den Spaltenkappen vom 04.10. und endeten am Budget, noch nicht konvergiert. Die Kappen sind `RR_DROP_RC` 0,05 (ab 05:44), `RR_COMPACT_MAX` 3 000 (ab 07:28) und `RR_LP_MAXCOLS` 3 000 (ab 10:58).

  | Fall | Runde | Flach-Wert | LP-Spalten | Rundenende |
  |---|---|---:|---:|---|
  | r.1 | PR20L | +0,0010 | 13 204 | Budget, Import 8 000/6 000 |
  | r.1 | PR21L | +0,0028 | 3 707 | konvergiert, mit Kappen |
  | r.1 | PR22L | +0,0027 | 3 232 | konvergiert, mit Kappen |
  | r.2 | PR10L | +0,0048 | 8 486 | Budget |
  | r.2 | PR11L | +0,0108 | 4 398 | konvergiert, mit Kappen |
  | r.2 | PR12L | +0,0104 | 3 000 | konvergiert, mit Kappen |

  - Mit Kappen enden die r.1-Runden zudem flach knapp über `ROUND_FLAT_MARGIN` 0,002. Die Kappen machten die Runden unter hoher Last schneller, halten diese beiden Fälle aber knapp über der Grenze.
- **Varianten:**
  - **A** (`run.sh`, unverändert): r.1 ab PR22L, r.2 ab PR12L, auf dem Mac.
  - **B** (Import 8 000/6 000 auch nahe der Grenze): nur r.1, auf dem Mac. Bei r.2 ist B gleich A, weil die Flach-Lücke > 0,01 ohnehin 8 000/6 000 ergibt; deshalb beendet.
  - **C** (Bepreisung 1 600/1 600): nur r.2, auf dem Mac. r.1 C beendet wegen Mac-Speicher.
  - **D**, neu, auf s17: Einstellungen der besten Runden, also ohne LP-, Auffrischungs- und Verdichtungskappe, `RR_DROP_RC` 0,3, Import immer 8 000/6 000, Bepreisung 1 600/1 600, `ROUND_FLAT_MARGIN` 0,005. Start ab PR20L (r.1) bzw. PR10L (r.2).
    - s17 hat 61 GB Speicher (PR20L brauchte 3,5 GB Spitze); D läuft dort mit Normalpriorität, die Baumschritte mit nice 10.
    - `tools/rr_pull_s17.sh` holt Zustände, Logs und Zusammenfassungszeilen alle 5 min zurück; ein Ausschluss wird auf dem Mac unverändert geprüft (`autocert.sh`, `cert_root.sh`, `root_close.sh`).
  - Schließt eine Variante, werden die übrigen des Falls über stopchain beendet.
- **Mac-Last:**
  - Vorher: 12 Rechenprozesse neben den Programmen des Nutzers, 16 GB Speicher, davon 15,5 GB ausgelagert, Last 91–133. `nice` 10 gegen 20 änderte unter macOS die CPU-Anteile kaum (alle etwa 62–77 %).
  - Jetzt: Die 4 Ketten laufen mit normaler QoS (Leistungskerne). Baum f10_c3 r.0, Blattprüfungen und Hilfsschleifen laufen mit `taskpolicy -b` (Effizienzkerne).
  - Danach: Last 12,6, 5,1 GB ausgelagert, Ketten bei 98 % CPU.

**Nachtrag 04:00 (05.10.) – f9_c3 r.1/r.2: Varianten nach den ersten Zwischenständen umgestellt; f9_c4-Prüfrückstand (NUMERISCH):**
- **Zwischenstände** (periodische Float-Prüfung „surplus“, negativ = Zertifikat fehlt noch so viel; bei Rundenmitte):
  - r.1: A (Import 3 000/2 000) −0,0034, B (8 000/6 000) **−0,0007**. Größerer Import hilft.
  - r.2: C (Bepreisung 1 600/1 600) lief **bitgleich** wie A: Gleiche Auffrischungen und Werte, weil die Importkappe 8 000/6 000 bindet. Die zusätzliche eigene Bepreisung wird vor dem LP wieder abgeschnitten.
  - r.2 A, PR13L: Lücke +0,0064, Flach +0,0120. Die Kette steht mit den Kappen bei +0,010 … +0,012 (PR11L +0,0108, PR12L +0,0104, PR13L +0,0120).
- **Umgestellt:**
  - r.1 A, r.2 A und r.2 C beendet; die laufenden Runden wurden verworfen und zählen in der CPU-Bilanz mit.
  - Neu **E** (Importkappe 16 000/12 000, LP-Kappen wie A) für r.1 ab PR22L und r.2 ab PR12L.
  - Neu **F** für r.2: wie D ohne Spaltenkappen, ab PR10L, mit Importkappe 16 000/12 000.
  - Stand:

    | Fall | Mac (Leistungskerne) | s17 |
    |---|---|---|
    | r.1 | B, E | D |
    | r.2 | E, F | D |

  - D nach 36 min: 15 000–16 400 LP-Spalten, Iterationen 75–130 s, Speicher 2,5–2,9 GB; erste Prüfungen −0,0035 (r.1) und −0,0036 (r.2).
- **f9_c4:**
  - In 30 min 13 neue ausgeschlossene Blätter (98 von 198 Knoten). Die Ecken-Neigungsteilung schließt die entarteten Knoten wie erwartet.
  - Der Prüfrückstand stieg auf 64 Blätter. `remote_cert.sh` (Mac) wartete auf ein ungeprüftes Blatt des angehaltenen Baums f9_c3 r.1. Beide angehaltenen f9_c3-Bäume sind in `tmp/watch_trees.txt` jetzt auskommentiert.
  - Die f9_c4-Prüfschleife läuft wieder auf s17 (2 parallel); ein f9_c4-Blatt kostet etwa 10 min (Python 150 s, JS ~9 min).

**Nachtrag 06:26 (05.10.) – f9_c3 r.1/r.2: Runden mit LP-Kappe 3 000 stehen; Varianten ohne bzw. mit weiter Kappe (NUMERISCH):**
- **Fertige Runden mit LP-Kappe 3 000** (frische Bibliothek von 03:09):

  | Fall | Runde | Import behalten | Lücke | Flach-Wert | It. | CPU |
  |---|---|---|---:|---:|---:|---:|
  | r.1 | PR23B | 8 000/6 000 | +0,0021 | +0,0022 | 183 | 6 009 s |
  | r.1 | PR23E | 16 000/12 000 | +0,0020 | +0,0023 | 272 | 8 687 s |
  | r.2 | PR13L (A) | 8 000/6 000 | +0,0064 | +0,0120 | 119 | 2 636 s |
  | r.2 | PR13E | 13 292/9 365 (alles) | +0,0077 | +0,0103 | 171 | 3 834 s |

  - Mit der Kappe stehen die Fälle unabhängig von der Importgröße: r.1 bei Flach +0,002, r.2 bei +0,010. Vergleich vor den Kappen: PR20L +0,0010, PR10L +0,0048.
  - Neu bepreiste Spalten (1 600 statt 800) ändern bei bindender Importkappe nichts (C gleich A).
- **Varianten ohne LP-Kappe** (D auf s17; F, G, H auf dem Mac):
  - LPs mit 15 000–19 800 Spalten. Iterationen auf dem Mac 140–215 s, auf s17 75–130 s; eine Runde dauert mehrere Stunden.
  - Zwischenstände: D r.1 Prüfung −0,0011 (It. ~50); F r.2 M vor der Auffrischung 8,0009 (It. ~60); G und H (r.1) −0,0024 bzw. −0,0041 (It. ~30).
- **Umgestellt:** B und E (r.1), E (r.2) und A (r.2) beendet. Neu **I** für r.2: LP-, Verdichtungs- und Auffrischungskappe 8 000, Import 16 000/12 000, ab PR10L. Das ist der Mittelweg zwischen schnell und nah.
- **Läuft:**

  | Fall | Mac | s17 |
  |---|---|---|
  | r.1 | G (ohne Kappen, ab PR20L), H (ohne Kappen, Bepreisung 3 200, ab PR23B) | D |
  | r.2 | F (ohne Kappen, ab PR10L), I (Kappe 8 000, ab PR10L) | D |

- **f10_c3 r.2.3.4.1** (Runde PR2 seit 4 h): Die Float-Prüfung steht bei Überschuss −0,00002 … +0,00000, also genau an der Ausschlussgrenze. Die Runde läuft weiter.

**Nachtrag 07:27 (05.10.) – f9_c3 r.1/r.2: Wurzel-LP steht knapp über der Grenze; Rundenende bei fast entarteter Prüfung; Lage der s17-Bäume (NUMERISCH):**
- **Wurzelketten f9_c3:** Neun Varianten seit 03:10 (A–I).
  - Mit LP-Kappe 3 000 enden die Runden bei Flach-Werten von etwa +0,002 (r.1) bzw. +0,010 (r.2).
  - Ohne Kappe (D, F, G, H) wird das LP mit 15 000–20 000 Spalten sehr langsam: 210–380 s je Iteration. In der Vollphase steigt M wieder über die Grenze: D r.1 8,0037, D r.2 8,0039, F r.2 8,0044, je weiter steigend.
  - Der Wurzelwert, den Import und Bepreisung erreichen, liegt damit für r.1 bei ≥ 8,002 und für r.2 bei ≥ 8,004.
  - Umgestellt: G und H beendet. Neu J und K für r.1 mit Kappe 8 000 (≈ 110 s je Iteration), ab PR20L bzw. PR23E. Es laufen r.1 J, K und D sowie r.2 F, I und D.
  - Die angehaltenen Bäume (r.1: 9 Knoten offen, 30/31 Blätter geprüft; r.2: 16 offen, 26/28) sind unverändert und jederzeit fortsetzbar.
- **Rundenende bei fast entarteter Prüfung** (`code/capped_lp.py`, `tools/rulecg.py`; Sicherungen `.bak_0710`; auf Mac und s17):
  - Anlass: f10_c3 r.2.3.4.1 PR2 (4,8 h) und r.1.3.4 PR4 (4 h) standen bei Überschuss −2·10⁻⁵ … +0 und M knapp unter need. Solche Runden laufen bis zur Iterationsgrenze 400.
  - Neu `RR_ZERO_STOP=6`, `RR_ZERO_TOL=5e-5` in den Baum-Umgebungen. Besteht die periodische Prüfung 6× in Folge knapp nicht, endet die Runde; danach bepreist eine neue Runde, oder der Treiber teilt.
  - Nur Suche; Ausschluss weiter nur über true_check und die exakte Prüfung.
  - Test an f10_c3 r.0.5.2 (Toleranz absichtlich 1): Runde endet bei It. 28, Zustand und Ergebnis geschrieben.
  - Die drei s17-Treiber sind mit der neuen Umgebung neu gestartet; laufende Schritte rechnen weiter, die Treiber warten auf sie.
- **Bäume auf s17, Wachstum** (07:20 gegenüber 05:35):

  | Baum | Knoten | Blätter | offen |
  |---|---|---|---|
  | f10_c3 r.1 | 78 → 85 | 16 → 17 | 40 → 45 |
  | f10_c3 r.2 | 96 → 103 | 19 → 20 | 51 → 56 |
  | f9_c4 | 267 → 344 | 123 → 159 (103 exakt geprüft) | 68 → 78 |

  - f9_c4: 59 der 78 offenen Knoten liegen im entarteten Ast r.0.5.3.0 (bis Tiefe 27).
  - Dort sind alle Klassen gesättigt. Die Umnormierung findet keine Zielklasse (87× `used: none`), jede Teilung schließt einige Kinder, mindestens eines bleibt exakt entartet. Der Zensus fand in diesem Bereich L − T = 0,21–0,25, also keine Beinahe-Packung; die Entartung ist eine Schwäche des LP.
  - Die SEMI-Burns-Blätter (Route U) brauchen lokalisierte Knoten (≥ 8 Klassen ≤ 0,12 / ≤ 8°); die Knoten hier sind es nicht.

**Nachtrag 11:36 (05.10.) – f9_c3-Ketten pendeln innerhalb der Runde; Fortsetzung mit Flach-Schwelle 0,002; Kapazität (NUMERISCH):**
- **Befund:** Die Runden mit Kappe 8 000 (J, K für r.1; I für r.2) pendeln innerhalb der Runde.
  - Die Vollphase wird bei M ≈ 8,005 flach. Eine Auffrischung aus dem festen Spaltenpool der Runde drückt M auf etwa 7,995, dann steigt M mit neuen Zeilen wieder.
  - Mit `ROUND_FLAT_MARGIN` 0,005 endet eine solche Runde erst an Iterations- oder Zeitgrenze (bis 11 h). Neue Spalten kommen aber nur aus einer neuen Runde, also neuer Bepreisung mit den aktuellen Dualen und neuem Import.
- **Maßnahmen:**
  - J, K und I über die Stopp-Datei beendet; die Zustände sind gespeichert.
    - Stand beim Stopp: r.1 PR23J M = 7,9984, PR24K M = 7,9997; r.2 PR13I +0,0037.
    - Das sind Momentaufnahmen mit unvollständigen Zeilen, kein Ausschluss.
  - Fortsetzung als P (r.1 ab PR23J), Q (r.1 ab PR24K) und S (r.2 ab PR13I): Kappe 8 000, Import 16 000/12 000, `ROUND_FLAT_MARGIN` 0,002.
  - F (r.2, ohne Kappe; 380–430 s je Iteration, M 8,0056 steigend) um 07:58 beendet. Den freien Leistungskern bekommt f10_c3 r.0.3 PR4, der vorher 4,9 h auf einem Effizienzkern lief.
  - D (s17) um 10:28 beendet (330–690 s je Iteration). s17 rechnet nur noch Bäume: f10_c3 r.1/r.2 je 5 Plätze, f9_c4 4.
  - f10_c3 r.0: Treiber um 08:40 neu gestartet, mit `RR_ZERO_STOP`, normaler QoS und 3 Plätzen. r.0.4.3.1 ist seit 05:39 ausgeschlossen und exakt geprüft; r.0.3 PR4 konvergiert bei +0,0007.
- **Bäume** (09:56):

  | Baum | Knoten | Blätter | exakt geprüft | offen |
  |---|---:|---:|---:|---:|
  | f9_c4 | 413 | 208 | 183 | 75 |
  | f10_c3 r.1 | 90 | 20 | 20 | 45 |
  | f10_c3 r.2 | 112 | 21 | 21 | 62 |

**Nachtrag 12:44 (05.10.) – f9_c3 r.1/r.2 wieder als Bäume (Wunsch des Nutzers):**
- **Ketten beendet:** P, Q und S über die Stopp-Datei, Zustände bleiben in `tmp/rr_lib`. Bilanz der Wurzelketten seit 03:10 (Varianten A–K, P, Q, S): kein Ausschluss.
  - Mit LP-Kappe 3 000 stehen die Runden bei r.1 bei Flach +0,002, bei r.2 bei +0,010.
  - Mit Kappe 8 000 oder ohne Kappe pendelt M um 8,000–8,005; ohne Kappe 210–690 s je Iteration.
- **Bäume neu gestartet:** Code, Teilungsregeln und Treiberregeln sind die aktuellen; neu dazu `RR_ZERO_STOP`.
  - `ft_f9_c3` (r.1, Mac): 4 Plätze, normale QoS. 9 offene Knoten; Blattprüfschleife im Hintergrund (`taskpolicy -b`). f10_c3 r.0 auf dem Mac dafür 2 Plätze.
  - `ft_f9_c3r2` (r.2, s17): 5 Plätze, Schritte mit nice 5 statt 10, also Vorrang vor den übrigen s17-Bäumen. 16 offene Knoten; Blattprüfschleife mit 2 parallel.
  - s17 übrige Bäume: f10_c3 r.1 und r.2 je 4 Plätze, f9_c4 3.
  - Beide Bäume stehen wieder in `tmp/watch_trees.txt`.

**Nachtrag 13:23 (05.10.) – Kerne auf die schließenden Wurzeln; Analyse der superharten Wurzeln f9_c4 r.0, f10_c3 r.1/r.2 (Auftrag des Nutzers):**
- **Kapazität (13:00):**
  - s17: f9_c3 r.2 mit 12 Plätzen (Schritte nice 5).
  - Mac: f9_c3 r.1 mit 5 Plätzen, f10_c3 r.0 mit 3.
  - Die Bäume f9_c4, f10_c3 r.1 und f10_c3 r.2 haben STOP_TREES und STOP_CERT; ihre laufenden Schritte rechnen mit nice 19 zu Ende, der Zustand bleibt.
- **Quellen gelesen:**
  - `F/superhart` (AUFTRAG, RESULT §§0–36, HANDOVER_FOKUS, ANALYTISCH, PHYSISCHE_PROFILE_BEWEIS): Mehrprofil-Überdeckung, Wandsehnen- und Eckabstandssätze, lokale exakte Polynomkarten, physische Wandprofile. Ergebnis dort: 0/5 Testknoten ganz geschlossen.
  - `F/degen/RESULT.md` (BEWIESEN): Bei c = 4 und Normierung auf ein Eckstück gilt M ≤ need an jedem Knoten. Keine Einzelteilung senkt das schlechteste Kind (die optimale Dualfläche ist breit); nur Spaltenerzeugung mit Vererbung senkt den Abstand.
- **Symmetrie f10_c3 r.1 / r.2:** keine Abkürzung.
  - Die Wurzeln unterscheiden sich nur in hugL/hugR mit Vorzeichen +1. Da die Hug-Box nicht unter x ↦ T − x symmetrisch ist, ist hugR+ das Spiegelbild von hugL−.
  - Die beiden Wurzeln sind also die zwei Händigkeiten des Hug-Quadrats, keine Kopien.
- **Frontkarte** (`analysis/superhart2/frontier_census.jsonl`; e3-Zensus FLOAT, beste Konfiguration exakt geprüft): f10_c3 r.2, alle 64 offenen Knoten.

  | L − T | Knoten |
  |---|---:|
  | 0,028 (Burns-Schatten) | 1 (r.2.4.3.5.0) |
  | 0,047–0,057 | 5 |
  | ≥ 0,07 | 48 (Median 0,101) |
  | keine Konfiguration bis L = 5,15 | 10 |

  - Der Burns-Schatten ist laut 02.10. 22:21 mit schmalem Bandprofil per LP exakt ausschließbar. Kein Teil braucht nach diesem Stand das Endspiel.
  - f9_c4 und f10_c3 r.1 laufen noch.
- **Kostenprofil** (`analysis/superhart2/cost_profile.py`):

  | Baum | Anteil der CPU in Runden | Median je Runde | Gewinn je CPU-h | Start-LP eines Kindes |
  |---|---:|---:|---:|---:|
  | f10_c3 r.1/r.2 | 95–97 % | 1 300–1 900 s (≈ 60 It. × 33 s, Bepreisung ≈ 230 s) | ≈ 0,013 | 76–174 s |
  | f9_c4 | 95 % (440 Runden, 204 ausschließend) | 315 s | – | – |

  - Teilungen in f10_c3: 35 % der Kinder schließen schon beim Start-LP.
- **Physisches Rahmenmodell** (gemeinsame D4-Isometrie der ganzen Packung, bildweise Gewichte; superhart `tools/physical_frame_lp.py` als Kopie in `analysis/phys`): Pilot an der f9_c4-Wurzel PR14L (gebunden +0,033), noch ohne Spaltenerzeugung im neuen Modell.
  - Mit 100 entbundenen Bahnen bei frühem Abbruch untere Schranken: (2,2,1,0) M ≥ 8,0073; (2,1,1,1) ≥ 8,0236; (2,1,2,0) ≥ 8,0075 (need 8).
  - Der voll entbundene Lauf (3 276 Spalten) läuft.
  - Superhart hatte an f9_c4 r.0.5.3.1 +0,110 → +0,021 gemessen (andere Normierung). NUMERISCH.

**Nachtrag 14:02 (05.10.) – Physisches Rahmenmodell an der f9_c4-Wurzel exakt entartet (NUMERISCH):**
- Voll entbunden (alle 412 aktiven Bahnen bildweise, 3 276 Spalten), Fall (2,2,1,0), ohne frühen Abbruch: M steigt von 7,58 auf genau 8,00000 und bleibt dort (It. 23–28, je ≈ 500 verletzte Zeilen, 2 104 CPU-s). Das ist need = 8.
  - Das gebundene Wurzel-LP stand bei 8,033.
  - Die bildweisen Gewichte erreichen also die gesättigte Lösung (jedes Quadrat trägt genau 1), aber nicht darunter. Das ist dieselbe Entartung wie bei c = 4 im gebundenen Modell (`F/degen` §1).
  - Für f9_c4 ist der gemeinsame Rahmen damit kein Durchbruch.
- Am Knoten r.0.5.3.1.1 (gebunden +0,043) brauchte das physische LP mit 6 812 Spalten 7–23 min je Iteration und stand nach 3–4 Iterationen bei 4,64–4,94 (need 5). Wegen des Wurzelbefunds und der Kosten (es verdrängte f9_c3 r.2 auf s17) abgebrochen; kein Urteil über diesen Knoten.
- **Folgerung:** Das physische Modell bleibt eine gültige Verschärfung, ist aber in dieser Form zu langsam und an f9_c4 entartet. Es wird nicht weiter verfolgt, solange keine Idee gegen die Sättigung vorliegt.

<!-- AUTO-BAEUME:BEGIN (tools/result_tables.py, nicht von Hand ändern) -->

### 9.2 Stand je Wurzelfall (automatisch erzeugt, Stand 04.10.2026, 18:10)

**Summe:** 151 Bäume, davon 145 exakt geschlossen (PASS), 6 unvollständig, 0 FAIL, 0 noch ohne Prüfung; 1878 Knoten; 581,7 CPU-h in den Knoten.

**Umnormierung (SAT_FIX, ab 22:45):** 137 exakt entartete Knoten; davon 137 umnormiert (LP übernommen), 0 nicht (keine Zielklasse, Zeitlimit oder Fehler: altes Verhalten); nach der Umnormierung noch geometrisch geteilt: 0.

| Familie | Wurzel | Rechner | Klassen | Knoten | Wurzel: Runden (Lücke) | Stand | Baumzertifikat | CPU |
|---|---|---|---|---|---|---|---|---:|
| f6_c1 | r.9 | Mac | int 11, corner 1, hugL 3, mid 2 | 1 (zu 1, leer 0, offen 0) | s0 +0,022 · PR1 −0,118 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,29 h |
| f6_c2 | r.0 | Mac | int 11, corner 2, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,179 · PR1 +0,033 · PR2 −0,074 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,30 h |
| f6_c2 | r.2 | Mac | int 11, corner 2, hugR 2, mid 2 | 1 (zu 1, leer 0, offen 0) | s0 −0,009 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,16 h |
| f6_c2 | r.3 | Mac | int 11, corner 2, hugL 1, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,157 · PR1 +0,043 · PR2 −0,068 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,51 h |
| f6_c2 | r.4 | Mac | int 11, corner 2, hugL 1, hugR 1, mid 2 | 1 (zu 1, leer 0, offen 0) | s0 +0,046 · PR1 −0,079 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,36 h |
| f6_c2 | r.5 | Mac | int 11, corner 2, hugL 2, mid 2 | 1 (zu 1, leer 0, offen 0) | s0 +0,075 · PR1 −0,067 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,33 h |
| f6_c3 | r.0 | Mac | int 11, corner 3, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,183 · PR1 +0,053 · PR2 −0,062 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,51 h |
| f6_c3 | r.1 | Mac | int 11, corner 3, hugR 1, mid 2 | 1 (zu 1, leer 0, offen 0) | s0 +0,061 · PR1 −0,032 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,36 h |
| f6_c3 | r.2 | Mac | int 11, corner 3, hugL 1, mid 2 | 1 (zu 1, leer 0, offen 0) | s0 +0,099 · PR1 −0,005 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,41 h |
| f6_c4 | r.0 | s17 | int 11, corner 4, mid 2 | 1 (zu 1, leer 0, offen 0) | s0 +0,101 · PR1 +0,008 · PR2 −0,105 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,54 h |
| f7_c0 | r.8 | Mac | int 10, hugL 1, hugR 3, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,026 · PR1 −0,139 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,24 h |
| f7_c0 | r.9 | Mac | int 10, hugL 2, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,112 · PR1 −0,107 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,28 h |
| f7_c0 | r.10 | Mac | int 10, hugL 2, hugR 1, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,131 · PR1 −0,078 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,27 h |
| f7_c0 | r.11 | Mac | int 10, hugL 2, hugR 2, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,072 · PR1 −0,106 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,27 h |
| f7_c0 | r.12 | Mac | int 10, hugL 3, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,128 · PR1 −0,048 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,29 h |
| f7_c0 | r.13 | Mac | int 10, hugL 3, hugR 1, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,096 · PR1 −0,100 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,26 h |
| f7_c0 | r.14 | Mac | int 10, hugL 4, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,095 · PR1 −0,109 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,29 h |
| f7_c1 | r.1 | s18 | int 10, corner 1, hugR 1, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,195 · PR1 +0,026 · PR2 −0,076 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,33 h |
| f7_c1 | r.2 | s18 | int 10, corner 1, hugR 2, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,156 · PR1 +0,007 · PR2 −0,066 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,44 h |
| f7_c1 | r.3 | s18 | int 10, corner 1, hugR 3, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,073 · PR1 −0,036 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,30 h |
| f7_c1 | r.4 | s18 | int 10, corner 1, hugL 1, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,243 · PR1 +0,051 · PR2 −0,050 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,53 h |
| f7_c1 | r.5 | s18 | int 10, corner 1, hugL 1, hugR 1, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,211 · PR1 +0,082 · PR2 −0,011 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,66 h |
| f7_c1 | r.6 | s18 | int 10, corner 1, hugL 1, hugR 2, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,133 · PR1 −0,020 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,34 h |
| f7_c1 | r.7 | s18 | int 10, corner 1, hugL 2, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,237 · PR1 +0,107 · PR2 −0,018 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,67 h |
| f7_c1 | r.8 | s18 | int 10, corner 1, hugL 2, hugR 1, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,172 · PR1 +0,033 · PR2 −0,055 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,62 h |
| f7_c1 | r.9 | s18 | int 10, corner 1, hugL 3, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,189 · PR1 +0,036 · PR2 −0,067 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,60 h |
| f7_c2 | r.0 | s17 | int 10, corner 2, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,069 · PR1 −0,044 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,52 h |
| f7_c2 | r.1 | s18 | int 10, corner 2, hugR 1, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,252 · PR1 +0,122 · PR2 +0,006 · PR3 −0,057 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,72 h |
| f7_c2 | r.2 | s18 | int 10, corner 2, hugR 2, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,163 · PR1 +0,082 · PR2 −0,016 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,55 h |
| f7_c2 | r.3 | s18 | int 10, corner 2, hugL 1, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,300 · PR1 +0,168 · PR2 +0,049 · PR3 −0,029 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,97 h |
| f7_c2 | r.4 | s18 | int 10, corner 2, hugL 1, hugR 1, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,219 · PR1 +0,087 · PR2 −0,012 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,73 h |
| f7_c2 | r.5 | s18 | int 10, corner 2, hugL 2, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,246 · PR1 +0,107 · PR2 +0,017 · PR3 −0,064 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,92 h |
| f7_c3 | r.0 | s17 | int 10, corner 3, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,329 · PR1 +0,192 · PR2 +0,086 · PR3 −0,006 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,77 h |
| f7_c3 | r.1 | s17 | int 10, corner 3, hugR 1, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,239 · PR1 +0,127 · PR2 −0,003 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,49 h |
| f7_c3 | r.2 | s18 | int 10, corner 3, hugL 1, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,278 · PR1 +0,140 · PR2 +0,055 · PR3 −0,028 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,99 h |
| f7_c4 | r.0 | s17 | int 10, corner 4, mid 3 | 1 (zu 1, leer 0, offen 0) | s0 +0,287 · PR1 +0,174 · PR2 +0,049 · PR3 −0,017 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,74 h |
| f8_c0 | r.3 | s18 | int 9, hugR 3, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,153 · PR1 −0,055 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,20 h |
| f8_c0 | r.6 | s18 | int 9, hugL 1, hugR 1, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,190 · PR1 −0,004 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,20 h |
| f8_c0 | r.7 | s18 | int 9, hugL 1, hugR 2, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,210 · PR1 +0,037 · PR2 −0,072 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,39 h |
| f8_c0 | r.8 | s18 | int 9, hugL 1, hugR 3, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,163 · PR1 −0,028 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,27 h |
| f8_c0 | r.9 | s18 | int 9, hugL 2, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,183 · PR1 −0,005 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,37 h |
| f8_c0 | r.10 | s18 | int 9, hugL 2, hugR 1, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,240 · PR1 +0,037 · PR2 −0,067 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,52 h |
| f8_c0 | r.11 | s18 | int 9, hugL 2, hugR 2, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,210 · PR1 +0,015 · PR2 −0,106 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,43 h |
| f8_c0 | r.12 | s18 | int 9, hugL 3, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,235 · PR1 +0,041 · PR2 −0,049 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,55 h |
| f8_c0 | r.13 | s18 | int 9, hugL 3, hugR 1, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,232 · PR1 +0,041 · PR2 −0,088 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,48 h |
| f8_c0 | r.14 | s18 | int 9, hugL 4, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,228 · PR1 +0,028 · PR2 −0,092 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,49 h |
| f8_c1 | r.1 | s18 | int 9, corner 1, hugR 1, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,274 · PR1 +0,104 · PR2 +0,003 · PR3 −0,070 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,63 h |
| f8_c1 | r.2 | s18 | int 9, corner 1, hugR 2, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,269 · PR1 +0,120 · PR2 +0,007 · PR3 −0,089 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,62 h |
| f8_c1 | r.3 | s18 | int 9, corner 1, hugR 3, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,210 · PR1 +0,083 · PR2 −0,028 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,53 h |
| f8_c1 | r.4 | s18 | int 9, corner 1, hugL 1, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,324 · PR1 +0,161 · PR2 +0,030 · PR3 −0,049 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,84 h |
| f8_c1 | r.5 | s18 | int 9, corner 1, hugL 1, hugR 1, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,322 · PR1 +0,181 · PR2 +0,068 · PR3 −0,018 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,90 h |
| f8_c1 | r.6 | s18 | int 9, corner 1, hugL 1, hugR 2, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,266 · PR1 +0,121 · PR2 +0,062 · PR3 −0,032 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,95 h |
| f8_c1 | r.7 | s18 | int 9, corner 1, hugL 2, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,351 · PR1 +0,174 · PR2 +0,083 · PR3 −0,015 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,00 h |
| f8_c1 | r.8 | s18 | int 9, corner 1, hugL 2, hugR 1, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,306 · PR1 +0,171 · PR2 +0,060 · PR3 −0,024 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,06 h |
| f8_c1 | r.9 | s18 | int 9, corner 1, hugL 3, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,325 · PR1 +0,158 · PR2 +0,033 · PR3 −0,046 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,81 h |
| f8_c2 | r.0 | s18 | int 9, corner 2, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,382 · PR1 +0,189 · PR2 +0,061 · PR3 −0,001 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,73 h |
| f8_c2 | r.1 | s18 | int 9, corner 2, hugR 1, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,364 · PR1 +0,236 · PR2 +0,124 · PR3 +0,030 · PR4 −0,006 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,28 h |
| f8_c2 | r.2 | s18 | int 9, corner 2, hugR 2, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,300 · PR1 +0,195 · PR2 +0,063 · PR3 +0,002 · PR4 −0,032 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,10 h |
| f8_c2 | r.3 | s18 | int 9, corner 2, hugL 1, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,407 · PR1 +0,280 · PR2 +0,156 · PR3 +0,064 · PR4 +0,027 · PR5 −0,009 | **zu, exakt** | PASS, Blätter exakt 1/1 | 2,19 h |
| f8_c2 | r.4 | s18 | int 9, corner 2, hugL 1, hugR 1, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,349 · PR1 +0,218 · PR2 +0,111 · PR3 +0,032 · PR4 −0,005 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,31 h |
| f8_c2 | r.5 | s18 | int 9, corner 2, hugL 2, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,370 · PR1 +0,272 · PR2 +0,141 · PR3 +0,044 · PR4 −0,006 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,32 h |
| f8_c3 | r.0 | s17 | int 9, corner 3, mid 5 | 12 (zu 10, leer 0, offen 0) | s0 +0,436 · PR1 +0,297 · PR2 +0,162 · PR3 +0,086 · PR4 +0,053 · PR5 +0,027 · PR6 +0,013 | **zu, exakt** | PASS, Blätter exakt 10/10 | 7,67 h |
| f8_c3 | r.1 | s17 | int 9, corner 3, hugR 1, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,370 · PR1 +0,264 · PR2 +0,139 · PR3 +0,088 · PR4 +0,048 · PR5 +0,016 · PR6 −0,001 | **zu, exakt** | PASS, Blätter exakt 1/1 | 2,08 h |
| f8_c3 | r.2 | s17 | int 9, corner 3, hugL 1, mid 4 | 1 (zu 1, leer 0, offen 0) | s0 +0,393 · PR1 +0,299 · PR2 +0,175 · PR3 +0,083 · PR4 +0,040 · PR5 +0,019 · PR6 +0,004 · PR7 −0,008 | **zu, exakt** | PASS, Blätter exakt 1/1 | 2,71 h |
| f8_c4 | r.0 | s17 | int 9, corner 4, mid 4 | 12 (zu 10, leer 0, offen 0) | s0 +0,397 · PR1 +0,273 · PR2 +0,168 · PR3 +0,100 · PR4 +0,052 · PR5 +0,031 · PR6 +0,006 | **zu, exakt** | PASS, Blätter exakt 10/10 | 3,19 h |
| f9_c0 | r.2 | s18 | int 8, hugR 2, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,168 · PR1 +0,014 · PR2 −0,096 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,36 h |
| f9_c0 | r.3 | s18 | int 8, hugR 3, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,230 · PR1 +0,055 · PR2 −0,081 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,36 h |
| f9_c0 | r.4 | s18 | int 8, hugR 4, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,209 · PR1 +0,033 · PR2 −0,105 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,38 h |
| f9_c0 | r.6 | s18 | int 8, hugL 1, hugR 1, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,233 · PR1 +0,049 · PR2 −0,064 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,47 h |
| f9_c0 | r.7 | s18 | int 8, hugL 1, hugR 2, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,288 · PR1 +0,125 · PR2 −0,003 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,45 h |
| f9_c0 | r.8 | s18 | int 8, hugL 1, hugR 3, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,264 · PR1 +0,100 · PR2 −0,031 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,52 h |
| f9_c0 | r.9 | s18 | int 8, hugL 2, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,225 · PR1 +0,047 · PR2 −0,081 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,46 h |
| f9_c0 | r.10 | s18 | int 8, hugL 2, hugR 1, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,315 · PR1 +0,126 · PR2 +0,023 · PR3 −0,082 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,74 h |
| f9_c0 | r.11 | s17 | int 8, hugL 2, hugR 2, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,309 · PR1 +0,133 · PR2 +0,009 · PR3 −0,091 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,59 h |
| f9_c0 | r.12 | s18 | int 8, hugL 3, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,310 · PR1 +0,135 · PR2 +0,058 · PR3 −0,049 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,75 h |
| f9_c0 | r.13 | s18 | int 8, hugL 3, hugR 1, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,325 · PR1 +0,149 · PR2 +0,016 · PR3 −0,082 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,69 h |
| f9_c0 | r.14 | s18 | int 8, hugL 4, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,323 · PR1 +0,136 · PR2 +0,016 · PR3 −0,066 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,72 h |
| f9_c1 | r.0 | s18 | int 8, corner 1, mid 8 | 1 (zu 1, leer 0, offen 0) | s0 +0,207 · PR1 +0,052 · PR2 −0,047 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,31 h |
| f9_c1 | r.1 | s18 | int 8, corner 1, hugR 1, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,317 · PR1 +0,159 · PR2 +0,043 · PR3 −0,044 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,65 h |
| f9_c1 | r.2 | s18 | int 8, corner 1, hugR 2, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,348 · PR1 +0,223 · PR2 +0,107 · PR3 +0,026 · PR4 −0,037 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,17 h |
| f9_c1 | r.3 | s18 | int 8, corner 1, hugR 3, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,308 · PR1 +0,169 · PR2 +0,070 · PR3 −0,015 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,68 h |
| f9_c1 | r.4 | s18 | int 8, corner 1, hugL 1, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,376 · PR1 +0,209 · PR2 +0,089 · PR3 −0,028 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,91 h |
| f9_c1 | r.5 | s18 | int 8, corner 1, hugL 1, hugR 1, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,403 · PR1 +0,237 · PR2 +0,110 · PR3 +0,029 · PR4 −0,013 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,44 h |
| f9_c1 | r.6 | s18 | int 8, corner 1, hugL 1, hugR 2, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,362 · PR1 +0,213 · PR2 +0,122 · PR3 +0,050 · PR4 −0,002 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,17 h |
| f9_c1 | r.7 | s18 | int 8, corner 1, hugL 2, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,431 · PR1 +0,242 · PR2 +0,126 · PR3 +0,052 · PR4 −0,016 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,45 h |
| f9_c1 | r.8 | s18 | int 8, corner 1, hugL 2, hugR 1, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,393 · PR1 +0,252 · PR2 +0,136 · PR3 +0,036 · PR4 +0,000 · PR5 −0,037 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,80 h |
| f9_c1 | r.9 | s18 | int 8, corner 1, hugL 3, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,402 · PR1 +0,256 · PR2 +0,151 · PR3 +0,080 · PR4 +0,032 · PR5 −0,007 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,98 h |
| f9_c2 | r.0 | s17 | int 8, corner 2, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,422 · PR1 +0,250 · PR2 +0,121 · PR3 +0,052 · PR4 +0,002 · PR5 −0,028 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,44 h |
| f9_c2 | r.1 | s18 | int 8, corner 2, hugR 1, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,441 · PR1 +0,295 · PR2 +0,215 · PR3 +0,107 · PR4 +0,060 · PR5 +0,030 · PR6 +0,015 · PR7 −0,000 · PR8 −0,012 | **zu, exakt** | PASS, Blätter exakt 1/1 | 4,45 h |
| f9_c2 | r.2 | s18 | int 8, corner 2, hugR 2, mid 5 | 1 (zu 1, leer 0, offen 0) | s0 +0,390 · PR1 +0,275 · PR2 +0,166 · PR3 +0,084 · PR4 +0,049 · PR5 +0,024 · PR6 +0,007 · PR7 −0,005 | **zu, exakt** | PASS, Blätter exakt 1/1 | 2,71 h |
| f9_c2 | r.3 | s18 | int 8, corner 2, hugL 1, mid 6 | 11 (zu 9, leer 0, offen 0) | s0 +0,481 · PR1 +0,325 · PR2 +0,237 · PR3 +0,158 · PR4 +0,110 · PR5 +0,070 · PR6 +0,049 · PR7 +0,031 · PR8 +0,015 · PR9 +0,006 | **zu, exakt** | PASS, Blätter exakt 9/9 | 14,35 h |
| f9_c2 | r.4 | s18 | int 8, corner 2, hugL 1, hugR 1, mid 5 | 50 (zu 33, leer 0, offen 0) | s0 +0,426 · PR1 +0,309 · PR2 +0,225 · PR3 +0,150 · PR4 +0,104 · PR5 +0,066 · PR6 +0,052 | **zu, exakt** | PASS, Blätter exakt 33/33 | 28,21 h |
| f9_c2 | r.5 | s18 | int 8, corner 2, hugL 2, mid 5 | 24 (zu 17, leer 0, offen 0) | s0 +0,433 · PR1 +0,331 · PR2 +0,219 · PR3 +0,147 · PR4 +0,084 · PR5 +0,060 · PR6 +0,040 · PR7 +0,028 | **zu, exakt** | PASS, Blätter exakt 17/17 | 15,62 h |
| f9_c3 | r.0 | mac | int 8, corner 3, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,499 · PR1 +0,317 · PR2 +0,215 · PR3 +0,158 · PR4 +0,125 · PR5 +0,105 · PR6 +0,093 · PR7L +0,046 · PR8L +0,034 · PR9L +0,037 · PR10L +0,024 · PR11L +0,015 · PR12L +0,011 · PR9X +0,013 · PR13L −0,014 · PR14L −0,020 · PR15L −0,000 | **zu, exakt** | PASS, Blätter exakt 1/1 | 14,69 h |
| f9_c3 | r.1 | s18 | int 8, corner 3, hugR 1, mid 5 | 259 (zu 69, leer 0, offen 123) | s0 +0,439 · PR1 +0,299 · PR2 +0,208 · PR3 +0,150 · PR4 +0,119 · PR5 +0,099 · PR6 +0,083 · PR7 +0,076 | offen: 123 Knoten | INCOMPLETE, Blätter exakt 15/69 | 59,23 h |
| f9_c3 | r.2 | s18 | int 8, corner 3, hugL 1, mid 5 | 158 (zu 32, leer 0, offen 88) | s0 +0,448 · PR1 +0,334 · PR2 +0,233 · PR3 +0,185 · PR4 +0,140 · PR5 +0,123 · PR6 +0,108 · PR7 +0,100 | offen: 88 Knoten | INCOMPLETE, Blätter exakt 8/32 | 30,53 h |
| f9_c4 | r.0 | s18 | int 8, corner 4, mid 5 | 205 (zu 20, leer 0, offen 138) | s0 +0,446 · PR1 +0,294 · PR2 +0,237 · PR3 +0,190 · PR4 +0,141 · PR5 +0,125 · PR6 +0,120 | offen: 138 Knoten | INCOMPLETE, Blätter exakt 15/20 | 33,71 h |
| f10_c0 | r.4 | s17 | int 7, hugR 4, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,110 · PR1 −0,027 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,33 h |
| f10_c0 | r.7 | s17 | int 7, hugL 1, hugR 2, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,112 · PR1 +0,001 · PR2 −0,078 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,70 h |
| f10_c0 | r.8 | s17 | int 7, hugL 1, hugR 3, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,169 · PR1 +0,003 · PR2 −0,076 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,42 h |
| f10_c0 | r.10 | s17 | int 7, hugL 2, hugR 1, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,126 · PR1 +0,031 · PR2 −0,064 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,69 h |
| f10_c0 | r.11 | s17 | int 7, hugL 2, hugR 2, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,180 · PR1 +0,057 · PR2 −0,050 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,61 h |
| f10_c0 | r.12 | s17 | int 7, hugL 3, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,129 · PR1 +0,019 · PR2 −0,072 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,78 h |
| f10_c0 | r.13 | s17 | int 7, hugL 3, hugR 1, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,182 · PR1 +0,057 · PR2 −0,075 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,46 h |
| f10_c0 | r.14 | s17 | int 7, hugL 4, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,182 · PR1 +0,059 · PR2 −0,063 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,46 h |
| f10_c1 | r.1 | s17 | int 7, corner 1, hugR 1, mid 8 | 1 (zu 1, leer 0, offen 0) | s0 +0,075 · PR1 −0,047 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,61 h |
| f10_c1 | r.2 | s17 | int 7, corner 1, hugR 2, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,170 · PR1 +0,069 · PR2 +0,009 · PR3 −0,028 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,69 h |
| f10_c1 | r.3 | s17 | int 7, corner 1, hugR 3, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,208 · PR1 +0,108 · PR2 +0,046 · PR3 +0,013 · PR4 −0,020 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,79 h |
| f10_c1 | r.4 | s17 | int 7, corner 1, hugL 1, mid 8 | 1 (zu 1, leer 0, offen 0) | s0 +0,123 · PR1 +0,003 · PR2 −0,041 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,05 h |
| f10_c1 | r.5 | s17 | int 7, corner 1, hugL 1, hugR 1, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,446 · PR1 +0,264 · PR2 +0,157 · PR3 +0,091 · PR4 +0,036 · PR5 +0,001 · PR6 −0,024 | **zu, exakt** | PASS, Blätter exakt 1/1 | 3,02 h |
| f10_c1 | r.6 | s17 | int 7, corner 1, hugL 1, hugR 2, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,239 · PR1 +0,128 · PR2 +0,077 · PR3 +0,037 · PR4 +0,011 · PR5 −0,008 | **zu, exakt** | PASS, Blätter exakt 1/1 | 3,02 h |
| f10_c1 | r.7 | s17 | int 7, corner 1, hugL 2, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,220 · PR1 +0,111 · PR2 +0,046 · PR3 +0,009 · PR4 −0,014 | **zu, exakt** | PASS, Blätter exakt 1/1 | 3,08 h |
| f10_c1 | r.8 | s17 | int 7, corner 1, hugL 2, hugR 1, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,251 · PR1 +0,162 · PR2 +0,082 · PR3 +0,044 · PR4 +0,015 · PR5 −0,009 | **zu, exakt** | PASS, Blätter exakt 1/1 | 3,98 h |
| f10_c1 | r.9 | s17 | int 7, corner 1, hugL 3, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,253 · PR1 +0,168 · PR2 +0,093 · PR3 +0,056 · PR4 +0,020 · PR5 −0,001 · PR6 −0,023 | **zu, exakt** | PASS, Blätter exakt 1/1 | 4,66 h |
| f10_c2 | r.0 | s17 | int 7, corner 2, mid 8 | 1 (zu 1, leer 0, offen 0) | s0 +0,441 · PR1 +0,160 · PR2 +0,079 · PR3 +0,034 · PR4 −0,009 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,35 h |
| f10_c2 | r.1 | s17 | int 7, corner 2, hugR 1, mid 7 | 31 (zu 17, leer 0, offen 0) | s0 +0,481 · PR1 +0,294 · PR2 +0,166 · PR3 +0,118 · PR4 +0,086 · PR5 +0,066 · PR6 +0,046 · PR7 +0,035 | **zu, exakt** | PASS, Blätter exakt 17/17 | 11,87 h |
| f10_c2 | r.2 | mac | int 7, corner 2, hugR 2, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,436 · PR1 +0,330 · PR2 +0,186 · PR3 +0,135 · PR4 +0,114 · PR5 +0,095 · PR6 +0,071 · PR7 +0,057 · PR9f +0,036 · PR10f +0,031 · PR11 +0,025 · PR11c +0,023 · PR12 −0,022 · PR13L −0,013 | **zu, exakt** | PASS, Blätter exakt 1/1 | 12,23 h |
| f10_c2 | r.3 | mac | int 7, corner 2, hugL 1, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,514 · PR1 +0,326 · PR2 +0,218 · PR3 +0,170 · PR4 +0,127 · PR5 +0,101 · PR6 +0,085 · PR7 +0,071 · PR8L −0,007 · PR9L −0,020 | **zu, exakt** | PASS, Blätter exakt 1/1 | 18,52 h |
| f10_c2 | r.4 | mac | int 7, corner 2, hugL 1, hugR 1, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,466 · PR1 +0,361 · PR2 +0,278 · PR3 +0,200 · PR4 +0,176 · PR5 +0,151 · PR6 +0,124 · PR7 +0,112 · PR8L +0,059 · PR9L +0,053 · PR10L +0,031 · PR11L +0,010 · PR12L −0,001 · PR13L −0,005 | **zu, exakt** | PASS, Blätter exakt 1/1 | 10,90 h |
| f10_c2 | r.5 | mac | int 7, corner 2, hugL 2, mid 6 | 1 (zu 1, leer 0, offen 0) | s0 +0,463 · PR1 +0,364 · PR2 +0,275 · PR3 +0,214 · PR4 +0,179 · PR5 +0,153 · PR6 +0,134 · PR7 +0,119 · PR8L +0,009 · PR9L −0,031 · PR10L −0,011 | **zu, exakt** | PASS, Blätter exakt 1/1 | 9,69 h |
| f10_c3 | r.0 | s17 | int 7, corner 3, mid 7 | 199 (zu 28, leer 0, offen 130) | s0 +0,527 · PR1 +0,336 · PR2 +0,233 · PR3 +0,210 · PR4 +0,176 · PR5 +0,160 · PR6 +0,140 · PR7 +0,130 | offen: 130 Knoten | INCOMPLETE, Blätter exakt 23/28 | 41,56 h |
| f10_c3 | r.1 | s18 | int 7, corner 3, hugR 1, mid 6 | 233 (zu 58, leer 0, offen 125) | s0 +0,474 · PR1 +0,344 · PR2 +0,270 · PR3 +0,229 · PR4 +0,208 · PR5 +0,191 · PR6 +0,178 | offen: 125 Knoten | INCOMPLETE, Blätter exakt 17/58 | 37,10 h |
| f10_c3 | r.2 | s18 | int 7, corner 3, hugL 1, mid 6 | 496 (zu 170, leer 7, offen 181) | s0 +0,474 · PR1 +0,365 · PR2 +0,274 · PR3 +0,239 · PR4 +0,217 · PR5 +0,197 · PR6 +0,187 | offen: 181 Knoten | INCOMPLETE, Blätter exakt 137/177 | 52,87 h |
| f11_c0 | r.2 | s18 | int 6, hugR 2, mid 9 | 1 (zu 1, leer 0, offen 0) | s0 +0,152 · PR1 −0,024 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,16 h |
| f11_c0 | r.3 | s18 | int 6, hugR 3, mid 8 | 1 (zu 1, leer 0, offen 0) | s0 +0,294 · PR1 +0,136 · PR2 +0,014 · PR3 −0,052 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,50 h |
| f11_c0 | r.4 | s18 | int 6, hugR 4, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,300 · PR1 +0,173 · PR2 −0,001 · PR3 −0,090 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,41 h |
| f11_c0 | r.6 | s18 | int 6, hugL 1, hugR 1, mid 9 | 1 (zu 1, leer 0, offen 0) | s0 +0,222 · PR1 +0,006 · PR2 −0,139 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,44 h |
| f11_c0 | r.7 | s18 | int 6, hugL 1, hugR 2, mid 8 | 1 (zu 1, leer 0, offen 0) | s0 +0,357 · PR1 +0,192 · PR2 +0,042 · PR3 −0,037 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,65 h |
| f11_c0 | r.8 | s18 | int 6, hugL 1, hugR 3, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,363 · PR1 +0,197 · PR2 +0,062 · PR3 −0,071 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,51 h |
| f11_c0 | r.9 | s18 | int 6, hugL 2, mid 9 | 1 (zu 1, leer 0, offen 0) | s0 +0,212 · PR1 +0,028 · PR2 −0,137 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,40 h |
| f11_c0 | r.10 | s17 | int 6, hugL 2, hugR 1, mid 8 | 1 (zu 1, leer 0, offen 0) | s0 +0,386 · PR1 +0,214 · PR2 +0,036 · PR3 −0,041 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,68 h |
| f11_c0 | r.11 | s17 | int 6, hugL 2, hugR 2, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,402 · PR1 +0,192 · PR2 +0,037 · PR3 −0,064 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,49 h |
| f11_c0 | r.12 | s18 | int 6, hugL 3, mid 8 | 1 (zu 1, leer 0, offen 0) | s0 +0,374 · PR1 +0,205 · PR2 +0,044 · PR3 −0,040 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,73 h |
| f11_c0 | r.13 | s18 | int 6, hugL 3, hugR 1, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,414 · PR1 +0,227 · PR2 +0,113 · PR3 +0,006 · PR4 −0,071 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,94 h |
| f11_c0 | r.14 | s18 | int 6, hugL 4, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,406 · PR1 +0,215 · PR2 +0,088 · PR3 −0,023 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,60 h |
| f11_c1 | r.1 | s18 | int 6, corner 1, hugR 1, mid 9 | 1 (zu 1, leer 0, offen 0) | s0 +0,314 · PR1 +0,118 · PR2 −0,092 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,34 h |
| f11_c1 | r.2 | s18 | int 6, corner 1, hugR 2, mid 8 | 1 (zu 1, leer 0, offen 0) | s0 +0,414 · PR1 +0,242 · PR2 +0,108 · PR3 +0,044 · PR4 +0,012 · PR5 −0,026 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,26 h |
| f11_c1 | r.3 | s18 | int 6, corner 1, hugR 3, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,394 · PR1 +0,233 · PR2 +0,127 · PR3 +0,070 · PR4 +0,034 · PR5 +0,011 · PR6 −0,014 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,37 h |
| f11_c1 | r.4 | s17 | int 6, corner 1, hugL 1, mid 9 | 1 (zu 1, leer 0, offen 0) | s0 +0,362 · PR1 +0,066 · PR2 −0,086 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,41 h |
| f11_c1 | r.5 | s18 | int 6, corner 1, hugL 1, hugR 1, mid 8 | 1 (zu 1, leer 0, offen 0) | s0 +0,469 · PR1 +0,305 · PR2 +0,138 · PR3 +0,075 · PR4 +0,039 · PR5 +0,011 · PR6 −0,013 | **zu, exakt** | PASS, Blätter exakt 1/1 | 2,53 h |
| f11_c1 | r.6 | s17 | int 6, corner 1, hugL 1, hugR 2, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,443 · PR1 +0,339 · PR2 +0,195 · PR3 +0,126 · PR4 +0,076 · PR5 +0,045 · PR6 +0,021 · PR7 −0,000 · PR8 −0,012 | **zu, exakt** | PASS, Blätter exakt 1/1 | 3,30 h |
| f11_c1 | r.7 | s18 | int 6, corner 1, hugL 2, mid 8 | 1 (zu 1, leer 0, offen 0) | s0 +0,492 · PR1 +0,269 · PR2 +0,112 · PR3 +0,052 · PR4 +0,012 · PR5 −0,013 | **zu, exakt** | PASS, Blätter exakt 1/1 | 1,83 h |
| f11_c1 | r.8 | s18 | int 6, corner 1, hugL 2, hugR 1, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,465 · PR1 +0,330 · PR2 +0,205 · PR3 +0,140 · PR4 +0,080 · PR5 +0,050 · PR6 +0,024 · PR7 +0,009 · PR8 −0,016 | **zu, exakt** | PASS, Blätter exakt 1/1 | 2,71 h |
| f11_c1 | r.9 | s17 | int 6, corner 1, hugL 3, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,455 · PR1 +0,323 · PR2 +0,230 · PR3 +0,145 · PR4 +0,085 · PR5 +0,052 · PR6 +0,030 · PR7 +0,016 · PR8 −0,004 | **zu, exakt** | PASS, Blätter exakt 1/1 | 3,68 h |
| f11_c2 | r.0 | s17 | int 6, corner 2, mid 9 | 1 (zu 1, leer 0, offen 0) | s0 +0,401 · PR1 +0,060 · PR2 −0,075 | **zu, exakt** | PASS, Blätter exakt 1/1 | 0,29 h |
| f11_c2 | r.1 | s17 | int 6, corner 2, hugR 1, mid 8 | 1 (zu 1, leer 0, offen 0) | s0 +0,491 · PR1 +0,277 · PR2 +0,144 · PR3 +0,088 · PR4 +0,059 · PR5 +0,031 · PR6 +0,012 · PR7 −0,001 | **zu, exakt** | PASS, Blätter exakt 1/1 | 2,65 h |
| f11_c2 | r.2 | mac | int 6, corner 2, hugR 2, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,459 · PR1 +0,296 · PR2 +0,195 · PR3 +0,163 · PR4 +0,131 · PR5 +0,109 · PR6 +0,095 · PR7 +0,077 · PR8L +0,007 · PR9T −0,005 · PR10L −0,005 · PR11L −0,003 | **zu, exakt** | PASS, Blätter exakt 1/1 | 9,17 h |
| f11_c2 | r.3 | s17 | int 6, corner 2, hugL 1, mid 8 | 1 (zu 1, leer 0, offen 0) | s0 +0,512 · PR1 +0,284 · PR2 +0,195 · PR3 +0,118 · PR4 +0,084 · PR5 +0,050 · PR6 +0,026 · PR7 +0,011 · PR8 −0,002 | **zu, exakt** | PASS, Blätter exakt 1/1 | 3,60 h |
| f11_c2 | r.4 | mac | int 6, corner 2, hugL 1, hugR 1, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,483 · PR1 +0,304 · PR2 +0,215 · PR3 +0,186 · PR4 +0,166 · PR5 +0,141 · PR6 +0,116 · PR7 +0,104 · PR8L +0,056 · PR9L +0,046 · PR10L +0,038 · PR11L +0,029 · PR12L +0,017 · PR13L +0,011 · PR14L +0,012 · PR15L −0,001 · PR16L −0,001 | **zu, exakt** | PASS, Blätter exakt 1/1 | 11,37 h |
| f11_c2 | r.5 | mac | int 6, corner 2, hugL 2, mid 7 | 1 (zu 1, leer 0, offen 0) | s0 +0,472 · PR1 +0,348 · PR2 +0,232 · PR3 +0,203 · PR4 +0,167 · PR5 +0,143 · PR6 +0,126 · PR7 +0,109 · PR8 +0,101 · PR9L +0,050 · PR10L +0,024 · PR11L +0,013 · PR12L +0,010 · PR13L −0,020 · PR14L −0,022 · PR15L −0,001 | **zu, exakt** | PASS, Blätter exakt 1/1 | 18,80 h |
| f11_c3 | r.0 | s17 | int 6, corner 3, mid 8 | 50 (zu 34, leer 0, offen 0) | s0 +0,520 · PR1 +0,228 · PR2 +0,138 · PR3 +0,089 · PR4 +0,056 · PR5 +0,034 · PR6 +0,024 | **zu, exakt** | PASS, Blätter exakt 34/34 | 13,02 h |

<!-- AUTO-BAEUME:END -->

## 10. Burns-Wurzelfälle f10_c4 r.0 (Ast r.0.4), f11_c3 r.1 und r.2 (Auftrag 02.10., 03:00)

**Auftrag:** die drei Endspiel-Wurzelfälle schließen, damit f10_c4 und f11_c3 ganz zu sind; E1 (f11_c4) gehört nicht dazu.
- In den Ästen liegen echte Beinahe-Packungen (L = T + 0,0021 bzw. T + 0,0023). Dort schließt nur ein lokaler Satz (SEMI-Burns oder der g10-Kettentest); der übrige Raum ist LP-Arbeit.
- Arbeitsverzeichnis `F/schranke/burns/`.
- Fremde Verzeichnisse (`an_cloud_fork`, `phase2/G2`, `phase2/E2`) werden nur gelesen.

### 10.0 Stufe 0: Bestandsaufnahme (läuft)

- **Material kopiert** nach `burns/src/`: `sb3_bundle` (Code, Daten, Vendor, Selbsttest), `sb2/code` und `check2`, der kombinierte Zertifizierer-Patch mit `tbnb_certify.sbx_fix2.py` sowie der g1-Pilotcode. Dazu `category_table.json` und `siblings.json` nach `burns/data/`. SHA-256 aller 486 Dateien in `burns/SOURCE_SHA256.txt`.
- **Reparaturen aus dem Review** (rv-semiburns, nur in meiner Kopie; die Originale liegen daneben als `*.orig.py`):
  - **M1** `check_cover.py`: Zertifikats- und Referenzpfade werden relativ zum Manifest aufgelöst.
  - **M2** `check_cover.py`: `kind` muss `chain` sein; ein `localised`-Endstück wird abgelehnt.
  - **M4** `check_tsb.canon`: angepasst. Die echten gebundenen Klassen tragen die wirkungslose Marke `signs: [1]` (make_tied_roots; tbnb, tied_lp und tbnb_certify lesen das Feld nicht). Das wörtliche „kein `signs`“ hätte jeden echten Knoten abgelehnt. Jetzt wird jede Angabe außer `[1]` abgelehnt; das ist der Fall, den M4 meint (Vorzeichenstück).
  - **M6:** Die explorativen Zertifikatsordner (`test`, `ttest`, `sbleaf`) habe ich nicht übernommen.
- **Arbeitsliste:** `category_table.json` enthält 452 eindeutige Randgeschwister: f10_c4 216, f11_c3 r.1 118, r.2 118. Davon sind 5 durch e3 geschlossen, bleiben also 447 offen.
  - Kategorien: NEAR 33, MID 130, FAR 168, OUT 47, BAND 74.
- **Produktionsbäume:**
  - f10_c4 r.0 (local-results-Klon): 1 765 Knoten, 35 offen. Davon liegen 34 außerhalb des Burns-Asts (r.0.0, r.0.1, r.0.2, r.0.3, r.0.5, r.0.6.x, …); r.0.4 selbst ist geparkt.
  - f11_c3 r.1 und r.2 sind in der UI-Quelle nur als Wurzeln vorhanden. Ihre Astbäume stammen aus d1/e3/sb3; den Ort klärt eine Suche.
  - f11_c3 r.0 rechnet bereits als Baum in meinem harten Kern (s17).
- **Umnormierung mit Ausweichen** (`tools/renorm.py`): Bleibt das umnormierte LP exakt entartet, gilt die Zielklasse als gesättigt, und die nächste ungesättigte Klasse wird Normierung. Höchstens 3 Versuche (`SAT_TRIES`); alle Versuche stehen im Zustand.
- **CPU-Budget je Baum** (`tree_driver --max_cpu_h`): Danach startet der Baum keine neuen Knoten mehr; offene Knoten bekommen den Status `open_budget`.
- **Pakete (Freigabe 02.10., ≈ 03:50):** Auf s17 und s18 sind in `/root/schranke/.venv` python-flint 0.9.0 und mpmath 1.3.0 installiert, dieselben Versionen wie in der phase1-Umgebung des Mac.
- **Selbsttest des SEMI-Pakets** (`sb3_bundle/selftest.sh`, mit meinen Reparaturen): auf dem Mac und auf s18 identisch (VERIFIZIERT-EXAKT).
  - Ungebunden: Blatt erzeugt und mit Pfad A und B geprüft; falsche Bindung abgelehnt.
  - Gebunden: Testzertifikat PASS (SHA-256 a5b6ca71…, 988 Nogoods, 4 SEMI-Überlebende).
- **Fundstellen** (Suche, nur gelesen):
  - Klassen aller Randgeschwister: `phase2/F2/sb3-handover/data/sibcls_*.json` (250/131/131).
  - d1-Familienbäume: `phase2/D/d1-tied-g10/e2e/fam_*`.
  - Fräsbaum unter r.1.0.0 mit den 124 Komplement-Kindern: `sb3-handover/runs/e2e_tied/U1_posthoc`.
  - 228 gebundene Zertifikate: `sb3-handover/certs/tri_*`. Sie sind an synthetische Fenster-Klassenlisten gebunden, nicht an nachgespielte Baumknoten. Wiederverwendung geht also nur, wenn das Fenster im Baum ausgefräst und das Zertifikat neu erzeugt wird.

### 10.1 Stufe 1: Pilot (Start 03:28, s18)

- 6 Pilot-Geschwister aus `siblings.json` als eigene Bäume: Regel-CG + SAT_FIX mit Ausweichen, Knotengrenze 200, CPU-Budget 2,5 h je Baum.
  - NEAR_f10c4 (Tiefe 57), MID_f10c4 (66), FAR_f10c4 (54), NEAR_f11c3r1 (39), FAR_f11c3r1 (64), BLOCKED_f11c3r1 (85).
- 10 Komplement-Kinder von f11_c3 r.1.0.0, aus sb3s Fräsbaum (`U1_posthoc`): jedes 12. der 121 nicht leeren Kinder, Knotengrenze 200. CPU-Budget anfangs 0,5 h je Kind, für die 5 offenen um 04:25 auf 1,5 h angehoben, damit das Gate messbar wird.

**Gate-Ergebnis Stufe 1 (Stand 06:50): NICHT erreicht.**

| Knoten | LP-Weg (Regel-CG + SAT_FIX mit Ausweichen) | Route U (entbinden, Aufzählung, SEMI/g10) |
|---|---|---|
| FAR_f11c3r1 | **an der Wurzel ausgeschlossen** (PR2, −0,026), 0,12 CPU-h; exakte Prüfung ausstehend | Aufzählung läuft über (OverflowError nach 6 s) |
| FAR_f10c4 | offen: 43 Knoten (14 leer, 10 ausgeschlossen, 17 geteilt), 1,12 CPU-h; die 6 bisher geprüften Blätter PASS | Überlauf nach 5 s |
| MID_f10c4 | **an der Wurzel ausgeschlossen** (PR1, −0,193), 0,04 CPU-h, **exakt PASS** (Python + JS) | 96 Überlebende: 79 per g10 zu, 17 gescheitert (1 664 CPU-s) |
| BLOCKED_f11c3r1 | **an der Wurzel ausgeschlossen** (PR2, −0,5), 0,09 CPU-h; exakte Prüfung ausstehend | 120 Überlebende: 113 per g10 zu, 7 gescheitert (738 CPU-s) |
| NEAR_f10c4 / NEAR_f11c3r1 | offen, 95 bzw. 80 Knoten, je ≈ 2,2–2,5 CPU-h (Familienmitglied; ohne SEMI nicht zu erwarten) | Überlauf nach 6 s |
| 10 Komplement-Kinder | **5 von 10 zu** (4 im LP, eines exakt leer); 3 mit aufgebrauchtem Budget, 2 laufen noch | **0 von 10**: 8 Aufzählungen in der Zeitgrenze; KOMP4 36/39 und KOMP5 162/165 Überlebende zu |
| CPU | 15,1 h (Pilotgrenze 20 h) | 1,6 h (Mac) |

- Gate-Bedingungen: Von den FAR-Geschwistern ist 1 von 2 geschlossen, von den Komplement-Kindern 50 % (gefordert ≥ 70 %).
- **Exakte Prüfungen bisher:** 19 von 19 geprüften Blättern sind PASS (Python + JS bitgleich), alle aus f10_c4. Die f11_c3-Blätter, auch BLOCKED, stehen noch im Rückstand auf s18 (dort laufen 10 Prüfungen parallel).
  - Zu BLOCKED: Die LP-Marge von −0,5 ist auffällig groß, weil e3 dort eine Beinahe-Packung bei T + 0,004 gefunden hatte. Das widerspricht sich nicht, denn die Packung passt bei Seite T nicht. Gezählt wird das Blatt aber erst nach der exakten Prüfung.
- **Entartung bei f10_c4:**
  - In den f10_c4-Bäumen ist die Eckklasse gesättigt (c = 4). Die Umnormierung hilft an vielen Knoten.
  - Tiefer findet sie oft keine ungesättigte Klasse mehr, weil alle Klassen G_j > 10⁻³ tragen. Dann wird nach Regel geometrisch geteilt; deshalb wächst FAR_f10c4 langsam.
- **Einordnung** (VERMUTUNG, aus 16 Knoten):
  - Die Wege ergänzen sich. Das LP schließt unlokalisierte Knoten und solche mit Marge ≥ 0,01, an denen Route U schon in der Aufzählung scheitert.
  - Route U trägt erst an lokalisierten Knoten und scheitert dort genau an den Familienmitgliedern; dafür ist SEMI-Burns gedacht.
  - Keiner der beiden Wege allein schließt die Äste.

**Plan (meine Planung, laut Auftrag ohne weitere Freigabe):**
1. **Stufe 2 an denselben offenen Pilotbäumen:** LP + SEMI/g10 kombiniert (`--burns`).
   - An lokalisierten Knoten (mindestens 8 Klassen mit ≤ 0,12 / ≤ 8°) zuerst der gebundene SEMI/g10-Erzeuger mit unabhängiger Prüfung.
   - Mit Familienmitglied keine Regel-CG-Runden, sondern geometrisch weiter lokalisieren; sonst LP.
   - Die Bäume setzen bei ihren Zwischenständen fort. Budget ≈ 10 CPU-h.
2. **Danach Hochrechnung** und Hauptlauf (Stufe 3), sortiert nach erwarteten Kosten: FAR und MID zuerst, NEAR, OUT und BAND zuletzt.
   - Gesamtverbrauch bisher ≈ 465 von 1000 CPU-h (s17 183, s18 256, Mac ≈ 25).
   - Die Liste und der harte Kern laufen weiter. Ein voller Lauf über 447 Geschwister wird nicht ins Restbudget passen; ich priorisiere nach Kosten.

### 10.2 Stufe 2: SEMI/g10 im Baumtreiber, Fenster-Ausfräsen (ab 06:48 bzw. 11:20)

**Stufe 2 an den offenen Pilotbäumen (ab 06:48):**
- Ablauf je Knoten der drei Äste: leer → SEMI-Burns gebunden → g10 → Regel-CG/LP.
  - Der SEMI/g10-Versuch läuft nur an lokalisierten Knoten: mindestens 8 Klassen mit ≤ 0,12 / ≤ 8°.
  - Geprüft wird unabhängig mit `check_tsb` (Pfad A + B).
- **Ergebnis (11:16):** 8 von 10 Komplement-Kindern sind geschlossen, darunter KOMP4, KOMP5 und KOMP7 neu.
  - In diesen drei Bäumen sind 13 Blätter SEMI/g10-Blätter mit bestandener Prüfung, der Rest LP-Blätter und leere Blätter.
  - **Gate-Bedingung „≥ 70 % der Komplement-Kinder“ damit erfüllt** (NUMERISCH; die exakten Blattprüfungen laufen).
- FAR_f10c4 stand bei Budgetende noch bei 4 offenen Knoten.
- Die NEAR-Bäume wuchsen ohne SEMI-Blatt: Die geometrische Teilung zielt nicht auf das Fenster um das Familienmitglied.

**Fenster-Ausfräsen (ab 11:20):** Liegt in einem Knoten der Äste ein Familienmitglied, fräst der Treiber dessen Fenster gezielt aus, statt LP-Runden zu rechnen.
- Erkennung (`tools/census_node.py`): der e3-Zensus in 25 s. Ein Mitglied zählt, wenn L − T < 0,03 ist, exakt bestätigt.
- Schnitt (`tools/carve_step.py`): Logik von sb3 `e2e_tied.windows`/`carve`, wörtlich übernommen.
  - Das Fenster ist ±0,01 / ±0,23° um das Mitglied.
  - Jeder Schnitt ist eine gewöhnliche gebundene Teilung (`split_children_tied`), die `tbnb_certify.replay` exakt nachspielt. Gültig ist er unabhängig vom Mitglied.
  - Nur das Fenster-Kind erbt das Mitglied. Es schließt dann über SEMI-Burns; die Komplemente gehen den normalen Weg.
- Die ersten Schnitte laufen, mit Mitgliedern bei L − T 0,008 … 0,022 in NEAR_f11c3r1.

**Stufe 3 (Hauptlauf) gestartet, s18:**
- 11:18: alle 295 FAR- und MID-Geschwister außerhalb des Piloten, Knotengrenze 400. Um 11:24 mit dem Ausfräsen neu gestartet.
- 11:24: die 31 NEAR-Geschwister außerhalb des Piloten.
- Danach folgen BAND (69) und OUT (47).
- Es gibt keine CPU-Grenze mehr (§11). Die Bäume teilen sich die Plätze von s18.

<!-- AUTO-BURNS:BEGIN (tools/result_tables.py, nicht von Hand ändern) -->

### 10.3 Hauptlauf Burns-Randgeschwister (automatisch erzeugt, Stand 04.10.2026, 18:10)

Je Kategorie: Geschwister, davon gestartet und im LP/SEMI vollständig geschlossen (alle Blätter zu; exakte Prüfung getrennt), Knoten, Blätter (LP ausgeschlossen, leer, SEMI/g10), Fenster-Schnitte, offene Knoten. NUMERISCH bis zur exakten Baumprüfung.

| Kategorie | Geschwister | gestartet | geschlossen | Knoten | LP-Blätter | leer | SEMI/g10 | Fenster-Schnitte | offen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| FAR | 168 | 168 | **56** | 399 | 86 | 46 | 0 | 6 | 194 |
| MID | 130 | 130 | **1** | 410 | 1 | 42 | 0 | 116 | 250 |
| BAND | 69 | 69 | **2** | 83 | 1 | 0 | 1 | 7 | 74 |
| OUT | 47 | 47 | **0** | 63 | 0 | 3 | 0 | 7 | 53 |
| NEAR | 33 | 33 | **0** | 426 | 66 | 91 | 0 | 30 | 113 |
| **Summe** | 447 | 447 | **59** | 1381 | 154 | 182 | 1 | 166 | 684 |

<!-- AUTO-BURNS:END -->

## 11. Ausschau nach echten Packungen: Kettenbeobachter (ab 02.10., 10:43)

**Auftrag (10:40):** Es gibt keine Grenze von 1000 CPU-h mehr. Ich soll nach Ketten Ausschau halten, die wir nicht lösen können und hinter denen echte Packungen stecken könnten.
- Die Budgetwächter auf s17 und s18 laufen mit einer Grenze von 100 000 CPU-h weiter; sie protokollieren also nur noch.

**Werkzeug** `tools/chain_watch.py`, auf dem Mac alle 30 Minuten (`watch_loop.sh`):
- Es durchsucht alle Bäume nach offenen Knoten in verdächtigen Ketten:
  - **S1:** mindestens 3 geteilte Vorfahren in Folge mit Lücke < 0,03;
  - **S2:** mindestens 3 Vorfahren in Folge wegen Entartung geteilt;
  - **S3:** Familienmitglied im Knoten (SEMI/g10-Versuch gescheitert);
  - **S4:** LP-Lücke ≤ 0, aber nicht ausgeschlossen.
- Für jeden neuen Kandidaten läuft der e3-Zensus `e3_minL.py` (kopiert, nur gelesen).
  - Er sucht numerisch (FLOAT) die kleinste Seite L einer Konfiguration im Knoten, mit dem Burns-Schatten als Saat.
  - Die beste Konfiguration prüft er exakt nach. Mit `exact_ok` ist L eine EXAKTE obere Schranke für das kleinste L des Knotens. „Nichts darunter gefunden“ ist nur FLOAT.
- **Alarm**, wenn L ≤ T exakt bestätigt wird:
  - Datei `burns/ALARM_*.json`;
  - zusätzlich der unabhängige Prüfer `e3_verify_conf.py` (eigene D4- und Trennachsen-Prüfung, nur Brüche);
  - sofortige Meldung an dich.
- Ergebnisse: `burns/data/watch.jsonl` und `watch_summary.json`.

**Test des Zensus:**
- NEAR_f11c3r1: L = T + 0,00239. Das ist e3s bekanntes Mitglied, exakt bestätigt.
- FAR_f11c3r1: L = T + 0,0356, also kein Mitglied unter T + 0,03, wie die Kategorie FAR sagt.
- **Erster Lauf (10:43):** 6 Kandidaten aus dem NEAR_f10c4-Baum, kleinste gefundene Lücke T + 0,049; kein Alarm. Es warten 119 weitere Kandidaten.

