# Geometrisch inkompatible Posen und zwangsläufig besetzte Gruppen

**BEWIESEN (abstrakter Satz).** Sei eine gültige endliche Poseüberdeckung
gegeben. Jedem Quadrat einer Packung wird genau eine überdeckende Pose
zugewiesen. Die binären Besetzungsvariablen seien x_v. Eine Kante uv darf
nur dann benutzt werden, wenn die gleichzeitige geometrische Realisierung
von u und v exakt ausgeschlossen ist. Sei G eine Posegruppe mit
Σ_(v∈G) x_v=q, q eine positive ganze Zahl. Für eine Pose j sei B⊆G die
Menge der mit j ausgeschlossenen Posen. Dann gilt

    Σ_(v∈B) x_v + q x_j ≤ q.

Beweis: Für x_j=1 ist jede Variable aus B null, nach der Bedeutung der
Kanten. Für x_j=0 ist die Summe über B höchstens die gesamte Gruppensumme
q. Das beweist beide binären Fälle. Eine geometrische Ladungsbehauptung
ist dafür nicht erforderlich. Für q=1 ist dies eine Cliquenzeile, auch
wenn die gegenseitige Unverträglichkeit aller Gruppenposen aus einer
Zählgleichung und nicht aus einzelnen geometrischen Paarkanten folgt.

**BEWIESEN (Verwerfung).** Bei q=1 kann eine Pose j verworfen werden,
wenn sie mit jeder verbleibenden Pose aus G geometrisch unverträglich
ist. Nach Setzung bereits exakt verworfener Variablen auf null bleibt
die Gruppengleichung erhalten. Deshalb ist wiederholte Anwendung gültig.
Eine leere Zwangsgruppe widerspricht ihrer Besetzungszahl eins.

Im bedingten Zehn-Gruppen-Fenster des Burns-Piloten liefern die zehn
getrennten Kapazität-eins-Selektorgruppen die Gleichungen eins. Dazu
kommen die drei übrigen physischen Eckgruppen aus der gemeinsamen
Hug-Zuordnung. Zwei der drei Kernquadrate liegen bereits in den festen
Gruppen; alle übrigen Kernposen haben deshalb zusammen Besetzungszahl
eins. Die letzte Gleichung ist nur unter den Fensterhypothesen gültig.
Sie ist keine globale geometrische Kapazität-eins-Aussage über den ganzen
Kern. Die Gesamtheit besitzt vierzehn zwangsläufig besetzte Gruppen.

**Evidenz der Implementierung:** `common_pose_pool_pilot.py --window
--group-links` benutzt derzeit den vorhandenen Float-Paargraphen.
Der abstrakte Satz ist BEWIESEN; die konkreten Zeilen und Verwerfungen
dieses Suchpiloten sind **NUMERISCH**, bis sämtliche benutzten Kanten
und zugrunde liegenden Überdeckungen unabhängig rational geprüft sind.
Eine endliche Verwerfung dieser Art wird nicht als vollständige
Wurzelüberdeckung ausgegeben. Für ein exaktes Zertifikat genügen die
Gruppengleichungen, die referenzierten exakten Kanten und eine endliche
geordnete Verwerfungsliste beziehungsweise rationale LP-Kombination.
