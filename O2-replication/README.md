# O2-Replication: die unabhängigen Prüfer aller exakten Ergebnisse auf einer zweiten Plattform

Stand: 27.09.2026, gebaut auf dem Mac der Lead-Sitzung (Apple Silicon, macOS 26, Apple clang 21, rustc 1.98.1,
Node v26.0.0, Python 3.14.6).

## Zweck

Das Paket führt die **unabhängigen Prüfer** der exakten Ergebnisse (Status VERIFIZIERT-EXAKT) des Beweisprogramms für
s₁₇ = U = 4,675530093604550951634 auf einer anderen Plattform erneut aus: anderer Rechner, anderes Betriebssystem, anderer
Compiler, andere libm/BLAS. So fallen Plattform- und Compilerfehler auf, zum Beispiel eine Außenrundung, die der
Compiler wegoptimiert, ein anderer Rundungsmodus oder eine andere Gleitkomma-Kontraktion. Das stärkt die Ergebnisse
für die Veröffentlichung.

Es wird **nichts Neues berechnet**. Das Paket enthält keine Produzentenläufe, keine Suche und keine
Forschungsentscheidung. Jeder Schritt ist ein Prüferaufruf oder ein dokumentierter Kontroll-Harness, genau so, wie er auf
dem Mac lief. Erwartet sind derselbe Exitcode und dieselben Ergebniszeilen.

Zwei Kontroll-Harnesses enthalten Hilfsrechnungen:
- S1.5 `nc_perturb.py` sucht in FLOAT eine zulässige Pose der gestörten Relaxation und prüft, dass der Generator dort
  scheitert.
- g4b `nc_far2.py` berechnet das FLOAT-Ziel seiner Kontrolle NC1.

## Die zehn Punkte

| Nr. | Punkt | Prüfer (Sprache) | Schritte | CPU-h (Mac) | Daten |
|---|---|---|---|---|---|
| 01 | LOCAL-E1 (Radius 1/100, Seitenwachstum) | a2 `check_a2.py` (Python: gmpy2, sympy, mpmath.iv); A3 (Node.js, BigInt); S3.3 (Rust, num-bigint) | 80 | 0,78 | 452 MB |
| 02 | SEMI-E1 bei 3/100 und 17/500 (S1.3) | Prüfer A (python-flint arb), B (reines Python), C (Node.js); STRUT-4 D034/D03: check1, check2 (Python), check3 (Node.js) | 170 | 3,08 | 1105 MB |
| 03 | Taschen-Fenster θ ∈ (0,45; 0,65) (S1.5) | `check_window.py` in zwei Modi (numpy + mpmath.iv); Gültigkeitslemma (arb + mpmath.iv) | 23 | 0,36 | 1 MB |
| 04 | E1 offener Typ (S1.6) | `check_e1v3` (C++17, eigene Außenrundung) auf 6 Gebieten; 28 Negativkontrollen | 7 | 0,24 | 97 MB |
| 05 | Burns: S4.1 h(b) > U, S4.2 offener Typ | `hmin_exact.py` (sympy + arb); S4.2 `check` und `check_w10` (C++17) | 33 | 0,20 | 66 MB |
| 06 | h-Wort / M2 / LOCAL-h (g4a) | `m2_exact.py`; C++-Prüfer Region C und Fenster 0,15°; LOCAL-h (arb + mpmath.iv); Wortzertifikate (mpmath + arb); Region B (arb 16/16, mpmath 5/16) | 57 | 1,85 | 211 MB |
| 07 | L3 und Cantrell (g4b), ohne das offene Tal | 8 C++17-Prüfer (arch, ext22, l3, l3 Bisektor, Fernfamilien) | 16 | 0,74 | 240 MB |
| 08 | Lokale Tabellen (g10) | `check2/check_node.py`, `check_chain.py`, `check_corner2.py` (mpmath.iv) auf allen 448 Zertifikaten | 457 | 1,16 | 274 MB |
| 09 | FOUR-TILT (g2), Klassenzählsätze A–G (g9), CENTRAL-FAR und AOF-count (n3) | Pfad B (S8-Code, numba) + Klassenprüfung; Pfad A; Kombination; Kontrollen | 95 | 6,88 | 11 MB |
| 10 | Kleddamag-Replay 4,640020 (S8) | eigener Pfad A (alle 2048 Intervalle) + Quittungsabgleich, eigener Pfad B (160 Intervalle), Kontrollen | 9 | 0,48 | Download |

