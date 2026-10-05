# Winkelabhängige Wandabstände in Projektionsketten

**BEWIESEN.** Es werden volle Einheitsquadrate im Behälter [0,T]^2 betrachtet.

Für t=tan(theta/2), |t|<1, D=1+t², C=1−t², S=2t ist der
halbe kartesische Stützradius bei festem Vorzeichen von t gleich

    h(t) = (C+|S|)/(2D).

Daher liegen beide Zentrumskoordinaten zwischen h(t) und T−h(t).
Folglich gelten für x+y die Grenzen 2h(t), 2T−2h(t), und für
x−y die Grenzen 2h(t)−T, T−2h(t). Zusätzlich bleiben alle gespeicherten
äußeren Poseboxgrenzen gültig. Jede einzelne dieser Grenzen darf
verwendet werden; das Minimum/Maximum zweier Grenzen muss nicht separat
symbolisch berechnet werden.

Betrachte eine notwendige Vertex-Trennbedingung für eine Seitennormale
mit Besitzer o und anderem Quadrat a. Für z=x,y,x+y oder x−y gilt
wie im Projektionskettenbeweis

    A D_a Delta_z + B D_a Delta_w − H >= 0.

Ist A überall positiv und hat B festes Vorzeichen, ersetzt man Delta_w
in H−b A D_a−B D_a Delta_w durch die passende obere Grenze (B>=0)
oder untere Grenze (B<=0). Die hierfür verwendeten einzelnen Grenzen
für w_i,w_j sind von der Form m+k h(t). m ist rational und k ist
0, +/-1 oder +/-2. k=0 bedeutet die konstante äußere Poseboxgrenze.

Nach Multiplikation mit dem positiven D_o wird die notwendige Prüfung

    D_o(H−b A D_a)
      − B [D_o D_a (m_j−m_i)
           + k_j (D_o D_a/D_j) H_j
           − k_i (D_o D_a/D_i) H_i] >= 0,

wobei H_i=(C_i+|S_i|)/2. Die Quotienten sind hier Polynome, da o,a
exakt i,j sind. Der Grad ist höchstens vier im Besitzerwinkel und
zwei im anderen Winkel. Nichtnegative Tensor-Bernstein-Koeffizienten
beweisen die Ungleichung im ganzen Winkelrechteck. A>0 und B>=0 bzw.
B<=0 werden unabhängig über ihre quadratischen Bernstein-Koeffizienten
geprüft. Bei wechselndem B-Vorzeichen bleibt die alte konstante
Intervallprüfung verfügbar.

Aus der ursprünglichen Trennbedingung folgt dann Delta_z>=b.
Wie bisher muss jede der acht Richtungen entweder exakt unmöglich
sein oder dieselbe Projektion erzwingen. Ein negativer rationaler
Kreis ist ein Widerspruch. Float-Sichtung und eine vermutete Kontakt-
richtung sind keine Beweisvoraussetzungen.

Das ist eine stärkere lokale Geometriebedingung. Ein Ganzknotenabschluss
benötigt weiterhin vollständige Poseüberdeckung und einen vollständigen
Restbelegungsschluss. Die neue Schranke allein behauptet keinen solchen
Abschluss.
