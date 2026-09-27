# SMOKE_LOCAL: Smoke-Test und Setup-Test auf dem Mac (27.09.2026)

Maschine: Apple M5, 10 Kerne, 16 GB RAM, macOS 26.6.2, Last 31–35 durch andere Agenten, deshalb Wandzeit ≈ 2 × CPU-Zeit.
Alles lief unter `nice -n 10`, geschrieben wurde nur im Paketordner.

## 1. SMOKE_TEST.sh mit der Projekt-venv (`phase1/venv`, Python 3.14.6)

```bash
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python /usr/bin/time -p nice -n 10 bash SMOKE_TEST.sh
```

- **Exitcode 0.** Die letzte Zeile lautet `SMOKE TEST PASSED`.
- Wandzeit 106 s, CPU 65,9 s (user 62,59 s + sys 3,29 s, inklusive Kindprozesse). Das ist der Lauf mit dem ausgelieferten Code; zwei frühere Läufe ergaben dieselben Knotenzahlen und Urteile.
- Versionen: numpy 2.5.3, highspy 1.15.1, python-flint 0.9.0, mpmath 1.3.0.
- Compiler: Apple clang 21.0.0 (clang-2100.3.34.2), Flags `-std=c++17 -O2 -ffp-contract=off`.
- Der gebaute Fernprüfer ist **bitgleich mit g4bs Binärdatei** `checker/check_l3_bf_far` (SHA-256 `415d8d8a1ec853d43c0ae461aeada1f6cbd1847d39a4938140b3e2b97eecc8a2`).

### Teil A: zwei Talzellen, nur Stufe 1, Deckel 2 000

| Zelle | FLOAT-Marge | Status L1 | Knoten | CPU | Prüfer (`--partial`) | Mindestmarge über Prüferziel |
|---|---|---|---|---|---|---|
| 42:33 (θ [52,53], γ [43,44]) | 0,0063074 | ok | 1 411 | 16,4 s | Exit 0, 706 Knotenzertifikate, 0 fehlgeschlagen | 2,452·10⁻³ |
| 45:28 (θ [55,56], γ [38,39]) | 0,0063070 | ok | 1 233 | 13,9 s | Exit 0, 617 Knotenzertifikate, 0 fehlgeschlagen | 2,833·10⁻³ |

- Die Knotenzahlen sind deterministisch und in allen lokalen Läufen gleich (1 233 und 1 411).
- `nc_far2.py` (Eingabe beide Zellen, hard pair 38:24) endet mit **EXIT 0**:
  - das Original wird angenommen;
  - NC1 (Ziel 4,686016…), NC2, NC3m, NC4, NC5 und NC7 werden abgelehnt;
  - NC6 wird angenommen (informativ, wie in g4b).
- `nc_bf.py` wird übersprungen, weil es keine Stufe-3-Wurzeln gibt.
- Der Prüfer brauchte 2,8 CPU-s.

### Teil B: Kompositions-Selbsttest, Zelle 39:37 (außerhalb des Tals), Deckel L1 60 / L2 40 / L3 3 000

- L1 ist bei 61 Knoten gedeckelt.
- Die Halbzellen h_078_074 (39 Knoten), h_078_075 (31) und h_079_075 (31) sind ok; h_079_074 ist bei 41 Knoten gedeckelt.
- Deren vier Viertelzellen q_158_148 … q_159_149 sind ok, je 32 Orthanten-Wurzeln und 96 Knoten.
- Die Zelle ist in Stufe 3 **geschlossen** (gemischt L2/L3).
- Das zusammengesetzte 1°-Zertifikat hat 615 Einträge, 308 Knotenzertifikate und Mindestmarge 4,194·10⁻³. Der unveränderte Fernprüfer gibt Exit 0.
- Der lokale Prüfer (Domäne per `-D`, `--partial`) gibt auf allen vier rohen Viertelzell-Dateien Exit 0.
- `nc_far2.py` endet mit EXIT 0: NC1, NC2, NC3m, NC4, NC5 und NC7 abgelehnt, NC6 informativ.
- `nc_bf.py` (Viertelzelle q_158_148, Vollmodus) liefert Exit 1, und zwar nur wegen NC1:
  - Das feste Ziel 4,6790 liegt hier unter min H_L3 = 4,685595 und ist deshalb keine falsche Aussage.
  - Der Ersatz NC1q (Ziel 4,686095) wird **abgelehnt**.
  - NC2 bis NC8 werden abgelehnt, NC9 ist informativ.
  - Bewertung: alle Kontrollen verhalten sich richtig (siehe CHANGES.md, Punkt 5).