Schritte: nur der volle Lauf, ohne die reinen Smoke-Schritte; zusammen 947 Prüferaufrufe, der Smoke-Test umfasst 44. CPU-h: Summe der auf dem Mac gemessenen oder geschätzten
Prüferzeiten pro Punkt (Details in `items/<nr>/RUNTIME.md`, Einzelwerte in `items/<nr>/expected.txt`).

**Nicht enthalten** (siehe GAPS unten): Produzentenläufe, FLOAT-Läufe, das offene L3-/Cantrell-Tal (Paket O1) und alle
Dateien aus jlevys Repository.

## Voraussetzungen

- Linux (x86-64 oder arm64) oder macOS. Der Arbeitspfad darf **keine Leerzeichen** enthalten.
- **Python 3.14** (lokal 3.14.6) mit `venv`. `setup.sh` installiert die gepinnten Pakete aus `requirements.txt`:
  python-flint 0.9.0, mpmath 1.3.0, gmpy2 2.3.1, sympy 1.14.0, numpy 2.5.3, scipy 1.18.1, numba 0.67.0 und llvmlite 0.49.0.
- **Node.js ≥ 20** mit BigInt (lokal v26.0.0) für die Punkte 01 und 02.
- **Rust/cargo** für den Prüfer S3.3 in Punkt 01 (lokal 1.98.1), siehe `RUST_TOOLCHAIN.md`.
- **C++17-Compiler**: `clang++` (Standard, falls vorhanden) oder `g++`; Auswahl mit `CXX=g++`.
- `tar`, `gzip`, `bash`; `unzip` ist optional (sonst Python-zipfile).
- **Platz:** etwa 8 GB (2,4 GB entpackte Daten, Builds und Ausgaben).
- **Speicher:** 16 GB empfohlen. Einige Node-Prüfer in Punkt 01 laufen mit `--max-old-space-size=8000`. Der Runner hält die
  Summe der Speicherhinweise gleichzeitig laufender Schritte unter 75 % des RAM (`--mem-gb`).
- **Internet** für Punkte 09 und 10: Kleddamags Zertifikat wird am festen Commit heruntergeladen und per SHA-256 geprüft
  (siehe unten). Für den Rust-Build ist Internet nur nötig, falls der Offline-Build scheitert.

## Daten

Die Zertifikate und Eingabedaten liegen in **einem** Archiv, `data/replication_data.tar.gz`. Es wird als Release-Anhang
bereitgestellt und ist nicht im Git.

- Größe: 1,26 GB (gzip), entpackt 2,43 GB in 2207 Dateien; SHA-256 siehe „Prüfsummen“ unten.
- Das Archiv enthält die Dateien unter ihren Pfaden relativ zur Wurzel des ursprünglichen Arbeitsbereichs
  (`phase1/…`, `phase2/…`). `data/DATA_FILES.sha256` listet jede Datei mit SHA-256; `verify_all.sh` prüft sie alle nach
  dem Entpacken.
- Das Archiv in `data/` legen. Danach `sha256sum -c data/replication_data.tar.gz.sha256` (Linux) bzw.
  `shasum -a 256 -c …` (macOS), aus dem Ordner `data/` heraus.
