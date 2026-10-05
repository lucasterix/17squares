# BEWIESEN: höchstens ein sehr stark geneigtes Quadrat zwischen zwei besetzten Ecken

Es gilt `T=4675530093604551/1000000000000000`. Zwei Eckquadrate
haben Zentren in `[1/2,4/5]^2` beziehungsweise
`[T-4/5,T-1/2] x [1/2,4/5]` und Halbwinkelparameter in
`[-17/100,17/100]`. Dann können im selben Behälter nicht zusätzlich
zwei Einheitsquadrate mit Zentren in
`[6/5,T-6/5] x [1/2,4/5]` und
`2/5 <= |tan(theta/2)| <= 20711/50000` liegen.

## Vollständige Vorzeichenüberdeckung

Die zwei freien Vierquadrat-Produktkörper wurden vollständig ausgeschlossen:

| Vorzeichen der zwei Wandquadrate | Zertifikat | SHA-256 | geschlossene / offene Blätter |
|---|---|---|---|
| beide positiv | `data/c4_two_high_wall_same_refine.json` | `0b9aa4e9e0750bc0539ce77b0dd837351079296c35248b2b588ffd721eac588b` | 344 / 0 |
| positiv, negativ | `data/c4_two_high_wall_opposite_refine.json` | `627b40fea31d1fd32f48ac6cdd66408f15e1b10ac2892c80397833b0f0010f42` | 269 / 0 |

**VERIFIZIERT-EXAKT:** Beide Körper bestehen die frischen Prüfungen
`tools/verify_poly_chart.py` und `tools/verify_poly_chart.js`.
Die Berichte heißen jeweils `_python_verify.json` und `_js_verify.json`.
Die Suche und beide Replays kosten zusammen 172,851231 beziehungsweise
152,879475 gemessene Prozess-CPU-s, dokumentiert in den beiden `*_run.json`.
`date` wurde vor der Zeitangabe ausgeführt.

Die zugrunde liegende Geometrie wird aus rationalen Zentren, Halbwinkel-
Intervallen, Wandbedingungen und sämtlichen acht gerichteten Trennachsen
je benutztem Paar rekonstruiert. Koordinaten- und Winkelkontraktionen
folgen aus nichtnegativen rationalen Kombinationen notwendiger
Ungleichungen. Jeder Schluss besitzt eine strikt negative exakte obere
Schranke, einschließlich der bereits bewiesenen Young-Schranke.
Alle Teilungen und verbleibenden Richtungen werden vollständig
nachgespielt. Der Beweisweg ist derselbe wie im Zweiquadratsatz
`ECK_WAND_HOHE_NEIGUNG_BEWEIS.md`; hier bleiben zusätzlich beide
Wandquadrate und beide Ecken im gemeinsamen Produktkörper.

Beide negativen Vorzeichen werden durch die globale Spiegelung
`(x,y,t) -> (T-x,y,-t)` auf den ersten Körper abgebildet. Dabei
vertauschen sich die zwei Eckrollen, deren Intervalle entsprechend
spiegelgleich sind. Der andere gemischte Vorzeichenfall folgt durch
Vertauschen der beiden Wandrollen, die dieselben Lageintervalle besitzen.
Es wurde keine Wandordnung vorausgesetzt. Die zwei geprüften Körper
überdecken damit sämtliche vier Vorzeichenkombinationen.

## Folgerung für f10_c4

Vier Eckquadrate besetzen vier verschiedene physische Ecken, wie im
Zweiquadratsatz durch die enthaltenen Kreisscheiben bewiesen. Der globale
Eckersatz aus `ECK_BEGRADIGUNG_BEWEIS.md` verändert nur Eckquadrate und
erhält alle anderen Quadrate. Daher gibt es eine Packung mit denselben
sechs Wandquadraten und Eckparametern `|t_C|<=17/100`.

Zwei sehr stark geneigte Wandquadrate an einer Wand würden in dieser
Packung zusammen mit den zwei dortigen Ecken einen ausgeschlossenen
Vierkörper bilden. Also gilt an jeder der vier Wände `n_H<=1` und
insgesamt `n_H<=4`, wobei H ausschließlich die genannten mid-Zentren
und `|t|>=2/5` zählt. Drehungen und Spiegelungen erhalten diese Aussage.
Die Ecknormalisierung muss für diese Folgerung keine engeren
Blattklassen erhalten: Sie erhält die H-Quadrate, und der Widerspruch
benutzt nur die weiterhin besetzten Ecken in den größeren Eckboxen.

Bei drei besetzten Ecken gilt die Ein-Wand-Aussage nur an einer Wand,
deren beide Ecken nachgewiesen besetzt sind. Eine globale Grenze vier
wird für f11_c3 nicht behauptet.

## Nachgewiesene Reichweite

`data/c4_high_wall_capacity_front_audit.json` prüft exakt die
Klassenprädikate aller 446 offenen Verpflichtungen der bisherigen
f10_c4-Partition. Keine enthält bereits mehr als vier gezählte
H-Quadrate. Somit **0 direkte neue Frontabschlüsse** durch diese Regel.
Die Regel streicht gültig spätere Neigungs-Zählfälle; ihre Wirkung bei
neu optimierten Gewichten oder veränderter Bandzerlegung ist OFFEN.
Eine neue allgemeine LP-Regelzeile oder ein Lean-Beleg dieser
Kapazitätszählung wurde noch nicht implementiert.
