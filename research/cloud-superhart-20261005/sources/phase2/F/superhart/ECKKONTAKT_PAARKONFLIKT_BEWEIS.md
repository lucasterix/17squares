# Winkelgekoppelter Eckkontakt im Paar-Ausschluss

**BEWIESEN, unter der bereits bewiesenen Ecknormalform.** Dieser Ausschluss
setzt voraus, dass die Packung zuerst durch die in
`ECK_CHIRALER_KONTAKT_BEWEIS.md` bewiesenen erhaltenden Operationen
normalisiert wurde. Er schließt keine beliebigen, nicht normalisierten
Lagefenster aus.

Die physikalischen Ecken sind 1 unten rechts, 2 oben rechts und 3 oben
links. Mit σ₁=σ₃=−1 und σ₂=1 ist bei einem strikt positiven lokalen
Winkel der verbleibende Kontakt der unteren lokalen Wand; bei einem
strikt negativen lokalen Winkel der linken lokalen Wand. Nach Rückrotation
ist die Kontaktachse y, falls sign(t)σ=1, andernfalls x. Für eine rechte
oder obere Wand gilt die exakte Kontaktgleichung z=T−h(t), für eine linke
oder untere Wand z=h(t), mit

    h(t)=(1−t²+2|t|)/(2(1+t²)).

Am Winkel null bleiben ausdrücklich beide Wandkontakte zulässig. Auf einem
Winkelband mit Endpunkt null darf die bevorzugte Kontaktgleichung daher
nur benutzt werden, wenn der andere Kontakt geometrisch unmöglich ist:
Seine Kontaktkoordinate wäre 1/2 bzw. T−1/2 und muss außerhalb der
entsprechenden geschlossenen Lagebox liegen. Bei einem reinen Nullband
wird keine zusätzliche chirale Gleichung verwendet.

Im vollständigen Paartrennungstest aus
`WANDHOEHEN_PAARKONFLIKT_BEWEIS.md` ersetzt Modus 2 sowohl die untere als
auch die obere Schranke der Kontaktachse durch diese gleiche Funktion.
Alle anderen Koordinaten behalten ihre gültigen Lage- oder Wandhöhen-
Schranken. Jede gewählte Seitennormale hat auf einem einseitigen Band mit
|t|<1/2 komponentenweise festes Vorzeichen. Daher liefert die Substitution
weiterhin eine obere Schranke des notwendigen Vertex-Ausdrucks. Nach
Multiplikation mit den positiven Nennern entsteht das bereits verwendete
Polynom vom Grad höchstens (4,2). Sind seine 15 rationalen
Tensor-Bernstein-Koeffizienten für einen Vertex strikt negativ, ist diese
Trennrichtung unmöglich. Ein Nachweis für alle acht Trennrichtungen
beweist die Unverträglichkeit beider Posen in jeder normalisierten Packung.

Die gesamte Verwendung im globalen Modell benötigt zusätzlich den Beweis,
dass die Ecknormalisierung die Klassenhypothesen erhält und dass die
normalisierten Posendomänen alle so erhaltenen Packungen überdecken.
Ein Paarnachweis alleine ist kein Ganzknotenabschluss und kein Baum-Replay.
