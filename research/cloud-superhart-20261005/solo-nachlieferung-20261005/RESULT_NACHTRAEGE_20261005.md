# Nachträge 05.10.2026, 13:23 bis 06.10.2026, 02:11 (Auszug aus F/schranke/RESULT.md)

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

**Nachtrag 16:30 (05.10.) – Entartung im f9_c4-Ast r.0.5.3.0, tote Zone der Runden, NEAR_FLAT (NUMERISCH):**
- f9_c4 hat 80 offene Knoten. 56 liegen im Ast r.0.5.3.0 (corner 4, mid 5, int.ring 5, int.core.ring.y1 3 und Teilungen davon). Die übrigen 24 (r.0.6.2, r.0.5.3.1, r.0.5.3.2) sind nicht entartet (Lücken +0,002 bis +0,04).
  - LP am Kopf r.0.5.3.0 (PR1, 8 858 Spalten, 2 498 Zeilen): M = need genau, für jede Normierungsklasse (mid 5,00000; int.ring 5,00000; int.core.ring.y1 3,00000; corner 4,0). Mit Kappe/wmax 1 200/20 und 12 000/200 bleibt M bei 5,00000 (`analysis/superhart2/bound_r0530.log`, `probe_r0530.log`).
  - Fraktionale Kapazität (`capacity_probe.py`): max Σ m_k = 17,097; max m_mid bei m_j = n_j genau 5; bei m_j ≤ n_j 8.
  - e3-Zensus (FLOAT, beste Konfiguration exakt geprüft): bester Punkt im Kopf bei L − T = 0,215 (8 Innenquadrate 40–45° geneigt, Rahmen achsparallel, Wandverteilung (1,2,2,0)); offene Kinder 0,13–0,44. Kein Endspielfall, sondern eine Schwäche der Relaxation.
  - Lokaler Hüllentest (`tools/local_hull.py`): Ecken-Duale chi bis 1,29, zentrale Duale (IPM) bis 1,24 im Fenster (1,9; 1,3); Punkttiefe 1,11 bzw. 1,06. Die Dualpackung ist lokal nicht realisierbar, gültige lokale Ungleichungen gegen sie gibt es. Die Bepreisung (Punkte, 2-aus-3) senkt M trotzdem nicht unter need (PR1: 400 Iterationen, 13 Auffrischungen bei 5,00000).
  - `tools/face_range.py`: mit allen Spalten > 20 min je LP; nur mit aktiven Spalten ist die Fläche zu breit (jede Teilung enthält eine ganze Zahl).
  - Teilbaum r.0.5.3.0: 531 Knoten, 289 ausgeschlossen (158 nach Umnormierung), 186 Teilungen, 56 offen. Die Zahl der offenen Knoten ist seit ≈ 8 h etwa konstant (Tiefe bis 47).
  - Treiber seit 15:16 mit `--prefer r.0.6.2,r.0.5.3.1,r.0.5.3.2` (nicht entartete Knoten zuerst; `tools/ft_launch.sh` reicht `PREFER` durch).
- Rundenkosten am Beispiel f10_c3 r.2.3.4.2.4 PR2 (9 982 s):
  - LP 94 %; je Iteration 22–40 s HiGHS bei 900–2 300 Simplex-Schritten.
  - Die LP-Matrix ist 38,5 % dicht (3,0 Mio. Nichtnullen bei 2 567 × 3 000).
  - IPM und LP_TUNE=0 sind nicht schneller (`analysis/prof/bench_*.log`).
- **Tote Zone:** In [need − 0,0005, need + 0,002) prüft eine Runde nicht (CHECK_BELOW) und endet nicht flach (ROUND_FLAT_MARGIN).
  - 48-h-Messung (`analysis/superhart2/deadzone_scan2.py`): s17 ≈ 21 h, Mac ≈ 10 h Iterationszeit nach dem ersten flachen Abschnitt dort. Beispiel f10_c3 r.0.4.3.2 PR2: > 6 h bei M = 5,0000 bis 5,0013.
  - Neu ab 16:25: `NEAR_FLAT=2e-4 NEAR_FLAT_IT=10` (`code/capped_lp.py`): flach in der Zone → Abschnittsende. `RR_NEAR_STOP=3` (`tools/rulecg.py`): nach 3 solchen Abschnitten Rundenende.
  - Das betrifft nur die Suche. Ausschluss weiterhin nur über true_check und die exakten Prüfer. Alle aktiven Treiber neu gestartet; laufende Schritte rechnen mit dem alten Code zu Ende.

