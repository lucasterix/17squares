# Rechenleistung der tbnb-Knoten: Messungen und Vorschläge (Server, 29.09.2026)

Alle Messungen auf Kopien der Läufe (Hetzner, 32 vCPU, parallel zur Produktion → absolute Zeiten erhöht, Vergleiche unter gleicher Last).
Skripte in `perf_tools/`. Kein Eingriff in die Produktion.

## 1. Wo die Zeit steckt (instrumentierte Knoten, `time_nodes.py`)

| Knoten | Dauer | LP (HiGHS run) | Zeilen bauen (`OrbitSystem.row`) | `addRow` | Sweep gesamt (numba / fast_boxes) | true_check |
|---|---:|---:|---:|---:|---:|---:|
| f10_c2 d=67 (Ausreißer) | 1874 s | **97 %** | 1 % | 0 % | 1 % | 0 % |
| f10_c1 d=41 split, 7 it (×2) | 94–96 s | 28 % | **39 %** | **20 %** | 12 % (6 / 5) | – |
| f10_c4 d=39 excluded, 99 it | 887 s | 21 % | 6 % | 5 % | **68 %** (40 / 25) | **37 %** (überlappt Sweep) |

- Kurze Knoten: ~60 % Verwaltungsaufwand (Zeilen in Python aufbauen, einzeln an HiGHS übergeben).
- Lange Knoten: Separation (Sweep) und true_check dominieren.
- Ausreißer: fast nur LP – siehe 2.

## 2. Ausreißer = unbeschränkte LPs (Fortsetzung von Nachtrag 7)
Aufzeichnung (`lp_record.py`) des f10_c2-Knotens d=67 (…1.1.1.1.0.1.0.0.3.0.0.1.0.0.0): **alle 19 LP-Lösungen `Unbounded`**, einzelne
Lösungen bis 713 s, Ende nach 2440 s per LPTimeout → geometrische Teilung ohne LP-Information. Ursache wie in Nachtrag 7 (Klasse ohne Zeile,
G unbeschränkt); seit dem Fix wird nicht mehr blind geteilt, aber die Schleife kommt nicht heraus, weil HiGHS im unbeschränkten Fall keine
brauchbaren G liefert und die Separation für die leere Klasse keine Zeile erzeugt.

**Vorschlag A – Schranke für die Klassenwerte:** freie Variablen G_c in [−B, B] mit B = 10⁴ (Test: `bench_gbound.py`, HiGHS dual):

| Knoten | ohne Schranke | mit B = 10⁴ |
|---|---|---|
| f10_c2 d=67 | 2440 s, LP 2403 s, 19/19 nicht optimal, Timeout-Teilung | **924 s, LP 123 s, 120/120 optimal, M = 3,0505**, Teilung [4,'x','487/256'] |
| f10_c4 d=39 (normal) | 855 s, excluded, M = 4,95342 | 718 s, excluded, M = 4,95343 |

Begründung Gültigkeit: bei jeder Klasse mit Zeilen gilt G_c ≤ a·w ≤ (Kosten-Deckel/Gewichtsschranke) ≪ 10⁴, die Schranke bindet dann nie;
sie wirkt nur im sonst unbeschränkten Fall (dort ist G_c = B, das LP optimal, M ≪ need, die Separation erzeugt die fehlenden Zeilen).
Ausschlüsse entscheidet weiter true_check + exaktes Zertifikat (nur w). Umsetzung z. B. in `IntervalClassLP.__init__`
(`lo = [1] + [-B]*(C-1)`, `hi = [1] + [B]*(C-1)`) oder per Umgebungsvariable.
Optional: Knoten mit `lp_timeout` (Timeout-Teilungen) per prune neu rechnen.

## 3. LP-Löser: Replay identischer LP-Folgen (`lp_record.py` / `lp_replay.py`)
Aufgezeichnet an echten Knoten (c1: 8 LPs, c3: 10, c4: 100), exakt nachgespielt; Zeiten unter gleicher Last:

| Löser | c1 | c3 | c4 | Anmerkung |
|---|---:|---:|---:|---|
| **HiGHS dual simplex (aktuell)** | 46,6 s | 35,3 s | 287,8 s | alle optimal, Referenz |
| HiGHS primal simplex | 488 s | 487 s | 1261 s (36/100 opt.) | 10–15× langsamer |
| HiGHS IPM ohne Crossover | 444 s | 540 s | 1217 s (18/100 opt.) | |
| HiGHS PDLP | 1912 s (2/8 opt.) | 1533 s | 1740 s (1/100) | ungeeignet |
| Gurobi 13 dual, 1 Thread | **22,0 s** | | | ~2× schneller als HiGHS dual, Zielwerte identisch (8/8) |
| Gurobi 13 concurrent, 16 Threads | 18,7 s | | | |
| Gurobi primal | 85,3 s | | | |
| Gurobi barrier, 16 Threads | 2055 s (1/8 opt.) | | | ungeeignet |

Fazit: **Dual simplex beibehalten.** Gurobi ist pro LP ~2× schneller, aber das LP ist bei normalen Knoten nur 20–30 % der Zeit
(≤ ~15 % Gewinn), und die akademische WLS-Lizenz erlaubt nur **2 gleichzeitige Sitzungen** (eine je Prozess/Umgebung) – für 30–40
parallele Worker ungeeignet. Gurobi wird daher nicht empfohlen.

## 4. Weitere Hebel (Engineering, keine Mathematik)
- **B – Zeilenaufbau:** `OrbitSystem.row` (Python-Schleifen je Platzierung, cKDTree) vektorisieren/numba, Zeilen gesammelt mit
  `addRows` übergeben. Betrifft ~60 % kurzer Knoten.
- **C – Sweep:** `fast_boxes` (25 % bei langen Knoten) rechnet je Intervall und Iteration alle Boxen neu; die rotierten Koordinaten
  hängen nur von (θ, b) ab und können je Knoten vorberechnet werden, nur die Gewichte ändern sich.
- **D – true_check:** alle 5 Iterationen volle Kette (37 % bei langen Knoten); ggf. seltener, solange M ≥ need − 0,02.
Schätzung B+C+D zusammen: Faktor ~1,5–2 für normale Knoten; A beseitigt die Ausreißer (bei ihnen ~20× weniger LP-Zeit).

## 5. Baumgröße (Sorge „nie fertig“)
- Baummaß (Knuth/SCIP-artig, `progress.py`): erledigt c4 12,5 %, c2 4,6 %, c1 2,9 %, c3 0,07 % – stark verzerrt durch Tiefensuche.
- Probe der flachsten wartenden Knoten (`probe.py`, 48 Knoten): c1 11/12 sofort ausgeschlossen, c2 7/12, c3 2/12, c4 2/12;
  die übrigen teilen mit M − need ≈ 0,05–0,25.
- Abgeschlossene geteilte Teilbäume (`subtree.py`): Median 8–12 Knoten, 90 %-Quantil 41–181, Maximum 522; laufende Tiefe-2-Äste 700–1500.
- Grobe Größenordnung: einige Tausend bis wenige Zehntausend Knoten je Familie → Tage bis wenige Wochen bei jetziger Leistung.

Bitte um Entscheidung zu A (Schranke), B–D (Engineering) und ob Knoten mit `lp_timeout` neu gerechnet werden sollen.
