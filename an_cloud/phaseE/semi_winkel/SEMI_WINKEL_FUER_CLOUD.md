# SEMI-WINKEL: SEMI-E1 anisotrop in den Winkeln der gekippten Quadrate (e2-semi-angle, 30.09.2026)

Für die Cloud-Session (Rahmenprogramm, Schritt 2c, Kostentreiber G2 aus d2). Verzeichnis
`phase2/E2/e2-semi-angle`. Kein ALERT: keine Packung mit Seite < U gefunden oder berechnet.
Status-Labels wie im Programm (BEWIESEN, VERIFIZIERT-EXAKT, FLOAT, VERMUTUNG, WIDERLEGT, OFFEN).

## 1. Kurzfassung

- **Domäne AN873** (im einen festen, gelabelten E1-Rahmen von SEMI-E1, Kernvektor z wie in semi_e1.tex):
  - Zentren aller 13 Kernquadrate: |Δx|, |Δy| ≤ 3/100;
  - Winkel der gekippten Kernquadrate T = {0, 3, 5, 7, 8}: |φ| ≤ A = 873/10000 rad = 5,002°;
  - Winkel der übrigen 8 Kernquadrate: |φ| ≤ 17/500 rad = 1,948°.
- **Knotenseite komplett zertifiziert** (Proposition AN-node, VERIFIZIERT-EXAKT, drei Checker A/B/C):
  auf AN873 außerhalb des SEMI-Würfels (Pose (φ0, φ3, φ5, φ8, φ7) ∉ (−17/500, 17/500)^5) hat kein
  Knotensystem von Chart B′ eine Lösung mit L − U ≤ G = 1/10000.
  Daten: 824 Blätter über einer 5-dim. Posebox, 1406 Knoten; Checker A, B, C je 824/824, 105 472 Systeme,
  Pflasterung 824, Exit 0.
- **Zweites Profil AN873P34** (Zentren bis 17/500, sonst gleich; passt zur jetzigen 17/500-Leiter der Cloud):
  1600 Knoten, 921 Blätter, Checker C 921/921, A 921/921, B 921/921 (je 117 888 Systeme, Pflasterung 921, Exit 0). VERIFIZIERT-EXAKT.
- **T1-AN** (Kern-SAT-Typen auf AN873): VERIFIZIERT-EXAKT (zwei Checker, 94/94 Linien, 95 Blätter).
- **Zone Z4 unbedingt** (nur φ7 über 17/500, φ0, φ3, φ5, φ8 innerhalb 17/500): SLOT-CONFINEMENT von s12b mit
  Quadrat 7 bei ±A neu zertifiziert (Bins mengengleich, beide Slot-Checker stufengleich) → Handover `PASS-Z4`.
- **Nicht-Kern-Zeilen** (S13, Midpoint-Shelf, S4 in der Zone Z4) außerhalb Z4: entweder
  - **Slot-Form** (keine offene Hypothese): an Knoten, an denen 13, 4, 2 als Einzelklassen lokalisiert sind,
    prüft der Handover-Checker die Hypothesen der STRUT- und SHELF-Lemmata von LOCAL-E1 exakt über den
    Knotenboxen → `PASS-SLOT`;
  - oder **Hypothese H-SLOT-AN** (SLOT-CONFINEMENT auf AN873; OFFEN, FLOAT-Evidenz unten) → `PASS-COND`.
- **Wirkung auf 2c:** die 10 Winkel-Geschwister der gekippten Quadrate (s88–s97, das sind genau die G2-Brammen)
  des d2-E1-Pfades schließen alle mit `PASS-SLOT` – mit Profil AN873P34 direkt auf den jetzigen Knoten, mit AN873
  nach Schnitt der Kernpositionen auf die 3/100-Zielregionen. Ihre `drop`-Varianten geben `PASS-COND`.
  d2-Knuth-Schätzungen dieser Geschwister: 410 bis 10 652 Knoten; mit AN je 1 Übergabeknoten.
- **CPU:** ≈ 4,3 CPU-h (Cap 6), alles nice 15, ein schwerer Prozess zur Zeit.

## 2. Was genau bewiesen ist