- **Herunterladen:** Das Archiv hängt an einem Entwurfs-Release im privaten Repo, Tag-Name `offload-o2-data-20260927`.
  Nötig ist ein angemeldetes `gh` mit Zugriff auf lucasterix/17squares:
  `gh release download offload-o2-data-20260927 -R lucasterix/17squares -p replication_data.tar.gz -D data`
  Falls `gh` den Entwurf nicht findet, geht es über die Asset-ID:
  `gh api repos/lucasterix/17squares/releases --jq '.[] | select(.tag_name=="offload-o2-data-20260927") | .assets[] | select(.name=="replication_data.tar.gz") | .id'`
  und dann
  `gh api -H "Accept: application/octet-stream" repos/lucasterix/17squares/releases/assets/<ID> > data/replication_data.tar.gz`.

## Ablauf (genau diese Befehle)

```bash
git clone --branch solo/offload --single-branch https://github.com/lucasterix/17squares.git 17sq-offload
cd 17sq-offload/O2-replication
gh release download offload-o2-data-20260927 -R lucasterix/17squares -p replication_data.tar.gz -D data
(cd data && sha256sum -c replication_data.tar.gz.sha256)     # macOS: shasum -a 256 -c
bash setup.sh                                                # venv + gepinnte Pakete, zeigt die Toolchain
bash verify_all.sh --smoke -j 4                              # Smoke-Test, wenige CPU-Minuten
bash verify_all.sh -j <Kerne>                                # voller Lauf, schreibt results/REPLICATION_RESULT.json
```

`verify_all.sh` erledigt nacheinander:
1. Es prüft die SHA-256 des Archivs, entpackt es nach `work/ws/` und prüft jede Datei gegen `data/DATA_FILES.sha256`.
2. Es kopiert die Prüferquellen (`items/*/src/…`, unveränderte Kopien) nach `work/ws/` und schreibt die absoluten
   Mac-Pfade um (siehe „Technische Hinweise“).
3. Es baut alle Prüfer mit den originalen Compilerflags (`items/*/build.sh`, Log in `results/<punkt>/build.log`).
4. Es führt alle Prüferaufrufe aus (`items/*/run.sh`), parallel mit `-j N`. Pro Schritt misst es die CPU-Zeit des ganzen
   Prozessbaums und vergleicht Exitcode und erwartete Zeilen.
5. Es schreibt `results/REPLICATION_RESULT.json` (beim Smoke-Test `results/SMOKE_RESULT.json`).

Weitere Optionen:
- `--items 01,04` wählt einzelne Punkte.
- `--nice N` setzt die Priorität.
- `--mem-gb M` setzt das Speicherbudget.
- `--skip-unpack` und `--skip-build` überspringen Schritte bei Wiederholungen.
- `--dry-run` zeigt nur die Befehle.

Ein einzelner Punkt läuft auch direkt mit `bash items/<punkt>/run.sh -j N`, nach Entpacken, Umschreiben und Build.

**Zweiter Compiler (erwünscht, falls vorhanden):** Mit `CXX=g++ bash verify_all.sh --items 04,05,06,07 --skip-unpack -j N`
laufen alle C++-Prüfer ein zweites Mal mit GCC. Vorher `results/` umbenennen, damit der erste Lauf erhalten bleibt.

## Erwarteter Aufwand

- **Voller Lauf:** etwa **16 CPU-Stunden**, gemessen in Mac-Kern-Sekunden (Apple M-Serie). Die Aufteilung steht in der
  Tabelle oben; die Summe der Einzelwerte ist 15,8 CPU-h, davon rund 1,5 CPU-h geschätzt, wo lokal keine Zeit
  aufgezeichnet wurde. Auf x86-Kernen ist mit dem 1- bis 2-Fachen zu rechnen.
- **Wanduhr:** Bei 16 Kernen sind 1,5 bis 3 Stunden zu erwarten. Den Schwanz bestimmen die längsten Einzelschritte:
  - g9 Satz E, alle Intervalle: rund 70 min, nach dem Klassenlauf;
  - n3 und g2 Pfad B: je 20 bis 45 min;
  - SEMI-E1 D05: rund 15 min.
