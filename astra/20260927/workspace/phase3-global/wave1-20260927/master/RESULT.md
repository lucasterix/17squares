# Ergebnis: geprüfter Konfliktimport funktioniert lokal; globaler Weg bleibt offen

Stand 2026-09-27. Alle Originale und baseline-solo blieben unverändert. Es lief ein zusätzlicher Worker mit HiGHS threads=1. Alle drei begrenzten Pilotfamilien sind vollständig abgearbeitet, einschließlich der offenen Fälle. TARGET=467/100=4,67 liegt ausdrücklich oberhalb der validierten Front4,66001. Die Messung verwendet freie Winkelintervalle, keine Festwinkelkalibrierung.

Der dritte, vorab eingefrorene Pilot zeigt einen echten, aber begrenzten Nutzen: Auf exakt denselben6144 lokalen Testzellen schließt der Importarm3892 statt2932 Zellen rational geprüft. Er benötigt bei konservativer vollständiger Kostenbilanz103,870 statt155,243 CPU-Sekunden, also rund33,1% weniger beziehungsweise Faktor1,495. Es bleiben2252 Zellen offen. Keines der sechs zugrunde liegenden Tilemuster ist für alle freien Winkel ausgeschlossen. Das ist keine Größenordnung globaler Rechenersparnis, kein globaler17-Quadrate-Beweis und kein Server-GO.

## Vollständige Versuchsfolge statt Auswahl positiver Läufe

| Vorab eingefrorene Familie | Training | Geprüfte Trainingskonflikte | Heldout | Baseline geschlossen | Import geschlossen | Gemessener Gesamtprozess CPU |
|---|---:|---:|---:|---:|---:|---:|
| run1: 3×3 Ecke, volle Winkelintervalle |210|0|126|0|0|0,448s|
| run_sign: gleiche3×3 Ecke, alle2^5 Vorzeichenkinder |2688|0|4032|0|0|21,230s|
| run_quarter: 2×3 Ecke, alle4^5 rationalen Winkelkinder |5120|967|6144|2932|3892|254,200s|

Der erste Lauf hatte nur FEAS_OPEN. Im zweiten waren3751 Testzellen FEAS_OPEN und281 UNK, in beiden Armen identisch. Einschließlich Training kostete der Importarm dort11,290 statt9,400 CPU-Sekunden, ohne eine Zelle zusätzlich zu schließen. Diese negativen Ergebnisse sind in den Originalmanifesten und Logs erhalten. Sie zeigen die konkrete Blockade der groben freien-Winkel-Relaxation vor jedem möglichen Wiederverwendungsgewinn.

Der Domainwechsel im letzten Versuch wurde in TASK_QUARTER.md vor Messung festgelegt: sechs statt neun Ecktiles. Deshalb dürfen die6144 neuen Testfälle nicht direkt mit den4032 früheren Fällen als identische Arbeit verglichen werden. Ausschließlich innerhalb jedes Laufs sind die Arme gepaart. Es gab keine Auswahl einzelner Muster nach Schwierigkeit. Alle Kombinationen und alle Winkelkinder wurden generiert, bevor der erste Oracle-Aufruf begann; die Manifesthashes stehen in jedem run-Verzeichnis.

## Präzise Domäne und geprüfte Implikation

Bei T=467/100 ist die Tilebreite367/600. Der letzte Pilot verwendet die Tiles0,1,6,7,12,13, also x∈{0,1}, y∈{0,1,2}. Die Testdomäne besteht aus allen sechs5-von-6-Belegungen. Für jedes Quadrat wird t=tan(theta/2) in vier geschlossene rationale Intervalle mit Grenzen −4143/10000, −4143/20000,0,4143/20000,4143/10000 zerlegt. Die Union ist die volle Winkeloberdeckung modulo90°; die Klassen sind in t gleich breit, nicht in Grad. Jede der sechs Belegungen hat genau1024 Kinder. Randüberdeckungen bleiben erlaubt und werden nicht als zusätzliches geometrisches Volumen interpretiert.