**Proposition AN-node** (VERIFIZIERT-EXAKT). G = 1/10000, A = 873/10000. Die 824 Blätter von
`data/an873` pflastern [−A, A]^5 ∖ (−17/500, 17/500)^5 in der Pose P5 = (φ0, φ3, φ5, φ8, φ7); die Faser
(34 Koordinaten) hat Radien 3/100 (Zentren) bzw. 17/500 (übrige Winkel). Für jedes Blatt und jedes der 128
AN-Knotensysteme (32 Klassen; SEMI-Relaxationen 6:0|3 und 15:0|3; **enge** Relaxation 7:3|8, bei der nur
`pair:8:1:7:3` wegfällt) schließen die gespeicherten Multiplikatoren bei d = G, also für alle d ≤ G.
Außerhalb der Zone Z4 (dort ist (φ0, φ3, φ5, φ8) nicht in [−17/500, 17/500]^4) ist der Multiplikator von S4
in jedem Record null: dort wird S4 nicht gebraucht (alle drei Checker prüfen das). S4 wird in 52 Blättern
benutzt, alle in Z4.

Warum die enge 7:3|8-Relaxation: die SEMI-Relaxation (alle drei TIGHT3-Zeilen weg) ist bei φ8 = −0,0785 mit
d = −5,4·10⁻³ zulässig (FLOAT), die enge nicht (min d = 4,1·10⁻³).

**Korrektur während des Laufs:** der erste Produktionslauf (Hesse-Inflation 1,05 im Produzenten) hatte 4 Blätter
mit Produzenten-Rand ≈ 10⁻⁷, die Checker C ablehnte (die eigenen Hesse-Einschließungen der Checker sind bis 0,21 %
größer als die arb-Einschließungen des Produzenten). Produktionslauf jetzt mit Inflation 1,06 im Produzenten
(Checker unverändert 21/20; gültig a fortiori), Abschlusstoleranz 10⁻⁸. Alter Lauf archiviert (`data/an873_v1_hinf105`).

**Negativkontrollen** (alle drei Checker, 19/19 Läufe abgelehnt, jeweils aus dem richtigen Grund): TZ (Multiplikatoren
eines Systems genullt), TH (größter Abschluss-Multiplikator halbiert), TP (Profil-Header), TE1 (Blätter auf den
SEMI-Würfel umetikettiert, E1 zulässig), TS4 (Blatt außerhalb Z4 mit S4 zertifiziert → „S4 used outside the S4 zone“),
TD (Replay bei d = 1/100); TC (Blatt gelöscht): C Volumenfehler, A/B-Pflasterungsfunktionen lehnen „minus eins“ und
Duplikat ab. Produzent: SEMI-Würfel-Box 0/32 Klassensysteme geschlossen (E1 zulässig); 6/6 echte Beinahe-Minimierer
(d_X 6,8·10⁻⁴ … 1,2·10⁻³) bleiben bei 1,2·d_X offen. T1-AN: 6/6 Kontrollen abgelehnt.

**Theorem AN, bedingte Form** (BEWIESEN modulo VERIFIZIERT-EXAKT und H-SLOT-AN): Ist P in [0, L]² AN-nah
über (g, π) mit Pose außerhalb des SEMI-Würfels, so gilt L − U > 1/10000. Mit Theorem x: jede AN-nahe
Packung in [0, U]² liegt in der Gleichheitsfamilie; keine Packung in kleinerem Quadrat ist AN-nah.

**Theorem AN-slot** (BEWIESEN modulo VERIFIZIERT-EXAKT, keine offene Hypothese): wie oben, wenn die
Nicht-Kern-Quadrate 13, 4, 2 die Hypothesen des STRUT-Lemmas für (3,13,12), (8,4,16) und des SHELF-Lemmas für
(2,6) erfüllen.

Eingaben: SEMI-E1 Theorem x(i); T1-AN (neu); T2 (Logik); LOCAL-E1 Lemmata STRUT/SHELF; in Z4 STRUT-4 (s12a,
Domäne D034: dessen (H1) betrifft nur 0, 3, 5, 8, 11, 12, 16 – nicht 7 – und gilt auf Z4); Kleddamag für den
Handover (L_min).

## 2a. Zone Z4 ohne Hypothese (nur Quadrat 7 über 17/500)

Quadrat 7 liegt weit weg von allen Slots. Die s12b-Slot-Suche mit Kernradius 17/500 und **nur Quadrat 7 bei ±A**
liefert Endbins, die mit den zertifizierten s12b-Bins bei 17/500 **mengengleich** sind (6212/8644/28233/21885).
Kopien der beiden s12b-Slot-Checker, in denen nur der Stufe-1-Ausschluss Quadrat 7 mit Winkelradius A prüft
(`code/slot/check_slotA_7.py`, `check_slotB_7.py`), verifizieren Stufen 1–4; ihre Stufenzeilen sind (ohne
Zeitangaben) identisch mit den zertifizierten s12b-Läufen (A7: 778 CPU-s, B7: 1894 CPU-s); Stufe 5 identisch (dieselben 73/36 STRUT-A-Bins
von 13, in s12b durch Stufe 5b geschlossen). Stufe 5/5b, SLIDE-4 (s12c Prop. 7) und STRUT-4 (D034) benutzen Quadrat 7
nicht. Damit gilt H-SLOT-AN auf Z4, und **Theorem AN ist auf Z4 unbedingt** (BEWIESEN modulo VERIFIZIERT-EXAKT).
Der Handover-Checker gibt dort `PASS-Z4` (auch ohne Lokalisierung von 13, 4, 2). Kontrolle: A7 mit Radius 1/2 für
Quadrat 7 scheitert sofort in Stufe 1 („exclusion witness not verified … witness 7“, Exit 1) – der Patch ist wirksam.

