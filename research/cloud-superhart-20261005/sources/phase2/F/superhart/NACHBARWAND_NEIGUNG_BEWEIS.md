# BEWIESEN: Neigungsobergrenze aus einem Quadrat an der Nachbarwand

## Aussage

Seien A und B zwei Einheitsquadrate einer Packung in [0,T]². Es gelten
T−6/5≤x_A≤T−4/5, y_A≤4/5,
T−697/1024≤x_B≤T−1/2,
371/256≤y_B≤1587/1024,
|tan(θ_B/2)|≤53/6000.
Die Neigungen werden modulo π/2 in [−π/4,π/4] dargestellt.
Dann gilt für das Quadrat A:

- bei positiver Neigung: tan(θ_A/2)<1/25;
- bei negativer Neigung: |tan(θ_A/2)|<3/25.

Die beiden Grenzen sind bewusst verschieden. Eine unabhängige Spiegelung
nur des Quadrats A ist nicht zulässig. Gemeinsame D4-Transformationen der
beiden Quadratstellungen geben dieselbe Aussage an allen Behälterecken.

## Gemeinsame notwendige Schranken

Für einen Widerspruch sei a=|tan(θ_A/2)| mindestens die entsprechende Grenze.
Setze c=cos|θ_A|, s=sin|θ_A|, h=(c+s)/2, b=1587/1024.
Behältereinschluss gibt y_A≥h und x_B≤T−1/2. Für d=z_B−z_A gilt deshalb

0<4/5−697/1024≤d_x≤7/10,
0<371/256−4/5≤d_y≤b−h.

Mit H=20711/50000 und v=53/6000 gelten a≤H<5/12 und
H+v+Hv<1. Daher liegt der Betrag des relativen Winkels strikt zwischen null
und π/2. Auf diesem ganzen Bereich ist die gemeinsame Minkowski-Stützweite
entlang jeder Normale von A oder B

rho=(1+|cos(θ_A−θ_B)|+|sin(θ_A−θ_B)|)/2.

Sie beträgt stets mindestens eins. Außerdem gilt

rho≥1/2+h−epsilon,
epsilon≤v+(3/2)v²=71603/8000000<1/100.

Denn c_B≥1−2v², |s_B|≤2v, c+s≤3/2 und |c−s|≤1. Die Formel für
cos(α±β)+sin(α±β) hat Abweichung höchstens
(c+s)(1−c_B)+|c−s| |s_B|; nach Halbierung folgt die Schranke.
Alle Faktoren und Vorzeichen sind auf dem oben nachgewiesenen Winkelsektor gültig.

Im gesamten Intervall a∈[1/25,H] gilt h≥337/626. Nach positivem
Nennerausgleich ist h−337/626 ein konkaves quadratisches Polynom. Es ist
am linken Ende null und am rechten Ende positiv, also überall nichtnegativ.
Ferner s≤3/4. Diese rein rationalen Endpunktprüfungen sind unabhängig replayt.

## Normalen des Nachbarquadrats B

Beide gerichteten horizontalen B-Normalen haben Projektion höchstens
7/10+(53/3000)(b−1/2)<1. Die negative vertikale B-Normale hat Projektion
höchstens (53/3000)(7/10)<1.

Die positive vertikale B-Normale hat Projektion höchstens
b−h+(53/3000)(7/10). Gegen die untere Stützweite bleibt die strikt positive
Differenz

1/2+2h−1/100−b−371/30000
≥2707903/600960000>0.

Damit ist keine der vier B-Trennrichtungen möglich.

## Positive Neigung des Quadrats A

Seine Normalen sind ±(c,s), ±(−s,c). Die drei Richtungen außer (c,s)
haben Projektion höchstens b−h, null bzw. (3/4)(7/10); sie liegen strikt
unter rho, insbesondere 1/2+2h−1/100−b>0.

Für die verbleibende Richtung genügt

1/2+h−1/100−[(7/10)c+s(b−h)]>0.

Multipliziert mit (1+a²)² ist dies

N_+(a)=29/100+(2−2b)a+(149/50)a²−2b a³+(69/100)a⁴.

Da 0≤a≤5/12 und b<31/20, gilt

N_+(a)≥29/100−(11/10)a+(5/3)a²
=(5/3)(a−33/100)²+217/2000>0.

Hier wird −2b a³≥−(5b/6)a² benutzt; der verbleibende quadratische
Koeffizient 149/50−5b/6 ist größer als 5/3. Damit ist auch diese Richtung ausgeschlossen.

## Negative Neigung des Quadrats A

Seine Normalen sind ±(c,−s), ±(s,c). Die drei Richtungen außer (s,c)
haben Projektion höchstens 7/10, (3/4)(b−1/2) bzw. null; alle sind kleiner
als eins und damit kleiner als rho.

Für die verbleibende Richtung genügt

1/2+h−1/100−[(7/10)s+c(b−h)]>0.

Nach Multiplikation mit (1+a²)² lautet das Polynom

N_−(a)=(149/100−b)+(3/5)a−(1/50)a²−(7/5)a³+(b+49/100)a⁴.

Auf dem vollständigen Intervall [3/25,H] sind alle fünf Bernstein-Koeffizienten
strikt positiv. Ihre rationalen Werte werden in data/adjacent_wall_tilt_cap_constants.json
mit dem SHA-256 72e5aacd567e550e162fd130de8cc55575c0c57bf6557f38a53df79325e72519
gebunden und von Python und JavaScript unabhängig aus dem Polynom rekonstruiert.
Die Konvexhülleneigenschaft der Bernstein-Basis beweist die strikte Positivität
auf dem gesamten Intervall; es gibt kein numerisch übersprungenes Winkelstück.

## Schluss und LP-Zeile

Alle acht gerichteten Quadratnormalen projizieren die Zentrendifferenz strikt
unter ihre Minkowski-Stützweite. Nach dem Trennachsensatz überlappen die
Quadratinnenräume. Das widerspricht der Packung und beweist beide Winkelgrenzen.

Für eine lokale rationale Karte werden die obigen Lage- und Winkelbedingungen
an den äußeren Kästen nach gemeinsamer D4-Transformation exakt geprüft. Die
neue notwendige Zeile ist cap−coefficient*t_A≥0, mit cap gleich 1/25 oder
3/25 und coefficient gleich dem aus der gemeinsamen Transformation
rekonstruierten Winkelvorzeichen. Sie ist eine **bewiesene geometrische Folge**
der zwei Quadrate in ihrer Karte, keine Zusatzhypothese über die Packung.

Das Metadatum adjacent_wall_caps speichert beide Quadratindizes, die gemeinsame
Symmetrie, das lokale Vorzeichen, die rationale Grenze und den gebundenen
Konstantenbeweis. Python und JS rekonstruieren die tatsächlichen Kästen und
alle Metadaten unabhängig. Erst dann wird die lineare Polynomzeile in den
Farkas-Kontext aufgenommen. Fehlt ein Lage- oder Winkelbereich, darf sie nicht
verwendet werden. Eine exakte Koordinatenkontraktion kann daraus die Winkelbox
verkleinern und neu zentrieren; die gesamte ursprüngliche Winkelbox wird dabei
weiter durch die gespeicherte notwendige Zeile bewiesen abgedeckt.
