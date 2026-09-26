# HANDOFF for the next planning round (Phase 1 closed 26 Sep 2026, about 03:30)

**Rolle.** Claude ist der alleinige Mathematiker für s₁₇ (lucasterix/17squares) und arbeitet ohne Teams.

**Repo.** Das Repo `/Users/lucas/Documents/ChatGPT/maths/17squares` ist nur lesbar. Commits gibt es nur mit Freigabe des Nutzers.

**Arbeitsbereich.** `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/` (unten mit WS abgekürzt).

## 1. Zuerst lesen, in dieser Reihenfolge

1. `WS/phase1/BERICHT_2026-09-26.md`: Abschlussbericht Phase 1 für die Stränge A, B und C, mit Status-Labels und nächsten Schritten.
2. `WS/phase1/A/LOCAL_E1_ASSEMBLED.md`: der zusammengesetzte LOCAL-E1-Satz mit der Quelle jedes Bausteins.
3. `WS/BERICHT_2026-09-25.md`: Bewertung des lucasterix-Repos und ursprüngliches Beweisprogramm, als Hintergrund.
4. Bei Bedarf die Einzelergebnisse in `WS/phase1/results/<label>.md` bzw. `.json`:
   - Strang A: `a1b-chartBprime`, `a2-radius`, `a3-independent-checker`, `a4-lemmas`, `a4b-slot-exact`, `a5-adversarial-review`;
   - Strang B: `b1-chain-lemma`, `b2-chain-census`, `b3-max-tilt`, `rev-b3-pocket`, `b4-forcing`, `rev-b1-b4-chain-forcing`, `b5-counting-hypothesis`;
   - Strang C: `c1-blind-search`.

## 2. Stand in Kürze

- **LOCAL-E1 ist fertig und von A3 und A5 geprüft.**
  - Jede Packung mit Seite ≤ U, deren 13 Kernquadrate in Chart-Distanz ≤ 1/100 von E1 oder einem D4-Bild liegen, gehört zur E1-Familie.
  - Für echte Packungen gilt L − U > 0,006741·δ für δ ≤ 1/125.
  - Der Beweis ist menschlich, modulo exakter Rechnungen: Nullkegel in Karte B′, Bootstrap-Radius, SAT-Gültigkeit 0,017, SLOT bis 0,01.
  - **Offene Reparaturen (nur Dokumentation):**
    - `A/a4-lemmas/local_e1.tex` ist veraltet und muss aus `LOCAL_E1_ASSEMBLED.md` neu geschrieben werden.
    - Lemma 2.3 gilt nur für ρ ≤ 1/30.
    - Der Wachstumsfaktor ist 0,006741, also knapp unter c/2. „Exakt c/2“ bleibt VERMUTUNG.
- **Strang B.**
  - Das Schichtketten-Lemma ist bewiesen.
  - U ist exakt die Schließbedingung der Tasche: Res_w = −16t²(t−1)⁴(t+1)⁴·P_t.
  - Taschen-Satz (E1-Typ, alle Blockwinkel): VERIFIZIERT-EXAKT, mit drei Implementierungen.
    - Voraussetzungen: exakt achsparalleler Rahmen, gemeinsamer Blockwinkel einschließlich Quadrat 5, E1s Trennlinien.
    - Im nicht-straffen Fall bleibt das Fenster (0,45; 0,65) rad offen.
  - Burns-Wort: menschlich bewiesen.
  - Geschlossene Wortschranken für Cantrell (ein Winkel) und L3 (zwei Winkel).
  - Level-0-Ketten mit allgemeinen Richtungen unterbieten die Margen aller Becken unter U + 0,005 (FLOAT). B4s „Level 0 tot“ ist widerlegt.
  - **Kernproblem:** die globale Überdeckung, also die Typ-Erzwingung.
- **Strang C.** Die blinde Suche findet E1 mit p ≈ 0,13 pro Kette. Alle Endpunkte unter 4,70 sind E1 oder Burns. Nichts liegt unter U.

## 3. Was noch läuft: Kampagne C, Phase c

Phase c läuft seit dem 26.09. um 03:28, mit Freigabe des Nutzers: „C auf allen Kernen … ~12 Stunden“.

- **Worker.** 9 Worker mit `nohup` und nice 10, unabhängig von jeder Chat-Sitzung.
  - camp17b w0–w3: Fortsetzung von Phase b.
  - camp17c w0–w4: neu, seedbase 3000000.
  - Engine mix3 und die 4 Startmodi sind unverändert.
- **Budget.** Harte Grenze 200 CPU-h insgesamt, per `C1_BUDGET_H=200` in `C/code/start_campaign_all.sh`. Die Worker stoppen sich selbst.
  - Beim Start von Phase c waren 16,98 CPU-h verbraucht.
  - Bei 9 Workern ist die Grenze nach etwa 20 h Wandzeit erreicht.
- **Schlafverhinderung.** `caffeinate -i`, gebunden an `C/code/keepawake.sh`; die PIDs stehen in `C/logs/keepawake.pid` und `C/logs/caffeinate.pid`. Beides endet automatisch, wenn alle Worker fertig sind. Ein zugeklappter Laptop im Akkubetrieb kann trotzdem schlafen.
- **Status.** `WS/phase1/C/STATUS.md`, `WS/phase1/C/BUDGET.md`, oder `bash WS/phase1/C/code/monitor.sh` mit E1-Trefferraten je Engine und Modus.
- **Steuerung.**
  - Stoppen: `touch WS/phase1/C/STOP`. Das hält alle Worker vor der nächsten Kette an.
  - Fortsetzen: STOP löschen, dann `WS/phase1/C/code/start_campaign_all.sh`. Fertige Seeds werden übersprungen.
