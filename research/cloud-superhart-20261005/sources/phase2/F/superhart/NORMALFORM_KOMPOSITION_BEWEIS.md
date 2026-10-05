# Ausschluss durch eine Folge notwendiger Normalformen

**BEWIESEN.** Sei B₀ ein freier Posekasten von n unabhängigen Einheitsquadraten.
Für jede Packung in Bᵢ liefere ein geprüftes geometrisches Lemma eine Packung
in Bᵢ₊₁ desselben Behälters. Wenn ein abschließender Kasten C alle Posen aus Bₘ
enthält und ein exaktes Geometriezertifikat C vollständig ausschließt, dann
enthält auch B₀ keine Packung. Beweis: Eine angenommene Packung in B₀ wird
durch wiederholte Anwendung der notwendigen Lemmas in eine Packung in Bₘ und
damit in C überführt, im Widerspruch zum letzten Zertifikat.

`normalform_poly_cover_v1` bindet eine nichtleere geordnete Liste der zugelassenen
Typen `axis_pair_normalform_v1`, `upper_left_corner_normalform_v1`,
`right_wall_axis_normalform_v1`, `monotone_wall_push_v1`, sowie das abschließende
freie Polynomzertifikat bzw. den physischen `rotated_poly_cover_v1` mit SHA-256.
Beide Prüfer führen jeden notwendigen Beleg frisch aus. Die Eingangsbox jeder
Stufe muss genau die Endpunktbox der vorhergehenden Stufe sein. Der letzte
Kasten muss koordinatenweise im freien Ausschlusskasten liegen. Kontakte,
Kopienordnungen und zusätzliche Klassenrestriktionen sind im Endbeleg verboten.
Der Endbeleg muss null offene Blätter haben. Der Wrapper bezieht sich auf die
freie Ausgangsbox, nicht auf eine ursprünglich gelieferte Gesamtwurzel.

Ein freier Ausschlusskasten darf in der bestehenden D4-Überdeckung verwendet
werden: Es wird eine injektive Auswahl verschiedener Quadratkopien vorausgesetzt,
deren vollständige Poseboxen nach einer gemeinsamen Behältersymmetrie enthalten
sind. Existenz der Gesamtpackung impliziert Existenz dieser Unterpackung.
Das neue Normalformlemma wird erst nach dieser Auswahl angewendet. Kein Erhalt
der neun weggelassenen Quadrate während der Ersetzung wird benötigt.

**VERIFIZIERT-EXAKT, synthetische Kontrolle:**
`data/control_normalform_overlap_cover.json`, SHA
`e78124de10ce8e860feb71b8b8faae09f8610537d73a95b4cd9af2b2af8d8ca6`,
besteht Python und JS. Ein entfernter Eckstein wird normalisiert; zwei andere
festgehaltene, identische Quadrate schließen den Endkasten exakt aus.
Diese Kontrolle ist kein Fokus- oder Testknotenabschluss.
