# O1 – L3-Tal: die letzten 203 Gradzellen

## Aufgabe und Zweck

Der offene L3-Taschentyp (Fenster 0,1°, Neigungen (θ, γ) = (φ6, φ5) ∈ [10°, 80°]²) ist in g4b auf 4 697 der 4 900 Gradzellen
bewiesen (Satz B-far-bis: Bisektor-Motor, C++-Prüfer, Negativkontrollen). Offen sind 203 Zellen des H_L3-Tals
(FLOAT-Marge 0,0029–0,0063); der Fernlauf hat sie wegen einer Frist nie versucht.
Dieses Paket rechnet genau diese 203 Zellen mit g4bs unverändertem Motor. Schließen alle, ist der L3-Typ für **alle** Neigungen
in [10°, 80°]² bei Fenster 0,1° ausgeschlossen. Der Prüfer bestätigt das dann in einem einzigen Lauf im Vollmodus über alle
4 900 Zellen (g4bs 4 697 Zertifikate liegen unter `data/`). Eine offen bleibende Zelle ist eine echte Information: melden, nicht umgehen.

Zellen: `cells/valley_203.txt` (Format `k:l`, θ ∈ [10+k, 11+k]°, γ ∈ [10+l, 11+l]°); Tabelle und Herkunft in `cells/valley_203.md`.

## Verfahren (fest, nicht ändern)

Jede Wurzel hat Fenster 1/10° (`G4B_W=1/10`) und g4bs Ziel U_HI + 2·10⁻⁵.

| Stufe | Wurzel | Motor (`code/s42l3bf`, byte-identisch zu g4b) | Knotendeckel |
|---|---|---|---|
| L1 | 1°-Zelle × volle Fensterbox | `far_l3bf.py … 10 10 1 70 70 --cells k:l` | 20 000 |
| L2 | nur wenn L1 gedeckelt: die 4 Halbgradzellen | `far_l3bf.py … 10 10 1/2 140 140` | 10 000 je Wurzel |
| L3 | nur für gedeckelte Halbzellen: je 4 Viertelzellen × 32 Rahmen-Orthanten (lokale Variante, von g4b mit 107–127 CPU-s je Viertelzelle gemessen) | `bb_l3bf.py … t0 g0 1/4` | 3 000 je Orthanten-Wurzel |

Ist eine Zelle auch in L3 gedeckelt (oder meldet eine Wurzel `below`), gilt sie als **OPEN**; es gibt keine vierte Stufe.
Das Zertifikat einer verfeinerten Zelle wird zu einer 1°-Zeile zusammengesetzt: leere Teilungsknoten, dann die Teilbäume.
g4bs unveränderter Fernprüfer leitet alle Boxen selbst her und prüft jeden Knoten erneut (Einzelheiten in `CHANGES.md`).

## Voraussetzungen

- Linux (glibc ≥ 2.28, z. B. Ubuntu ≥ 20.04, Debian ≥ 10, RHEL/Rocky ≥ 8) oder macOS; x86_64 oder arm64.
- **Python ≥ 3.12**, empfohlen 3.14. Die Versionen sind aus der Projekt-venv (3.14.6) gepinnt. Python 3.11 geht nicht, weil es für numpy 2.5.3 keine Wheels gibt.
- C++17-Compiler (`clang++` oder `g++`); `python3-venv`; Netz nur für `pip` in `setup.sh`.
- RAM: etwa 2 GB je Worker genügen reichlich.

## Befehle

```bash
bash setup.sh 2>&1 | tee setup.out           # venv ./venv, gepinnte Pakete, Prüfer bauen, Versionen ausgeben
bash SMOKE_TEST.sh 2>&1 | tee smoke.out      # ≈ 2 CPU-min; letzte Zeile muss "SMOKE TEST PASSED" sein
nohup bash run.sh start > run.out 2>&1 &     # Produktionslauf; Worker = Kerne − 1, sonst: bash run.sh start -j 60
bash run.sh status                           # Fortschritt, verbrauchte CPU, ETA, OPEN-Zellen
bash check.sh 2>&1 | tee check.out           # nach dem Lauf: Zusammenführen, Prüfer, Negativkontrollen → work/results/
```

- **Fortsetzen** nach Absturz oder Neustart: `bash run.sh start` erneut. Fertige Jobs werden übersprungen; begonnene Jobs werden neu gestartet, fertige Wurzeln darin bleiben erhalten.
- **Anhalten:** `touch work/STOP` (laufende Jobs laufen zu Ende) oder `kill -TERM <Runner-PID>` (PID steht in `work/runner.json`; Jobs werden abgebrochen und später neu gestartet).
- **Erlaubte Parameter:** nur `-j N` und `--nice N` für `run.sh start`, `-j N` für `check.sh`, sowie die Umgebungsvariablen `PYTHON`/`CXX` beim Setup.
  Knotendeckel, Stufen, Zellliste und Compiler-Flags bleiben unverändert.

## Erwarteter Aufwand

- g4b-Plan mit reinen Viertelgrad-Wurzeln: 3 248 Viertelzellen × 107–127 CPU-s ≈ **110 CPU-h**, auf 60 Kernen **≈ 2 h**.
- Das adaptive Verfahren braucht voraussichtlich deutlich weniger. Die Hochrechnung aus g4bs Fernlauf ergibt ≈ 10–50 CPU-h (VERMUTUNG).
  Im schlimmsten Fall, wenn jede Zelle bis L3 geht, sind es ≈ 150 CPU-h, also ≈ 2,5 h auf 60 Kernen.
- `check.sh`: Prüfer parallel. Erwartet sind Minuten, im schlimmsten Fall ≈ 12 CPU-h. Der Vollmodus-Lauf über 4 900 Zellen ist einfädig und dauert entsprechend länger.

## Rückgabe

Den Ordner `work/results/` nach `results/O1-l3-valley/` auf Branch **`solo/offload-results`** von
`github.com/lucasterix/17squares` committen und pushen. Er enthält:

- `RESULT.json`: geschlossene Zellen je Stufe, OPEN-Zellen, Knoten- und CPU-Statistik, Exitcodes der Prüfer, Negativkontrollen, SHA-256 aller Zertifikate, Plattform, Kerne, Python-, Paket- und Compiler-Versionen;
- `SHA256SUMS`;
- `logs/`: Runner, alle Job-Logs, Prüfer-Ausgaben;
- `certs/`: Zellzertifikate und rohe Job-Zertifikate, gzip-komprimiert.

Dazu kommen `setup.out`, `smoke.out`, `run.out` und `check.out`.
Nichts veröffentlichen, nichts nach außen schicken, **`main` nie anfassen**.
Die Deutung macht die Lead-Sitzung; sie prüft jedes Zertifikat auf dem Mac nach.