- **Smoke-Test:** auf dem Mac 8,3 CPU-Minuten für den ganzen `verify_all.sh --smoke` (Entpacken, SHA-Prüfung, Builds 1,6 CPU-min, 41 Schritte), siehe `SMOKE_LOCAL.md`.

## Ergebnis und Rückgabe

`results/REPLICATION_RESULT.json` enthält:
- für jeden Punkt den Status (`PASS`, `FAIL`, `BUILD_FAILED`, `NOT_RUN`);
- für jeden Schritt den erwarteten und den tatsächlichen Exitcode, fehlende erwartete Zeilen, CPU-Zeit, Wanduhr, maximalen
  Speicher und den Log-Pfad;
- die Plattform: Betriebssystem, CPU-Modell, Kerne, RAM;
- die Toolchain: Python und die Paketversionen (python-flint, mpmath, numpy, …), Node, rustc und cargo, Compiler und
  Version;
- die SHA-256 des Datenarchivs.

Zurückgegeben wird der **ganze Ordner `results/`**, also JSON, Build-Logs und die Logs aller Schritte:

```bash
git clone --branch solo/offload-results --single-branch https://github.com/lucasterix/17squares.git 17sq-results
mkdir -p 17sq-results/results/O2-replication
cp -r <paket>/results/. 17sq-results/results/O2-replication/
cd 17sq-results && git add results/O2-replication
git commit -m "O2-replication: Ergebnisse <Plattform>" && git push origin solo/offload-results
```

- **Nur** auf den Branch `solo/offload-results` in `results/O2-replication/`.
- `main` wird **nie** angefasst, und nichts wird veröffentlicht oder nach außen geschickt.
- Nicht committen: die Daten und `work/`, beides ist groß.
- Danach dem Nutzer Bescheid geben. Die Deutung bleibt in der Lead-Sitzung.

## Auswertung

- **`all_as_expected: true`**: Alle Exitcodes stimmen, und alle erwarteten Zeilen stehen in den Logs. Dann ist die
  Replikation grün.
- **Abweichender Exitcode oder fehlende erwartete Zeile:** Das ist ein ernster Befund, möglicherweise ein Plattform- oder
  Compilerproblem. **Nicht umgehen, nichts ändern:**
  - den Schritt so lassen;
  - Log, Build-Log und `REPLICATION_RESULT.json` mitgeben;
  - optional den Schritt einmal einzeln wiederholen, mit `bash items/<punkt>/run.sh` oder `--filter`, um einen Zufall
    wie Speichermangel auszuschließen.
- **Negativkontrollen** (Schritte `NEG_…`) gibt es in zwei Formen:
  - Ein direkter Prüferaufruf auf manipulierten Daten muss **scheitern**; das Soll ist meist Exitcode 1 oder 3.
  - Ein Kontroll-Harness endet mit 0, wenn alle seine Manipulationen abgelehnt wurden; dazu kommen die erwarteten
    Ablehnungsgründe und, bei g2 und n3, der Abgleich der einzelnen Exitcodes.

  Wird eine Manipulation akzeptiert, ist das ebenso ein Befund.
- **Schritte mit `INFO_`:** Sie prüfen keine Aussage. Ihr Soll ist trotzdem der lokal aufgezeichnete Exitcode; eine
  Abweichung bitte melden.
- **Erwartete Zeilen:** Sie enthalten ganzzahlige Zählungen und in einigen Fällen gedruckte Ränder, etwa
  `min margin 1.640e-04`. Die Ränder sind exakt berechnet und nur zur Ausgabe gerundet. Weicht eine solche Zahl ab,
  obwohl der Exitcode stimmt, bitte ebenfalls melden. Das kann ein Hinweis auf eine andere Rundung sein.

## Technische Hinweise