- **Alarm.** `WS/phase1/ALERT_CANDIDATE_BELOW_U.md` erscheint mit exakter Zulassung und automatischem STOP, sobald eine Float-zulässige Seite unter U − 10⁻⁹ auftaucht. **Dann sofort melden.**
- **Nach dem Ende.**
  - Pfadpunkte polieren: `C/code/pathpolish.py --skipnear 4.6755301,4.6776483 runs/camp17*_path.jsonl`.
  - Katalog vergleichen: `C/code/compare_catalogue.py`.
  - Manifest aktualisieren: `C/code/manifest.py`.
  - Aussagekraft auswerten: p₁₇, Anzahl der E1-Treffer, Entdeckungsschranke.

Nichts anderes läuft. Die Checkpoint-Schleife ist beendet (`phase1/checkpoints/STOP`), und es gibt keine offenen Workflows.

## 4. Vorschlag für die nächste Planungsrunde

Details stehen im Bericht, Abschnitt 5.

1. **Taschen-Satz verallgemeinern:**
   - Rahmen-Neigungen, über Monotonie der Stützfunktionen bündiger Wandquadrate, gekoppelt an LOCAL-E1;
   - getrennte Winkel für 13 und 4; Quadrat 5 braucht dafür Quadrat 4 im Modell;
   - das nicht-straffe Fenster (0,45; 0,65) rad schließen.
2. **Wort-Endspiel vervollständigen:** MAX-TILT für Burns (Winkel nicht exakt), M2, L3 (zwei Winkel) und Cantrell, jeweils mit den Verlusttermen aus B1 statt exakter Winkelmuster.
3. **Globale Überdeckung (Kernproblem):**
   - Pilot für einen Baum, der über Wörter verzweigt und an jedem Knoten positionelle Erzwingung (B4, Satz 3.4), bedingtes Counting (B5, Flügel-Kapazität) und Kettenschnitte (B1) kombiniert.
   - Zuerst den Bereich zwischen den Wörtern mit Marge ≥ 0,002 bepreisen.
   - Kalibrierung an n = 11 in Betracht ziehen (jlevys Stufe-0-Box).
4. **LOCAL-E1 abschließen:** tex neu schreiben; optional einen zweiten fremden Prüfer schreiben; den Radius Richtung Burns-Niveau erweitern (semi-globale Box). Lean später.
5. **Auswertung von Kampagne C** nach ihrem Ende, siehe oben.

## 5. Arbeitsregeln (bewährt, beibehalten)

- **Speicherorte.** Nur persistente Ordner unter `WS/…`, nie `/private/tmp`, denn ein Reboot hat einmal alles gelöscht.
- **Nachvollziehbarkeit.** Zeugen immer mit SHA-256 speichern; `STATE.md` pro Agent führen.
- **Checkpoints.** `WS/tools/checkpoint.py --out <dir> <run-ids>` schreibt Ergebnisse und Fortschritts-Digests. Eine Vorlage für eine 5-Minuten-Schleife liegt unter `WS/phase1/tools/checkpoint_loop.sh`, liest `RUNS.txt` und stoppt bei `checkpoints/STOP`.
- **Warten.** Agenten blockieren nie länger als 8 Minuten; wer länger wartet, wird als hängend abgebrochen und neu gestartet. Jeder Agent bekommt ein Wandzeit-Budget.
- **Threads.** OMP, OPENBLAS, NUMBA und HiGHS auf 2 begrenzen. Der Rechner hat 10 Kerne, und **9 sind gerade durch C belegt**. Neue Rechnungen deshalb klein halten oder C vorher mit `touch C/STOP` pausieren.
- **Labels.** BEWIESEN, VERIFIZIERT-EXAKT, FLOAT, VERMUTUNG, WIDERLEGT, OFFEN. Float ist nie eine Schranke. Exakte Behauptungen brauchen einen unabhängigen Prüfer in zweiter Sprache oder separatem Code, dazu ganzzahlige Zählungen, Exit-Codes und Negativkontrollen.
- **Adversariale Reviews lohnen sich nachweislich.** Sie fanden in Phase 1 fünf echte Fehler:
  - Ecken-Regalzeilen;
  - die Lücke in der D4-Zuordnung;
  - den Modus des B3-Prüfers;
  - die falsche Annahme zu Quadrat 5;
  - B4s „Level 0 tot“.

  Jede Behauptung auf BEWIESEN- oder EXAKT-Niveau bekommt deshalb ein Review, das ausdrücklich widerlegen soll.
- **Workflow-Resume.** Ändert man einen Prompt, laufen alle späteren Agenten neu, weil der Cache nur für das unveränderte Präfix greift. Für geänderte Aufgaben einen neuen Workflow starten. Fertige Ergebnisse können Agenten von der Platte lesen.
- **Gedächtnis.** Den Ordner `WS/` als Wahrheit behandeln; die Gedächtnisnotizen sind nur Zeiger.
- **Python.** `WS/phase1/venv/bin/python` (numpy, scipy, mpmath, sympy, python-flint 0.9, highspy, gmpy2, numba). Node: `/opt/homebrew/bin/node`.
- **Git.** Nur über `export PATH="/Library/Developer/CommandLineTools/usr/bin:$PATH"`.
- **Rückfragen.** Vor Rechnungen über etwa 50 CPU-h außerhalb von C oder bei einem Kandidaten unter U: erst fragen bzw. melden.
