# Unabhängige Prüfung des Minimiererpiloten

Prüfdatum: 2026-09-27. Ergebnis: **kein mathematischer Blocker gefunden; 51/51 registrierte Fälle korrekt replayt. Null der 32 primären Boxen unter U geschlossen.** Die erfolgreichen Abstiegszertifikate betreffen elf historische Kalibrierungsboxen oberhalb U und eine synthetische positive Kontrolle. OPEN ist kein mathematischer Ausschluss.

## Umfang und unabhängige Ausführung

Die unveränderten Eingaben und die ursprünglich geprüfte Checkerversion liegen in `../endgame/minimizer_audit_copy/`. Der vollständige Replay benötigte 14,838732 CPU-Sekunden und 15,514501 Wall-Sekunden; `CHECK.json` bestätigt vollständige Familie und 51 erfolgreiche Prüfungen. Eingabehashes:

- checker.py: `13f6a5133fe01ac1d1364548c9188561a85262721a885a7ad14c9d47084609bd`
- FAMILY.json: `25d6ae260e2bd8ec2b96eaeb50381c532b639172f0c91714a9c91182b886dea9`
- FREEZE.json: `3700318c64820ca49240f6d2c07ba9f7e2a7d8bba94a939c3a6429ae87c1349c`
- certificates.jsonl: `ae0d627ae9c7299c1456e284f8e9de864df37e4f4b4caf5a7bcf0938fa778f30`

Nach dem Review wurde ausschließlich ein Startguard gegen Python `-O`/`-OO` ergänzt. Der aktuelle Checkerhash ist `435b30e45b32a0c92026a9b7a5cb96778939a6471d0a80858e1ef36d08b56640`. Ein unmittelbarer Dateidiff bestätigt genau diese zwei zusätzlichen Zeilen und unveränderte normale Rechenlogik. Damit ist die zuvor gemeldete Assert-Härtung erledigt; kein neuer vollständiger Replay nötig.

## Mathematischer Ausschluss

Die acht möglichen gerichteten SAT-Stücke eines Quadratpaares sind vollständig: jeweils vier Kanten des einen oder des anderen Quadrats. Ein Stück besteht aus vier Vertexungleichungen. Es wird nur entfernt, wenn mindestens eine Ungleichung über der ganzen Box strikt negativ ist. Eine tatsächlich gültige Trennung kann dadurch nicht verschwinden. Bei einem durchgehend strikt trennenden Stück darf das Paar übersprungen werden. Ansonsten werden aus **allen** noch möglichen Stücken sämtliche möglicherweise aktiven Vertexzeilen geschützt. Diese Vereinigung kann unnötig stark sein, ist aber sicher.

Die physikalischen Wandzeilen umfassen sämtliche Quadratvertices. Die rationalen Intervallgradienten entsprechen den Ableitungen der tatsächlichen Vertexbedingungen. Für eine Paarzeile g=n_b·(c_a−c_b+w_a)−1/2 sind die Winkelableitungen n_b·Jw_a und Jn_b·(c_a−c_b+w_a). Die Zeilen für rechte und obere Containerwand haben L-Ableitung 1. Die überprüfte Richtung hat Ldot=−1 und strikt positive untere Schranken für jede geschützte Zeilenableitung.

Für jeden tatsächlich zulässigen Punkt der Box wählt man pro Paar eines seiner gültigen SAT-Stücke. Alle dort aktiven Zeilen sind geschützt und wachsen streng. Inaktive Zeilen behalten für hinreichend kleine positive Zeit ihr strikt positives Polster. Endlich viele Bedingungen ergeben einen gemeinsamen positiven Zeitschritt. Somit besitzt jeder zulässige Punkt eine reale Bewegung mit kleinerem L und ist kein lokaler, folglich kein globaler Minimierer. Es ist kein einheitlicher Zeitschritt für die ganze Box erforderlich, und keine Regularitäts- oder KKT-Annahme wird benutzt.

