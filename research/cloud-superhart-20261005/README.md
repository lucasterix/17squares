# Arbeitsgrundlage für die drei Superhart-Wurzeln

Dieser Branch übergibt einer einzelnen Cloud-Session die verfügbare Arbeitsbasis
für **f9_c4 r.0, f10_c3 r.1 und f10_c3 r.2**. Der aktuelle Auftrag ist
[TASK.md](TASK.md). Die Quellen dokumentieren auch andere Fälle; sie bleiben
historische Belege und wiederverwendbare Bausteine.

## Ergänzung zum achsennahen Rest

Die [Ergänzung vom 5. Oktober 2026](results/axis-rest-20261005/README.md)
präzisiert die fehlende geometrische Kopplung im entarteten Rest. Sie enthält
den Autorenbeweis, 62 positive rationale Rahmenbeispiele, zwei unabhängige
netzfreie Prüfer und SHA-256-Bindungen. [TASK.md](TASK.md), insbesondere §3.5,
ist entsprechend angepasst. Alle drei Zielwurzeln bleiben offen.
Die Ergänzung liegt getrennt in `results/`; der eingefrorene Quellsnapshot,
Payload und `SNAPSHOT_MANIFEST.json` behalten ihre ursprünglichen Bytes.

## Inhalt und Herkunft

`SNAPSHOT_MANIFEST.json` bindet jeden Eingangsdateinamen, seine Größe und seinen
SHA-256 sowie die drei eingefrorenen Baumdateien. Der Snapshot wurde am
5. Oktober 2026 erstellt. Der Branch basiert auf `main`-Commit
`661e8cabe55a5b9d9b976e664a13472011d719bd`.

- `sources/phase2/F/superhart/`: vollständige Berichte, analytische Beweise,
  Übergaben, aktuelle Register und Code-/Prüferquellen.
- `sources/phase2/F/schranke/`: vollständige Berichte und Schranken, Code,
  aktuelle Zielbäume, historische Vergleichsbäume und Solverparameter.
- `payload/`: **echte Git-Dateien**, keine LFS-Zeiger. Die komprimierte Eingabe
  liegt in geordneten Teilen von höchstens 40 MiB. Ein Standard-Pythonprogramm
  entpackt sie ohne Netzabruf.
- In diesen Teilen: alle Superhart-JSON-Daten, Zertifikate, JSON-Teilbäume,
  numerische Zustände und kleine Diagnoseprotokolle; alle von den aktuellen
  drei Zielbäumen referenzierten LP-Zustände; deren Blattzertifikate und
  Prüfquittungen; globale Regelbibliotheken; Wurzeldefinitionen, Zensusdaten
  und physische LP-Piloten. Zusätzlich sind die gebundenen CNFs der
  RUP-/Journalprüfungen komprimiert enthalten.
- `sources/external/kleddamag/bounds/4.66001/`: die tatsächlich verwendete
  Basiseingabe mit den benötigten nativen arithmetischen Quellen und
  Methoden-/Beweisdokumenten. Keine zusätzliche Repository-Abhängigkeit.
- `sources/phase2/F/superhart/vendor/`: vorhandene CaDiCaL-Quellen; bei Bedarf
  in einer eigenen Cloud-Arbeitskopie kompilieren. Keine Mac-Binärdatei.
- `tools/`: Offline-Extraktion, Eingabebindung, portable Dateipfadauflösung
  und Handoff-Audit.
- `EXCLUDED_FILES.json`: explizite Auslassungen. Nicht übernommen sind
  Caches, Locks/PIDs, große Diagnosetabellen, MPS- und unvollständige
  LRAT-Suchläufe. Ihre positiven/negativen Befunde stehen in den Berichten.
  Ein abgebrochenes LRAT ist kein Widerspruchszertifikat.
- `VALIDATION.json`: gemessene Übergabeprüfung; keine neue Wurzelschließung.
- `results/`: Ziel für neue, nachvollziehbar gebundene Cloud-Ergebnisse.

Die ursprünglichen Eingangsbytes bleiben erhalten. Absolute Pfade in historischen
Belegen sind Herkunftsinformation; die neue Umgebung löst sie ausschließlich auf
die eigenen mitgelieferten Dateien auf. Sie verweisen auf keinen erreichbaren
Mac und erteilen keine Serverfreigabe. Quellen und Payload werden nicht editiert.

## Einrichtung aus dem Repository-Wurzelverzeichnis

Python 3.12 ist die Referenzumgebung; Node.js wird für den unabhängigen Prüfer
benötigt. Prüfe die vorhandene Cloud-Umgebung zuerst. Die deklarierte Einrichtung
der Pythonpakete ist Teil des Auftrags; neue mathematische Eingaben werden
hierbei nicht heruntergeladen.

```bash
python3 --version
node --version
# Halte auch die Einrichtungscaches im eigenen Lauf.
mkdir -p research/cloud-superhart-20261005/work/tmp \
  research/cloud-superhart-20261005/work/pip-cache
export TMPDIR="$PWD/research/cloud-superhart-20261005/work/tmp"
export PIP_CACHE_DIR="$PWD/research/cloud-superhart-20261005/work/pip-cache"
# Falls die passende Umgebung noch nicht eingerichtet ist:
python3.12 -m venv research/cloud-superhart-20261005/.venv
research/cloud-superhart-20261005/.venv/bin/python -m pip install \
  -r research/cloud-superhart-20261005/requirements.txt

research/cloud-superhart-20261005/.venv/bin/python \
  research/cloud-superhart-20261005/tools/prepare.py
source research/cloud-superhart-20261005/work/env.sh
"$PY" "$CLOUD_PACKAGE/tools/audit.py"
```