- **Quellen unverändert.**
  - `items/<punkt>/src/` enthält Byte-Kopien der Prüferquellen vom Mac; die SHA-256 stehen in `items/<punkt>/SOURCES.sha256`.
  - Mehrere Prüfer enthalten absolute Pfade des Mac-Arbeitsbereichs, zum Beispiel `E1_PATH` im Rust-Prüfer.
  - `lib/relocate.py` ersetzt beim Kopieren nach `work/ws/` genau zwei Zeichenketten:
    - `/Users/lucas/Documents/ChatGPT/maths/17squares-solo` durch den Pfad von `work/ws`;
    - `/opt/homebrew/bin/node` durch das lokale `node`.
  - Jede umgeschriebene Datei steht mit beiden SHA-256 in `work/ws/_relocation.json`.
  - Die mathematische Logik wird nicht verändert.
- **Compilerflags.**
  - Alle Build-Befehle stehen in `items/*/build.sh` und stammen aus den Original-Skripten und Protokollen.
  - Für alle C++-Prüfer (S1.6, S4.2, g4a, g4b) wurde auf dem Mac geprüft, dass ein Neubau mit genau diesen Flags das
    ursprüngliche Binary **Byte für Byte** reproduziert (gleiche SHA-256).
  - Die Flags sind durchweg `-O2 -std=c++17 -ffp-contract=off`. S4.2 verwendet zusätzlich `-fno-fast-math` und die
    Warnflags.
  - Alle C++-Prüfer runden selbst nach außen: Sie rechnen mit Round-to-nearest und weiten jedes Ergebnis mit `nextafter`
    um eine Einheit. Sie brechen mit Exit 9 ab, wenn `fegetround() != FE_TONEAREST`.
  - `-frounding-math` wurde lokal nirgends verwendet. Die Flags bitte **nicht** um `-ffast-math`, `-Ofast` oder
    `-ffp-contract=fast` ergänzen.
- **Rust:** siehe `RUST_TOOLCHAIN.md`.
- **Numba.** Die Punkte 09 und 10 kompilieren Kernels zur Laufzeit. Der Cache liegt in `work/numba_cache`, nie neben
  den Quellen.
- **Kleddamag v1.1.0.**
  - Kleddamags Zertifikat und Quittungen werden **nicht** mitgeliefert. `lib/fetch_kleddamag.py` lädt sie von
    `https://github.com/Kleddamag/17-squares-certified-bound` am Commit `13821ddfa24133a8d796648383464574404d5fa0`.
  - Das Skript prüft die SHA-256 aus `phase2/external/kleddamag-v1.1.0/PROVENANCE.md`. Für `certificate.json` ist das
    `5f4f0988acc23b738bdf29ee855b9827cda10fce0e12a7b3a78e6923cc5f8dda`.
  - Ohne Internet: Setze `KLEDDAMAG_LOCAL=/pfad/zu/einer/kopie` auf einen Klon des Repositorys am selben Commit.
  - Lizenz MIT, Copyright (c) 2026 Kleddamag and contributors (`THIRD_PARTY.md`).
  - Die FOUR-TILT-Zertifikate in Punkt 09 übernehmen Stellen- und Regelformen teilweise aus Kleddamag v1.1.0. Die
    Zuordnung steht in jeder Zertifikatsdatei, der Lizenztext in `THIRD_PARTY.md`.
- **jlevy:** Das Paket enthält **keine** Datei aus jlevys Repository (github.com/jlevy/squares) und nichts, was davon
  abgeleitet ist. Das wurde beim Packen geprüft: Es gibt keine Pfade unter `phase2/external`, keine
  `jlevy`/`exp-231`-Treffer, keine Transkripte.