**Nachtrag 17:50 (05.10.) – Teilungswahl an entarteten Knoten über die Dualfläche (NUMERISCH):**
- Die Faltteilung (Spiegelung x → T − x eines symmetrischen Wandstücks) ist mit den gebundenen Stücken UNGÜLTIG. Die Stücke sind auf θ ≥ 0 normiert, und diese Spiegelung kehrt das Vorzeichen. Die Versuche in `analysis/superhart2/fold` sind verworfen und gingen in keinen Baum.
- Gewöhnliche x-Schnitte symmetrischer Wandstücke außerhalb der Achse sind gültig. `geometric_split_sym` schließt sie bisher ganz aus. Am Kopf r.0.5.3.0 (Start-LP mit vererbten Spalten):
  - x-Schnitt int.core.ring.y1 bei 2035/1024: 2 von 4 Kindern sofort zu.
  - Die Baumteilung (int.ring Neigung): 0 von 6 sofort zu.
  - Die überlebenden Kinder sind nach PR1 wieder genau entartet (M = 5,00000).
- Am tiefsten entarteten Knoten (Tiefe 47, 21 aktive Spalten, alle Klassen n ≤ 2) sind y und Neigung der Dualen fast punktgenau. x streut entlang der Wände um ±0,3 bis ±0,7. Die fraktionale Lösung nutzt die Wandlage, die der Baum dort nie teilt.
- Neu: `tools/face_split.py` (eingebunden in `tools/node_ops.py`, Schalter `FACE_SPLIT=1`).
  - Gilt an exakt entarteten Knoten. Für jede Kandidatenteilung (Neigung an den Bandgrenzen, y und x an 4 inneren Punkten, x nicht an der Achse) wird die Breite [min f, max f] der unteren Masse über der optimalen Dualfläche bestimmt, mit aktiven Spalten wie bei der Vererbung.
  - Gewählt wird die Teilung mit den wenigsten Kindern, die den Elternwert behalten können. Die übrigen liegen schon mit den vererbten Spalten unter need (F/degen §9, Satz).
  - Kopf r.0.5.3.0: mid y 379/512, 1 von 6 Kindern überlebt (56 Kandidaten, 26 s).
  - Es ist nur die WAHL einer gewöhnlichen gebundenen Teilung; `tbnb_certify.replay` prüft sie unverändert exakt.
- f9_c4 seit 17:40: `FACE_SPLIT=1`, `--prefer r.0.5.3.0` (der entartete Ast ist der kritische Pfad), 5 Plätze.
  - Vergleichsbasis der alten Regel 'degenerate': 151 Teilungen, 399 Kinder, 37 sofort zu, 190 nach Runde zu, 149 wieder geteilt (0,99 je Teilung, also kritische Verzweigung). Werkzeug `analysis/superhart2/face_effect.py`.
- Wertmodus für knapp nicht entartete Knoten (M = need + 0,002, z. B. f9_c3 r.2.5.3.0.2.1.2.2.1): je Kind der Kindwert auf den Elternzeilen. Mit 1 458 aktiven Spalten dauert ein Dual-LP ≈ 100 s, für den Baum zu langsam; dort nicht eingeschaltet.

