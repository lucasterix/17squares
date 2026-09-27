# Begrenzter Fortsetzungsversuch an einer offenen Kachel

Nach dem vollständigen Replay wurde die bisher offene Kachel Δθ=−1°, Δφ7=0°, Halbbreiten 1/8° gezielt getestet. Der Zielwert wurde auf U_hi+0,000005 gesenkt, sodass ein erfolgreicher Leerheitsnachweis unmittelbar einen weiteren bedingten Ausschluss unter U ergeben hätte. Hierzu wurde der vorhandene Pocket-Producer in einer eigenen Kopie benutzt; absolute Quellenpfade wurden auf eingefrorene Daten umgestellt.

Zwei Versuche: ursprüngliches steifes Winkelfenster 1/4° sowie engeres 1/8°. Beide Produzenten endeten regulär, aber ohne Leerheitszertifikat. Der erste liefert nur eine Kernhülle von ungefähr 0,0429; der zweite ungefähr 0,0307. Das reicht für den hier verwendeten Übergang mit 0,03 nicht. Eine automatische Übergabe an einen größeren lokalen Radius wurde nicht vorgenommen: Winkelschnittstelle und vollständige Hypothesen müssten dafür gesondert geprüft werden.

**Ergebnis: kein zusätzlich belegter Ausschluss.** Die 74/117-Kacheldeckung bleibt unverändert. Es handelt sich weder um ein Gegenbeispiel zur Optimalität noch um eine bewiesene Methodengrenze. Insbesondere begründet das zweite, verengte Fenster auch keine Deckung der ursprünglichen großen Kachel. Keine globale Suchkampagne wurde daraus abgeleitet.

Reproduzierbare Ein- und Ausgaben: `experiments/e1-pocket-pilot/spec*.json`, `run_pilot.py`, `run_narrow.py`, `production*.log`, `SUMMARY.json`. Laufzeiten liegen unter einer Minute je Versuch; kein Originalprozess wurde verändert.

Nachprüfung: Der Übergang zu Radius 0,034 wurde inzwischen ausdrücklich geprüft und ebenfalls verworfen. Die angezeigten Produzentenradien beziehen sich auf die verschobene LP-Referenz; die entscheidende E1-relative Hülle ist 0,055452. Siehe E1_RESTKACHEL_R034.md. Die neue experimentelle Pocket-Kopie kennzeichnet diese Ausgabe nun eindeutig; Berechnung und ursprüngliche Beweisdateien bleiben unverändert.
