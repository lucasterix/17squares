# Globale Kapazität zwei für eine neigungsabhängige Posevereinigung

## 1. Endlicher Konfliktgraph — BEWIESEN

Gegeben seien endlich viele rationale Poseboxen für Mittelpunkt und
Halbwinkelparameter eines Einheitsquadrats. Für jede Box sei universelle
Selbstüberlappung bewiesen; sie kann höchstens ein Quadrat einer Packung
enthalten. Für ausgewählte Boxpaare seien universelle Überlappungszeugen
auf sämtlichen acht gerichteten Quadrat-Trennachsen bewiesen. Diese
Paare bilden die Kanten eines endlichen Graphen G.

Die exakten algebraischen Zeugen sind dieselben wie für Kapazität 1 in
`POSE_BEWEIS.md`: Eine streng kleinere Projektionsobergrenze als die
Untergrenze der beidseitigen Stützweite schließt jeden Trennachsenfall
aus. Jede Kante und jedes Selbstpaar wird unabhängig rekonstruiert.

## 2. Vereinigungs-Kapazität — BEWIESEN

Angenommen, G besitzt keinen unabhängigen Satz mit drei Vertices. Drei
verschiedene Quadrate in der Posevereinigung lassen sich je einer
überdeckenden Box zuweisen, deterministisch etwa der ersten passenden.
Zwei verschiedene Quadrate können nicht derselben Box zugewiesen sein
(Selbstüberlappung). Sie können auch nicht einem Kantenpaar zugewiesen
sein (universelle Paarüberlappung). Ihre drei Boxindizes bildeten daher
einen unabhängigen Dreiersatz, Widerspruch. Die ganze Vereinigung besitzt
somit Kapazität höchstens zwei. Sich überdeckende Boxen sind zulässig.

Die notwendige endliche Graphprüfung ist äquivalent dazu, dass der
Komplementgraph kein Dreieck hat. Für jedes Komplementkantenpaar i,j
müssen ihre Komplement-Nachbarmengen disjunkt sein. Ein unabhängiger
Bitmengen-Replay genügt; ein numerisches MILP-Optimum genügt nicht.

## 3. Ladung — BEWIESEN

Ein Quadrat erhält Zusatzladung η≥0, wenn seine tatsächliche Pose in
der Vereinigung liegt. Mitgliedschaft wird als **Oder**, nicht als Summe
der Boxmitgliedschaften, ausgewertet. Die Gesamtladung einer Packung
ist höchstens 2η. Acht D4-Bilder liefern zusammen die gültige Kappe 16η,
auch wenn ihre Gebiete sich überschneiden. Bei einem konservativen
Teiltrigger, der nur sicher enthaltene Lage-/Winkelgebiete erfasst,
bleibt dieselbe Kappe gültig. Klassenminima müssen den Trigger über die
vollständigen Winkelketten korrekt unterbewerten.

## 4. Echte Erweiterung / Suchzeuge — OFFEN

Ist der Komplementgraph bipartit, zerfällt die Vertexmenge in zwei
Kapazität-1-Cliquen. Ein solcher Kandidat wird nicht als neue
Kapazität-2-Verstärkung gewertet. Gesucht werden Kandidaten mit
nichtbipartitem, dreiecksfreien Komplement, etwa mit einem ungeraden
Zyklus. Nichtbipartitheit ist ein Suchkriterium; sie ist für die
geometrische Gültigkeit des Satzes nicht erforderlich.

Der erste Pilot wählt nur endliche numerische Dual-Quelllagen, deren
unabhängige Dreiersätze durch Überlappungen abgeschnitten sind. Erst
positive Preise rechtfertigen rationale kontinuierliche Poseboxen,
geometrische Kanten-/Selbstpaarreplays und die unabhängige endliche
Graphprüfung. Ein endlicher Punktzeuge allein ist weder ein globaler
Pose-Kapazitätssatz noch ein geschlossener Testknoten.