**Nachtrag 20:50 (05.10.) – Physisches Blatt für den entarteten f9_c4-Ast: zwei von drei Wandfällen EXAKT geprüft:**
- **Befund (NUMERISCH):** Der Kopf r.0.5.3.0 ist im gebundenen Modell bei jeder Normierung genau entartet. Grund: Jedes Quadrat hat eine eigene D4-Freiheit, und die fraktionale Lösung verschmiert Mid- und Ringquadrate gleichmäßig über die vier Wände (1,25 je Wand).
  - Das physische Rahmenmodell (gemeinsame Isometrie, Wandzahl-Vertreter, bildweise Gewichte; `analysis/phys/tools/physical_frame_lp.py`, superhart-Kopie, Mid-Wandabstand jetzt per `PHYS_R`) mit den 134 aktiven Bahnen des Knotens, gebundene Mid-Box `PHYS_R=6/5`:
    - (2,2,1,0) ausgeschlossen, M = 4,9415, wahrer Überschuss +4,9·10⁻⁵, 233 CPU-s;
    - (2,1,2,0) ausgeschlossen, M = 4,9802, +1,6·10⁻⁵, 270 CPU-s;
    - (2,1,1,1): mit den aktiven Bahnen M ≥ 5,118 (offen). Läufe mit einem Spaltenpool aus den Endzuständen der 381 ausgeschlossenen Nachfahren (`analysis/physcert/merge_pool.py`, je 200 bzw. 600 häufigste Punkt- und Regelbahnen) laufen.
- **Neue Blattart „physisches Blatt“** (Beweis `PHYSISCHES_BLATT_BEWEIS.md`; Grundlage superhart `PHYSISCHE_PROFILE_BEWEIS.md` §1–§3; mit der gebundenen Mid-Box `[6/5, T−6/5]`, also ohne den Eckabstandssatz):
  - Profilprüfer `tools/verify_physical_profile.py` (Python) und `code/verify_physical.js` (JS, aus Kleddamags `verify_box.js` abgeleitet; geändert nur Bildgewichte und Stücke mit Vorzeichen; − über das Spiegelbild).
  - Validierung: Das gebundene Zertifikat `f9_c3_r.1.0_I0`, ins physische Format umgeschrieben, ergibt in beiden Prüfern dieselben Klassenminima und denselben Überschuss (1 578 645 672) wie die gebundenen Prüfer. Mit zusätzlichen Spiegelstücken ändern sich die Minima nicht.
  - Blattprüfer `tools/verify_physical_leaf.py` und `code/verify_physical_leaf.js`: Profilherleitung aus den Knotenklassen, Vollständigkeit der Wandzahl-Vertreter (16 Vektoren, drei Bahnen), Abgleich und SHA-256 der Prüferberichte.
  - Exporter `tools/export_physical.py`; `tools/tree_certify.py` kennt den Blattstatus `excluded_physical` (`phys_ok`). Regressionstest f9_c3 r.1 unverändert.
- **Exakt (Python):** Mit Mid-Wandabstand 1499/1000 bestehen (2,2,1,0) (Überschuss 58 498 018 Einheiten, 395 s) und (2,1,2,0) (19 788 166, 417 s).
  - Die endgültigen Fassungen mit der gebundenen Mid-Box 6/5 sind exportiert; Python- und JS-Prüfung laufen.
- **Folge:** Fällt auch (2,1,1,1), ersetzt ein physisches Blatt an r.0.5.3.0 den ganzen entarteten Ast (bisher 531 Knoten, davon ≈ 50 offen).

**Nachtrag 23:00 (05.10.) – Physische Blätter an den Kindern von r.0.5.3.0; Stand aller Wurzeln; Nachlieferung an die Cloud-Sitzung:**
- **Kopf r.0.5.3.0, Fall (2,1,1,1) (NUMERISCH):** Mit einem Spaltenpool aus 200 Punkt- und 200 Regelbahnen der Nachfahren
  konvergiert das LP bei M = 5,00147 > need 5, der Fall bleibt offen.
  - Pool 400 und der bepreiste Pool brauchten 6–22 min je Iteration; um 22:37 abgebrochen.
  - Weiter geht es über die sechs Kinder der Kopfteilung `[2, 't', 1495]` (Neigung int.ring, t0/t1 = (0,5) … (5,0)).
- **Kinder (NUMERISCH; PHYS_R = 6/5; need = Zahl der Normierungsklasse):**

  | Kind | need | (2,2,1,0) | (2,1,2,0) | (2,1,1,1) | Stand |
  |---|---:|---|---|---|---|
  | .0 | – | – | – | – | gebunden ausgeschlossen |
  | .1 | 4 | 3,760 | 3,799 | 3,98890 | laufen; Teilbaum im Baum 706 Knoten, 18 offen |
  | .2 | 3 | 2,79758 aus | 2,85029 aus | 2,99198 aus | exakter Blattbau läuft auf s17 |
  | .3 | 3 | – | – | 2,962 | läuft; gebunden I0 offen (5,157 bei need 5) |
  | .4 | 4 | – | – | 3,879 | läuft; gebunden I0 offen (5,092) |
  | .5 | 5 | – | – | – | gebunden I0 ausgeschlossen (4,938), exakte Prüfung offen |

  - Der exakte Blattbau für .2 umfasst Export, Python und JS je Fall sowie den Blattprüfer (`ft_f9_c4/certs/phys_r.0.5.3.0.2`).
