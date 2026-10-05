# Gruppierte Darstellung bestehender Ladungsbedingungen

**BEWIESEN, als Folgerung aus der ursprünglichen Ladungszeile.**
Die geometrisch exakte Bestätigung der jeweiligen Quell-Ladungswerte
bleibt separat erforderlich. Float-Quellwerte werden NUMERISCH ausgewiesen.

Es seien x_p in {0,1} Posebelegungen, mit Sum_(p in Klasse c) x_p=n_c,
und Sum_p a_p x_p<=b eine gültige ursprüngliche Ladungsbedingung. Für
jedes c wähle gamma_c=min_(p in der erlaubten Klasse c) a_p. Dann gilt

    Sum_p (a_p−gamma_class(p)) x_p <= b−Sum_c n_c gamma_c.

Die Gewichte auf der linken Seite sind nichtnegativ. Für eine positive
Skala q liefern w_p=floor(q(a_p−gamma_class(p))) und
B=ceil(q(b−Sum_c n_c gamma_c)) die notwendige ganzzahlige Bedingung
Sum_p w_p x_p<=B. Ein nichtnegativer zusätzlicher Budgetpuffer schwächt
sie weiter und kann keinen unzulässigen geometrischen Ausschluss erzeugen.

Gleiche Ganzzahlgewichte innerhalb derselben Klasse werden zu Gruppen G
zusammengefasst. Für g_G=Sum_(p in G) x_p gilt 0<=g_G<=n_c. Ein exakter
Boolescher Addierer erzeugt das Binärwort von g_G. Die Vergleichsbedingung
g_G<=n_c ist bereits durch die Klassenzählung notwendig. Deshalb sind
alle Bits mit Index >= bit_length(n_c) null. Nur die übrigen Bits werden
mit dem jeweiligen Gruppengewicht multipliziert und weiter addiert.

Die so dargestellte Zeile ist exakt dieselbe gerundete ganzzahlige
Bedingung, zusammen mit den ohnehin notwendigen Gruppen-Zählkappen.
Ein Literal mit w_p>B muss bei nichtnegativen übrigen Gewichten falsch
sein. Die Schaltungsdefinition und ihre vollständigen Addierer stehen
in `POSE_CNF_BEWEIS.md`.

Es werden die bestehenden Ladungsfunktionen benutzt. Die algebraische
Subtraktion der festen Klassenminima und die Gruppierung ändern die
Funktionen nicht. Bei numerischer Erzeugung wird eine schwächere,
gerundete Zeile verwendet. Vor einem geometrischen Ganzbeweis sind die
Quellgewichte und ihre Minima exakt nachzuweisen.