## 3. Handover-Checker (Schritt 4)

`handover/code/check_aniso_handover.py` (Kopie des a3a-Checkers als Bibliothek, unverändert).

```bash
cd phase2/E2/e2-semi-angle/handover
nice -n 15 ../../../../phase1/venv/bin/python code/check_aniso_handover.py REQUEST.json --out RESULT.json
```

Request = a3a-Format plus `"profile": "AN873"` und optional `"slot_labels": {"13": cls, "4": cls, "2": cls}`.

| Verdikt | Bedeutung | Exit |
|---|---|---|
| PASS-SEMI | a3a-Test bei r = 17/500 besteht (Theorem x) | 0 |
| PASS-Z4 | Kern in der Zone Z4 (0, 3, 5, 8 innerhalb 17/500, 7 innerhalb A): unbedingt | 0 |
| PASS-SLOT | Kern in AN873 (Pfade A und B) und Slot-Form verifiziert (Pfade A und B) | 0 |
| PASS-COND | Kern in AN873, Slot-Form fehlt oder scheitert: nur unter H-SLOT-AN | 4 |
| FAIL | sonst | 1 |
| DISAGREE / Eingabefehler | Pfade uneinig / Format | 3 / 2 |

Radien pro Koordinate (bei Seite T, mit der a3a-Zentrierung):
- Positionen: wie a3a mit r = 3/100, also uniform ρ_unif = 0,0239792655506304 (a3a `allowance.py`);
- Winkel: gekippte Quadrate A = 873/10000 um θ_i^E1 (Halbwinkel-Tangenten exakt, Pfad B über tan_lower(A/2)),
  übrige 17/500.

Tests: `tests/run_an_tests.py` 32/32 wie erwartet (inkl. D4-Bilder, falsches g, Winkel 5,2–6°, Achsenquadrat 2–2,5°,
Verschiebung 0,02, Slot-Negativkontrollen). d2-Zensus: `tests/d2_census_an.py`, `tests/d2_census_an_cut.py`.

**Wichtig für die Leiter im E1-Bereich:** AN verlangt Positionen innerhalb 3/100 (effektiv 0,02398 bei Seite T),
nicht 17/500 (0,02799). Die d2-Geschwister auf den 17/500-Positionszielen fallen deshalb im Positionstest
durch; die Winkeltests bestehen. Empfehlung: Positionsziele 3/100 verwenden (dann deckt AN den ganzen Rest
ab, auch den SEMI-Würfel über Theorem x), oder ein zweites Profil mit Positionen 17/500 rechnen (siehe offene Punkte).

## 4. Offene Hypothese H-SLOT-AN und FLOAT-Evidenz

H-SLOT-AN: für Packungen mit L ≤ U + 1/1000, AN-nah über (id, π), lassen sich die Nicht-Kern-Quadrate als
2, 4, 9, 13 labeln mit S13 ≥ 0 und y(M6) ≥ 1; in Z4 erfüllt 4 zusätzlich (H3) (u_min = −4/25) und (H4).
Das ist T3 (s12b) + SLIDE-4 (s12c) auf AN873 statt auf der Sup-Kugel 17/500.

FLOAT-Evidenz (keine Schranke):
- **Echte Packungen** (`code/slot_margins_an.py`, Kern in AN873, L ≤ U + 1/1000, 9 Starts je Größe, lokale Minima):
  STRUT-13-Schlupf ≥ 0,357, STRUT-4-Schlupf ≥ 0,137, Shelf-Rand ≥ 0,382, S13 und S4 ≥ −10⁻¹³ (Null auf der
  Familie), u4 ≥ −0,130 (> −4/25), u13 ≥ −0,128 (> −7/50). Weit weg von den Grenzen.