- **Exakt am Kopf (Python, R = 6/5):** (2,2,1,0) PASS mit Überschuss 58 498 028, (2,1,2,0) PASS mit 19 788 182. JS läuft.
- **Werkzeuge:**
  - `tools/tree_driver.py --skip` bzw. `ft_launch.sh SKIP=`: Knoten unter den Präfixen werden nicht gestartet. Der f9_c4-Treiber
    läuft mit `--skip r.0.5.3.0`; seine 5 Plätze gehen an r.0.6.2, r.0.5.3.1 und r.0.5.3.2.
  - `tools/build_physical_leaf.sh` mit `EXPORT_S` (S des physischen Laufs, also der Code-Stand für den Systemaufbau).
- **Stand aller Wurzeln (22:50, NUMERISCH):**

  | Wurzel | offen | zu (exakt) | letzte 6 h |
  |---|---:|---|---|
  | f9_c3 r.1 | 9 | 54 (38) | +2 |
  | f9_c3 r.2 | 22 | 47 (44) | +11 |
  | f10_c3 r.0 | 17 | 11 (11) | +4 |
  | f9_c4 r.0 | 64 | 460 (267) | −19 |
  | f10_c3 r.1 | 66 | 22 (21) | pausiert |
  | f10_c3 r.2 | 70 | 24 (23) | pausiert |

  - Zusammen sind 248 Knoten offen.
  - Vom f9_c4-Ast r.0.5.3.0 stammen 727 der 804 Knoten und 31 der 64 offenen.
  - Die übrigen 33 offenen f9_c4-Knoten sind nicht entartet (+0,002 bis +0,058).
- **Nachlieferung an die Cloud-Sitzung:** Branch `solo/superhart-nachlieferung-20261005` (lucasterix/17squares, auf deren
  Commit 2469c6c), Ordner `research/cloud-superhart-20261005/solo-nachlieferung-20261005`. Er enthält:
  - Beweis, neue Werkzeuge und Diffs gegen den Übergabestand;
  - Kopf-Zertifikate mit Python-Berichten;
  - Pools, physische und gebundene Zustände sowie Logs;
  - den f9_c4-Baum und den Stand aller Wurzeln.

**Nachtrag 00:50 (06.10.) – Zwei physische Blätter im f9_c4-Baum eingetragen (EXAKT):**
- **r.0.5.3.0.2** (00:18) und **r.0.5.3.0.1** (00:50) haben jetzt den Status `excluded_physical`.
  - Je Blatt gibt es drei Wandfall-Zertifikate (PHYS_R = 6/5). Python- und JS-Prüfer sind bitgleich PASS (gleiche Überschüsse,
    Klassenminima und SHA-256). Blattprüfer: Python PASS und JS PASS.
  - Eingetragen mit `tools/apply_physical_leaf.py` bei angehaltenem Treiber, mit den Sicherungen `.bak_phys_221830` und
    `.bak_phys_224924`.
  - `tools/tree_certify.py` nimmt beide Blätter an (physical 2, keine Fehler).

  | Blatt | need | (2,1,1,1) M / Überschuss | (2,2,1,0) | (2,1,2,0) | JS je Zertifikat | ersetzt |
  |---|---:|---|---|---|---|---|
  | r.0.5.3.0.2 | 3 | 2,99198 / 8 016 671 | 2,79758 / 118 224 507 | 2,85029 / 69 196 810 | 4 660–5 040 s | 15 Knoten, 10 offen |
  | r.0.5.3.0.1 | 4 | 3,98894 / 11 062 982 | 3,76021 / 188 279 465 | 3,80481 / 101 097 714 | 5 080–5 450 s | 705 Knoten (432 zu, 255 geteilt), 18 offen |

