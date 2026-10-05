# Achsenersetzung an der rechten Wand

**BEWIESEN.** A hat `a∈[0,1/100]` und eine Mittelpunktshöhe zwischen 1/2 und
T−1/2. Ersetze A durch A′ mit Mittelpunkt `(T−1/2,A_y)` und Winkel 0.
Universell getrennte Nachbarn bleiben getrennt. Für jeden übrigen B verlangen
wir `b=t_B∈[−21/50,0]` und nur folgende mögliche ursprüngliche Trennachsen:
`−u_A` von A nach B, oder `v_B` von B nach A. Für die erste Achse wird außerdem
`A_y−B_y≤d≤(1−e²)/(2(1+e²))−1/100` geprüft, `e=1/100`.

Setze `c_A=cos θ_A`, `s_A=sin θ_A`, `c=cos θ_B`, `k=−sin θ_B≥0`.
Auf dem Blockintervall gelten `c>0`, `k≤4c/3` und `c−k≥−1/50`.
Die letzte Aussage folgt aus
`1−b²+2b+(1+b²)/50=51/50−49b²/50+2b≥891/125000>0`
auf `[−21/50,0]`; dieser Ausdruck ist dort monoton zunehmend.

Für die erste Trennachse ist die Blockhalblänge entlang u_A
`h_B(u_A)=[c_A(c+k)+s_A(c−k)]/2`. Wände geben
`A_x≤T−h_A`, `h_A=(c_A+s_A)/2`. Also

`B_x+(c+k)/2 ≤ T−h_A−1/(2c_A)−(c−k)tan θ_A/2
                         +(A_y−B_y)tan θ_A`.

Der abgezogene Betrag ist mindestens 1, denn

`h_A+1/(2c_A)+(c−k)tan θ_A/2−d tan θ_A−1
 = (c_A+1/c_A)/2−1
   +tan θ_A [c_A/2+(c−k)/2−d] ≥0`.

Hier ist der erste Summand nichtnegativ durch `(c_A−1)²/(2c_A)≥0`, der
zweite durch die Höhenbedingung und `c_A≥(1−e²)/(1+e²)`. Daher liegt das
ganze B links von x=T−1 und ist vom neuen A′ horizontal getrennt.

Für die zweite Achse wählen wir w=v_B=(k,c). Der minimale Stützwert von A′
ist mindestens derjenige von A, weil A_x≤T−h_A und

`min_A′ w·x−min_A w·x
 ≥ k(c_A−1)+c(c_A+s_A−1)/2
 = a/(1+a²) [c−a(c+2k)] ≥0`.

Die letzte Ungleichung folgt aus `k≤4c/3`, `a≤1/100`.
Die ursprüngliche Trennung `max_B w·x≤min_A w·x` bleibt erhalten.
Alle anderen Nachbarn werden über rationale x-/y-Abstände der gesamten neuen
Höhenbox geprüft. A′ liegt im Behälter. Dies beweist die Ersetzung.

`right_wall_axis_normalform_v1` dokumentiert die acht Achsenoptionen,
ausgeschlossene Optionen mit rationalen Taylorobergrenzen, universelle Abstände
und die Höhenreserve. Python und JS rekonstruieren den Beleg unabhängig.
Der Typ ist eine notwendige Normalform, kein Ausschlussblatt.
