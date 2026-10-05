# Neigungsabhängige rationale Paarkonflikte

**BEWIESEN – Trennachsensatz und quadratische Tensor-Bernstein-Schranke.**
Der Satz bezieht sich auf die expliziten rationalen äußeren Poseboxen. Ihre
vollständige notwendige Überdeckung eines ganzen Packungsknotens und der
ältere Float-Graph sind davon getrennte Prüfvoraussetzungen.

Für ein Quadrat mit Halbwinkeltangens u schreibe
D(u)=1+u², C(u)=1−u², S(u)=2u. Seine unnormalisierten Seitenrichtungen sind
U=(C,S), V=(−S,C); die eigentlichen Einheitsrichtungen entstehen durch
Division durch D. Beide Posewinkelintervalle liegen in (−1,1) und haben
ein festes Vorzeichen, wobei ein Endpunkt null sein darf. Damit hat jede
Komponente einer der vier gerichteten Seitennormalen N=±U,±V ein festes
Vorzeichen auf dem ganzen Intervall.

Sei A das Normalenquadrat, B das andere Quadrat, Δ=z_B−z_A. Jede
Trennstellung muss für mindestens eine der acht gerichteten Normalen
sämtliche vier Ungleichungen

    P_(σ,τ) = (N·Δ−D(u)/2)D(v)
              + N·(σ U(v)+τ V(v))/2 ≥ 0,    σ,τ∈{−1,1},

erfüllen. Die vier Vorzeichenpaare erfassen die Projektionen sämtlicher
Ecken von B. Da die kleinste dieser Projektionen die negative Stützweite
von B ist, entspricht ihre gemeinsame Nichtnegativität genau der
Trennbedingung. Die positiven Nenner D(u),D(v) verändern kein Vorzeichen.

Aus den rationalen Lageboxen folgt eine Rechteckhülle für Δ. In P wähle
für jede Lagekomponente den oberen oder unteren Δ-Endpunkt entsprechend
dem festen Vorzeichen der zugehörigen N-Komponente. Dadurch entsteht ein
Polynom P⁺(u,v)≥P für alle erlaubten Zentren. Es hat Grad höchstens zwei
in jeder Winkelvariablen.

Die quadratischen Bernstein-Koeffizienten einer univariaten Komponente
q(t)=q₀+q₁t+q₂t² auf [a,b] sind

    q(a),  q₀+q₁(a+b)/2+q₂ab,  q(b).

Auf dem Produkt zweier Intervalle ist die entsprechende Tensorbasis
nichtnegativ und ihre neun Basisfunktionen summieren sich zu eins.
Deshalb ist P⁺ überall höchstens sein größter Tensor-Koeffizient. Findet
man für eine gerichtete Normale ein Vorzeichenpaar (σ,τ), dessen neun
Koeffizienten strikt negativ sind, kann diese Normale nicht trennen.
Sind alle acht gerichteten Normalen so ausgeschlossen, überlappen alle
Stellungen aus beiden Poseboxen im Inneren. Der Konflikt p_A+p_B≤1 ist
geometrisch gültig, einschließlich möglicher Randkontakte im Behälter.

`bernstein_pose_pairs.py` benutzt einen Float-Vorfilter, aber übernimmt
ausschließlich anschließend rational bestätigte Paare. Für jede der acht
Normalen speichert das Zertifikat den gewählten Vertex und die exakte
obere Schranke. Python rekonstruiert diese Tensor-Koeffizienten; der
unabhängige JS-Prüfer rekonstruiert das bivariate Polynom und führt eine
eigene rationale Basistransformation aus. Die Paarliste wird an die
Domänendatei durch SHA-256 gebunden. Der Float-Vorfilter ist keine Prämisse
der Gültigkeit: Übersehene Paare schwächen lediglich den Graphen.
