# BEWIESEN: rationale Wandhülle und gewöhnliches Leerblatt

Für eine kanonisch positive Klasse seien
`0 <= k0 < k1 <= 2486`,
`a=k0/6000`, `b=min(k1/6000,20711/50000)` und
`h(t)=(1-t^2+2t)/(2(1+t^2))`.
Setze `m=min(h(a),h(b))`. Dann ist `h(t)>=m` auf dem gesamten Band:
Der nach positivem Nennerausgleich verbleibende Zähler

`1-2m+2t-(1+2m)t^2`

ist konkav und an beiden Endpunkten nichtnegativ. Er liegt damit auf dem
ganzen Intervall oberhalb seiner nichtnegativen Verbindungssehne.

Wandeinschluss erzwingt für jedes Quadrat der Klasse
`x,y in [h(t),T-h(t)]`, also insbesondere
`x,y in [m,T-m]`. Verfehlt eine der beiden Lagekoordinaten der
Klassenbox dieses geschlossene Intervall strikt, kann kein Quadrat in
dieser Klasse liegen. Bei positiver Klassenzahl ist das ganze Profil leer.
Die strenge Prüfung erhält mögliche Wandkontakte.

## Zertifikatsdefinition

`wall_box_empty_profile_v1` ist eine Quittung für das schon vorhandene
gewöhnliche Leerblatt. Sie enthält `T`, die vollständigen ursprünglichen
Klassen, den Index der leeren Klasse, die rationalen Endpunkte und `m`,
den Quellsnapshot samt SHA-256 und den ursprünglichen Knotenindex und Namen.
Die Prüfer berechnen `m` und die leere Schnittmenge erneut.

Der Batch `data/front_empty_batch.json` bindet 242 solche ursprünglichen
Frontprofile. `tools/front_empty_profiles.py` prüft die Geometrie und das
gewöhnliche Einblatt-Replay; `tools/verify_front_empty_profiles.js` prüft
unabhängig in BigInt-Arithmetik. Berichte:
`data/front_empty_batch_python_verify.json` und
`data/front_empty_batch_js_verify.json`.

In den vollständigen partiellen Wurzelbäumen wird derselbe Test direkt auf
den nachgespielten Klassen ausgeführt. Die dort gespeicherte
`wall_empty_proof` ist erläuternde Metadaten; die beiden Prüfer vertrauen
ihr nicht. Ein solches Blatt benutzt den bestehenden Status `empty` und
benötigt keinen neuen Teilungs- oder Ausschlusstyp.

**VERIFIZIERT-EXAKT** bezeichnet die genannten 242 Leerprofile. Ihre
Anzahl ist weder die Anzahl neuer schwieriger Abschlüsse noch ein Beleg
für eine geschlossene Wurzel.
