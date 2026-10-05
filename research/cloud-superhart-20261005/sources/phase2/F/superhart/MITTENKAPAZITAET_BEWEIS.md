# Höchstens zwei Mid-Quadrate je Wand bei vier virtuellen Eckankern

## Voraussetzungen — BEWIESEN

Es gelten das vollständige Wandpotential aus `WANDPOTENTIAL_BEWEIS.md`
und die Ankersättigung aus `VIRTUELLE_ECKEN_BEWEIS.md`. Vier verschiedene
Eck-/Hugquadrate schöpfen die acht offenen Markerregeln bei Wandtiefe
D=6/5 und Markern s=999999999/10^9, T−s aus. Andere Quadrate meiden
deren offene Triggergebiete.

Ein gewöhnliches Mid-Quadrat besitzt an seiner tatsächlichen Wand
Normaltiefe ≤4/5 und Tangentialkoordinate x∈[6/5,T−6/5]. Diese Eigenschaft
folgt aus der Mid-Klassenbox und bleibt unter deren tatsächlicher
D4-Zuordnung erhalten. Seine kanonische absolute Neigung sei α∈[0,π/4].

## Zusätzliche uniforme Untergrenze — BEWIESEN

Für t=tan(α/2) ist q_{4/5}(α)>12/25. Nach Multiplikation mit der positiven
Zahl 250(1−t⁴) ist dies äquivalent zur Positivität

P(t)=5−75t+500t²−325t³+245t⁴.

Positive rationale Bernsteinuntergrenzen auf 16 lückenlosen Intervallen
über [0,20711/50000] bestätigen P>0. Der obere Endpunkt liegt über
tan(π/8). Für D=6/5 gilt außerdem q_D>2/5 durch die zuvor unabhängig
geprüfte Potentialfamilie.

## Wandkapazität — BEWIESEN

Weil x≥6/5>s−q_D und x≤T−6/5<T−s+q_D, kann ein Mid-Quadrat die beiden
Markergebiete nur auf der jeweils inneren Seite meiden. Deshalb

x≥s+q_D(α),    x≤T−s−q_D(α).

Angenommen, drei verschiedene Mid-Quadrate derselben Wand seien nach
x₁≤x₂≤x₃ sortiert. Der Wandabstandssatz bei Tiefe 4/5 liefert

x₃−x₁≥q_{4/5}(α₁)+2q_{4/5}(α₂)+q_{4/5}(α₃)>48/25.

Die beiden gesättigten Marker liefern dagegen

x₃−x₁≤T−2s−q_{6/5}(α₁)−q_{6/5}(α₃)<T−2s−4/5.

Die rationale Zielkonstante erfüllt T<2s+48/25+4/5. Die beiden
Abstandsschranken widersprechen sich. Daher gibt es **höchstens zwei
Mid-Quadrate an jeder tatsächlichen Wand**, unabhängig von den
Neigungen und davon, ob der zugehörige Eckanker ein Eck- oder
Hugquadrat ist.

Dies ist eine gemeinsame physische Zählaussage. Eine kanonische
D4-Klassenbox darf nicht mit einer fest gewählten tatsächlichen Wand
verwechselt werden.

## Endliche Wandzählungen — BEWIESEN / exakter Replay vorgesehen

Für m Mid-Quadrate ist die vollständige Menge zulässiger Wandzahlen
{(n₀,n₁,n₂,n₃)∈{0,1,2}⁴:Σnᵢ=m}. Für m=5 sind es 16 Vektoren in drei
D4-Bahnen; für m=6 zehn Vektoren in drei Bahnen; für m=7 vier Vektoren
in einer Bahn. Ein Anker, dessen physische Ecke oder Chiralität bereits
fixiert ist, verringert die verbleibende gemeinsame Symmetrie. Die
drei D4-Repräsentanten allein dürfen dann nicht ohne zusätzliche
Überdeckung eingesetzt werden; alle zehn bzw. vier Vektoren bleiben
eine gültige vollständige Fallliste.

## Reichweite — OFFEN

Die Aussage benötigt c+h=4. Sie gilt für Testknoten 0,1,2,4, nicht für
Testknoten 3 mit c+h=3. Sie liefert noch keinen Knotenausschluss. Die
geometrische Zuordnung der vier verschiedenen Anker zu den vier
virtuellen Ecken muss vor einem gemeinsamen Rahmenprofil ausdrücklich
behalten werden. Numerische gemeinsame Profile benötigen anschließend
vollständige Minima und unabhängige Ladungs-/Fallreplays.
