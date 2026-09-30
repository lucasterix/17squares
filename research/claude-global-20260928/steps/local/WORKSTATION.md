# Workstation (Windows + WSL2): gebundene Familien f=8, c=4,3,2,1

Aufteilung nach CLOUD_DECISION.md Nachtrag 2: **Mac = Familien f=10**, **Workstation = Familien f=8** (je c=4,2 und c=3,1 als zwei Ströme).
Worker pro Strom: `NP` (Standard: (physische Kerne − 1)/2, beim Ryzen 7 also 3).
Ergebnisse der Workstation: Branch `local-results-ws`.

## 1. Windows vorbereiten (PowerShell als Administrator)
```
wsl --install -d Ubuntu
powercfg /change standby-timeout-ac 0
powercfg /change hibernate-timeout-ac 0
```
Neu starten, Ubuntu öffnet sich, Benutzername + Passwort anlegen.

## 2. In Ubuntu
```
sudo apt update && sudo apt install -y git python3-venv python3-pip
git config --global credential.helper store
mkdir -p ~/s17 && cd ~/s17
git clone -b local-results https://github.com/lucasterix/17squares.git
#   (Benutzername: GitHub-Name, Passwort: Personal Access Token mit repo-Rechten)
git clone https://github.com/Kleddamag/17-squares-certified-bound.git kleddamag
git -C kleddamag checkout 57519bb
cd 17squares/research/claude-global-20260928/steps/local
nohup ./ws_run.sh > ws_wrapper.log 2>&1 &
```

## 3. Kontrolle
Live-Anzeige (aktualisiert alle 30 s, Strg+C beendet nur die Anzeige):
```
cd ~/s17/17squares/research/claude-global-20260928/steps/local
./status.sh
```
Einzelne Logs:
```
cat ws_wrapper.log              # Start/Ende
tail -2 log_cd4_u8_*.txt        # Fortschritt je Muster
cat auto_prune_ws.log push_watch_ws.log
```
Das Ubuntu-Fenster offen lassen (sonst kann Windows die WSL-VM anhalten), PC am Strom, kein Ruhezustand.

## 4. Stand 30.09.2026 (~12 Uhr MESZ) und Fortsetzen auf einem anderen Rechner

**Code:** Branch `local-results-ws` = `local-results` (v2_perf + bugfix1, Nachträge 1–14, M1–M3) + f8-Daten.
Der erste f8-Lauf (29.09. 10:52 – 30.09. 02:51, Windows heruntergefahren) lief noch mit Code-Stand Nachtrag 3 (Kettenfehler).
Vor dem Neustart am 30.09. erledigt:
- `prune_thm.py`: f8_c3 16 oberste Satzblatt-Knoten (327 Ergebnisse), f8_c4 5 (111 Ergebnisse).
- Kettenköpfe (`chainfix_heads.py`) auf Kopien mit `head_eval.py` ausgewertet, geschlossene mit `prune_subtree.py` zurückgesetzt:

| Familie | Kopf | alter Teilbaum | neu (v2_perf + bugfix1) | Aktion |
|---|---|---|---|---|
| f8_c3 | r.1.8.8.8 | 210 offen, 71,5 CPU-h | 'q', Kind excluded_lp M = 7,788 < 8 (35 s) | gestutzt |
| f8_c3 | r.1.7.2.7.7 | 29 offen | excluded_lp M = 6,540 < 7 (28 s) | gestutzt |
| f8_c4 | r.0.7.1.7.7 | 141 offen, 65,3 CPU-h | 'q', Kind excluded_lp M = 6,716 < 7 (40 s) | gestutzt |
| f8_c4 | r.0.7.2.7.7 | 104 offen | excluded_lp M = 6,374 < 7 (22 s) | gestutzt |
| f8_c4 | r.0.8.8.8 | 98 offen | 'q', Kind excluded_lp M = 7,990 < 8 (52 s) | gestutzt |
| f8_c3 | r.1.8.8.6 | 30 offen, 0,4 CPU-h | 'q', Kind teilt (M = 6,066) | bleibt |
| f8_c3 | r.1.8.8.7 | 57 offen, 0,7 CPU-h | nicht fertig ausgewertet | bleibt |

Sicherungen: `tbnb_f8_c*/events.jsonl.bak_thm_*`, `.bak_prune_*` (lokal, nicht im Repo).

**Laufend:** `ws_run.sh` pusht jetzt zusätzlich alle 2 h einen Sicherungsstand (`BACKUP_EVERY`) nach `local-results-ws`
(root.json, events.jsonl, lib/*.npy, mincache, Logs). `rows/` wird nicht gebraucht.

**Fortsetzen auf einem anderen Rechner** (Linux/WSL2, Schritte 1–2 oben, aber):
```
git clone -b local-results-ws https://github.com/lucasterix/17squares.git
git clone https://github.com/Kleddamag/17-squares-certified-bound.git kleddamag && git -C kleddamag checkout 57519bb
cd 17squares/research/claude-global-20260928/steps/local
./ws_start.sh &          # Dashboard + ws_run.sh; setzt aus events.jsonl fort
```
Den alten Rechner vorher stoppen (`pkill -f ws_run.sh; pkill -f tbnb_queue_local.sh; pkill -f tbnb.py`), sonst rechnen zwei.
Nicht ausführen: `prune_it0.py` (M3), `git reset --hard`, `git clean`.

**Autostart (Windows):** Aufgabe „S17 Workstation“ (Aufgabenplanung, bei Anmeldung) startet
`wsl.exe -d Ubuntu --exec …/steps/local/ws_start.sh`. Das Skript bleibt aktiv, solange gerechnet wird, und hält damit WSL wach.

**Dashboard:** http://localhost:8717 (`dashboard/server.py`, nur lesend; Verlauf in `~/s17/dash_history.jsonl`).

## 5. Übernahme M6 (Spaltengenerierung, 30.09. ~18 Uhr MESZ)

`local-results` mit CG (ea119059) eingemergt. `ws_run.sh` setzt jetzt `CG_ROUNDS=1 CG_GAP=0.12 CG_GAP_MIN=-0.01`
(das Commit von local-results hatte CG für die Workstation nicht eingeschaltet) und pusht `lib/*.cg.json` mit.
Kein f9_c4-artiger Ausreißer in f8 (f8_c4: 130 offen, Tiefe ≤ 19, 42/230 Teilungen entartet). Entartete Köpfe mit CG
auf Kopien ausgewertet (`head_eval.py`), alle schließen, mit `prune_subtree.py` zurückgesetzt:

| Familie | Kopf | alter Teilbaum | mit CG |
|---|---|---|---|
| f8_c4 | r.0.7.2.7.0.4.6.3.2 | 73 Knoten, 32 offen | excluded, M0 = 4,000 → M = 3,880 < 4 |
| f8_c4 | r.0.7.2.7.0.4.6.3.3 | 31 Knoten, 6 offen | excluded, M = 3,879 < 4 |
| f8_c4 | r.0.7.2.7.0.4.6.3.4 | 40 Knoten, 3 offen | excluded, M = 3,785 < 4 |
| f8_c3 | r.1.7.2.7.1.4.5.3.2 | 129 Knoten, 4 offen | excluded, M0 = 3,000 → M = 2,913 < 3 |

CG-Blätter gelten bis zum Review der CG-Prüfer als vorläufig (M6).
