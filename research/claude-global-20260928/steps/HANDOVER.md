# Übergabe Cloud-Session „Schritt 1/2“ (Stand 29.09.2026, ~20:30 UTC)

Zweck: Eine neue Session soll hier nahtlos übernehmen können. Die Arbeit liegt ausschließlich auf Branch `claude/epic-wozniak-59y8ab` unter `research/claude-global-20260928/`. Weder PR noch `main` wurden angefasst.

Evidenzstufen:
- Alle PASS-Ergebnisse sind **Autor-Prüfungen**, exakt in Python.
- Den zweiten Rechenkern (JS) gibt es nur, wo er angegeben ist.
- Das Review (Solo-Seite, Fable, `solo/step3:an_cloud/PHASE_A_FUER_CLOUD.md`) fand **keinen fatalen Fehler**. S1 und S2 sind behoben (CLOUD_DECISION Nachtrag 11).

## 1. Ziele und Stand

| Schritt | Ziel | Stand |
|---|---|---|
| 1 | alle Rahmenmuster mit f ≥ 12 ausschließen (57 Muster bis D4) | **Abgeschlossen (29.09.)**: 57/57 exakt ausgeschlossen; (3,3,3,3) 50/50 Blätter exakt PASS und JS 50/50 identisch. Master-Annahme steht aus. |
| 2a/2b | f ≤ 10 ausschließen; bei f = 11 nur das E1-Muster (4 Ecken; 1,2,2,2) | f ≤ 5 komplett. f = 6 … 11 laufen als gebundene Familien (f, c) (siehe §3). Abgedeckt sind bisher 91/540 Muster mit f = 5 … 11 (Pools, gebundene Profile). Familien zählen erst mit einem PASS-Bericht und 0 offenen Knoten. |
| 2c | E1-Muster bis SEMI-E1-Übergabe oder gelistete Restboxen | Nicht gestartet. Die Schnittstelle steht in `SCHRITT2.md` und in `solo/step3:an_cloud/SCHNITTSTELLE_2c_E1.md`: exakte Radien 0,023979 bzw. 0,027993 bei Seite T, nur 13 Kernquadrate, Quadrate 2/4/9/13 nicht lokalisieren. Einen exakten Übergabeprüfer liefert die Solo-Seite (`phaseA/handover_semi/`). **Wichtig:** Alle 18 bekannten Becken haben das E1-Muster, und die Typsätze akzeptieren nur Winkelfenster ≈ 0,05°. Vor dem Start sollte an Burns gemessen werden: Winkel adaptiv eingrenzen oder LP-Ausschluss? |

Eigene exakte Nachrechnung von Kleddamag s(17) > 4,66001: PASS (`step2/kled466_replay/`).

## 2. Methode, kurz

- **Rahmenwerk:** `FRAMEWORK.md` (Skalierung auf T, D = 4/5, Lemma A/B/C, Eckzonen-Lemma in `ANALYSE_3333.md`).
- **Gebundener Klassen-B&B `tbnb.py`:**
  - Wurzelfälle nach dem Eckzonen-Lemma.
  - Knoten-LP: `tied_lp.py`/`capped_lp.py`, HiGHS dual simplex, Schnittebenen.
  - Teilungen: Ring/Kern, x/y/Winkel, geometrische Teilung bei entarteten oder stagnierenden Knoten sowie bei LP-Timeout.
  - Satzblätter vor dem LP: MT23, TT14, FOUR-TILT (`tbnb_thm.py`).
  - Bibliotheksgewichte: Vorfahren, Geschwister und MT23/TT14.
- **Zertifizierung `tbnb_certify.py`:**
  - Baum-Replay mit Fallregel und Lemma exakt.
  - Jedes Blatt wird aus dem nachgespielten Knoten neu exportiert und byteweise verglichen; Prüfung mit `verify_classprofile_batch.py` (exakt).
  - JS-Ausgaben werden nur mit passendem Zertifikats-Hash angenommen; zusätzlich müssen Status, Überschuss und Minima übereinstimmen (`js_match`).
  - Satzblätter: Bedingung neu geprüft, Summe 17, Satzzertifikate mit vollem SHA-256 und PASS-Prüfdatei.
- **Abdeckung:** `verify_coverage.py fmin fmax 'excl' <verify/pool/report-Dateien>`.
- **Entscheidungsprotokoll** für alle Rechner: `local/CLOUD_DECISION.md`, Nachträge 1–13. Das ist die maßgebliche Liste aller Code-Änderungen und ihrer Begründung.

## 3. Laufende Rechnungen

### Cloud (Scratchpad `…/scratchpad/charge/`, geht beim Session-Ende verloren)

Vier Suchströme:
- `tbnb_queue.sh 1 6:4 6:3 6:2 6:1 6:0`
- `tbnb_queue.sh 1 9:3 9:2 9:1 9:0 10:0 8:0`
- `tbnb_queue.sh 1 11:3 11:2 11:1 11:0`
- `tbnb.py tbnb_f9_c4 1`

Stand ~20:00 UTC:

| Familie | fertig | offen |
|---|---:|---:|
| f6_c4 | 164 | 110 |
| f9_c4 | 131 | 140 |
| f9_c3 | 137 | 105 |
| f11_c3 | 71 | 75 |

f6_c3, f9_c2 und f11_c2 sind nur kurz angelaufen. Alle bisher geprüften Blätter sind exakt PASS.

