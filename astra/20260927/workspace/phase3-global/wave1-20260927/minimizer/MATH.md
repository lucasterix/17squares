# Mathematischer Vertrag des uniformen Abstiegsfilters

## Aussage

Für jede Posebox B, deren NO_MINIMIZER-Zertifikat `checker.py` akzeptiert, enthält B **keinen lokalen und damit keinen globalen Minimierer** der Behälterseite L unter den wirklichen Packungsbedingungen. Die Aussage ist bedingt auf echte Packungen in B; B darf auch gar keine Packung enthalten. Es wird keine geometrische Leerheit behauptet.

Die Eingaben sind geschlossene rationale Intervalle für (x_i,y_i,t_i,L), t_i=tan(θ_i/2), -1≤t_i≤1. Jedes θ_i bleibt unabhängig frei. Die im Pilot benutzten Boxen sind eine endliche kleine Teilfamilie, keine Rootdeckung. Randkontakte der Quadrate sind zulässig.

## Richtungssemantik

Der Zertifikatsvektor hat die Reihenfolge `(xdot_0,ydot_0,ω_0,…,xdot_(n−1),ydot_(n−1),ω_(n−1),Ldot)` mit **ω_i=dθ_i/dε in Radiant** und Ldot=-1. ω ist NICHT dt/dε. Der geprüfte Weg ist

`c_i(ε)=c_i+ε v_i`, `θ_i(ε)=θ_i+ε ω_i`, `L(ε)=L−ε`.

In der Half-angle-Koordinate gilt lokal `dt_i/dε=(1+t_i²)ω_i/2`. Dass checker.py die Gradienten über `J(w)` und `J(n)` bildet, entspricht genau der θ-Ableitung. Der Weg darf die Suchbox, die t-Intervallgrenzen, ihre künstlichen Kachelwände und den eingegebenen L-Bereich verlassen. Die Minimierung betrifft die ursprüngliche Geometrie; diese Grenzen sind keine physikalischen Nebenbedingungen. Bei t=±1 kann ein Winkellift fortgesetzt werden; derselbe geometrische Winkel darf in einem anderen Chart dargestellt werden.

## Exakte Intervallgeometrie

Für t∈[-1,1] ist `sin θ=2t/(1+t²)` monoton. `cos θ=(1−t²)/(1+t²)` hat dort sein einziges inneres Maximum bei t=0; Endpunkte und gegebenenfalls 0 liefern sichere rationale Intervallhüllen. Nenner sind stets positiv. Alle weiteren Intervalloperationen benutzen Python Fraction ohne Floating-Point-Akzeptanz.

Für jedes Quadrat sind alle vier gedrehten Vertexoffsets w_k und die vier Kantennormalen n_j eingeschlossen. Alle 16 Vertex-Wandrows werden behandelt. Für ein geordnetes Paar (a,b) und eine Kante j von b lautet das Separationsstück

`g_(a,k;b,j) = n_(b,j)·(c_a−c_b+w_(a,k))−1/2 ≥ 0`, k=0,…,3.

Die acht Stücke pro ungeordnetem Paar sind die vier Kanten jedes Elternquadrats. Ihre Vereinigung ist exakt die Möglichkeit disjunkter Inneren (Separationsachsensatz). Ein Stück wird nur verworfen, wenn irgendeine seiner Rows auf der ganzen Box eine strikt negative obere Schranke hat. Damit ist jede tatsächlich gültige Trennkante eines echten Paars weiterhin enthalten.

Hat ein Stück vier strikt positive untere Rowgrenzen, ist das ganze Paar in B mit positiver Reserve getrennt. Solch ein Paar braucht nicht aktiv geschützt zu werden; durch Stetigkeit bleibt es für ausreichend kleine Bewegung getrennt. Sonst werden aus ALLEN nicht verworfenen Stücken alle Rows mit unterer Grenze≤0 geschützt. Eine echte aktive Row eines gewählten gültigen Stücks kann niemals aus dieser Liste fehlen. Die Liste kann viel zu groß sein; dies führt nur zu fehlenden Zertifikaten.