- **Slot-Suche von s12b** (Stufen 1–4, Kernradien pro Quadrat, `code/slot/slot_search_an.py`): mit der AN873-Kernbox
  besteht alles – Kapazität (exakter Hülldurchmesser der 4-Region 0,90152 < 1), 3 Taschen-Komponenten ohne innere
  Kante, Bogenkonsistenz konvergiert; Endbins 2/9/13/4 = 5630/11227/42595/32942 (Referenz mit allen Winkeln 0,034:
  5341/7954/24374/18977). Die Slots werden also nur leicht größer (13: x ≤ 2,531 statt 2,516; 4: x ≤ 3,250 statt 3,234).
- Nur Quadrat 7 erweitert (Situation der Zone Z4): siehe `logs/q3_slotsearch_only7.log`.
- Status: VERMUTUNG, dass H-SLOT-AN gilt; OFFEN als Satz. Für den exakten Beweis müssen check_slotA/B von s12b auf
  Radien pro Quadrat umgestellt werden (RHO kommt dort an ~10 Stellen vor) und die STRUT-13-Stufe 5/5b mit Quadrat 3
  bei ±5° laufen.

## 5. Kosten 2c (Schätzung, VERMUTUNG)

- d2-Schätzung (VERMUTUNG): Slot-Teil ≈ 2·10⁵ Knoten ≈ 150 CPU-h pro E1-Bild, davon ≈ 70 % Winkel-Brammen der
  gekippten Quadrate (G2), ≈ 25 % die ±0,05-Stufe.
- Mit AN873P34 (Positionen 17/500, passt zur jetzigen Leiter): jede G2-Bramme der Stufe „Winkelziel“ wird ein
  einziger Übergabeknoten (Zensus: s88–s97 alle `PASS-SLOT`, sofern 13, 4, 2 lokalisiert sind). Mit AN873
  (Positionen 3/100) dasselbe, wenn die Positionsziele der Leiter 3/100 statt 17/500 sind.
- Schätzung (VERMUTUNG, Spanne 10–200): Slot-Teil pro E1-Bild von ≈ 150 auf ≈ 45 CPU-h; die tiefen G2-Teilbäume
  (Knuth s89/s90/s92: 3 116 / 10 652 / ≥ 4 098 Knoten) entfallen.
- Voraussetzung für `PASS-SLOT`: 13 in ±0,1/±5°, 4 in ±0,05/±3°, 2 in ±0,1/±10° (um die jeweilige Familienlage;
  alle 6 getesteten AN-Ecken, beide Profile). Die `drop`-Varianten (Nicht-Kern-Quadrate nicht lokalisiert) geben
  `PASS-COND` und brauchen H-SLOT-AN.

## 6. Dateien

- Zertifikat: `data/an873/` (journal.jsonl, shard_*.json/.npz), Systeme `data/systems_an.json`.
- Produzent: `code/abb.py`, `code/aproducer.py`, `code/acommon.py`, `code/aniso_systems.py`.
- Checker: `code/chk/checkA_an.py`, `checkB_an.py`, `checkC_an.mjs` (erzeugt durch `patch_A.py`, `patch_B.py`,
  `patch_C.py` aus den unveränderten Kopien `*_orig.*` der s13-semi-Checker, jede Ersetzung mit assert).
- T1-AN: `code/sat/satA_an.py`, `satB_an.py` (aus s12b per `patch_sat.py`), `data/satA_an_cert_AN873.json`.
- FLOAT: `code/aniso_scan.py`, `code/nodesys_nlp.py`, `code/nodesys_scan2.py`, `code/altA_test.py`,
  `code/droprow_test.py`, `code/slot_margins_an.py`, `code/slot/slot_search_an.py`.
- Negativkontrollen: `code/make_ncs.py`, `code/producer_ncs.py`, `data/nc_an/`, `logs/exit_codes_an873.txt`.
- LaTeX: `tex/semi_aniso.tex` (+ `numbers_an.tex`).
- Handover: `handover/`.

## 7. Offene Punkte

1. **H-SLOT-AN beweisen** (T3 + SLIDE-4 auf AN873): die Slot-Suche von s12b akzeptiert schon Radien pro Quadrat
   (`code/slot/slot_search_an.py`); zu portieren sind check_slotA/check_slotB (RHO → Radien pro Quadrat) und die
   STRUT-13-Stufe (Quadrat 3 ist gekippt: Produktboxen reichen vermutlich nicht, Stufe 5b nötig). In Z4 ist nur
   Quadrat 7 erweitert (weit weg von allen Slots).
2. Reviews (mathematisch: Reduktion, Knotenlemma mit Radien pro Koordinate, Slot-Form; numerisch: die drei
   gepatchten Checker, der Handover-Checker).
3. Optional: größeres A (d2: Quadrat 8 schließt ab 5,5° von selbst) oder eine zweite Wachstumsstufe.