- **Paketeigene Prüfskripte** (nicht Teil der Originalprüfer, klar getrennt):
  - `items/10-kleddamag-replay/pkg_checks/*.py` wiederholen den dokumentierten Ad-hoc-Abgleich der S8-Sitzung:
    Quittungen gegen Pfad A, Pfad B gegen Pfad A, Exitcodes der Kontrollen gegen die lokal aufgezeichneten Werte.
  - `lib/check_controls_report.py` vergleicht bei den Kontroll-Harnesses von g2 und n3 die Exitcodes beider Pfade
    pro Manipulation mit den aufgezeichneten Werten (Exit 3 = abgelehnt). Diese Harnesses zählen jeden Exitcode
    ungleich 0 als Ablehnung; ohne den Abgleich sähe eine kaputte Umgebung (Import-Fehler, Exit 1) wie eine
    erfolgreiche Kontrolle aus.
- **Python-Pfad der Harnesses:** Einige Kontroll-Harnesses rufen den festen Pfad `<ws>/phase1/venv/bin/python` auf.
  Das Paket legt dort ein kleines Wrapper-Skript an, das die venv-Python aus `setup.sh` startet (kein Symlink:
  ein verlinkter venv-Interpreter liefe ohne die venv-Pakete).
- **Reproduzierbarkeit des Pakets:**
  - `tools/gen_package.py` erzeugt aus dem Mac-Arbeitsbereich die Quellenkopien, `run.sh`, `build.sh`, `expected.txt`,
    `RUNTIME.md`, die Datenliste und das Archiv.
  - Die Punkte sind in `tools/items_[abc].py` definiert.
  - `MANIFEST.sha256` deckt alle Paketdateien ab, außer dem Datenarchiv.

## GAPS (bewusst nicht enthalten oder nicht zuverlässig bestimmbar)

1. **01 LOCAL-E1.**
   - Die FLOAT-Validierungen von A3 fehlen (`hess_fd_validate.py`, `d4float.py`, `familybins.py`, `lemma_float.py`).
     Sie sind nicht exakt.
   - Die eigenen Prüfer von a4b (SLOT, `check_exact`, `check2_vertex`) und von A4 (Lemma 6.1) fehlen ebenfalls.
     SLOT-CONFINEMENT und SAT-Gültigkeit werden über die unabhängigen A3-Prüfer (`slotcheck`, `slotcombi`, `slotsat`,
     `coresat`) repliziert.
   - Die INFO-Proben des Rust-Prüfers fehlen, weil sie keine Aussagen sind.
2. **02 SEMI-E1.** Die Zertifikate der Typseite fehlen:
   - s12a STRUT-4 D03 mit dessen Prüfern check1/check2; enthalten ist nur die Nachprüfung von `cert_D03` durch `check3`;
   - s12b T1–T3;
   - s12c SLIDE-4.

   Laut Aufgabenliste gehören sie nicht zu diesem Punkt.
3. **05 Burns S4.2.**
   - Die Einzelbox-Kontrollen NC1/NC1b/NC1c/PC/NC2 und NC8 fehlen. Ihre Boxen und Basen entstehen erst im FLOAT-LP-Harness
     (`nc_all.py`/`nc_extra.py`, Primärcode mit HiGHS) und sind nicht gespeichert.
   - NC5b fehlt; es wurde lokal als INFO umklassifiziert.
4. **06 g4a.**
   - `w15_pocket_45_50p25.jsonl` liegt nicht doppelt im Archiv. Es ist Byte für Byte der Anfang (2688 Zeilen) von
     `w15_pocket_full.jsonl`; `build.sh` erzeugt es mit `head -n 2688` und prüft die SHA-256.
   - Der mpmath-Wortprüfer lief lokal nie auf B012 (4.682975); dort gibt es nur den arb-Prüfer.
   - Der mpmath-Prüfer für Region B lief lokal nur auf 5 von 16 Zweigen. Das Paket repliziert genau das.
   - Die einzige Kontrolle des mpmath-Region-B-Prüfers lief interaktiv, ohne Log und mit älterem Code. Sie fehlt.
