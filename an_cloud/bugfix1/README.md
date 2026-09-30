# Patch-Paket bugfix1 (Solo-Fork, Fehlersuche 30.09.2026 vormittags) — gegen den laufenden Stand chainfix_v2_perf

Alle Patches sind gültigkeitsneutral (ändern weder Kinder noch Blattkriterien noch Zertifikate), außer den `cert_*`-Patches, die die Prüfkette **strenger** machen. Jeder Befund ist belegt (Reproduktion oder Datenbeleg), Details in den RESULT.md der Stränge bug-core / bug-data / bug-cert (lokal `phase2/F/bug-*/`).

| Patch | Befund | Wirkung / Beleg | Empfehlung |
|---|---|---|---|
| `F1_binding_dual.diff` (capped_lp) | `binding()` meldet „bindend“, obwohl Deckel-Dual und reduzierte Kosten an wmax 0 sind → 3 nutzlose Relax-Zyklen je Knoten (Deckel 120→3240) und gesperrte Frühteilung | f10_c4: 114/164 Teilungen mit Relax, M nie verändert, ≈ 19 % der LP-Zeit; Repro 72 → 24 Iterationen, gleiches M und gleiche Teilung, 191 s → 57–85 s; Schalter `BIND_DUAL=0` = alt | **sofort** |
| `01_capped_lp_timer.diff` | HiGHS zählt `time_limit` über alle `run()` eines Knotens; `LP_TLIM`/`LP_TLIM2` (1200/2400 s) wirken je Knoten statt je Lösung → nach 1200 s nur noch IPM, bei 2400 s blinde geometrische Teilung | 9 lp_timeout-Knoten (f9_c4, f6_c4), ≈ 6,3 CPU-h; bitgleich für Knoten < 1200 s LP-Zeit | **sofort** |
| `04_prune_it0_retire.diff` | `prune_it0.py` würde heute legitime Frühteilungen verwerfen (≈ 35 CPU-h: f11_c2 508, f10_c0 138, f10_c2 180 Knoten) | läuft nur noch mit `--legacy` | **sofort** (bzw. prune_it0 nicht mehr starten) |
| `F2F3_sibling_schedule.diff` (tbnb main) | Geschwister starten parallel, Geschwister-Gewichte kommen zu spät; `sib[-4:]` nimmt die entferntesten | ≈ 11 % (c3), ≈ 6 % (c4); Baum unverändert; Schalter `SIB_SERIAL` | nächster Neustart |
| `03_tbnb_restart_children_errors.diff` | Neustart repariert nur Kind .0 → bei `kill -9` gehen Kinder verloren; `error`-Ergebnisse werden wieder geöffnet | an Kopie reproduziert | nächster Neustart |
| `07_queue_end_only_if_done.diff` | Queue schreibt END auch bei Absturz → sync pusht „Familie fertig“ | latent | nächster Neustart |
| `05/06_*_seen.diff`, `08_sync_server_partial_line.diff`, `09_chainfix_watch_fetch.diff`, `10_prune_subtree_backup_unique.diff`, `11_tbnb_single_controller_lock.diff` | Schein-Pushes nach Neustart; halbe letzte Zeile im Commit; Watchdog überspringt bei fetch-Fehler; Backup-Überschreiben bei gleichzeitigen Prunes; zwei Steuerprozesse je Familie möglich | latent | bei Gelegenheit |
| `02_capped_lp_degen_exit_optin.diff` | opt-in: Abbruch, sobald M ≥ need feststeht (91–94 % der Iterationen nicht ausgeschlossener Teilungen liegen danach) | nur nach A/B-Test | später |
| `cert_P_tbnb_certify.diff` | Fallregel-Konstanten nicht gepinnt (D = 4/5, W = 2/5 aus root.json ungeprüft; Beleg: D = 7/10 wird akzeptiert); Wurzel ohne `cases` nicht mit root.json verglichen; Batch-Robustheit | alle heutigen Wurzeln korrekt (D = 4/5) | vor der Schlusszertifizierung |
| `cert_P_verify_coverage.diff` | Abdeckung übernimmt gebundene Zertifikate nur über Name/Status (target, Σ = 17, Winkelbereich, Standardboxen, Hash ungeprüft; gefälschte Datei deckt 108/108 ab) | echte Dateien bestehen unverändert | vor der Schlusszertifizierung (bitte gegen die Cloud-Version von verify_coverage anwenden) |
| `cert_P_verify_classprofile_batch.diff`, `cert_P_exact_box.diff` | ein kaputtes Zertifikat bricht den Batch ab; relativer Pfad, Rückgabecode ignoriert; defensive Behandlung entarteter Regionen | Regression mini_q identisch | vor der Schlusszertifizierung |

**Weitere Hinweise zur Zertifizierung:**
- **Versionsfalle:** Familien mit `'q'`-Teilungen (f10_c0, f10_c2, f10_c4, f9_c4) lassen sich nur mit `chainfix_v2/tbnb_certify.py` zertifizieren. Der Cloud-Stand 0c457763 kennt `'q'` nicht.
- FOUR-TILT-Blätter werden bisher nur über den SHA der Zertifikatsdatei angenommen. Bitte das Prüfprotokoll mit anheften: `phase2/R/rv-fourtilt` bzw. die Solo-Prüfpfade A/B.
- Die JS-Eingabe sollte aus dem Zertifikat neu erzeugt werden. Sonst würde eine fremde JS-Eingabe als js=PASS zählen.
- Für die Schlussprüfung empfohlen: `cert/*_verify.json` löschen und mit `EXACT_FAST=0` neu prüfen.

**Ohne Befund geprüft:**
- 45 Negativkontrollen im Replay, darunter `'q'`.
- Eckzonen-Lemma, Satzblatt-Schwellen, Leer-Kriterium, Budget, Kette, Kerne.
- numba-Zeilen und Sweep-Schnellpfade gegen die Referenz.
- Daten aller 14 Familien: keine doppelten Knoten, Kinderzahlen exakt, Σn = 17.

**Geklärt, kein Fehler:** In c=4-Familien endet das LP oft exakt bei M = need. Die Relaxation ist dort wirklich straff: Auch mit Normierung auf die größte Nicht-Eckklasse bleibt M bei need + 0,016 bzw. + 0,020.