Für Wandrows mit strikt positiver Untergrenze gilt ebenfalls Reserve. Ist eine Wandrow auf der ganzen Box strikt negativ, oder sind alle acht Stücke eines Paars unmöglich, liefert die Baseline ein EMPTY-Blatt. Diese Baseline ist nur elementare Intervallleerheit, kein vollständiger oder starker Geometriesolver.

## Ableitungen und Satzbeweis

Für `g=n_b·(c_a−c_b+w_a)−1/2` sind die Ortsableitungen +n_b auf a und −n_b auf b. Die Winkelableitungen lauten

`∂g/∂θ_a = n_b·J(w_a)`,
`∂g/∂θ_b = J(n_b)·(c_a−c_b+w_a)`.

Wandrows haben Ortsableitung ±e, Winkelableitung ±e·J(w), und bei rechter/oberer Wand zusätzlich ∂g/∂L=1. Die Gradientenintervalle in checker.py enthalten diese Ableitungen für jeden Punkt der ganzen Box.

Der Checker verlangt Ldot=-1 und für jede geschützte Row eine **strikt positive** rationale Untergrenze auf `∇g·v`. Sei nun z irgendeine echte Packung in B. Wähle für jedes Paar irgendeines seiner gültigen Separationsstücke. Es wurde nicht verworfen. Alle dort aktiven Rows sind geschützt, außer bei einem uniform strikt getrennten Paar, wo keine aktive Row benötigt wird. Alle aktiven Wandrows sind geschützt. Also haben alle aktiven Nebenbedingungen strikt positive Ableitung. Nicht aktive Nebenbedingungen haben am Punkt z positive Reserve. Es gibt nur endlich viele glatte Rows. Daher bleiben alle ausgewählten Rows für ein genügend kleines ε>0 nichtnegativ, während L um ε fällt. Das ergibt eine echte bessere Packung und widerspricht lokaler Minimalität. □

Eine gemeinsame explizite ε-Zahl wird nicht exportiert und ist für diese notwendige Minimiererbedingung nicht nötig: Der Beweis liefert für jeden möglichen Punkt z ein positives ε. Es gibt keine Annahme von Kontaktgenericity, isolierter Lösung, Starrheit oder KKT-Regularität. Keine Bewegung bei bloß konstantem L wird als Abstieg gezählt.

## Produzent, Checker und Vertrauensgrenze

SciPy/HiGHS liefert nur eine Kandidatenrichtung. Die LP benutzt robuste Gradientenintervalle und die Suchbeschränkung |v_k|≤20 für die Posekomponenten. Diese Beschränkung gilt nur für den Kandidatensucher und schränkt die mathematische Aussage erfolgreicher Zertifikate nicht ein. Der Checker prüft den dyadisch rationalisierten Vektor exakt und benötigt weder SciPy noch SymPy.

Produzent und Checker benutzen dieselbe Geometriefunktion aus checker.py; das ist **keine unabhängige zweite Implementierung**. Unabhängiges Gegenlesen und Replay durch einen anderen Agenten gehören deshalb zur Freigabe dieser Pilotartefakte. OPEN bedeutet nur kein vorgelegter Beleg, nicht Existenz einer Packung oder eines Minimierers.

## Separater Obstruktionsbeleg

`obstruction.py` darf für eine primäre Box die protected-Rows am rationalen Boxmittelpunkt auswerten und nichtnegative rationale λ mit `Σλ∇g=e_L` nachweisen. Wenn dies exakt gelingt, kann kein Richtungsvektor mit Ldot=-1 alle diese Rows strikt verbessern: sein Skalarprodukt mit der Summe wäre gleichzeitig strikt positiv und -1.

Dieser Satz gilt auch ohne die numerische Geschwindigkeitsgrenze20. Er betrifft aber nur das bewusst konservative VEREINIGTE Rowcover. Der Mittelpunkt kann geometrisch unzulässig sein; Rows verschiedener Stücke können dort nicht gleichzeitig ein echtes aktives System bilden. Der Beleg ist daher weder ein echter KKT-Punkt noch eine Existenzbehauptung noch ein Hindernis gegen fallabhängige Abstiegsrichtungen oder andere Minimiererfilter. Er isoliert eine konkrete algorithmische Ursache fehlender Breitenrobustheit.