5. **07 g4b.**
   - Das offene Tal fehlt: 80 Arch-Paare und 203 L3-Zellen, siehe Paket O1.
   - Die Harnesses `nc_arch.py` und `nc_l3.py` fehlen, weil sie Primärläufe enthalten (NC7/NC8). Deren NC1 läuft direkt.
   - ext22 hat keine dokumentierte Negativkontrolle.
   - Enthalten ist Satz A-far-bis: die 223 **zertifizierten** Paare des Arch-Bisektorlaufs. Die 80 offenen Paare dieses
     Laufs sind nicht Teil davon.
6. **08 g10.**
   - Jedes Zertifikat läuft als eigener Schritt durch `check_node.py` bzw. `check_chain.py`, genau wie
     `check2/verify_all.py` es auswählt. `verify_all.py` selbst wird nicht benutzt, weil es Zertifikate überspringt, die
     schon in `logs/checks.jsonl` stehen.
   - `negctl_corner2.sh` lief lokal nie und fehlt.
   - Die Lokalisierungskontrollen (6/6) liefen lokal ohne Log; hier zählt nur der Exitcode.
   - Der finale Prüfercode lief lokal nie auf allen 448 Zertifikaten. Frühere Einträge stammen aus der Zeit vor dem
     Root-Choice-Guard und dem EMPTY-Leaf-Fix. Diese Replikation ist also der erste vollständige Lauf.
7. **09.**
   - g2: Das Tamper-Harness `controls_dual.py` zu Satz 8 fehlt; sein Exitcode ist immer 0, und es gibt kein Log.
   - g2: Die alten Kontrollen des 1/64-Zertifikats fehlen; `controls_cert.py` stürzte lokal ab.
   - g2: Pfad B für 1/64 läuft hier in einem Prozess statt in vier Stücken.
   - g9: Die Exitcodes der Hauptläufe B, C, D und F wurden lokal nicht aufgezeichnet. Das Soll 0 ist aus `"status": "PASS"`
     erschlossen.
   - g9: Die Zählkontrolle `comb_k16c3u1_neg15` lief lokal nie.
   - n3: Die exakten Dual-Obstruktionen (`rc_check_dual.py`) gehören nicht zum Umfang.
8. **10 S8.**
   - Die T-Scans und die Sonde fehlen; sie sind informativ.
   - Die Exitcodes von Pfad A und Pfad B wurden lokal nicht aufgezeichnet. Das Soll 0 plus Abgleich stammt aus den
     Ausgabedateien.
9. **CPU-Zeiten.**
   - Die Werte mit „estimate“ in `expected.txt` sind geschätzt, weil die Zeit lokal nicht gemessen wurde.
   - Alle lokalen Zeiten stammen von einem stark ausgelasteten Mac (Last 25–45 auf 10 Kernen). Wanduhren sind dort
     deutlich länger als die CPU-Zeit.
10. **Rundungsvarianten.** Das Paket testet die Plattform so, wie sie ist. Einen Lauf mit absichtlich anderem
    Rundungsmodus sieht es nicht vor. Die C++-Prüfer verweigern das ohnehin.

## Prüfsummen

- Datenarchiv `data/replication_data.tar.gz`: 1 263 644 237 Bytes (1,26 GB, gzip), SHA-256
  `7a68c531586e0735f4ad65ef840a3268c459f3af71b19e9a3a9afd7eb37c3d23` (auch in `data/replication_data.tar.gz.sha256`).
  Es enthält 2207 Dateien mit zusammen 2,43 GB, vollständig für alle zehn Punkte; es wurde nichts ausgedünnt.
- Dateien im Archiv: `data/DATA_FILES.sha256`.
- Paketdateien ohne das Archiv: `MANIFEST.sha256`.
- Die lokalen Smoke-Ergebnisse vom Mac stehen in `SMOKE_LOCAL.md`, die zugehörigen Logs in `smoke_local/`.
