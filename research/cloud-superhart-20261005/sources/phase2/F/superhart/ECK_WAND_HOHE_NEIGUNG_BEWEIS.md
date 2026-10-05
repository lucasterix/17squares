# BEWIESEN: ein stark geneigtes Wandquadrat braucht Abstand zur besetzten Ecke

Alle Konstanten sind rational. Es gilt
`T = 4675530093604551/1000000000000000`, der bisherige Behälter des
Klassenmodells. Der Halbwinkelparameter ist `t = tan(theta/2)`.

## Zweiquadratsatz

Es gibt keine Packung zweier Einheitsquadrate C und B in `[0,T]^2` mit

* Zentrum von C in `[1/2,4/5]^2`, `t_C` in `[-17/100,17/100]`;
* Zentrum von B in `[6/5,31/20] x [1/2,4/5]`;
* `t_B` in `[7/25,20711/50000]` oder in
  `[-20711/50000,-7/25]`.

**VERIFIZIERT-EXAKT:** Die beiden vollständigen rationalen Produktkörper
sind getrennt ausgeschlossen:

| Vorzeichen B | Zertifikat | SHA-256 | geschlossene / offene Blätter |
|---|---|---|---|
| positiv | `data/c4_corner_mid_high_angle_refine.json` | `987d7abf9bbb6139e0a1971efaff44cb0bbfc5c518568532d28ff384df36c974` | 2 / 0 |
| negativ | `data/c4_corner_mid_negative_angle_refine.json` | `ada2ca9f1be8200452ff60b6be30b1355c2dfafe148e72235dec7c3b66259650` | 1 / 0 |

Zu jedem Körper gehören die frisch ausgeführten Berichte
`<Zertifikatname>_python_verify.json` und `_js_verify.json`.
Die ausführbaren Prüfer sind `tools/verify_poly_chart.py` und
`tools/verify_poly_chart.js`. Der Negativwinkel wurde ausdrücklich geprüft;
eine Spiegelung allein des positiven Zweiquadratsatzes hätte noch nicht
beide Vorzeichen am selben Wandende bewiesen.

## Beweis des Zweiquadratsatzes

Die Orientierung wird durch
`cos(theta)=(1-t^2)/(1+t^2)` und `sin(theta)=2t/(1+t^2)` beschrieben.
Die Wandeinschlussbedingungen und die acht gerichteten Trennachsen zweier
Quadrate werden nach Multiplikation mit positiven Nennern zu rationalen
Polynomungleichungen. Die Trennachsenüberdeckung wird vollständig geprüft:
Eine Richtung darf nur dann gestrichen werden, wenn eine ihrer notwendigen
Ungleichungen auf dem ganzen Produktintervall strikt verletzt ist. Alle
verbleibenden Richtungen werden als vollständige Disjunktion behandelt.

In jedem Ast verwenden die Zertifikate nichtnegative rationale
Linearkombinationen notwendiger Ungleichungen. Exakte Taylorrestschranken
liefern notwendige Koordinatenkontraktionen. Anschließend ist die obere
Schranke einer solchen Kombination strikt negativ. Im negativen
Vorzeichenkörper wird dabei zusätzlich die bereits bewiesene
Young-Quadratikschranke benutzt; ihre vollständige Herleitung steht in
`YOUNG_PARABEL_SCHRANKE_BEWEIS.md`. Da für eine zulässige Stellung jede
notwendige Ungleichung und damit jede nichtnegative Kombination nichtnegativ
sein müsste, folgt der Widerspruch. Beide Prüfer rekonstruieren die
Ungleichungen und Schranken aus der Geometrie, einschließlich aller
Trennrichtungen und Koordinatenkontraktionen.

Der Beweis benutzt keinen gefundenen Primalpunkt und keinen Float-LP-Status
als Ausschluss. HiGHS dient ausschließlich der Zeugensuche.

## Folgerung für vier besetzte Ecken

In der Wurzel f10_c4 r.0 befinden sich vier Eckquadrate. In einer physischen
Eckbox kann höchstens eines liegen: Wandeinschluss beschränkt die Zentren
auf `[1/2,4/5]^2`, dessen Durchmesser strikt kleiner als 1 ist. Jedes
Einheitsquadrat enthält die offene Kreisscheibe mit Radius 1/2; zwei
disjunkte Quadrate müssen daher Zentrumsabstand mindestens 1 haben.
Folglich ist jede der vier Ecken besetzt.

Der bereits bewiesene globale Eckersatz aus
`ECK_BEGRADIGUNG_BEWEIS.md`, Zertifikat
`data/corner_straighten_017.json`, erhält die Packung und alle anderen
Quadrate und bringt die Eckwinkel auf `|t_C|<=17/100`. Die volle
Eckklasse enthält die Ersatzstellung. Dies ist eine Existenzaussage für
das Wurzelprofil; enger geteilte Eckklassen dürfen damit nicht ungeprüft
normalisiert werden.

Wende den Zweiquadratsatz an der unteren linken Ecke an. Spiegelung an der
vertikalen Mittellinie liefert wegen der separat geprüften beiden
Vorzeichen den gleichen Schluss am rechten Wandende. Drehungen ergeben
die Aussage an allen vier Wänden. Jedes Wandquadrat der normalisierten
Packung hat daher entweder `|t_B|<=7/25` oder sein wandparalleles Zentrum
liegt in `[31/20,T-31/20]`. Die Randwerte werden konservativ in beiden
Teilmengen belassen; eine mögliche Packung geht dadurch nicht verloren.

Die Einschränkung ist gültig für diese vollständige Vier-Ecken-Wurzel.
Bei drei Ecken benötigt jede Anwendung einen gesonderten Nachweis, dass
die betreffende physische Ecke besetzt ist.

## Wirkung des bisherigen Piloten

**NUMERISCH:** Unter zwei schon vorhandenen Gewichten lässt die Einschränkung
die ausschlaggebenden Klassenminima unverändert. `data/c4_filter_w10.json`
und `data/c4_filter_w11.json` weisen keinen Schrankenfortschritt aus.
Dieser Satz ist damit ein gültiger geometrischer Baustein, aber kein
Wurzelausschluss und noch keine Rechtfertigung für eine Skalierung.
