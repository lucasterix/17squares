# Workstation (Windows + WSL2): f=8-Muster mit Ecken

Aufteilung: **Mac = f=10**, **Workstation = f=8** (87 Muster mit ≥ 1 Ecke). Der Mac überspringt f=8 per `skip_tags.txt` (nur lokal, nicht im Repo).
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
