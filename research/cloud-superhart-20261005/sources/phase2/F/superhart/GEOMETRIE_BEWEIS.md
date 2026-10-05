# Rationale lokale Ausschlüsse beliebiger Quadratkerne

**BEWIESEN:** Die folgenden Aussagen gelten für jede endliche Unterpackung von Einheitsquadraten. Eine vorgegebene Referenz muss selbst keine Packung sein. Ein lokaler Ausschluss enthält noch keinen Einschlusssatz für ein Klassenprofil.

## 1. Karte und genaue Geometrie

Eine Karte besteht aus rationalen Zahlen `T > 0`, `c ∈ Q^(3m)` und `r ∈ Q^(3m)`, `r ≥ 0`. Ihre reellen Variablen sind `p=(x_i,y_i,t_i)_(i=0,…,m−1)` mit `|p_j−c_j|≤r_j`. Setze

`d_i=1+t_i²`, `U_i=(1−t_i²,2t_i)`, `V_i=(−2t_i,1−t_i²)`.

Dann bilden `u_i=U_i/d_i`, `v_i=V_i/d_i` eine positiv orientierte Orthonormalbasis: `U_i·V_i=0`, `|U_i|²=|V_i|²=d_i²`, `det(U_i,V_i)=d_i²`. Das zugehörige Einheitsquadrat ist

`Q_i={z_i+(s u_i+t v_i)/2: −1≤s,t≤1}`, `z_i=(x_i,y_i)`.

Dabei ist der Parameter `t_i` unabhängig von der in dieser Mengenschreibweise verwendeten Hilfskoordinate `t`. Der Winkel ist `2 arctan(t_i)`, modulo π/2. Es gibt keine individuelle Lagefaltung innerhalb dieser Karte.

**WAND.** `Q_i⊆[0,T]²` ist äquivalent dazu, dass für alle `σ,τ∈{−1,1}` und `a∈{x,y}` die beiden Polynome

`x_(i,a) d_i +(σ U_(i,a)+τ V_(i,a))/2`,

`(T−x_(i,a))d_i −(σ U_(i,a)+τ V_(i,a))/2`

nichtnegativ sind. Beweis: Ein konvexes Polygon liegt genau dann im konvexen Quadrat `[0,T]²`, wenn seine vier Ecken darin liegen; `d_i>0` erhält die Vorzeichen.

**PAAR.** Zwei solche Quadrate haben disjunkte Innenräume genau dann, wenn mindestens eine der folgenden acht Optionen gilt: Man wählt den Besitzer `a∈{i,j}` und eine gerichtete äußere Normale `n∈{u_a,−u_a,v_a,−v_a}`. Alle vier Ecken des anderen Quadrats `b` erfüllen

`n·(z_b−z_a+(σ u_b+τ v_b)/2) −1/2 ≥ 0`.

Beweis: Nach Translation liegt eine innere Überlappung genau dann vor, wenn `z_b−z_a` im Inneren des Minkowski-Differenzpolygons der beiden zentrierten Quadrate liegt. Dieses Polygon ist die Summe von vier symmetrischen Strecken; jede seiner Kanten ist parallel zu einer Kante eines der beiden Quadrate. Seine Facettennormalen gehören daher zu `±u_i,±v_i,±u_j,±v_j`. Liegt der Differenzvektor außerhalb des Inneren, verletzt er mindestens eine strenge Facettenungleichung. Die entsprechende Projektion der beiden Quadrate besitzt disjunkte Innenräume; dies ist genau eine der acht Optionen. Umgekehrt trennt jede Option die Innenräume durch die Randgerade des Besitzerquadrats. Randkontakte sind in beiden Richtungen erlaubt. Doppelte Normalen bei parallelen Kanten ändern die Vereinigung nicht.

Für Besitzer `a`, anderes Quadrat `b` und Numerator `N∈{U_a,−U_a,V_a,−V_a}` ist die zu einer Ecke gehörige Option nach Multiplikation mit `d_a d_b>0` exakt

`P_(a,b,N,σ,τ)=N·(z_b−z_a)d_b + N·(σ U_b+τ V_b)/2 − d_a d_b/2 ≥ 0`.

Der Prüfer baut diese vier Polynome je Option selbst auf. Jede ausgewählte Paarbedingung ist notwendig. Nicht ausgewählte Paare wegzulassen vergrößert die erlaubte Menge und kann keinen falschen Ausschluss erzeugen.

