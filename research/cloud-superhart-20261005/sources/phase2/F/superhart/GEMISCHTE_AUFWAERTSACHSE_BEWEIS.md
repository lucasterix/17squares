# Gemischte Aufwärtsachsen erzwingen vertikale Trennung

**BEWIESEN / VERIFIZIERT-EXAKT.** Diese lokale Aussage schließt eine Lücke der
Quadranten-Paarersetzung, ohne Neigungs-Zählkinder zu erzeugen.

## Aussage

A und B sind enthaltene Einheitsquadrate mit Halbwinkelparametern
|a|≤2/5 und |b|≤1/2. Es gilt B_x−A_x≥4/29.
Wenn eine ursprüngliche gerichtete Trennachse von A nach B die Normale
v_o=(-sin θ_o,cos θ_o) mit positivem Eigentümerparameter o hat, wobei der
Eigentümer A oder B sein darf, folgt

B_y−h_B ≥1,  h_B=(cos θ_B+|sin θ_B|)/2.

Damit liegt B vollständig oberhalb der Geraden y=1 und ist von dem
achsenparallelen Ersatz A′=[1,2]×[0,1] getrennt. Diese Folgerung benötigt keine
gemeinsame Neigung, Kontakte oder Referenzpose. Die A-Wandbedingung A_y≥h_A
ist wesentlich.

## Stützrechnung

Die ursprüngliche Trennung verlangt

cos θ_o(B_y−A_y)−sin θ_o(B_x−A_x) ≥1/2+h_rel,

mit h_rel=(|cos(θ_A−θ_B)|+|sin(θ_A−θ_B)|)/2.
Weil cos θ_o>0 und tan θ_o≥0, folgt durch A_y≥h_A und Δx≥d=4/29

B_y−h_B ≥h_A+(1/2+h_rel)/cos θ_o−h_B+tan θ_o d.

Die rechte Seite ist mindestens eins. Dies wird auf dem gesamten erlaubten
Winkelbereich durch sechs rationale Bernsteinpolynome bewiesen.

## Vollständige Polynome und Fallüberdeckung

Setze Da=1+a², Db=1+b², Ca=1−a², Cb=1−b²,
Ha=Ca+2|a|, Hb=Cb+2|b|, Do=Da bzw. Db und Co=Ca bzw. Cb.
Die relative Stützweite besitzt die untere Schranke

rel/(2Da Db),  rel=Ca Cb+4ab+2|a−b|(1+ab).

Bei gleichen Vorzeichen ist der relative Kosinus positiv und die Schranke
exakt. Bei verschiedenen Vorzeichen kann der relative Kosinus in einem kleinen
Randbereich negativ sein; sein vorzeichenbehafteter Wert bleibt eine gültige
untere Schranke für seinen Absolutwert. 1+ab>0 im ganzen erlaubten Bereich.
Die Sinusvorzeichen folgen daher genau aus a−b.

Multipliziert man die Differenz der rechten Seite zu eins mit dem strikt
positiven Nenner 2Da Db Co, erhält man die untere Schranke

P_o=Ha Db Co+Da Db Do+rel Do−Hb Da Co−2Da Db Co+4o Da Db d.

Für Eigentümer A ist a≥0, für Eigentümer B b≥0. Je Eigentümer werden drei
vollständige Fälle geprüft:

* anderer Parameter negativ: a=s,b=−v für A bzw. a=−s,b=v für B,
  s∈[0,2/5],v∈[0,1/2];
* 0≤b≤a: b=s,a=s+(2/5−s)v, s∈[0,2/5],v∈[0,1];
* 0≤a≤b: a=s,b=s+(1/2−s)v, s∈[0,2/5],v∈[0,1].

Die drei Bereiche überdecken sämtliche benötigten Vorzeichen und Ordnungen,
einschließlich a=b und Parameter null. Alle 142 rationalen Bernstein-Koeffizienten
der sechs Polynome sind nichtnegativ. Datei
`data/mixed_vertical_escape_constants.json`, SHA-256
`cf92911dd075c5d22ed6dd4e6476516e63b850c20abead79dc3b3a075bd04c4d`.
Python und JS bauen Polynome, Parametrisierungen und Koeffizienten unabhängig
neu auf. Damit ist die vertikale Folgerung exakt bewiesen.

## Einbindung in die Paar-Normalform

`axis_pair_quadrant_normalform_v3` erweitert v2 unter denselben Paar- und
Höhenvoraussetzungen. Für eine verbleibende gerichtete +v-Option darf bei
Δx_min≥4/29 statt des Ausschlusses der positiven Eigentümer-Winkelhälfte
die obige vertikale Folgerung verwendet werden. Auf der nichtpositiven Hälfte
liegt +v im Nordostquadranten und der bisherige Stützdominanzbeweis greift.
Jede tatsächliche Option erhält somit A′,B-Trennung in mindestens einem Fall.

Der neue Typ bindet sowohl den großen Paar-Konstanzenbeleg als auch diesen
separaten Sechsfallbeleg mit SHA-256. Beide Prüfer rekonstruieren Δx_min,
Eigentümer, gerichtete Option, Winkelgrenzen und beide Vorzeichenfälle.
C′-Abstände und alle übrigen Paarvoraussetzungen bleiben unverändert.
Der Typ ist notwendige Normalform; erst der separat geschlossene Endpunktkörper
liefert einen freien Ausschluss und dessen vollständige Klassenüberdeckung
einen ganzen Original-Teilbaum. Ein nicht erfasster Fall bleibt offen.