## 2. Weitere lokale Tests (Entwicklung)

- **Komposition.** Zelle 0:69 wurde in L1, L2 und L3 erzwungen, Zelle 40:41 ebenso (L2 mit mehrknotigen Teilbäumen).
  - Alle zusammengesetzten Zeilen bestehen den unveränderten Fernprüfer.
  - Die rohen L3-Wurzeln bestehen den lokalen Prüfer im Vollmodus (512 Wurzeln, ALL VERIFIED, gleiche Mindestmarge wie das Kompositum).
  - Vertauschte Nachbar-Teilbäume einer leichten Zelle werden ebenfalls angenommen. Das ist korrekt, denn der Prüfer leitet jede Box selbst her. Solidität hängt nur am Prüfer.
- **Abbruch und Fortsetzen.**
  - SIGTERM auf den Runner nach 5 s: Exit 130, der Job wird als unterbrochen protokolliert.
  - Neustart: derselbe Job läuft neu, mit identisch 1 233 Knoten; die CPU beider Läufe wird summiert.
  - Eine L3-Datei wurde nach 10,5 Zeilen abgeschnitten und `done.json` gelöscht. Beim Neustart bleiben 10 Zeilen erhalten, der Motor rechnet die 22 fehlenden Orthanten, das Ergebnis ist 32/32 ok.
- **Reproduktion der Binärdateien.**
  - `clang++ -std=c++17 -O2 -ffp-contract=off` ergibt exakt g4bs `check_l3_bf_far` (415d8d8a…) und `check_l3_bf` (cdc0547d…).
  - Ohne `-std=c++17`, ohne `-ffp-contract=off` oder mit `-O3` ergeben sich andere Binärdateien.

## 3. setup.sh in einer Wegwerf-venv (danach gelöscht)

```bash
PYTHON=/opt/homebrew/bin/python3.14 VENV=$PWD/_devtmp/venv-setuptest PIP_CACHE_DIR=$PWD/_devtmp/pipcache TMPDIR=$PWD/_devtmp/tmp nice -n 10 bash setup.sh
```

- **Exit 0**, Wandzeit 38 s, CPU 11,5 s. Pakete von PyPI: numpy 2.5.3, highspy 1.15.1, python-flint 0.9.0, mpmath 1.3.0.
- Der Motor-Import ist ok (W_DEG 1/10, Ziel 4675550093604551/10¹⁵).
- Der Prüfer ist bitgleich mit g4b (415d8d8a…).
- Die venv, der pip-Cache und TMPDIR lagen im Paketordner und wurden danach gelöscht.

Wheel-Verfügbarkeit der gepinnten Versionen (pip `--dry-run --only-binary=:all:`):

| Plattform | Py 3.11 | Py 3.12 | Py 3.13 | Py 3.14 |
|---|---|---|---|---|
| Linux x86_64, glibc ≥ 2.28 | nein (numpy 2.5.3) | ja | ja | ja |
| Linux aarch64, glibc ≥ 2.28 | nein | ja | ja | ja |
| macOS arm64 | nein | ja | ja | ja |
| macOS x86_64 | – | ja | ja | ja |

Daraus folgt: Python **≥ 3.12**, nicht 3.11+.

## 4. CPU dieser Paket-Sitzung

Etwa 7 CPU-min insgesamt, alles unter `nice -n 10`: Builds, Entwicklungstests, drei Smoke-Läufe à ≈ 66 CPU-s, Setup-Test, pip-Auflösung, Analysen. Die Obergrenze lag bei 15 CPU-min.
