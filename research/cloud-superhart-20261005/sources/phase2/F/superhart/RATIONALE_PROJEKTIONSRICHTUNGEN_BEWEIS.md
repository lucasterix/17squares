# Projektionsketten in rationalen Richtungen

**BEWIESEN.** Die Projektionsketten brauchen keine der vier bisherigen
festen Richtungen. Wähle zwei linear unabhängige rationale Vektoren
(p,q) und (r,s). Für z=px+qy und w=rx+sy gilt exakt

    N·Δcentre = A Δz + B Δw,
    A=(s Nx−r Ny)/(ps−qr),
    B=(−q Nx+p Ny)/(ps−qr).

Das folgt durch Invertieren der 2×2-Koordinatenmatrix. Jede ursprüngliche
Seiten-Trennbedingung wird damit genau umgeschrieben. Bei A>0 folgt eine
untere Schranke für Δz. Wie zuvor wird für jede der acht Trennrichtungen
entweder ihre Unmöglichkeit oder die gleiche Abstandsforderung bewiesen.
Alle Vorzeichen-, Vertex- und Bernsteinprüfungen bleiben vollständig.

Für einen enthaltenen Einheitsquadratmittelpunkt gelten x,y∈[h,T−h].
Daher gilt für w=rx+sy

    T(min(r,0)+min(s,0))+(|r|+|s|)h ≤ w,
    w ≤ T(max(r,0)+max(s,0))−(|r|+|s|)h.

Zusätzlich gelten die durch die Lagebox errechneten rationalen Endpunkte.
Je nach Vorzeichen von B darf eine dieser bewiesenen Schranken gewählt
werden. Multipliziert man die notwendige Abstandsforderung mit den
positiven Nennern 1+t_owner² und 1+t_other², erhält man dieselben
rationalen Tensor-Bernstein-Prüfungen vom Grad höchstens (4,2). Bei einem
Vorzeichenwechsel von B benutzt die exakte Prüfung stattdessen beide
konstanten Lageendpunkte; die numerische Sichtung darf diesen Fall auch
ohne Gewinn zurücklassen.

Die negativen Differenzkreise schließen wie bisher: Summiert man die
nachgewiesenen gerichteten Abstands- und Boxbedingungen, verschwinden
alle z-Koordinaten. Eine strikt negative Kreissumme ist unmöglich.
Auch die bewiesene Verallgemeinerung auf disjunkte Posegruppen bleibt
unverändert gültig.

Die neuen festen z-Vektoren sind (2,±1), (1,±2), (3,±1), (1,±3),
(3,±2), (2,±3), jeweils mit w-Vektor (−q,p). Die ersten vier
Projektionsindizes behalten ihre ursprüngliche z- und w-Definition;
das vermeidet jede Umdeutung vorhandener Zertifikate. Das neue
Sammlungsformat heißt `rational_direction_projection_chain_collection_v1`;
für Gruppen heißt die Prüfmethode `rational_direction_wall_height_v1`.

Ein lokaler negativer Kreis ersetzt weiterhin weder die vollständige
Belegungsüberdeckung noch den Klassenprofil- und Baum-Replay.
