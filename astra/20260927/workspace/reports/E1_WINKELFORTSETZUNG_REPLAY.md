# Vollständige Fortsetzung des le5a-Kachelchecks

Am 27.09.2026 wurden die beim Claude-Abbruch bereits berechneten **117 Kacheln** vollständig mit dem vorhandenen unabhängigen Ganzzahl-Intervallchecker nachgespielt. Originale und eingefrorene Baseline blieben unverändert.

| Ergebnis | Zahl |
|---|---:|
| geprüfte Kacheln | 117 |
| lokalisierte Kacheln | 30 |
| als leer ausgeschlossene Kacheln | 44 |
| verifizierte Claims insgesamt | 74 |
| noch unentschiedene Kacheln | 43 |
| gescheiterte beanspruchte Claims | 0 |

Der maximale angezeigte Abstand der lokalisierten Kernkoordinaten ist 0,029253 < 0,03. Das ist ein gekürzter Anzeigewert; der Checker entscheidet mit rationalen gerichteten Intervallen. Schwellwert U_loc = 4,675530093604551 + 1/1600. Laufzeit: 226,10 s Wandzeit, 181,24 s User-CPU und 1,77 s System-CPU.

Die Aussage gilt nur innerhalb der im Manuskript definierten Wort-/Typbedingungen und der einzeln verifizierten Winkelkacheln. **Es folgt weder eine Deckung aller 117 Kacheln noch aller Packungen.** 43 `noclaim FAIL` sind offen; sie widerlegen den lokalen Satz nicht. Die 44 leeren Kacheln schließen Typ-Packungen bis U_loc aus. Die 30 lokalisierten Kacheln liefern eine Schnittstelle zum bereits bewiesenen SEMI-E1-Satz, sofern dessen übrige Hypothesen erfüllt sind.

## Reproduktion

```sh
cd /Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/experiments/e1-angular-replay
python3 check_loc.py tiles_full_check.jsonl
```

`check_loc.py` wurde ausschließlich auf die lokale eingefrorene Datei `e1_exact.json` umgestellt. Rechenlogik und Geometrie bleiben bytegleich zum Original. `INPUTS.json` hält Hashes und Vorbereitung fest. Der Header stammt aus dem bereits vorhandenen Testinput; die Primärclaims wurden exakt nach `code/mkcheck.py` gesetzt. `SUMMARY.json` enthält jede Kachel und ihr Prüfergebnis; `full_replay.log` ist das vollständige Protokoll.

Ein gesonderter Agent prüft zusätzlich die mathematische Schnittstelle in `reports/E1_WINKELFORTSETZUNG_SCOPE.md`. Ein zweiter arithmetischer Checker allein ersetzt die analytische Typprüfung nicht.