- **Kopf r.0.5.3.0:** (2,2,1,0) und (2,1,2,0) sind EXAKT (Python + JS, Überschüsse 58 498 028 / 19 788 182). (2,1,1,1) bleibt am
  Kopf offen; deshalb geht der Weg über die Kinder.
- **Übrige Kinder von r.0.5.3.0:**
  - .0 und .5 sind gebunden zu; .5 im Baum bei I0 mit Lücke −0,0618, Prüfung läuft.
  - .4 ist physisch in allen drei Fällen aus (3,89628 / 3,67994 / 3,71728, need 4). Python PASS für alle drei, JS läuft.
  - .3: (2,1,1,1) 2,98406 und (2,1,2,0) 2,80671 sind aus (need 3); (2,2,1,0) bei 2,766 ist fast konvergiert.
- **f9_c4-Baum jetzt:** 87 statt 804 Knoten, 34 offen, davon .3 und .4 in Arbeit; 31 Blätter, davon 27 exakt.
  - Die Prüfschleife läuft wieder (STOP_CERT aufgehoben), weil nur noch gebundene Blätter mit billiger Prüfung übrig sind.
  - Die übrigen 32 offenen Knoten (r.0.5.3.1, r.0.5.3.2, r.0.6.2) sind nicht entartet (Lücken +0,002 bis +0,068) und
    bleiben im gewöhnlichen Baum.
- Die Zeitangaben dieses und des vorigen Nachtrags stammen von `date`. Die Einträge 23:08/23:13 in `queue.log` sind
  nachträglich korrigiert worden.

**Nachtrag 02:11 (06.10.) – f9_c4: entarteter Ast r.0.5.3.0 vollständig EXAKT geschlossen:**
- **Ast r.0.5.3.0:** Kopfteilung `[2, 't', 1495]` mit sechs Kindern.
  - **.0** und **.5**: gebundene Blätter, Python + JS PASS (Überschüsse 4 399 812 bzw. 68 415 351).
  - **.1–.4**: physische Blätter (`excluded_physical`), je drei Wandfall-Zertifikate mit PHYS_R = 6/5. Python- und
    JS-Prüfer bitgleich PASS, Blattprüfer in Python und JS PASS.

  | Blatt | need | (2,1,1,1) M / Überschuss | (2,2,1,0) | (2,1,2,0) |
  |---|---:|---|---|---|
  | .1 | 4 | 3,98894 / 11 062 982 | 3,76021 / 188 279 465 | 3,80481 / 101 097 714 |
  | .2 | 3 | 2,99198 / 8 016 671 | 2,79758 / 118 224 507 | 2,85029 / 69 196 810 |
  | .3 | 3 | 2,98406 / 15 940 919 | 2,76560 / 139 382 079 | 2,80671 / 75 690 191 |
  | .4 | 4 | 3,89628 / 61 343 360 | 3,67994 / 154 211 189 | 3,71728 / 65 156 750 |

  - Die JS-Prüfung dauerte 4 150–5 450 s je Zertifikat.
  - Eingetragen mit `tools/apply_physical_leaf.py`; Sicherungen `.bak_phys_221830/224924/232852/001103`.
  - Ersetzt sind 720 Knoten des gebundenen Baums, davon 28 offene.
- **`tools/tree_certify.py` f9_c4 r.0:** 102 Knoten, 35 Blätter, **alle 35 exakt** (physical 4), keine Fehler; INCOMPLETE nur
  wegen 41 offener Knoten.
- **Offen bleiben die nicht entarteten Äste:** r.0.5.3.1, r.0.5.3.2 und r.0.6.2 (Lücken +0,002 bis +0,068). Sie werden im
  gewöhnlichen Baum weitergerechnet; der Treiber bevorzugt jetzt r.0.6.2 und r.0.5.3.2, deren Kinder kleine Elternlücken haben.
- **Folgerung:** Die physischen Wandzahl-Profile schließen exakt entartete c = 4-Teilbäume, die das gebundene Modell nicht
  schließen kann. Für die Hug-Knoten von f10_c3 r.1/r.2 fehlt noch die Hug-Erweiterung (superhart §5, 10 Wandzahlvektoren);
  das liegt bei der Ursprungssitzung bzw. der Cloud.

