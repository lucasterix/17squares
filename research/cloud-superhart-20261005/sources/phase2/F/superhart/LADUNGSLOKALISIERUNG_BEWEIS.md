# Vollständige Lokalisierung durch das verbleibende Ladungsbudget

## 1. Ladungssatz — BEWIESEN

Seien nichtnegative Gewichte eines geometrisch gültigen Ladungssystems fest gewählt. Die Gesamtladung jeder Packung sei höchstens B. Für jede Klasse k seien n_k Quadrate vorgeschrieben und eine Untergrenze Γ_k für die Ladung jedes eingeschriebenen Kerns bewiesen. Setze δ=B−Σ_k n_k Γ_k. Die Kernladung ist höchstens die Ladung des Elternquadrats, weil die Regeltrigger monoton bezüglich der enthaltenen Punktmenge sind.

Falls δ<0, ist der Knoten ausgeschlossen. Andernfalls hat **jeder** Kern eines Quadrats der Klasse k Ladung höchstens Γ_k+δ: Eine größere Ladung ergäbe zusammen mit den Untergrenzen aller anderen Kerne eine Gesamtladung >B. Allgemeiner gilt für jede Teilmenge A der Quadrate Σ_{i∈A}(H_i−Γ_{k(i)})≤δ. Jeder Summand ist nichtnegativ. Der Satz braucht keine Referenznähe und keine unbewiesene Winkelannahme.

## 2. Vollständige endliche Lageüberdeckung — BEWIESEN

Eine rationale Winkelkette überdeckt alle Elternwinkel. Je Kettenglied besitzt der Elternmittelpunkt einen fest rational orientierten eingeschriebenen Kern. In dessen gedrehten Mittelpunktkoordinaten sind native Punkt- und Regelladungen endliche Summen gewichteter Rechteckindikatoren. Auf jedem offenen Anordnungsrechteck ist die Ladung konstant. Nur Rechtecke mit Ladung ≤Γ_k+δ müssen beibehalten werden. Ihr konservativer Schnitt mit dem zulässigen Mittelpunktkasten, abgeschlossen, bildet eine Überdeckung.

Auch Ereignisgrenzen sind erfasst: Die enthaltene Punktmenge an einer Grenze enthält die Punktmenge einer hinreichend nahen benachbarten offenen Zelle. Monotone geschlossene Regeltrigger und nichtnegative Gewichte geben dort mindestens deren Ladung. Eine niedrige Grenzlage liegt daher im Abschluss einer niedrigen Nachbarzelle. Degenerierte Mittelpunktdomänen verlangen gesonderte niedrigdimensionale Überdeckungen.

Eine Liste der K besten Sweepergebnisse ist **keine** Überdeckung. Alle niedrigen Anordnungszellen müssen erfasst werden. Ein begrenzter Export mit Überlauf oder eine ausgedünnte Winkelkette bleibt NUMERISCH und unvollständig.

## 3. Geometrische Ganzzahlprüfung — BEWIESEN

Alle D4-Bilder der verbleibenden Posegebiete werden in derselben physischen Ebene betrachtet. Jedem tatsächlichen Quadrat kann eine überdeckende Posezelle zugewiesen werden. Universelle Überlappung zweier Zellen auf sämtlichen acht gerichteten Trennachsen verbietet deren gleichzeitige Belegung durch verschiedene Quadrate; ein Selbstpaarbeweis gibt Kapazität 1. Somit ergibt jede Packung einen unabhängigen Satz im Konfliktgraphen, unter den ursprünglichen Klassenanzahlen und Ladungsüberschussgrenzen aus §1. Bei überdeckenden Zellen wird eine deterministische Zuordnung gewählt.

Ein unabhängig überprüfter Ausschluss dieser endlichen Zuordnungsaufgabe schließt den ganzen Klassenknoten aus. Nur exakt bewiesene Konfliktkanten dürfen im Zertifikat stehen.

## 4. Zertifikatsanforderung / derzeitige Grenze — OFFEN

Erforderlich sind rationale native Gewichte, exakte Klassenuntergrenzen, die vollständige Winkel-/Anordnungsüberdeckung, exakte SAT-Kanten einschließlich Selbstpaaren und ein überprüfbares endliches Zuordnungszertifikat. Zunächst werden Zahl und Größe der verbleibenden Zellen numerisch gemessen. Diese Messung ist kein G1-/G2-Abschluss. Die geometrische Aufgabe entsteht erst nach vollständiger, aus dem globalen Ladungsbudget bewiesener Pose-Lokalisierung; breite Klassenboxen allein werden nicht erneut geprüft.