Training: alle20 dreielementigen Belegungen mit je64 Winkelmustern und alle15 vierelementigen Belegungen mit je256 Winkelmustern. Heldout hat fünf Quadrate und besteht damit aus anderen vollständigen Belegungsmustern. Import verlangt identische Tileboxen, identische Winkelintervalle und identisches T; nur die vollständige geprüfte Trainingskonfiguration muss als Teilmenge enthalten sein. Es werden keine Symmetriebilder oder Translationen genutzt. Symmetrische Fälle sind in der vollständigen endlichen Domäne vorhanden; sie werden nicht als empirisch unabhängige Stichproben oder als globale Beschleunigung verkauft.

Die mathematische Schnittstelle steht in CONTRACT.md. Insbesondere benötigt ein globaler Master eine eindeutige Zuordnung verschiedener Quadrate zu Tiles, bevor geschlossene Boxen verwendet werden. Die rohe Mehrfachzählung eines Mittelpunkts auf mehreren Tilegrenzen wäre kein gültiger Master. Die967 geprüften Konflikte sind in clauses.json mit kanonischen Zertifikat-IDs und tatsächlichen Datei-SHA256-Hashes exportiert.

## Paired Resultat und offene Fälle

| Status | Baseline | Import |
|---|---:|---:|
| Exakt CLOSED |2932|3892|
| FEAS_OPEN der Relaxation |776|776|
| UNK durch Knotengrenze |2436|1476|
| UNKNOWN_BUDGET |0|0|
| Zertifikat abgewiesen |0|0|
| Insgesamt offen |3212|2252|

3739 Importtreffer ersetzen Oracle-Aufrufe. Von diesen hätte die Baseline2779 mit einem Disjunktionsbaum selbst geschlossen und960 unter der identischen256-Knoten-Grenze offengelassen. Keine Baseline-geschlossene Zelle geht durch den Import verloren. Weitere153 Zellen schließt der Importarm mit dem gleichen Oracle direkt. Der Anteil geschlossener endlicher Kindzellen steigt von47,721% auf63,346%; diese Quote ist keine geometrische Volumenquote und keine globale17er-Abdeckung.

Der komplette Trainingslauf hat967 CLOSED,3946 FEAS_OPEN und207 UNK. Alle967 Zertifikate wurden vor Import unabhängig rational geprüft und von Platte nochmals validiert. Die Proofs erwähnen284mal drei und683mal vier Quadrate. Das ist keine Behauptung minimaler Supportgröße.

## Paarbaseline und mathematische Qualität

Beide Arme benutzen den bisherigen Oracle einschließlich seiner Box-/Paar-Disjunktionsprüfungen. Zusätzlich wird der notwendige Einheitskreis-Paarabstand exakt geprüft: max möglicher Abstand²<1 würde ein Paar sofort ausschließen. Kein Paar der verwendeten vollständigen verschiedenen Tileboxen fällt darunter.

Nach Abschluss wurden alle240 unterschiedlichen Zwei-Quadrat-/Winkelmuster der lokalen6-Tile-Domäne mit dem gleichen Oracle bei256 Knoten geprüft. Kein einziges Paar ist INF oder UNK; alle sind lediglich relaxed-FEAS. Entsprechend haben alle3739 importierten Testzellen ausschließlich relaxed-feasible Paare. Der beobachtete Konflikttransfer geht somit über diesen vorhandenen Paaroracle hinaus. Es ist dennoch nicht bewiesen, dass jedes Paar geometrisch realisierbar ist oder dass jeder gespeicherte3-/4-Support minimal ist. pair_diagnostic/pairs.json enthält alle Fälle; die zusätzlichen0,184 CPU-Sekunden werden konservativ dem Importarm belastet.

Jeder INF-Claim wird mit Fraction aus regenerierten geometrischen Relaxationsbedingungen, vollständig überdeckten Disjunktionsästen und strikt widersprechenden rationalen Farkas-Kombinationen geprüft. FEAS und UNK erzeugen niemals Klauseln. Es gibt keine Survivor-Nogoods. Der vollständige Replay prüfte3899 verschiedene Zertifikate und alle6144 Ergebniszeilen. Manipuliertes T, falsche Memberboxen, ungültiger Proof und Import in eine fremde Belegung wurden abgewiesen. Der Replaywrapper verweigert python -O/-OO ausdrücklich; der dritte Frozen Pilot enthält denselben Guard. Die alten unveränderten Skripte sind ausschließlich über replay.py sicher zu wiederholen. Die Vertrauensbasis bleibt mathematische Korrektheit des dokumentierten geometrischen Checkers sowie Python/Fraction, kein formal verifizierter Kernel.

