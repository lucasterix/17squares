# Früher unabhängiger Reviewvertrag für den physischen Stressfilter

Stand27.09.2026, vor Review der Produktionszertifikate. Dies ist der mathematische Kontrakt, keine Behauptung neuer Boxabschlüsse.

## Sounde Generatorfamilie

Für jeden geordneten Paarindex a≠b, jeden Vertex p_a von QuadratA und jede nach außen gerichtete Einheits-Kantennormaleν_b vonB betrachte g=ν_b·(p_a−c_b)−1/2. Ein echter physischer Generator verlangt gleichzeitig:

1. g=0: der Vertex liegt auf der Trägerlinie der B-Kante.
2. p_a∈B: alle vier B-Halbebenen erfüllt; insbesondere der Vertex liegt tatsächlich auf dem endlichen Kantensegment.
3. GanzA liegt in der äußeren geschlossenen Halbebene dieser B-Kante: ν_b·(p_{a,k}−c_b)−1/2≥0 für alle vier A-Vertices. Dadurch istν_b eine echte trennende Drucknormale, nicht nur eine zufällig aktive Kantenlinie.

Der Gradient in den originalen Zentren-/Winkelkoordinaten ist der physische Wrench:

w_{c_a}=ν_b, w_{c_b}=−ν_b, w_{θ_a}=ν_b·J(p_a−c_a), w_{θ_b}=Jν_b·(p_a−c_b), w_L=0.

Da Jν·r=−ν·Jr, stimmen die beiden Winkelkomponenten mit den Momenten am gemeinsamen Punkt überein. Bei Verwendung von t=tan(θ/2) muss jede Winkelkomponente zusätzlich mit2/(1+t²) multipliziert werden. Posewerte, Gradienten und Testvektor müssen dasselbe Koordinatensystem benutzen.

Jeder in PLANAR_CONTACT_COMPLEX bewiesene extreme physische Paarwrench besitzt eine solche Darstellung: Segmentendpunkte sind Vertices mindestens eines Körpers; beim punktförmigen Kontakt stammt jeder extreme gemeinsame Normalenstrahl von einer Kante mindestens eines Körpers. Dafür müssen beide geordneten Paarrichtungen angeboten werden. Eine Kontaktstrecke kann ihre beiden Endpunkte aus verschiedenen Richtungen beziehen. **Gemischte gleichzeitig gültige SAT-Stücke desselben Paars sind daher zulässig und dürfen nicht durch genau-ein-Stück-Regeln ausgeschlossen werden.**

Wandgeneratoren stammen von tatsächlich auf der Wand liegenden Quadratvertices. Bei rechter/oberer Wand istw_L=1, bei linker/untererw_L=0. Container-Eckkontakte dürfen beide Wandnormalen beitragen. Isolierte/rattlerartige Körper dürfen ohne positiven Stress bleiben. Der äußere Containerknoten ist kein frei beweglicher zusätzlicher Körper.

## Sichere Intervall-Verwerfung

Ein Generator darf nur verworfen werden, wenn eine notwendige Kontaktbedingung auf der **gesamten** Box unmöglich ist. Sichere hinreichende Tests sind:

- 0 liegt nicht im rigorosen Intervall von g;
- irgendeine andere B-Halbebene besitzt eine strikt positive Untergrenze fürν_{b,e}·(p_a−c_b)−1/2, sodass p_a∉B überall;
- irgendein A-Vertex besitzt eine strikt negative Obergrenze fürν_b·(p_{a,k}−c_b)−1/2, sodass die ganze-A-Außenhalbebene unmöglich ist;
- bei Wänden liegt0 nicht im Intervall der entsprechenden Wandkontaktfunktion;
- ein separat geprüfter exakter Widerspruch des gesamten notwendigen Kontaktconditionssystems.

Gleichheit darf nicht verworfen werden. Ein Intervall, das0 berührt, bleibt möglich. Kein Verwerfen allein wegen ungünstigem Mittelpunkt, FLOAT-Toleranz, nicht belegtem KKT-Support oder nur einem gewählten SAT-Zweig. Fehlen starke Filter, darf man unphysische Zusatzgeneratoren behalten: Das schwächt den Ausschluss, bleibt aber sound. Einen möglichen echten Generator zu verlieren wäre unsound.

Für edge–edge-Kontakte werden beide wirklichen Segmentendpunkte und bei vertex–vertex alle zulässigen Extremalnormalen erfasst; ein doppelter Generator schadet nicht. Normierungs-/Chartgrenzen dürfen nicht als zusätzliche physische Wände eingeführt werden. Ein Vorzeichenwechsel einer Normalen ohne gleichzeitigen Rollentausch verändert den Wrench und ist kein freier Symmetrietrick.

## Kegelausschluss statt direkter geometrischer Abstieg

Am lokalen Seitenlängenminimierer gilt nach dem unabhängig geprüften physischen Stresstheorem e_L=Σρ_j w_j, ρ_j≥0. Liefert ein rationaler Vektorv mitv_L=−1 auf der ganzen Box für jeden verbleibenden möglichen physischen Generator die rigorose Ungleichung w_j·v≥0, so wäre −1=e_L·v=Σρ_j(w_j·v)≥0: Widerspruch. Das Blatt darf **NO_MIN** heißen.

Nichtstrikte≥0 genügt wegen der strikt negativen Zielkoordinate. Es wird kein direkt zulässiger Abstieg behauptet; v darf physischen Constraints in erster Ordnung nicht strikt genug verbessern. Die Logik verwendet ausschließlich die notwendige Kegelidentität. Umgekehrt bedeutet fehlenderv keinen Minimierer und keine Machbarkeit. UNKNOWN bleibt OPEN.

Paarwrenches haben exaktw_L=0. Ein reiner Paarstress kann e_L nicht darstellen. w_L der oberen/rechten Wände darf nicht vergessen, normalisiert oder mit falschem Vorzeichen eingesetzt werden. Falls eine Box sämtliche positiven-L-Wandgeneratoren nach exakt sounden Tests verliert, istv=−e_L ein zulässiges Kegelausschlusszertifikat.

## Anforderungen an den unabhängigen Replay

Der Checker rekonstruiert Boxen und sämtliche Kandidatengeneratoren selbst, prüft jeden Ausschluss und jeden verbleibenden Skalarproduktsbound exakt beziehungsweise mit rigorosen rationalen Intervallen. Die vom Produzenten übermittelte reduzierte Generatorliste darf nicht als vollständig vorausgesetzt werden. Dimensions-/Koordinatenbindung, v_L=−1, Quell-/Boxhashes, negative Kontrollen und alle32 Originalboxen sind Pflicht. Jeder Generator darf inklusive Ausschlussgrund maschinenlesbar protokolliert werden.

Kontrollen: Phantomvertex auf Trägerlinie außerhalbSegment; echter partieller edge–edge-Kontakt; vertex–vertex-Doppelnormalen; Wand-Eckkontakt; θ/t-Koordinatenwechsel; positive-L-Wandkomponente; exact zero im Scalarprodukt akzeptieren; eine negative rationale Verletzung auch bei10^-20 verwerfen. Kein NO_MIN wird zu EMPTY oder neuem globalen Bound befördert.
