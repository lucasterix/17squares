# Lokaler Worker: Rahmenmuster f = 10 und f = 8

Dieses Verzeichnis ist ein eigenständiger Schnappschuss des Codes aus `scratchpad/charge`. Dazu kommen die Warmstart-Daten.

Die Cloud rechnet f = 10 und f = 8 **nicht**: Ihr Driver überspringt diese Muster über `skip_tags.txt`. Der Bereich lässt sich anpassen, siehe unten.

## Voraussetzungen

1. **Python 3.11+** mit `numpy`, `numba`, `scipy`, `highspy` sowie **Node ≥ 18** für die JS-Nachrechnung.
2. **Kleddamag-Repository** in der gepinnten Version:
   ```
   git clone https://github.com/Kleddamag/17-squares-certified-bound.git kleddamag
   git -C kleddamag checkout 57519bb     # "Publish verified bound s(17) > 4.66001"
   sha256sum kleddamag/bounds/4.66001/certificate.json
   # muss 280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5 ergeben
   export KLEDDAMAG_SRC=$PWD/kleddamag/bounds/4.66001/global_src
   ```
   Alle Prüfer brechen ab, wenn der Hash nicht stimmt.

## Lauf

> **Stand 28.09., ~17:30: Bitte zuerst `CLOUD_DECISION.md` lesen.** Kurz: `capped_lp.py` aktualisieren; lokal nur noch Muster mit mindestens einer Ecke (`cover_driver4.py 4 10,8 4 1`) und `CHECK_SAFETY=1e-4` setzen; für u10_none_0334 genau ein gezielter Nachlauf. Die Muster ohne Ecke übernimmt die Cloud mit gebundenen Profilen und symmetrischen Aufteilungen.


Arbeitsverzeichnis ist dieses Verzeichnis. `NPAR` ist die Zahl paralleler Muster, etwa Kerne − 1.

```
export KEEP=keep_orbits_v1.pkl
python3 -u cover_driver4.py NPAR 10,8 4 0 > log_cover_local.txt 2>&1
```

- **Anderer Bereich:** z. B. `10` oder `9,8` angeben. Bitte im Branch `local-results` notieren, damit die Cloud den Bereich nicht doppelt rechnet.
- **Was der Driver tut:**
  - Er nimmt bereits vorhandene Pools (`u*_ucert_pool.json`) auf und überspringt die davon abgedeckten Muster (f=10: 65 von 76 offen, f=8: 100 von 103 offen).
  - Für jedes offene Muster rechnet er `run_untied_cert6.py`. Das ist ein gedeckeltes LP mit Innere-Punkte-Löser und Warmstart aus `u*_rows.pkl` und `probe_e1pattern_fine.pkl` samt D4-Bildern.
  - Nach dem numerischen Ausschluss folgen das exakte Zertifikat und `exact_pool.py`.
- **Zustand:** Er liegt in `cover4_state_10_8.json`, der Lauf ist wiederaufnehmbar. Muster ohne Ausschluss erscheinen dort unter `failed`.
- **Hinweis:** Das gedeckelte LP nutzt standardmäßig den IPM (`LP_SOLVER=ipm`). Ein Muster braucht grob 0,5–2 CPU-Stunden plus 20–60 Minuten für den exakten Pool.

## Rückgabe (Branch `local-results`)

Je ausgeschlossenem Muster `<tag>`:
- `<tag>.json`, `<tag>_ucert.json`, `<tag>_ucert_pool.json`, `log_cd4_<tag>.txt`;
- `<tag>_rows.pkl` (optional, für Warmstarts);
- `cover4_state_*.json` für die Liste der nicht ausgeschlossenen Muster.

Die Cloud übernimmt **nichts ungeprüft**. Sie rechnet für jedes Zertifikat neu:
1. `python3 exact_pool.py <tag>_ucert.json` (exakt, Python);
2. `./js_pool_check.sh <tag>_ucert.json` (unabhängiger JS-Kern, alle 9 Poolminima);
3. `python3 verify_coverage.py 5 11 '[[["BL","BR","TL","TR"],[1,2,2,2]]]' *_verify.json *_ucert_pool.json`.

Erst danach zählt ein Muster als abgedeckt. Lokale Pooldateien werden dabei durch die in der Cloud neu berechneten ersetzt.