## 2. Rationale obere Schranken

Sei `g` eines dieser Polynome, um `c` exakt entwickelt als `g(c+h)=γ+a·h+…`. Für jeden Hessianeintrag bestimme man eine rationale Intervallschranke auf der **ursprünglichen** Karte. Dazu werden die exakten Ableitungspolynome in zentrierten Monomen ausgewertet: `h_j^k∈[−r_j^k,r_j^k]` für ungerades `k`, `h_j^k∈[0,r_j^k]` für positives gerades `k`; Produkte und Summen werden mit rationaler Intervallarithmetik eingeschlossen. Abhängigkeiten zu ignorieren macht den Einschluss nur weiter.

Seien `H_jj≥max(0,sup ∂²_jj g)` und `H_jk≥sup |∂²_jk g|` für `j<k`. Auf jeder symmetrischen Teilkarte mit Radien `ρ≤r` gilt

`g(c+h) ≤ γ+a·h+E_g(ρ)`,

`E_g(ρ)=Σ_j H_jj ρ_j²/2 + Σ_(j<k) H_jk ρ_jρ_k`.

Beweis: Das Taylorintegral entlang `c+s h`, `0≤s≤1`, lautet `∫(1−s) hᵀ Hess(g)(c+s h) h ds`. Für diagonale Terme genügt die nichtnegative obere Hessianschranke; gemischte Terme werden im Betrag beschränkt. Die Faktoren `1/2` auf der Diagonale und `1` bei gemischten Termen folgen aus dem Integral und der zweifachen symmetrischen Summe. Das Segment liegt in der ursprünglichen Karte. Daher bleiben deren Hessianschranken auch nach einer Verkleinerung gültig.

Die sofortige Optionsprüfung verwendet `γ+Σ_j |a_j|ρ_j+E_g(ρ)`. Ist diese Zahl streng negativ, ist die betreffende Ecke in der ganzen Karte unzulässig und die Option darf verworfen werden. Eine Option darf nur mit einem solchen Zeugen entfallen.

## 3. Analytisches Ausschluss- und Verkleinerungslemma

Die für ein Optionswort notwendigen Zeilen seien `g_ℓ≥0`. Für beliebige rationale `λ_ℓ≥0` setze

`C=Σ_ℓ λ_ℓ(γ_ℓ+E_(g_ℓ)(ρ))`, `A=Σ_ℓ λ_ℓ a_ℓ`.

Dann erzwingt jede zulässige Stellung `0≤Σ λ_ℓ g_ℓ≤C+A·h`. Insbesondere ist sie unmöglich, falls

`C+Σ_j |A_j|ρ_j < 0`.

Das ist ein vollständiger Widerspruch; eine LP-Optimalitätsaussage ist nicht erforderlich. Gerundete Multiplikatoren sind erlaubt, wenn der rationale Prüfer ihre Nichtnegativität und die strenge Schlussungleichung bestätigt.

Für ein Vorzeichen `σ∈{−1,1}` und eine Koordinate `k` gilt außerdem

`σ h_k ≤ C+Σ_j |A_j+σ 1_(j=k)|ρ_j = B_(k,σ)`.

Denn `σ h_k ≤ σ h_k+Σ λ_ℓ g_ℓ ≤ C+(A+σ e_k)·h`. Multiplikatoren dürfen für die beiden Vorzeichen verschieden sein. Daher darf man `ρ_k` durch eine rationale Zahl `ρ'_k` mit

`0≤ρ'_k≤ρ_k`, `ρ'_k≥max(B_(k,−1),B_(k,+1))`

ersetzen. Unter diesen Bedingungen geht keine zulässige Stellung verloren. Sind beide `B` streng negativ, entsteht bereits ein Widerspruch. Jede Folge solcher Verkleinerungen erhält induktiv alle ursprünglich zulässigen Stellungen; alle späteren Ausschlüsse gelten deshalb für die ursprüngliche Karte.

## 3a. Gemeinsame Zeilen für eine Vereinigung von Optionen

Der Zielvektor `σ e_k` im Verkleinerungslemma darf durch jeden rationalen Vektor `b` ersetzt werden. Für jede erhaltene Option `o` eines ausgewählten Paares sucht man eigene nichtnegative Multiplikatoren ihrer vier notwendigen Eckzeilen. Das Lemma liefert dann eine rationale Obergrenze `B_o` für `b·h`, sofern diese Option gilt. Wegen der vollständigen Optionsvereinigung gilt für jede zulässige Stellung