Wesentlich: Die dritte Bewegungskomponente ist **ω=dθ/dε**, nicht dt/dε. Der rationale Parameter t liefert Sinus-/Cosinusintervalle; auf dem geometrischen Pfad θ(ε)=θ+εω gilt dt/dε=(1+t²)ω/2. `MATH.md` macht dies inzwischen ausdrücklich. Die Bewegung darf künstliche Suchboxgrenzen und Winkelchartgrenzen verlassen. Nur physikalische Containerwände sind zu schützen. Deshalb sind die freien Richtungen bei t=±1 zulässig; ein künstlicher Boxrand darf nicht als physikalisches Hindernis verwendet werden.

## Eigene zusätzliche Gegenprüfungen

`reviewer_controls.py` implementiert rationale Dualzahl-Ableitungen der skalaren Vertexformeln, einschließlich der t-Kettenregel, statt die analytischen J-Gradienten erneut zu verwenden. Alle 160 geprüften Richtungsableitungen an rationalen Kontrollpunkten und Boxecken liegen in den behaupteten Intervallen. Dazu kamen zwei akzeptierte freie Abstiege am Winkelchartende t=±1. Sieben falsche oder missgebildete Eingaben wurden abgewiesen: Ldot=0, verschwindende Posegeschwindigkeiten, falsche Vektordimension, nicht rationale Zahl, falscher Zertifikattyp, invertiertes Intervall und Winkelparameter außerhalb der Domäne. CPU: 0,189496 Sekunden; Beleg `REVIEWER_CONTROLS.json`.

Die neun exakten Rowcover-Obstruktionszertifikate wurden getrennt nachgerechnet; neun positive und neun manipulierte Kontrollen bestehen, CPU 5,841922 Sekunden (`OBSTRUCTION_CHECK.json`). Ihre Aussage ist begrenzt: Eine nichtnegative rationale Kombination der gewählten Mittelpunktgradienten ergibt e_L. Daher kann keine Richtung mit Ldot=−1 sämtliche Zeilen dieser Vereinigung strikt verbessern. Der Mittelpunkt muss kein zulässiger Packungspunkt sein; die Zeilen können verschiedenen SAT-Zweigen angehören. Dies beweist **keinen Minimierer**, keine Unzulässigkeit und keine Unmöglichkeit eines verzweigten Abstiegsverfahrens. Es blockiert den konkreten uniformen Rowcover-Test unabhängig von dessen Geschwindigkeitsgrenze.

`reviewer_witnesses.py` prüft die zwölf rationalen 17-Quadrate-Zeugen mit einer eigenen konventionellen Vierachsen-SAT-Formel, exakter Containmentprüfung, Orientierungsnorm und Familienboxzugehörigkeit. Alle zwölf sind gültige Packungen in den zwölf Kalibrierungsboxen, sämtlich oberhalb U; CPU 0,321705 Sekunden (`REVIEWER_WITNESSES.json`). Damit sind insbesondere die elf dort erfolgreichen Abstiegszertifikate nicht bloß vakuöse Ergebnisse auf leeren Boxen. Diese Zusatzprüfung importiert die Herstellergeometrie nicht.

Gesamter hier berichteter unabhängiger Replay-/Kontrollaufwand: ungefähr 21,2 CPU-Sekunden. Der Vollchecker selbst teilt Geometriecode mit dem Produzenten; der zusätzliche AD-/SAT-Test und das analytische Review sind ergänzende unabhängige Evidenz, kein zweiter vollständiger Implementierungsbeweis.

## Verbleibende Reichweite

Die 24 primären Transit- und acht primären Beckenboxen bleiben OPEN. Ebenso bleiben vier stationäre Becken, zwei exakte Achsenminima und eine historische Transitkalibrierung offen. Der Pilot ist ein überprüfter Baustein für spätere vollständige Minimiererausschlüsse. Er liefert hier weder eine geschlossene primäre Region noch eine globale Schranke oder E1-Optimalität.
