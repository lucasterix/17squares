# Lokaler Smoke-Test auf dem Mac (27.09.2026)

Durchgeführt mit genau dem Paket, wie es ausgeliefert wird. Befehl: `_smoke_work/run_smoke.sh`, das heißt:

```bash
REPL_WORK=_smoke_work REPL_OUT=_smoke_work/results PY=<phase1/venv/bin/python> \
KLEDDAMAG_LOCAL=<phase2/external/kleddamag-v1.1.0> PYTHONDONTWRITEBYTECODE=1 \
  /usr/bin/time -p nice -n 10 bash verify_all.sh --smoke -j 3 --nice 0
```

Die Pipeline lief vollständig durch:
- Das echte Datenarchiv wurde entpackt: 1263.6 MB, SHA-256 `7a68c531586e0735f4ad65ef840a3268c459f3af71b19e9a3a9afd7eb37c3d23`.
- Alle entpackten Dateien wurden gegen `data/DATA_FILES.sha256` geprüft.
- Die Quellen wurden kopiert, und die Pfade wurden umgeschrieben.
- Alle Prüfer wurden gebaut: 14 C++-Binaries mit clang++ und der Rust-Prüfer offline mit den mitgelieferten Crates.
- Die Smoke-Schritte aller zehn Punkte wurden ausgeführt, alles unter `nice -n 10`.

Abweichungen vom Remote-Ablauf:
- `setup.sh` wurde nicht ausgeführt, weil es hier keinen PyPI-Zugriff gibt. Benutzt wurde die Original-venv
  (`phase1/venv`), nur lesend. Sie hat genau die gepinnten Versionen aus `requirements.txt`.
- Kleddamags Dateien kamen aus der lokalen Kopie `phase2/external/kleddamag-v1.1.0` (`KLEDDAMAG_LOCAL`), nicht
  aus dem Netz. Die SHA-256 wurden wie auf dem Remote-Rechner geprüft.
- Die Download-URL wurde nur per HEAD-Anfrage geprüft: HTTP 200.

## Erster Lauf und Wiederholungen

Im ersten Lauf waren 38 von 41 Schritten wie erwartet. Die drei Abweichungen waren Fehler des Pakets, keine
Fehler der Prüfer; sie hatten zwei Ursachen, beide wurden behoben:

1. `08/NEG_node_L3` (Exit 1 statt 0) und `09/n3_aof7_NEG_controls` (Exit 3 statt 0).
   - Ursache: Einige Kontroll-Harnesses rufen den festen Pfad `<ws>/phase1/venv/bin/python` auf.
   - Das Paket hatte dort einen Symlink auf die venv angelegt. Ein so verlinkter venv-Interpreter findet seine
     `pyvenv.cfg` nicht und läuft ohne die venv-Pakete; die Import-Fehler führten zu Exit 1.
   - Beide Harnesses haben das korrekt als Abweichung gemeldet: die Positivkontrolle bzw. „nicht mit Exit 3 abgelehnt“.
   - Fix: `lib/relocate.py` legt jetzt ein kleines Wrapper-Skript an, das die venv-Python per `exec` startet.
   - Ein dritter Harness, `09/g2_NEG_controls_5deg`, zählt jeden Exitcode ungleich 0 als Ablehnung. Er war deshalb
     trotz des Fehlers grün. Das Paket prüft seither die einzelnen Exitcodes (3) beider Pfade gegen die lokal
     aufgezeichneten Werte: `lib/check_controls_report.py`, Schritte `…_as_recorded` für g2 und n3.
2. `02/s4x_check3_D03`: Exit 0 wie erwartet, aber eine erwartete Zeile fehlte.
   - Ursache: Der Prüfer gibt den übergebenen absoluten Zertifikatspfad aus, und die erwartete Zeile enthielt
     noch den Mac-Pfad.
   - Fix: Die Generierung setzt in erwarteten Zeilen den Pfad des Arbeitsbereichs als `$WS` ein.

Danach wurden die Smoke-Schritte der Punkte 02, 08 und 09 wiederholt, Punkt 09 ein zweites Mal mit dem neuen
Kontrollschritt. Punkt 10 lief erneut mit einer zusätzlichen Negativkontrolle (`s8_smoke_NEG_weight_plus1`).
Dabei wurden Daten und Builds wiederverwendet (`--skip-unpack --skip-build`). Die Tabelle unten zeigt
für jeden Punkt den letzten Lauf:

- 01-local-e1: results (erster Lauf: PASS, 7/7 ok)
- 02-semi-e1: results_rerun (erster Lauf: FAIL, 5/6 ok)
- 03-pocket-window: results (erster Lauf: PASS, 2/2 ok)
- 04-e1-open-type: results (erster Lauf: PASS, 3/3 ok)
- 05-burns: results (erster Lauf: PASS, 3/3 ok)
- 06-hword-m2-localh: results (erster Lauf: PASS, 8/8 ok)
- 07-l3-cantrell: results (erster Lauf: PASS, 2/2 ok)
- 08-local-tables: results_rerun (erster Lauf: FAIL, 1/2 ok)
- 09-fourtilt-classes-ringcore: results_rerun09 (erster Lauf: FAIL, 5/6 ok)
- 10-kleddamag-replay: results_rerun10 (erster Lauf: PASS, 2/2 ok)

## Gesamtergebnis

- all_as_expected: **True**
- Schritte: 44, davon unerwartet: 0
- CPU der Smoke-Schritte: 419.2 s
- CPU der Builds: 95.9 s
- CPU des ersten ganzen `verify_all.sh --smoke`: 496.6 s = 8.3 CPU-Minuten, bei 473 s Wanduhr. Das umfasst Entpacken, SHA-Prüfung, Umschreiben, Builds und Schritte.
- Wiederholungen: 261.0 s CPU in den Schritten
- Plattform: Darwin 25.6.0 arm64, Apple M5, 10 Kerne
- Toolchain:
  - Python 3.14.6
  - python-flint 0.9.0, mpmath 1.3.0, numpy 2.5.3, sympy 1.14.0, gmpy2 2.3.1, scipy 1.18.1, numba 0.67.0, llvmlite 0.49.0, highspy 1.15.1
  - node v26.0.0
  - rustc 1.98.1 (48a229cea 2026-09-01)
  - CXX clang++: Apple clang version 21.0.0 (clang-2100.3.34.2)

## Builds

| Punkt | Exit | CPU s |
|---|---|---|
| 01-local-e1 | 0 | 47.4 |
| 02-semi-e1 | 0 | 0.5 |
| 03-pocket-window | 0 | 0.3 |
| 04-e1-open-type | 0 | 4.9 |
| 05-burns | 0 | 6.5 |
| 06-hword-m2-localh | 0 | 10.1 |
| 07-l3-cantrell | 0 | 24.3 |
| 08-local-tables | 0 | 0.1 |
| 09-fourtilt-classes-ringcore | 0 | 1.2 |
| 10-kleddamag-replay | 0 | 0.6 |

## Schritte

NEG_…-Schritte sind Negativkontrollen. Entweder ist es ein direkter Prüferaufruf, der scheitern muss (Soll-Exit
ungleich 0). Oder es ist ein Kontroll-Harness, der mit 0 endet, wenn alle seine Manipulationen abgelehnt wurden.
Pro Punkt lief mindestens eine dokumentierte Kontrolle.