`b·h ≤ max_o B_o`.

Die affine Zeile `max_o B_o−b·h≥0` ist somit **BEWIESEN notwendig**, ohne vorher eine Option festzulegen. Unterschiedliche Zielvektoren dürfen mehrere solcher Zeilen liefern. Alle Optionen müssen in jeder Zeile geprüft werden; ein numerisches Optimum oder eine ausgesuchte Referenzoption genügt nicht. Diese gemeinsamen Zeilen können mit Wand- und später gewählten Paarzeilen kombiniert werden. Die Zertifikatsliste `union_cuts` nennt Zielvektor und Multiplikatoren für jede erhaltene Option; beide Prüfer rekonstruieren alle Grenzen und ihr Maximum auf der Originalkarte. Ihre affine Restschranke ist null. Die Fallüberdeckung darf unabhängig davon weiter über die ursprünglichen Optionen verzweigen.

## 4. Vollständige endliche Fallüberdeckung

**Gemeinsamer Kontext (BEWIESEN).** In §3a dürfen die vier Optionszeilen um
Zeilen ergänzt werden, die unabhängig von dieser Option notwendig sind. Hier
ist der Kontext ausschließlich die vollständig rekonstruierte Liste aller
Wandzeilen und der zulässigen Ordnungszeilen. Eine positive Kombination dieser
Kontextzeilen und der vier Optionszeilen darf zunächst eine Option streng
ausschließen (`context_rejections`). Das ist §3 auf dieser Teilhypothese.
Jede nicht so ausgeschlossene Option bleibt erhalten. Gemeinsame Zeilen mit
`context=true` verwenden für jede erhaltene Option genau denselben Kontext,
jedoch eigene Multiplikatoren. Ihr Maximalwert gilt wieder für die ganze
Vereinigung. Es besteht keine zyklische Abhängigkeit: Kontextzeilen verwenden
keine gemeinsamen Zeilen und keine zuvor gewählten Paaroptionen. Die beiden
Prüfer rekonstruieren diese feste Zeilenreihenfolge und prüfen jede Verwerfung
vor dem Hinzufügen gemeinsamer Zeilen.

**Ordnungslemma für identische Kartenplätze (BEWIESEN).** Haben mehrere Quadratvariablen dieselben drei Koordinatenintervalle, darf man ihre Zentren nach einer gewählten Koordinate x oder y sortieren: Jede Packung in der ungeordneten Karte wird durch Umbenennen dieser Quadrate zu einer Packung der geordneten Karte. Wand- und sämtliche Paar-Nichtüberlappungsbedingungen bleiben erhalten. Es genügt deshalb, die geordnete Karte auszuschließen. Erlaubt ist eine einzige Sortierkoordinate je Gruppe, mit disjunkten Gruppen; eine gleichzeitige Sortierung nach zwei Koordinaten wird nicht behauptet. Der Prüfer bestätigt die Identität aller drei Intervalle und fügt genau die affinen Nachbarzeilen `x_j−x_i≥0` beziehungsweise `y_j−y_i≥0` ein. Individuell verschiedene Winkelintervalle sind nicht austauschbar. Bei einer Erweiterung zu gemeinsamen Intervallen ist die größere Karte die ausdrückliche Satzhypothese.

Für jedes ausgewählte Paar wird die ursprüngliche Liste von acht Optionen entweder durch einen exakt negativen Eckzeugen verkleinert oder unverändert erhalten. Eine leere Liste schließt die Karte. Eine Liste mit einer Option liefert notwendige Zeilen. Für jede größere Liste verzweigt der Zertifikatsbaum über **alle** erhaltenen Optionen. Die Paar-Liste muss auf einem Pfad nicht vollständig abgearbeitet werden: Ein bereits bewiesener Widerspruch schließt jede mögliche Fortsetzung. Ein Paar darf auf einem Pfad nur einmal gewählt werden.

**SATZ.** Stimmen die Kartenparameter, Optionszeugen und Zeilenrekonstruktion; enthält jede Teilung alle erhaltenen Optionen; und trägt jedes Blatt einen nach §3 geprüften strengen Ausschluss, dann existiert in dieser Karte keine Unterpackung der `m` Quadrate in `[0,T]²`.

