# Bewegliche lokale Kartenboxen und einseitige Verkleinerung

## 1. Rezentrierung — BEWIESEN

Eine aktuelle Karte ist die geschlossene Box c-r<=p<=c+r. Alle
notwendigen ursprünglichen Geometrie- und bereits bewiesenen affinen
Zeilen P_l(p)>=0 bleiben bei Rezentrierung dieselben Polynome. Für
jedes neue c werden sie unabhängig als P_l(c+h) rekonstruiert. Ihre
Taylor-/Monomschranken werden auf der neuen Box berechnet. Alte
Hessianschranken werden nicht ungeprüft auf andere Zentren übertragen.

Seien lambda^-,lambda^+>=0 geprüfte rationale Multiplikatoren. Aus den
notwendigen Zeilen und `GEOMETRIE_BEWEIS.md` beziehungsweise
`POLYNOMSUMME_BEWEIS.md` folge

    -h_i <= B^-,     h_i <= B^+.

Jede zulässige Stellung erfüllt daher

    L=max(c_i-r_i,c_i-B^-), U=min(c_i+r_i,c_i+B^+).

Ist L>U, ist die Karte ausgeschlossen. Andernfalls darf das Intervall
durch jedes rationale [L',U'] ersetzt werden, das

    c_i-r_i <= L' <= L <= U <= U' <= c_i+r_i

erfüllt und streng kürzer ist. Rundung nach außen ist damit erlaubt.
Das neue Zentrum ist (L'+U')/2 und der neue Radius (U'-L')/2. Alle
anderen Koordinaten bleiben erhalten. Induktiv entfernt eine beliebige
endliche Folge solcher Schritte keine zulässige Stellung.

## 2. Boxteilung — BEWIESEN

Für jeden rationalen Schnitt c_i-r_i<q<c_i+r_i überdecken die beiden
geschlossenen Intervalle [c_i-r_i,q] und [q,c_i+r_i] das alte Intervall
vollständig. Randpunkte dürfen doppelt überdeckt sein. Die anderen
Koordinaten und sämtliche bisher gewählten Optionshypothesen bleiben
in beiden Kindern erhalten. Schließen beide Kinder, schließt die
Elternbox. Zwischen Boxteilungen dürfen weiterhin vollständige
Optionsvereinigungen nach `GEOMETRIE_BEWEIS.md` verzweigen.

## 3. Erweiterte Zertifikatssemantik — BEWIESEN

Die neuen lokalen Knotentypen von `geometric_local_poly_farkas_v1`
lauten:

- `pose_box_split`: Achse, absoluter rationaler Schnitt, genau zwei
  Kinder in unterer/oberer Reihenfolge; deren Boxen werden abgeleitet.
- `coordinate_contract`: Achse, zwei Multiplikatorlisten und Grenzen,
  rationale äußere neue Intervallgrenzen, genau ein Kind.
- `coordinate_empty`: dieselben beiden Zeugen, geprüfter Fall L>U.
- `local_closed`: explizite bekannte Schrankenmethode und ein strenger
  rationaler Farkas-/Polynomzeuge auf der abgeleiteten aktuellen Box.

Die Methoden dürfen `separate_taylor_v1` oder
`aggregate_monomials_v1` sein. Python und JS prüfen jede
Multiplikatorzahl und Nichtnegativität, rekonstruieren die globalen
Polynome, leiten sämtliche Kindboxen selbst ab und kontrollieren die
vollständige endliche Baumstruktur. Kein offenes Budgetblatt zählt als
Ausschluss. Die ursprünglichen Kontext- und Optionszeugen werden vor
den lokalen Verfeinerungen unverändert geprüft.

**OFFEN:** Ein vollständig geschlossener solcher Kartenbaum ist ein
lokaler Satz über das genau angegebene Fenster. Ein ganzer gebundener
Testknoten braucht zusätzlich seine vollständige globale Überdeckung.


## 4. Bisher ausgelassene Paare ergänzen — BEWIESEN

Ein bislang nicht in der Kopf-Paarliste aufgeführtes Quadratpaar darf in einem beliebigen lokalen Options-/Boxzweig durch `additional_pair_split` ergänzt werden. Voraussetzungen: gültige verschiedene Indizes i<j, Paar auf diesem Pfad noch nicht benutzt, genau die Optionen [0,1,2,3,4,5,6,7] und acht verschiedene Kinder. Beide Prüfer rekonstruieren die vier ursprünglichen globalen Trennpolynome je Option unabhängig und fügen sie nur im zugehörigen Kind hinzu. Der Trennachsensatz garantiert, dass jede Packung mindestens einem Kind entspricht. Keine Option wird numerisch weggelassen. Bereits geprüfte Schlüsse oberhalb oder in anderen Zweigen bleiben gültig. Die Quelle darf weiterhin unentbehrliche Paare zur Entlastung auslassen; ein möglicher lokaler Primalzeuge steuert nur die Auswahl einer späteren Ergänzung.