Bei einer bereits passenden aktivierten Umgebung genügt stattdessen:

```bash
python research/cloud-superhart-20261005/tools/prepare.py
source research/cloud-superhart-20261005/work/env.sh
"$PY" "$CLOUD_PACKAGE/tools/audit.py"
```

Der vollständige vorbereitete Lauf braucht etwa 6,4 GiB plus Caches/Ergebnisse;
zusätzlich braucht der Checkout ungefähr 1 GiB für dieses Paket. `prepare.py`
prüft den freien Platz, alle Archivteile und **jede** entpackte Eingangsdatei.
Er braucht weder Git LFS noch ein zusätzliches Entpackungsprogramm.
Existiert `work/runtime` bereits, wird es nicht überschrieben. Verwende die
erzeugte Umgebung weiter oder lege mit `--work-dir` einen anderen eigenen Lauf an.

`work/PREPARE_REPORT.json` dokumentiert alle reinen Dateipräfixanpassungen in
den kopierten Python-/JS-/Shell-Quellen. JSON-Zertifikate und mathematische
Prüfbedingungen werden nicht angepasst. `sitecustomize.py` und `node_paths.cjs`
übersetzen lediglich Dateinamen beim Dateizugriff; ihre Vererbung über
`PYTHONPATH` und `NODE_OPTIONS` ist für alte Belege erforderlich.

## Arbeiten mit den bereitgestellten Programmen

```bash
source research/cloud-superhart-20261005/work/env.sh
cloud_use_superhart
# Beispiel für einen kleinen vorhandenen rationalen Beweisbaustein:
"$PY" tools/mixed_vertical_escape_constants.py \
  --verify data/mixed_vertical_escape_constants.json
node tools/verify_mixed_vertical_escape_constants.js \
  data/mixed_vertical_escape_constants.json

# Beispiel: auf die eigene Kopie eines Zielbaums wechseln.
cloud_use_tree ft_f9_c4
```

Für die anderen Zielbäume stehen `cloud_use_tree ft_f10_c3r1` und
`cloud_use_tree ft_f10_c3r2` zur Verfügung. Ihre `code/`, `tools/`, `data/` und
`burns/` sind relative Links innerhalb deines eigenen vorbereiteten Laufes.
Keine historische `env.sh`, Watcher-/SSH-Schleife oder PID-Liste starten.
Die aktuellen Parameter können aus den eingefrorenen Quellen gelesen und
bewusst in die eigenen LP-Läufe übernommen werden.

Die native Zertifikatprüfung bleibt dieselbe. In einem eigenen Zielbaum wird
ein Ladungsblatt über `tools/verify_classprofile_rules.py` und unabhängig über
`code/verify_box.js` frisch gerechnet; danach bindet `tools/tree_certify.py`
die Klassen und prüft die Struktur. Sein alleiniger Lauf kann historische
Quittungen lesen und ist deshalb **kein** automatischer frischer Minimatest.
Die geometrischen Blattarten besitzen eigene Python-/JS-Prüfer.

Der Handoff-Audit bestätigt Dateiintegrität, historische Dateipfadauflösung in
beiden Sprachen, die deklarierte Pythonumgebung, eine kleine HiGHS-Rechnung
mit einem Thread, alle referenzierten LP-Zustände samt Klassenbindung und
den vollständigen strukturellen Replay der drei Zielbäume. Er schließt
keinen offenen Knoten und rechnet nicht sämtliche Klassenminima nach.

Der Export hat vollständige numerische Zustände, aber bei 14/1/1 als
`excluded` gespeicherten Knoten fehlen die fertigen Zertifikateingaben.
`VALIDATION.json` benennt diese Knoten. Erzeuge deren Belege bei Bedarf aus
den mitgelieferten Endzuständen und prüfe sie frisch. Vorhandene Quittungen
und vollständig verfügbare Float-Zustände beweisen diese Blätter noch nicht.
Für die Übergabe wurde außerdem das native numerische System jeder Wurzel
rekonstruiert und der kleine rationale Sechsfallbeleg mit beiden Kernen
frisch geprüft. Die Ausführung erfolgte auf macOS; die portable Linux-
Einrichtung liegt bei, wurde hier jedoch nicht in einem Linux-Container ausgeführt.

`running` im Snapshot beschreibt eine frühere Sitzung. Es ist kein laufender
Cloud-Prozess. Setze solche Betriebsstatus nur in deiner eigenen Kopie zurück
und dokumentiere dies. Alle drei ursprünglichen Wurzeln sind offen.

## Ergebnisse und spätere Übergabe

Große Arbeitsdateien, Caches und venv bleiben in den ignorierten Laufordnern.
Neue Ergebnisse kommen mit ihren exakt benötigten Eingaben, Code,
Reproduktionsbefehlen und Prüfprotokollen nach `results/`. Neue große Belege
können nach demselben Prinzip in Git-kompatible komprimierte Teile zerlegt
werden; behalte pro Eingabe die eindeutige SHA-Bindung.

Committe nachvollziehbare Zwischenstände auf dem Auftragsbranch. Bestehende
Berichte und andere Sitzungsbereiche werden nicht überschrieben. Keine
Behauptung von Vollständigkeit bei offenen Kindern, fehlenden Belegen oder
partiellen geometrischen Körpern. Die Endabnahme steht in `TASK.md`.