Beweis: Eine hypothetische Unterpackung liegt in der Karte und erfüllt die Wandzeilen. Nach PAAR besitzt sie für jedes ausgewählte Paar eine Option. Kein exakt verworfener Fall kann gelten. Man folgt an jeder Verzweigung einer geltenden Option. Die endliche, vollständige Baumüberdeckung führt zu einem Blatt; dort bleibt die Unterpackung nach jeder geprüften Verkleinerung zulässig, widerspricht aber dessen strenger Schlussungleichung. Bei einer leeren Optionsliste ergibt sich der Widerspruch schon unmittelbar.

**Erweiterung auf größere Packungen.** Sind in einer größeren Packung `m` beschriftete Quadrate in dieser Karte enthalten, bilden sie eine Unterpackung und erzeugen denselben Widerspruch. Die übrigen Quadrate sind dabei vollständig frei. Eine gemeinsame Isometrie des Behälterquadrats oder eine Umbenennung aller Kernquadrate erhält den Satz. Eine individuelle Lagefaltung ist keine gemeinsame Isometrie und braucht eine gesonderte vollständige Bildzuordnung.

## 5. Zertifikatssemantik und Reichweite

`geometric_local_poly_farkas_v1` enthält `T`, die Kartenmitte und Originalradien, die Kernbeschriftung, ausgewählte Paare mit exakt rekonstruierten Optionszeugen, notwendige Einzeloptionen und einen Baum. Blatttypen sind `closed`, `bootstrap_empty` und `empty_pair`. `option_split` hat genau ein Kind je erhaltener Option. `open` und `open_budget` sind **keine** Ausschlüsse. Die Positivbehauptung `chart_closed` ist genau dann wahr, wenn keine offenen Blätter existieren.

Eine Datei enthält stets `full_test_node_closed=false`. Der obige Satz prüft eine reale Karte und keinen gebundenen Klassenknoten. Für ein entsprechendes Blatt im Hauptbaum ist zusätzlich ein bewiesener Einschlusssatz oder eine vollständige Überdeckung seiner Klassenstellungen durch geprüfte Karten erforderlich. Bis dahin wird dieses Zertifikat ausschließlich als lokaler geometrischer Baustein geführt.

Der unabhängige JavaScript-Prüfer liest keine vorgefertigten Python-Polynome oder Suchentscheidungen als Geometrie ein. Er rekonstruiert Zeilen, Ableitungen, Hessianintervalle, Optionsverwerfung, Verkleinerungen und Schlusskombinationen mit BigInt-Brüchen. Quellenwerte des Zensus werden überhaupt nicht als notwendige geometrische Aussagen verwendet.


## 7. Erzwungene Nachbarschaftsoptionen als gemeinsamer Kontext — BEWIESEN

Wenn alle bis auf eine Option eines Paars durch bereits geprüfte rationale
Widersprüche ausgeschlossen sind, gelten deren vier verbliebene
Eckpolynome in jeder zulässigen Stellung der Karte. Sie dürfen daher als
notwendige Zeilen zum gemeinsamen Kontext einer anderen Optionsprüfung
oder Optionsvereinigung hinzugefügt werden. Jede neue Verwerfung wird
in der Reihenfolge geprüft, in der sie bewiesen wurde. Das Feld
`context_forced_pairs` nennt die zu diesem Zeitpunkt bereits singulären
Paare und die einzige zulässige Option. Beide Replays verlangen deren
Singularität vor der neuen Verwerfung und verbieten doppelte Zeilenreferenzen.
Dies verhindert zirkuläre Annahmen. Nach endlich vielen Verwerfungen
sind dieselben Zeilen auch in gemeinsamen Vereinigungszeilen zulässig.
Die geometrischen Polynome und alle Multiplikatoren bleiben unverändert
rational; es wird keine ungeprüfte Numerik als Kontext vorausgesetzt.


## 8. Gemeinsame Monomauswertung — BEWIESEN

Die optionale Methode `aggregate_monomials_v1` bildet zuerst die rationale positive Polynomkombination und schließt dann ihre zusammengefassten zentrierten Monome ein. Der vollständige Beweis, die Verkleinerungs- und Vereinigungsform sowie die neue Such-LP-Form stehen in `POLYNOMSUMME_BEWEIS.md`. Das Feld gilt einheitlich für alle Kombinationen in derselben Datei. Alte Zertifikate ohne dieses Feld behalten ihren getrennten Taylorreplay. Beide Prüfer verlangen eine bekannte Methode. Ein Kartenabschluss ersetzt weiterhin keinen globalen Testknotenabschluss.
