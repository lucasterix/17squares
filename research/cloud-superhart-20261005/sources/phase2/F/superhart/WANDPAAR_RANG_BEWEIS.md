# Neigungsabhängige Rangdomänen an einer physischen Wand

## 1. Voraussetzungen und Überdeckung — BEWIESEN

Ein gemeinsamer physischer Rahmenfall hat genau zwei gewöhnliche
Mid-Quadrate an der betrachteten Wand. Ihre Zentrumstiefe beträgt
höchstens 4/5; ihr tangentiales Zentrum liegt im selben Intervall [A,B].
Die vollständige gemeinsame D4- und Wandzahlüberdeckung ist Voraussetzung,
wie in `PHYSISCHE_PROFILE_BEWEIS.md` beschrieben. Individuelle Quadrate
dürfen hierfür nicht unabhängig in dieselbe kanonische Wand gefaltet werden.

Sortiere die beiden tatsächlichen tangentialen Zentren als x_lo<x_hi.
Die strenge Verschiedenheit folgt bereits aus dem Wandpotential:

    x_hi-x_lo >= q(t_lo)+q(t_hi),     q(t)>12/25.

Hier ist q das bewiesene Potential aus `WANDPOTENTIAL_BEWEIS.md`.
Die strenge Untergrenze stammt aus `MITTENKAPAZITAET_BEWEIS.md`.
Es folgt für jedes tatsächliche Winkelpaar

    A <= x_lo <= B-12/25-q(t_lo),
    A+12/25+q(t_hi) <= x_hi <= B.

Die zwei neuen Klassen enthalten jeweils genau ein Quadrat. Das
Umbenennen nach Rang ist eine vollständige Überdeckung, keine Annahme
über die Identität eines bestimmten Quadrates. Beide Winkelvorzeichen
bleiben erlaubt. An vertikalen Wänden ist die Tangentialkoordinate y;
an horizontalen Wänden x. Gemeinsame Spiegelungen werden nach dem
physischen Rangschritt auf die ganze Geometrie angewandt.

## 2. Rationale Winkelzellen — BEWIESEN

Auf einer rationalen Halbwinkelzelle [a,b] innerhalb
[0,20711/50000] schließe man den Zähler

    N(t)=5-3t+20t²-13t³+5t⁴

mit rationaler Horner-Intervallarithmetik ein. Sei N_lo die untere
Grenze. Der positive Nenner 10(1-t⁴) hat obere Grenze 10(1-a⁴).
Damit gilt auf der ganzen Zelle

    q(t) >= max(12/25,N_lo/(10(1-a⁴))).

Dieser Maximalwert ist weiterhin eine untere Schranke, weil beide
Einzelwerte gültige Untergrenzen sind. Im Rangschritt darf q durch
diesen kleineren Wert ersetzt werden; dadurch vergrößern sich die
zugelassenen Rangdomänen. Die gebundenen Grundladungs-Winkelkerne
bleiben unverändert. Eine nach Float gerundete Umsetzung ist nur
NUMERISCH; ein exakter Blattprüfer muss die Grenzen rational ableiten.

## 3. Reichweite

**BEWIESEN:** die oben definierte geometrische Überdeckung.
**NUMERISCH:** der erste feste Gewichtspilot im F1-Wandzahlfall (2,2,1,0)
hebt den vollen Ladungsüberschuss von -1,403733401 auf -1,342975246;
kein Ausschluss. Ein exakter Minimaprüfer dieses neuen Domänentyps ist
noch OFFEN und wird erst für einen tatsächlich schließenden Zeugen benötigt.
Die anderen physischen Fälle und der ganze Testknoten bleiben OFFEN.