Hilfsprozesse:
- `cert_loop2.sh`, stündlich: JS-Import vom Server, exakte Prüfung aller Familien, Export der Familien nach `steps/js_offload/` sowie Commit und Push.
- Importschleife `import_local.sh` mit `JS_RUN=0`, alle 30 min: Branches `local-results`, `local-results-ws`, `cloud-f7-results`.
- `event_watch.py`.

### Extern

- **Mac:** f10_c3, f10_c4.
- **Server (Hetzner, 32 vCPU):** f10_c1, f10_c2 sowie die JS-Nachrechnung aller Familien (`steps/js_offload/README.md`).
- **f=7-Session:** f7_c0 … c4, Rückgabe `cloud-f7-results`.
- **Workstation (f = 8):** bisher kein Branch `local-results-ws`.

Nachprüfung der Mac/Server-Familien in der Cloud: bisher kein FAIL. f10_c3 267/267 exakt PASS, f10_c1 98/98.

**Offen:** f=10 mit 0 Ecken und f=8 mit 0 Ecken. Beide stehen in der Cloud-Warteschlange hinter f=9.

## 4. So übernimmt eine neue Session

1. Kleddamag klonen (`git clone https://github.com/Kleddamag/17-squares-certified-bound.git`, `checkout 57519bb`), SHA-256 von certificate.json prüfen: `280af3d4…e6e5`. Danach `export KLEDDAMAG_SRC=…/bounds/4.66001/global_src`.
2. Arbeitsverzeichnis `W` anlegen:
   - `cp -r steps/code/* W/`: vollständiger Code-Stand, einschließlich `thm_certs/`.
   - Pools, Zertifikate und Prüfausgaben aus `step1/certificates`, `step2/certificates` und `local/` nach `W/`, soweit für `verify_coverage` nötig.
3. Die Cloud-Familien liegen in `steps/js_offload/<familie>/` (root.json, events.jsonl, lib/), stündlich aktualisiert. Nach `W/` kopieren; `tbnb.py` setzt aus `events.jsonl` fort.
4. Pfade in `cert_loop2.sh`, `import_local.sh`, `tbnb_queue.sh` und `js_offload_*.sh` anpassen; sie enthalten den alten Scratchpad-Pfad. Dann mit `LP_SOLVER=simplex CHECK_SAFETY=1e-5` die Ströme wie in §3 starten.
5. Nie `pkill -f`/`pgrep -f` mit Mustern wie `python3 -` verwenden, das trifft alle Läufe. Nur explizite PIDs.
6. **Warteschlangen:** Endet ein `tbnb.py`, gilt die Familie für die Queue als beendet und sie springt weiter. Nach einem Abbruch muss die Queue deshalb mit der unterbrochenen Familie zuerst neu gestartet werden.

## 5. Offene Entscheidungen und nächste Schritte

1. **PERF_REPORT (Server, `local-results:…/steps/local/PERF_REPORT.md`):**
   - A (Schranke G_BOUND = 10⁴) ist umgesetzt, siehe Nachtrag 12.
   - B/C/D sind noch nicht umgesetzt. Das sind reine Engineering-Maßnahmen, geschätzt Faktor 1,5–2, gültigkeitsneutral: B Zeilenaufbau/`addRows`, C Sweep vorberechnen, D true_check seltener.
2. **JS-Nachrechnung (3,3,3,3):** Server-Ergebnisse importieren. Bei 50/50 `js_match` Schritt 1 formal abschließen (`SCHRITT1.md`, `STATUS.md`).
3. **Kleinere Review-Punkte:**
   - Profil-Summen-Assert in `verify_coverage.py`.
   - JS-Summenschranke 2^50 gegen 2^62.
   - JS-Pool `u12_BLTR_2323`: Die Datei `step1/certificates/js_pool_u12_BLTR_2323_out.json` existiert. Alle 9 Klassenminima sind identisch mit dem exakten Pool. Das Feld `status: FAIL` bezieht sich auf die Boxsumme und ist bei Pool-Minima bedeutungslos.
4. **Unabhängige Reviews** von Variante B (Bibliotheksgewichte MT23/TT14) und FOUR-TILT-Blättern stehen aus.
5. **Schritt 2c** vorbereiten (§1).
6. **Baumgröße laut PERF_REPORT §5:** einige Tausend bis wenige Zehntausend Knoten je Familie, also Tage bis wenige Wochen bei jetziger Leistung.
7. **Nachtrag 13:** Die Satzvektoren MT23/TT14 laufen jetzt an jedem Knoten. Die Wirkung in den Cloud-Familien steht noch aus: Anteil `excluded_lib` mit `lib` = MT23/TT14 und exakte Bestätigung durch den Zertifikatslauf prüfen.
8. **Fortsetzungspunkt:** `sync_loop.sh` pusht alle 20 min `steps/js_offload/<familie>/` (root.json, events.jsonl, lib/). Ein anderer Rechner startet `tbnb.py` auf einer Kopie davon und setzt exakt dort fort. Verloren gehen nur die Knoten, die seit dem letzten Push gerechnet wurden, höchstens 20 min. Nicht enthalten sind `rows/` (Warmstart, nur Tempo) und `cert/` (daraus deterministisch neu gebaut).
9. **Nach einem Container-Neustart:** `start_all.sh` startet alle Cloud-Prozesse neu (Suchströme mit `COARSE_FAR=100`, `cert_loop2`, `sync_loop`, Import mit `JS_RUN=0`). Laufen die Suchläufe noch, tut es nichts. Neustarts kamen am 29./30.09. mehrmals pro Stunde vor.
