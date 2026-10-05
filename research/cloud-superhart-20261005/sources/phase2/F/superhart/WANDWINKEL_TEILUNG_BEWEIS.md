# BEWIESEN: analytische Wandwinkelgrenze als gewöhnliche t-Teilung

Sei eine gebundene Klasse durch eine Zentrumslagebox
`[x0,x1]×[y0,y1]` und ein nichtnegatives Halbwinkelband in
`[0,20711/50000]` gegeben. Im Quadrat der Seite T benötigt ein gedrehtes
Einheitsquadrat in beiden Koordinaten die Halbhöhe

`h(t)=(1-t²+2t)/(2(1+t²))`.

Für jede erlaubte Lage folgt aus dem Wandeinschluss

`h(t) ≤ H := min(x1,T-x0,y1,T-y0)`.

Dies gilt auch nach jeder D4-Faltung der Klasse, weil die Halbhöhe unter
D4 unverändert ist. Wähle eine rationale Grenze `e=k/6000` strikt im
Klassenband. Wenn

`q(e)>0` und `q(1/2)>0`,

mit `q(t)=1-2H+2t-(1+2H)t²`, dann gilt `q(t)>0` auf `[e,1/2]`:
das quadratische Polynom ist konkav, sofern H≥0. Für H<0 ist schon
die gesamte Klasse wand-leer. Somit `h(t)>H` für alle erlaubten `t≥e`.
Kein Quadrat kann im oberen Teilband der Klasse liegen.

Die gewöhnliche t-Teilung verteilt die n Klassenquadrate als
`j/(n-j)` auf die beiden überlappenden geschlossenen Teilbänder. Jedes
Kind mit `n-j>0` besitzt eine leere Klasse. Nur das Kind `j=n` benötigt
weitere Prüfung. Die Randüberlappung lässt keinen Fall aus; sogar die
Grenze t=e ist wegen der strengen Ungleichung ausgeschlossen.

Alternativ bestätigen die vorhandenen Leerprüfer unmittelbar
`min(h(e),h(t_max))>H`. Der Beweis der Endpunktminimumschranke steht in
`WAND_LEERBLATT_DEFINITION_BEWEIS.md`.

`tools/profile_wall_caps.py` ist nur der Suchproduzent für diese
gewöhnlichen Teilungen. Maßgeblich ist der vollständig von
`verify_geometric_subtree.py` und `verify_geometric_subtree.js` geprüfte
Baum. Er enthält ausschließlich vorhandene t-Teilungen, gewöhnliche
Leerblätter und ein gegebenenfalls noch offenes Restblatt. Es entsteht
keine neue Blatt- oder Teilungsart.

## VERIFIZIERT-EXAKT: Profil 529

`state/tree_wallcap_profile529.json` hat vier gewöhnliche t-Teilungen,
sechs exakt wand-leere Blätter und ein offenes Restblatt.
Die drei betroffenen mid-Klassen werden bei k=317,868,868 geteilt,
die Eckklasse mit n=3 bei k=126. Beide Prüfer rekonstruieren sämtliche
Kinder, leere Klassen und die eine verbleibende Verpflichtung.
Dies ist ein partieller Teilbaum, kein Ausschluss von Profil 529.
