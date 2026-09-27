# Reichweite und Ergebnis

Vier verbleibende Originaldomänen, vier offene LPs. Kosten siehe RESULT.json. Insbesondere erzeugt die grobe17er-Klasse keinen einzigen eindeutig erzwungenen SAT-Zweig:82Paare sind mehrdeutig,54 bereits im ganzen Kasten getrennt. Das aktuelle gemeinsame LP hat dort nur272Wandbedingungen. Dieses negative Ergebnis widerlegt daher weder stärkere gemeinsame Winkelmodelle noch einen globalen Beweisweg. Es zeigt, dass die hier getestete einfache Übernahme nur eindeutig erzwungener Zweige nicht reicht. Kein Ausschluss wird aus diesem Pilot übernommen.

Die gemeinsame Variable ist t=tan(theta/2). Alle Rechtecke verwenden dieselben x,y,t in sämtlichen aufgenommenen Zeilen. Für jede notwendige glatte Bedingung g(z)>=0 und einen Kasten z=m+r*d, |d_k|<=1, seien [l_k,u_k] gültige Intervalle der Ableitungen auf dem gesamten Kasten. Mit a_k=(l_k+u_k)/2 und e_k=(u_k-l_k)/2 folgt aus dem Integral-Mittelwertsatz:

g(z)<=g(m)+sum a_k*r_k*d_k+sum e_k*r_k.

Daher ist -sum a_k*r_k*d_k<=g(m)+sum e_k*r_k notwendig. Die vorhandenen theta-Ableitungen werden mit dtheta/dt=2/(1+t²) multipliziert. Die vier Vertex-Bedingungen eines eindeutig möglichen gerichteten SAT-Stücks sind gemeinsam notwendig. Ist ein Stück bereits auf dem ganzen Kasten gültig, muss dieses Paar nicht in das LP. Bei mehreren möglichen Stücken lässt dieser erste Pilot das Paar aus.

Für nichtnegative rationale Zeilengewichte y und kombinierte Zeile A*d<=b gilt A*d>=-sum|A_k|. Somit ist -sum|A_k|>b ein exakt prüfbarer Widerspruch. Floating-Point-LP und Gradientenmittelpunkte sind keine Ausschlussbeweise. Die vier Hauptfälle liefern überhaupt keinen solchen Widerspruch.

Dieser Code wurde vomRoot analytisch überprüft, aber nicht durch einen zweiten vollständigen Geometriekernel nachimplementiert. Weil keine Ausschlüsse übernommen werden, hängt kein neuer mathematischer Hauptclaim von seinem Ergebnis ab.