## Kosten einschließlich Erzeugung, Prüfung und Speicherung

| Kostenblock CPU | Baseline | Import |
|---|---:|---:|
| Manifestgenerierung |0,022s|0,022s|
| Training mit Zertifikaterzeugung/-prüfung |0|26,795s|
| Erneute Importzertifikatsprüfung von Platte |0|12,258s|
| Heldoutlösung/Import mit Zertifikaterzeugung/-prüfung |115,587s|46,592s|
| Separater Replay aller für diesen Arm erforderlichen Zertifikate |38,664s|17,050s|
| Gemeinsame sonstige Pilotkosten konservativ jedem Arm voll belastet |0,971s|0,971s|
| Zusätzliche Paarprüfung |0|0,184s|
| **Konservatives Gesamt** |**155,243s**|**103,870s**|

Zugehörige Wallzeit157,101s versus105,719s. Der Baselinearm benötigt2932 verschiedene Zertifikate, der Importarm1120 einschließlich aller967 Trainingszertifikate und153 eigener Testzertifikate. Armbezogene reproduzierbare Artefakte einschließlich gemeinsamer Quellen/Manifest und Ergebniszeilen benötigen14.884.630 beziehungsweise8.676.490Bytes. Die gemeinsame physische Ablage dedupliziert identische Proofdateien; ihr tatsächlicher Platz ist kein fairer armbezogener Vergleich und wird separat in accounting.json berichtet.

Insgesamt wurden für alle drei Läufe, den zusätzlichen armbezogenen Replay und die Paarprüfung331,775 CPU-Sekunden gemessen, deutlich unter1800 Sekunden. Prozessinterne Zeitmessungen umfassen die numerischen Arbeitsblöcke und Dateiausgaben im Lauf; frühe Interpreter-/Checkerimports vor Eintritt in run() sowie kleine Authoring-/Exportkommandos sind nicht enthalten. Der übergeordnete Agent hat anschließend unabhängig Domäne, Quellhashes und alle3899 Zertifikate erneut geprüft: INDEPENDENT_REPLAY.json meldet PASS bei50,893 CPU-Sekunden und51,804 Sekunden Wallzeit, mit identischen Counts. Einschließlich dieses zusätzlichen Reviews sind382,668 CPU-Sekunden aufgezeichnet. Keine anderen laufenden Originalprozesse wurden gestoppt oder in diese Zeitmessung eingerechnet.

## Reproduktion und Fortsetzungsentscheidung

Interpreter: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python. Dieser wird nur als bestehende Laufzeit verwendet. Alle Quellenkopien und Ausgabeziele liegen unter diesem Masterordner. vendor/cegar.py schreibt beim Import und bei Oracle.solve nichts; sein nicht aufgerufener CLI-Hauptteil ist nicht Bestandteil des Piloten. Vollständige Quellhashes stehen in run_quarter/sources.json, Manifesthash ist7f84ab2a5a8598de545eedd1d7cea53876088137c2de7192472ce44f2097e58d.

Sicherer Proofreplay: `python replay.py run_quarter`. Neue vollständige Messung: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python pilot_quarter.py run --out /absoluter/Masterpfad/neuer_lauf`. Das Ziel muss neu und innerhalb dieses Masterordners liegen. Der festgelegte Prozess-CPU-Limit und die beiden Phasenbudgets bleiben aktiv. Für die alten Läufe dienen `python replay.py run1` und `python replay.py run_sign` der unveränderten Kontrolle.

Der nächste sinnvolle Fortschritt wäre die Einbindung genau dieser verifizierten Klauseln in eine vollständig definierte globale endliche Oberdeckung, mit identischem T und gültiger Grenzzuordnung, einschließlich der nicht erfassten Zustände. Der lokale Importmechanismus hat ein belastbares positives Messergebnis; eine gangbare globale Restrechnung ist dadurch noch nicht gezeigt. Vor allem bleiben2252 der6144 lokalen Kinder und alle sechs vollen Tilemuster teilweise offen. Keine weiteren Winkel-/Schwierigkeitsanpassungen wurden nach diesem letzten Pilot versucht. Lean, Publikation und80-Kern-Rechnung bleiben zurückgestellt.