| Punkt | Schritt | Soll-Exit | Ist-Exit | fehlende Zeilen | CPU s | ok |
|---|---|---|---|---|---|---|
| 01-local-e1 | a2_smoke_boot_d100 | 0 | 0 | 0 | 9.1 | ja |
| 01-local-e1 | a3_e1check | 0 | 0 | 0 | 0.6 | ja |
| 01-local-e1 | a3_rp_eps0_d100 | 0 | 0 | 0 | 9.1 | ja |
| 01-local-e1 | a3_NEG_rp_eps0_dropS4 | 1 | 1 | 0 | 11.5 | ja |
| 01-local-e1 | s33_selftest | 0 | 0 | 0 | 14.0 | ja |
| 01-local-e1 | s33_R01_fixed_d100 | 0 | 0 | 0 | 19.7 | ja |
| 01-local-e1 | s33_NEG_R01_drop_S4 | 1 | 1 | 0 | 22.2 | ja |
| 02-semi-e1 | checkA_central_main0 | 0 | 0 | 0 | 10.8 | ja |
| 02-semi-e1 | checkB_central_main0 | 0 | 0 | 0 | 6.8 | ja |
| 02-semi-e1 | checkC_central_main0 | 0 | 0 | 0 | 2.6 | ja |
| 02-semi-e1 | checkC_inventory | 0 | 0 | 0 | 0.2 | ja |
| 02-semi-e1 | NEG_checkC_main0_as_DL1e-3 | 1 | 1 | 0 | 0.2 | ja |
| 02-semi-e1 | s4x_check3_D03 | 0 | 0 | 0 | 33.4 | ja |
| 03-pocket-window | check_window_rel | 0 | 0 | 0 | 2.2 | ja |
| 03-pocket-window | NEG_rel_T1_flip_a_code | 1 | 1 | 0 | 2.4 | ja |
| 04-e1-open-type | check_e1v3_far_chain | 0 | 0 | 0 | 0.1 | ja |
| 04-e1-open-type | check_e1v3_near_up | 0 | 0 | 0 | 1.7 | ja |
| 04-e1-open-type | NEG_smoke_near_up_hole | 1 | 1 | 0 | 1.7 | ja |
| 05-burns | s41_hmin_exact | 0 | 0 | 0 | 1.5 | ja |
| 05-burns | NEG_NC3_00 | 1 | 1 | 0 | 0.1 | ja |
| 05-burns | NEG_NC4c_target_LB | 1 | 1 | 0 | 0.0 | ja |
| 06-hword-m2-localh | m2_exact | 0 | 0 | 0 | 0.9 | ja |
| 06-hword-m2-localh | valid_s42_pocketfar | 0 | 0 | 0 | 0.8 | ja |
| 06-hword-m2-localh | NEG_w15_pocketfar_target | 1 | 1 | 0 | 0.4 | ja |
| 06-hword-m2-localh | localh_radii_arb | 0 | 0 | 0 | 1.2 | ja |
| 06-hword-m2-localh | localh_radii_check_mpmath | 0 | 0 | 0 | 0.4 | ja |
| 06-hword-m2-localh | wordcert_mpmath_4.682461_hw1 | 0 | 0 | 0 | 39.5 | ja |
| 06-hword-m2-localh | NEG_wordcert_arb_target | 1 | 1 | 0 | 0.9 | ja |
| 06-hword-m2-localh | regB_arb_br1101 | 0 | 0 | 0 | 7.3 | ja |
| 07-l3-cantrell | check_arch_ext22 | 0 | 0 | 0 | 100.4 | ja |
| 07-l3-cantrell | NEG_arch_NC1_target | 1 | 1 | 0 | 1.1 | ja |
| 08-local-tables | node_Burns_r1_100_w1_100 | 0 | 0 | 0 | 0.5 | ja |
| 08-local-tables | NEG_node_L3 | 0 | 0 | 0 | 6.8 | ja |
| 09-fourtilt-classes-ringcore | g2_NEG_controls_5deg | 0 | 0 | 0 | 18.4 | ja |
| 09-fourtilt-classes-ringcore | g2_NEG_controls_5deg_as_recorded | 0 | 0 | 0 | 0.0 | ja |
| 09-fourtilt-classes-ringcore | g2_dual_V4_a0.8952 | 0 | 0 | 0 | 3.4 | ja |
| 09-fourtilt-classes-ringcore | g9_smoke_NEG_G_tamper_c0 | 3 | 3 | 0 | 2.2 | ja |
| 09-fourtilt-classes-ringcore | n3_aof7_pathA | 0 | 0 | 0 | 52.4 | ja |
| 09-fourtilt-classes-ringcore | n3_aof7_smoke_pathB_128 | 0 | 0 | 0 | 2.8 | ja |
| 09-fourtilt-classes-ringcore | n3_aof7_NEG_controls | 0 | 0 | 0 | 12.0 | ja |
| 09-fourtilt-classes-ringcore | n3_aof7_NEG_controls_as_recorded | 0 | 0 | 0 | 0.1 | ja |
| 10-kleddamag-replay | s8_test_charge_engine | 0 | 0 | 0 | 6.9 | ja |
| 10-kleddamag-replay | s8_pathB_smoke_1207 | 0 | 0 | 0 | 9.9 | ja |
| 10-kleddamag-replay | s8_smoke_NEG_weight_plus1 | 0 | 0 | 0 | 1.0 | ja |

Die Logs aller Schritte liegen in `smoke_local/<punkt>/`, die Build-Logs in `smoke_local/<punkt>/build.log`,
das maschinenlesbare Ergebnis in `smoke_local/SMOKE_RESULT.json`.
