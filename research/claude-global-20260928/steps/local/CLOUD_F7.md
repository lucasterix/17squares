# Separate Cloud-Session: Rahmenzahl f = 7 (gebundene Familien c = 4 … 0)

Stand 29.09.2026. Die Haupt-Cloud-Session rechnet f = 7 **nicht mehr**. Ihre Warteschlange wurde auf f = 6 gekürzt. Diese Session übernimmt alle fünf Familien `tbnb_f7_c4` … `tbnb_f7_c0`.

## Auftrag für die Session

Arbeite im Repo `lucasterix/17squares`, Branch `claude/epic-wozniak-59y8ab`, Verzeichnis `research/claude-global-20260928/steps/local/`. Pushe Ergebnisse **nur** auf den neuen Branch `cloud-f7-results`, niemals auf `main` oder andere Branches, und öffne keinen PR.

### 1. Einrichtung

```
cd research/claude-global-20260928/steps/local
pip install numpy numba scipy highspy        # falls nicht vorhanden; Node >= 18 für JS
git clone https://github.com/Kleddamag/17-squares-certified-bound.git /tmp/kleddamag
git -C /tmp/kleddamag checkout 57519bb
sha256sum /tmp/kleddamag/bounds/4.66001/certificate.json
#  muss 280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5 sein
export KLEDDAMAG_SRC=/tmp/kleddamag/bounds/4.66001/global_src
```

`kleddamag` gehört nicht ins Repo.

### 2. Lauf

`nproc` bestimmt die Zahl der Ströme. Bei 4 Kernen:

```
nohup ./tbnb_queue_local.sh 1 7:4 7:2 7:0 >/dev/null 2>&1 &
nohup ./tbnb_queue_local.sh 1 7:3 7:1     >/dev/null 2>&1 &
```

Der Lauf ist wiederaufnehmbar. Bei einem Neustart des Containers dieselben Befehle erneut ausführen; `events.jsonl` wird fortgesetzt.

- **Code-Stand:** `capped_lp.py` begrenzt jede LP-Lösung zeitlich, zuerst mit Simplex (`LP_TLIM`, 1200 s), danach mit IPM (`LP_TLIM2`, 2400 s). Endet ein Knoten-LP nicht, wird der Knoten geometrisch geteilt (`lp_timeout`). Das kostet nur Rechenzeit, nie Gültigkeit.
- **Fortschritt:** Mit `python3 ../code/tbnb_stats.py tbnb_f7_c4/` den Stand prüfen. Ein Knoten braucht grob 2–30 min; tiefe Äste mit LP-Wert knapp über dem Bedarf sind normal.
- **Überwachung:** Auf `Traceback`, ` d=<n> error ` und `END tbnb_` in den Logs achten. Fehlerknoten zählen **nicht** als ausgeschlossen. Nach einer Korrektur die Fehlerzeilen (`"status": "error"`) aus `events.jsonl` entfernen und neu starten. Vorher eine Sicherungskopie anlegen.

### 3. Eigene Prüfung (während/nach dem Lauf)

```
python3 tbnb_certify.py tbnb_f7_c4 --verify --partial   # während des Laufs
python3 tbnb_certify.py tbnb_f7_c4 --verify --js         # nach STOP mit open 0
```

`tbnb_certify.py` prüft Folgendes:
- Es spielt den Baum exakt nach.
- Es prüft die Fallregel und die Eckzonen-Lemma-Ungleichungen.
- Es prüft jedes Blatt exakt mit rationaler Geometrie und dem Kleddamag-Integer-Sweep.
- Mit `JS_SAMPLE` rechnet es zusätzlich eine JS-Stichprobe nach.

Ein Familienbericht zählt erst mit `status: PASS` und `open 0`.

Blätter mit Status `residual` (Knoten zu klein, nicht ausgeschlossen) **nicht** wegdiskutieren. Sie im Bericht auflisten und melden.

### 4. Rückgabe auf Branch `cloud-f7-results`

Je Familie:
- `tbnb_f7_c<c>/root.json`
- `tbnb_f7_c<c>/events.jsonl`
- `tbnb_f7_c<c>/lib/*.npy`
- `tbnb_f7_c<c>/cert/` (Zertifikate und Bericht)

Dazu `log_tbnb_f7_c<c>.txt`, gekürzt auf wenige MB. `rows/` und `mincache*` gehören nicht dazu. Nach jeder abgeschlossenen Familie committen und pushen.

Die Haupt-Session übernimmt nichts ungeprüft. Sie liest `cloud-f7-results` ein und rechnet `tbnb_certify.py --verify` selbst nach, einschließlich JS-Stichprobe. Erst danach kommt `verify_coverage.py 5 11 …`. Danach zählt f = 7 als abgedeckt.

### Regeln

- Keinen Beweis erfinden und keine numerischen Ausschlüsse als exakt melden.
- `python -O` nicht verwenden.
- Keine Credentials und keine großen Logs committen.
- `control/` nicht ändern, Team-Verzeichnisse ebenfalls nicht.
- Kein Force-Push.
