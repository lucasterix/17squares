# Notwendige Kontaktpolynome mal nichtnegative Boxfaktoren

## 1. Gültigkeit — BEWIESEN

Die aktuell abgeleitete Karte sei p=c+h, |h_i|<=r_i. Auf einer
zulässigen Stellung gelten alle bislang bewiesenen notwendigen
Polynomzeilen P_l(p)>=0. Außerdem gelten r_i+h_i>=0 und r_i-h_i>=0.
Folglich sind auf jeder zulässigen Stellung auch

    (r_i+sigma h_i) P_l(c+h) >= 0,      sigma in {-1,+1}.

notwendige Bedingungen. Die Faktoren sind an die **aktuelle** Box
gebunden. Eine spätere Rezentrierung muss sie anhand der zu diesem
Beweisschritt gehörenden Grenzen rekonstruieren; sie darf keine
engeren Grenzen ohne vorher bewiesene Verkleinerung einsetzen.

Man addiere die ursprünglichen P_l und beliebige dieser Produkte mit
rationalen nichtnegativen Multiplikatoren. Auf einer zulässigen
Stellung ist die Summe nichtnegativ. Ihre gemeinsame Monomschranke
aus `POLYNOMSUMME_BEWEIS.md` ist eine gültige obere Schranke auf der
ganzen Box. Eine streng negative rational nachgerechnete Grenze
schließt die Box aus. So können Kopplungen erhalten bleiben, die bei
einer alleinigen Linearisierung der ursprünglichen Bedingungen verloren
gehen. Eine numerische LP-Suche liefert nur Kandidaten für Multiplikatoren.

## 2. Endliche Rekonstruktionsangaben

Ein Produkt wird durch den Index l in der aktuellen notwendigen
Zeilenliste, den gültigen Variablenindex i und sigma angegeben. Der
Prüfer muss die ursprüngliche Geometriezeile, das aktuelle rationale
Zentrum und den Radius selbst ableiten und das Produkt rational
multiplizieren. Keine mitgelieferten Produktkoeffizienten sind zu
vertrauen. Rezepte dürfen nur auf ursprüngliche Zeilen dieses Schritts
verweisen, nicht zyklisch auf erst definierte Produktzeilen.

**OFFEN:** Der laufende Pilot ist zunächst eine Diagnose auf acht
offenen lokalen Boxen. Die Erweiterung beider unabhängigen Kartenprüfer
erfolgt bei einem brauchbaren schließenden Produktzeugen. Ein lokal
geschlossener Bereich ist erst mit vollständiger Überdeckung des
Klassenknotens ein Ergebnis für G1.

## 3. Blatttyp `local_product_closed` — BEWIESEN

Das Blatt gehört zum vorhandenen Typ `geometric_local_poly_farkas_v1`.
Es speichert `bound_method=aggregate_monomials_v1`, die vollständige
Liste dreifeldriger Rezepte `[l,i,sigma]`, die nichtnegative rationale
Multiplikatorliste für alle ursprünglichen Zeilen gefolgt von sämtlichen
Produktzeilen und den exakten Wert B<0. Der aktuelle Baumzweig leitet
Zentrum, Radien und alle notwendigen ursprünglichen Polynome selbst ab.
Python und JS rekonstruieren jedes Produkt unabhängig. Die Rezepte
verweisen ausschließlich auf die ursprüngliche Zeilenliste; Indizes und
Vorzeichen müssen gültige ganze Zahlen sein. Die Multiplikatorzahl muss
exakt passen. Die gemeinsame Polynomschranke muss genau mit dem
angegebenen rationalen Wert übereinstimmen und streng negativ sein.

Die Suchnormierung darf sämtliche ursprünglichen und zusätzlichen
Produktgewichte gemeinsam auf Summe eins setzen. Nur ursprüngliche
Gewichte zu normieren kann zu einer tatsächlich unbeschränkten Suche
führen: Schon eine reine Produktkombination kann den Zweig ausschließen.
Die gemeinsame Normierung verhindert diese Suchentartung und entfernt
keinen homogenen Ausschlusszeugen. Sie ist keine geometrische Prämisse.

Für reine Produktauswertung dürfen Taylor-Hessianschranken entfallen:
Verwendet werden nur vollständig rekonstruierte, verschobene rationale
Polynomkoeffizienten. Ein solcher Objektmodus darf nicht als Taylorhülle
benutzt werden; beide Programme brechen bei diesem unzulässigen Zugriff ab.

**VERIFIZIERT-EXAKT:** Die positive Kontrollkarte verwendet einen echten
nichtnull Produktmultiplikator und schließt mit identischem Python-/JS-Hash
`4a47251fedc690abdd5ee4b67d0aa82faec9123c786521cab36cf025deb349b7`.
Fünf Manipulationen werden von beiden Prüfern verworfen: ungültiger
Zeilenindex, ungültige Koordinate, ungültiges Vorzeichen, fehlender
Multiplikator und falscher rationaler Grenzwert. Die Kontrolle ist ein
Semantiktest, kein neu ausgeschlossenes breites Fenster.

## 4. Zwei Boxfaktoren und positive Normierung — BEWIESEN

Auch ein Produkt von zwei Faktoren r_i+sigma h_i und r_j+tau h_j
ist auf der aktuellen Box nichtnegativ. Die Indizes dürfen gleich
sein: beide einzelnen Faktoren sind nichtnegativ, deshalb ihr Produkt
auch. Es darf mit jeder notwendigen ursprünglichen Zeile multipliziert
werden. Bei r_i>0 darf jeder Faktor zusätzlich durch r_i geteilt werden;
der positive konstante Divisor ändert kein geometrisches Vorzeichen.
Die Normierung macht Suchkoeffizienten vergleichbarer, ist aber keine
neue Ungleichung.

Das strukturierte Rezept hat genau die Felder `row`, `factors`,
`normalized`. `factors` ist eine Liste von einem oder zwei Paaren
[Index,Vorzeichen]. `normalized` ist ein echter boolescher Wert.
Bei true muss jeder benutzte Radius streng positiv sein, und sein
Faktor wird durch diesen Radius geteilt. Die alten dreifeldrigen
Listenrezepte bleiben unverändert ein unnormierter einzelner Faktor.
Beide Prüfer leiten die ursprüngliche Zeile und die aktuelle Box ab;
das Rezept liefert lediglich die endliche Auswahl. Alle übrigen
Multiplikator-, Identitäts- und Negativitätsprüfungen aus §3 bleiben
bestehen. Die aktuelle Suche ergänzt normierte Einzelfaktoren und
Zweifaktoren nur, wenn die erste Produktstufe nicht schließt. Ohne
rationalen negativen Wert bleibt das Blatt offen.
