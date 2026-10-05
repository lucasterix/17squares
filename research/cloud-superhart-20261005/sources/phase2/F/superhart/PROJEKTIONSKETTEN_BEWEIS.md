# Rationale Projektionsketten für gemeinsame Posebelegungen

**BEWIESEN.** Jede Pose ist eine rationale äußere Box in x,y,u, mit
u=tan(theta/2), |u|<1 und festem Vorzeichen. Ihre globale Überdeckung
bleibt eine gesonderte Voraussetzung.

Als skalare Projektion z benutze man x, y, x+y oder x-y. Die zweite
Koordinate w ist entsprechend y, x, x-y oder x+y. Ein Paar getrennter
Quadrate hat eine der acht gerichteten Seitennormalen als Trennrichtung.
Für jede Richtung und jeden Vertex des anderen Quadrats gilt notwendig

    P = A(u_owner) D_other (z_j-z_i)
        + B(u_owner) D_other (w_j-w_i) - H(u_owner,u_other) >= 0.

Hier entsteht H aus dem halben Eigenquadrat und dem gewählten anderen
Vertex. Bei Besitzer j wird das Normalenvorzeichen für die relative
Zentrumskoordinate j-i umgekehrt; der Vertexterm behält seine ursprüngliche
Richtung. Die Herleitung ist dieselbe Vertex-Trennbedingung wie im
rationalen Paartest. Die Winkelfunktionen sind quadratische Polynome.

Sei [wl,wh] eine äußere Box für w_j-w_i. Um
z_j-z_i>=b zu beweisen, genügt für die betreffende Trennrichtung:

1. Alle drei Bernstein-Koeffizienten von A sind strikt positiv.
2. Für einen Vertex sind sämtliche neun Tensor-Bernstein-Koeffizienten
   von H-b A D_other-wl B D_other und von
   H-b A D_other-wh B D_other nichtnegativ.

Dann ist A D_other>0. Beide Endpunktprüfungen gelten durch die
Bernstein-Hülleneigenschaft für alle Winkel. Linearität in w gibt
H-b A D_other-w B D_other>=0 auf dem ganzen Intervall. Mit P>=0
folgt daher A D_other (z_j-z_i-b)>=0 und die behauptete Projektion.

**Vollständige Richtungsprüfung.** Für jede der acht Richtungen muss
entweder dieser Projektionsnachweis oder ein strikt negativer
Vertex-Bernstein-Paartest vorliegen. Deshalb gilt dieselbe Projektion
unabhängig davon, welche Richtung die tatsächlichen Quadrate trennt.
Die numerisch vermutete Kontaktfolge ist keine Prämisse. Wird b nur
durch einen Float-Vorfilter gefunden, bleibt der Vorschlag NUMERISCH
bis zur vollständigen rationalen Acht-Richtungs-Prüfung.

**Kettenschluss.** Jede solche Paarbedingung wird als
z_i<=z_j-b geschrieben. Die Posebox liefert zusätzlich z_i<=hi_i
und -z_i<=-lo_i. Mit einer Konstantenvariable z_*=0 bilden diese
Ungleichungen gerichtete Kanten z_v<=z_u+c. Ein geschlossener
gerichteter Weg mit strikt negativer rationaler Kostensumme widerspricht
seiner eigenen Summe 0<=sum c. Alle auf dem Weg verwendeten gesamten
Poseboxen können somit nicht gemeinsam besetzt sein.

Die Belegungsklausel verbietet nur die gemeinsam verwendeten Posen.
Übrige Quadrate bleiben beliebig. Ein negativer Kreis und die
zugehörigen exakten Richtungstests bilden ein lokales Zertifikat.
Weder ein einzelner Kreis noch eine endliche unvollständige Sammlung
schließt einen ganzen Klassenknoten. Dafür ist weiterhin vollständige
notwendige Poseüberdeckung und ein kompletter endlicher Ausschluss
aller restlichen Belegungen erforderlich.
