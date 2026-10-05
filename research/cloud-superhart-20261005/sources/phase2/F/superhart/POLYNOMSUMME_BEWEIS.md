# Gemeinsame Polynomschranken für lokale Quadratkarten

## 1. Gültiger Ausschluss — BEWIESEN

Die notwendigen Wand-, Options- und bereits bewiesenen affinen Zeilen
der Karte aus `GEOMETRIE_BEWEIS.md` seien P_l(c+h)>=0. Für rationale
Multiplikatoren lambda_l>=0 bilde man **zuerst** das exakte Polynom

    P(h) = Sum_l lambda_l P_l(c+h).

Gleiche zentrierte Monome werden dabei algebraisch zusammengefasst.
Für ein Monom h^k auf |h_i|<=rho_i gilt: jeder gerade positive Faktor
liegt in [0,rho_i^k_i], jeder ungerade in [-rho_i^k_i,rho_i^k_i]. Die
rationale Intervallmultiplikation liefert einen gültigen Einschluss
[L_k,H_k]. Ist a_k der zusammengefasste Koeffizient, folgt

    P(h) <= Sum_k max(a_k L_k, a_k H_k) = B.

Ist B<0, kann keine Stellung alle notwendigen Zeilen erfüllen. Dieser
Ausschluss benutzt weder ein numerisches LP-Optimum noch getrennt
geschätzte Taylorfehler. Abhängigkeiten verschiedener Monome werden
ignoriert; der Einschluss wird dadurch nur schwächer. Algebraische
Auslöschung innerhalb gleicher Monome wird vollständig behalten.

## 2. Verkleinerung und Optionsvereinigung — BEWIESEN

Für einen beliebigen rationalen Zielvektor b schließt dasselbe Verfahren
P(h)+b.h ein. Wegen P(h)>=0 gilt b.h<=B. Für b=+/-e_i ergeben zwei
solche Schranken die in `GEOMETRIE_BEWEIS.md` definierte gültige
Koordinatenverkleinerung. Die Grenzen werden nach jedem Schritt auf
den aktuellen Radien neu ausgewertet. Für mehrere mögliche Optionen
gilt erneut das Maximum ihrer vollständig geprüften Einzelgrenzen.
Die erzwungenen Kontextzeilen dürfen nur in der bereits bewiesenen,
azyklischen Reihenfolge verwendet werden.

## 3. Multiplikatorsuche und Zertifikatssemantik

**BEWIESEN:** Der rechte Ausdruck B ist eine konvexe, stückweise lineare
Funktion der nichtnegativen Multiplikatoren: je Monom ein Maximum
zweier affiner Funktionen. Seine numerische Minimierung kann durch
Hilfsvariablen z_k>=a_k L_k und z_k>=a_k H_k als HiGHS-LP erfolgen.
Die Normierung Sum lambda=1 ist nur eine Suchkonvention für einen
homogenen Ausschluss. Ein eventuell gerundeter Multiplikator ist erst
dann ein Zeuge, wenn B rational nachgerechnet streng negativ ist.

**Zertifikatsdefinition (BEWIESEN):** Das optionale Feld
`bound_method="aggregate_monomials_v1"` in
`geometric_local_poly_farkas_v1` wählt für sämtliche Kombinationen,
Optionsverwerfungen, Optionsvereinigungen und Verkleinerungsschritte
die obige gemeinsame Monomauswertung. Ohne Feld gilt unverändert der
alte getrennte Taylorreplay. Die acht geometrischen Optionen, deren
elementare Einzelverwerfungen und die vollständige Baumüberdeckung
bleiben dieselben. Beide Prüfer rekonstruieren die ursprünglichen
Geometriepolynome selbst und akzeptieren keine mitgelieferten
Polynomkoeffizienten als geometrische Prämissen.

**OFFEN:** Ein Erfolg auf einer lokalen Karte liefert weiterhin keinen
ganzen Testknoten. Dessen vollständiger Einschluss beziehungsweise
globale Überdeckung bleibt separat erforderlich.
