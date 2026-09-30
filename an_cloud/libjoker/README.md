# Saat-Bibliothek und Joker-Replay (Solo-Fork, 30.09.2026, Nutzerpunkte 6 und 5)

Beide Verfahren sind gültigkeitsneutral: Die Blätter sind gewöhnliche `excluded_lib`-Blätter. `tbnb_certify.py` (Stand chainfix_v2) bleibt unverändert; die Vektordateien müssen nur in `lib/` des Laufverzeichnisses liegen bleiben. Details, Messungen und Läufe stehen lokal in `phase2/F/libjoker/RESULT.md`.

**1. Saat-Bibliothek** (`tbnb_seed.diff`, nur `tbnb.py`, 80 Zeilen)
- `SEED_LIBS=<dir>`: Jede Datei wird einmal nach `lib/S.<name>.npy` kopiert. Die Ids sind unveränderlich, sonst bricht der Lauf ab; die Herkunft steht in `seeds.json`.
- Die Saat wird nach Vorfahren und Geschwistern geprüft, vor dem LP. Optional begrenzt `SEED_MAXDEPTH` die Tiefe.
- Messung (NUMERISCH):
  - f6_c0-Blattvektoren schließen in f6_c1/c2/c4 nichts: 0/10, 0/6, 0/192 Ring/Kern-Kinder, 0/55.
  - Flache f6_c4-Blattvektoren schließen 175/372 Ring/Kern-Kinder von f6_c0–c2 (jedes Kind mit ≥ 7 Kernquadraten) und 40/241 offene Ring/Kern-Kinder anderer Familien. `r.0.0` ist ein reines Kernkapazitäts-Zertifikat: höchstens 6 Quadrate in [3/2, T−3/2]².
  - Harte mittlere Kinder und tiefe Knoten trifft kein fester Vektor.
- Test: `test_seed.py` 6× PASS. Ein Mini-Baum (f6_c1, Ring 2 / Kern 9) wird durch `S.f6c4_r.0.0` geschlossen; das unveränderte `tbnb_certify --verify` meldet **PASS**.
- Gewinn klein: f6_c4 ≈ 1,3/53 CPU-h, f7_c4 ≈ 0,1/50, f10 < 1 %. Empfehlung: optional, Saat aus f6_c4 `r.0.0, r.0.5, r.0.6, r.0.10` mit `SEED_MAXDEPTH=3`.

**2. Joker-Replay** (`joker_replay.py BASE_RUNDIR TARGET_RUNDIR [--dry]`)
- Aus einem **fertigen** Basisbaum (f, c) entsteht für die Zielfamilie (f, c+1) ein Gerüst gewöhnlicher tbnb-Ereignisse:
  - Die Zielwurzel ist die `make_tied_roots`-Wurzel; Fallliste und Profil werden geprüft.
  - Es gelten dieselben Teilungen. Ein Seitenquadrat der Basis wird Eckquadrat („Joker“); wo es in der Basis liegt, wählt eine DP je Teilung.
  - Die Blätter werden `excluded_lib` mit dem kopierten Basisvektor `J.<basis>.<lid>`. Übrige Knoten bleiben offen, und `tbnb.py` rechnet dort normal weiter.
- Tests:
  - `test_joker.py` ALL PASS: Replay, Herkunftsbedingung, Negativkontrolle.
  - Das Gerüst läuft durch das unveränderte `tbnb_certify --partial --verify`.
- Übertragungsquoten (je 1 Teilbaum-Stichprobe, NUMERISCH/exakt wie angegeben):

| Paar | Ergebnis |
|---|---|
| c3→c4 | 4/4 Blätter, exakt PASS |
| c0→c1 | Basisteilbaum 3,3 CPU-h → 1 Teilung + 2 Blätter, exakt PASS |
| c2→c3 | 69 Knoten, knappste Blätter exakt PASS |
| c1→c2 | nur 5/21 |
| f6_c0→f6_c1 (echte Wurzeln) | 0/10 |

- Voraussetzung: Die Basis muss fertig sein, bevor die Zielfamilie startet. Die Queues rechnen derzeit c=4 zuerst. Natürliche Kandidaten sind **f11_c2 → f11_c3**, weil f11_c3 wegen der Burns-Schatten ohnehin zuletzt läuft, sowie f=6 in der Reihenfolge c1 → c2 → c3.
- Vorher immer einen `--dry`-Lauf machen. Das Ziel-Laufverzeichnis muss frisch sein; ein bestehender Teilbaum (f11_c3 hat 57 Knoten) wird nicht zusammengeführt.
