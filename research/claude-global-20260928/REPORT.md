# Globaler Weg zu s₁₇: Prüfung von Astra Phase 3, Grenzen globaler Ladungsschranken, neue exakte Struktursätze

Stand 28.09.2026. Branch `claude/epic-wozniak-59y8ab`. Unabhängige Sitzung im Auftrag des Nutzers. Keine Änderung an `control/`, an Team-Queues oder an eingefrorenen Belegen.

## Kurzfassung

- **Ein vollständiger globaler Optimalitätsbeweis wurde nicht gefunden.** Die gesicherte Front bleibt 4,66001 < s₁₇ ≤ U ≈ 4,6755300936. Die 4,66001 stammen von Kleddamag; das Repository hat bisher 23099/5000 zugelassen.
- **Astra Phase 3 taugt nicht als Hauptweg.** Die Kontaktstruktur-Enumeration (planarer Stützkomplex, Kettenkatalog) ist mathematisch korrekt, aber als vollständiger Aufzähler aussichtslos. Die „exakte Barriere isolierter Teilgruppen“ betrifft ausschließlich die Grobzelle von E1 selbst und ist deshalb kein Argument gegen verzweigende Architekturen. Einzelne Lemmata bleiben als Werkzeuge nützlich (Abschnitt 1).
- **Eine globale Zähl- oder Ladungsschranke kann den Optimalbeweis nicht allein rechnerisch schließbar machen.** Jede solche Schranke ist der Dualwert einer Relaxation. Diese bräuchte bei U exakt den Wert 17 (tight). Gemessen liegt sie mit Kleddamag-Features bei U bei ≈ 17,49. Sechs weitere Verstärkungen ändern daran nichts oder fast nichts (Abschnitte 2, 2b–2d):
  - neue Features;
  - Verankerung;
  - Klassenprofile;
  - Kapazitätsregeln aus bewiesenen s(n);
  - Rahmenzählung;
  - Winkelleitern.
- **Neues, exakt verifiziertes Teilergebnis (MT23; autorgeprüft, noch ohne unabhängiges Review):** Jede Packung mit L ≤ T = 4675530093604551/10¹⁵ (> U) enthält ein Quadrat mit Neigung > 23,00007°. Bisher war RDZB-WB95 mit 9,5° der stärkste zugelassene Winkelsatz. MT20, MT21 und MT22 liegen als schwächere Varianten mit größerer Marge bei (Abschnitt 2a). Das ist ein Strukturbaustein, keine Lösung.
- **Neuer Zwei-Quadrat-Satz (TT14; exakt, autorgeprüft, Review ausstehend):** Jede solche Packung enthält sogar **mindestens zwei** Quadrate mit Neigung > 14,00005° (Abschnitt 2a′; TT13 mit größerer Marge). Beide neuen Sätze sind zusätzlich mit Kleddamags unabhängigem JavaScript-Prüfer nachgerechnet; die Minima und Budgets stimmen überein.
- **Neuer Strukturbefund aus dem Atlas der 194 bekannten Becken (L ≤ 4,75):** Jedes Becken hat 10, 11 oder 12 Quadrate mit Zentrum im Wandabstand < 0,8.
  - Die 11er-Klasse enthält E1 und alle Becken unter 4,69455.
  - Die beste 12er-Packung liegt bei 4 + 1/√2 = 4,70711, die beste 10er bei 4,69455.
  - Ein Einschlusssatz „genau 11 Rahmenquadrate“ ist damit die natürliche erste Konfinement-Stufe.
  - Level-1-Ladungen scheitern an beiden Seiten: bei 12 knapp (+0,042 Masse), bei 10 deutlich (+0,467); Abschnitt 2c.
- **Diagnose der eigentlichen Lücke:** Level-1-Ladungen sind verfeinerte Flächenschranken. Sie können dichte ganzzahlige Teilpackungen geneigter Quadrate nicht auflösen. Mit Kleddamag-Features reproduzieren sie im Rahmenprofil f = 12 nicht einmal die s(5)-Aussage (s(5) = 2 + 1/√2). Genau daran hängt jeder globale Einschluss: an der Innenraumkapazität bei gegebenem Rahmen. Einfache Teilquadrat-Kapazitäten helfen nicht, weil die fraktionale Lösung in die Rahmenlücken ausweicht. Die fehlende Information ist **rahmenbedingt**. Daraus folgt die Architektur in Abschnitt 4: Rahmenklassen, Innenraum-B&B je Rahmenbox, lokale Typsätze je Konkurrenzbecken.

## 1. Prüfung von Astra Global Phase 3

| Baustein | Mathematisch | Als globaler Weg | Entscheidung |
|---|---|---|---|
| Planarer physischer Kontaktkomplex (≤ 52 Lasten, ≤ 70 Knoten, ≤ 104 Kanten; Welle 2: ≤ 44/84 Kernknoten/-kanten) | korrekt (Trennlinien-Lift, Baryzentrum, Einbettung) | Jeder lokale Minimierer erfüllt ihn; es gibt ~194 bekannte Becken ≤ 4,75. Die Anzahl planarer bipartiter Kerne dieser Größe ist astronomisch, eine Zählung fehlt, und jede Klasse bleibt ein volles reell-algebraisches Realisierungsproblem. | **Nicht als Aufzähler verfolgen**; als Hilfslemma für Endspiele und Typsätze behalten |
| Zweikraft-Ketten (≤ 5 Körper, 46 A/D-Wörter) | korrekt (unabhängig geprüft) | beschränkt nur unverzweigte Ketten; keine Typanzahl | als Werkzeug für Cluster-Typsätze behalten |
| Barriere isolierter Teilgruppen (alle 24310 Neunergruppen packbar) | exakt korrekt | Die Grobklasse wurde aus E1 selbst abgeleitet (Seeds = E1-Positionen/-Winkel) und **enthält E1 für L ≥ U**. Dass lokale Verbote diese Zelle bei 4,675 nicht schließen, ist zwingend und erwünscht: Diese Zelle muss an das E1-Endspiel übergeben werden. | Aussage korrekt, Schlussfolgerung „Informationsgrenze der Architektur“ **überinterpretiert** |
| Gepaarter Geometriepilot 29/32 Boxen | korrekt | Mikroboxen (0,02–0,06 Zentrum, 0,2–1,15° Winkel) um bekannte Minima; oberer Rand 4,67553 < U; keine Überdeckung | lokaler Messwert |
| Getrennte Kontaktzweige 0/154, Kraftfilter 0/32 | korrekt | kein Fortschritt | beenden |
| Kritischer-Wert-Gap | korrekte Existenzaussage | Die Berechnung des Gaps ist so schwer wie das Problem selbst. Die Trennungsschranken algebraischer Zahlen wären astronomisch klein. | kein Rechenweg |

Die vorhandenen B&B-Architekturen N2/N4/N5 sowie die Wellen 1 und 2 scheitern an denselben dokumentierten Stellen:

- **Scheiben-Boden:** Bei groben Winkelintervallen verhält sich jedes Quadrat wie eine Scheibe. Nichts schließt, bevor alle 17 Winkel auf ≈ 22° lokalisiert sind; das ergibt eine Multiplikation über 17 Quadrate.
- **UNK durch Trennachsen-Disjunktionen.**
- **Gelernte Klauseln** umfassen nahe den Optima 10–17 Quadrate.
- **Knuth-Schätzungen** liegen bei 10¹⁴–10¹⁶ Zellen je Würfel.

Ladungen wurden im Baum nur bei T ≤ 4,645 eingesetzt.

## 2. Messungen: Stärke globaler Ladungsschranken bei U

Die gesamte Rechnung in diesem Abschnitt und in 2b–2d ist numerisch (Gleitkomma, Winkelgitter, Schnittebenen-LP) und liefert **kein Zertifikat**. Sie misst die Stärke der Methode.

**Werkzeug.** Eine exakte Arrangement-Sweep-Engine (Numba) für Ladungsfunktionen aus Punkten, Schwellenregeln, Gewinner-Masken und kollinearen k-aus-n-Linienregeln, jeweils mit strikten Kernen.

- **Validierung:** Auf Kleddamags 4,66001-Zertifikat reproduziert sie auf allen 23 Stichprobenintervallen exakt das zertifizierte Minimum 1000026844 (vgl. `evidence/publication/theorem.json`).
- **Behobene eigene Implementierungsfehler (vier):** Leaf-Bereich, fehlende Randslabs, nicht-legale Repräsentanten, verworfene Randzellen. Den letzten Fehler deckte erst die exakte Prüfung in Abschnitt 2a auf.
- **Folge für Befund E:** Die Werte der ersten fünf Zeilen stammen aus Läufen vor dieser Behebung. Sie sind deshalb untere Schranken für die jeweilige Feature-Familie, denn fehlende Nebenbedingungen senken das Minimum. Die Aussage „Lücke vorhanden“ bleibt davon unberührt.

**Befund A – Wo Kleddamags Schranke klemmt.** Die Minimalladungen des 4,66001-Zertifikats werden bei *allen* Winkeln von Wand- und Eckplatzierungen angenommen: Quadrate, die an einer Wand entlanggleiten, haben überall exakt Γ. Die Schranke ist somit durch fraktionale Wandreihen limitiert.

**Befund B – Wert der Relaxation als Funktion von L.** Kleddamags Sites und Regeln wurden auf L skaliert und die Gewichte per LP optimal neu gesetzt. Tabelle: kleinster erreichbarer Wert M/Γ; ein Zertifikat existiert genau dann, wenn M/Γ < 17.

| L | 4,66001 | 4,662 | 4,665 | 4,67 | U |
|---|---:|---:|---:|---:|---:|
| M*/Γ (neu gewichtet) | ≈ 17,0 | ≥ 17,02 | ≥ 17,16 | ≥ 17,30 | **17,488** |

Werte mit „≥“ sind Zwischenstände vor Konvergenz (jede weitere Schnittebene erhöht den Wert). Schon bei 4,662 liegen die neu gewichteten Kleddamag-Features über 17. Das Zertifikat ist also extrem fein auf 4,66001 abgestimmt. Die Lücke bei U beträgt ≈ 0,49 „Quadrateinheiten“; der Wert ist stabil über Winkelgitter von 0,25° bis 1°.

**Befund C – Mehr Features helfen kaum.** Die spaltengenerierende Optimierung bei U fügt pro Runde 300 Punkt-Sites an den Stellen maximaler fraktionaler Überdeckung hinzu, außerdem Dreiecks- und Linienregeln. Das senkt den Wert nur um ≈ 0,02 pro Runde, von 17,476 auf 17,458. Die fraktionale Lösung weicht jeweils auf andere Stellen aus (Überdeckung bleibt > 3).

**Befund D – Keine Lokalisierung durch Ladungsüberschuss.** Jede Packung muss Σᵢ(F(pᵢ)−1) ≤ g = 0,488 erfüllen.

- Punktweise erfüllt E1 die Bedingung mit 0,461. Burns, L3, M2 und Cantrell liegen dagegen darüber (0,54–0,79), wenn man ihre Zentren in den U-Container transportiert.
- Bereits in Nachbarschaften von ±0,02 Länge und ±0,5° fällt die minimale Überschusssumme aller Becken jedoch auf 0,07–0,30 < g.
- Die Ladungslandschaft ist zu feinkörnig für eine grobe Trennung.

**Befund E – Verankerung und Klassen schließen die Lücke nicht (Level 1).** Die Tabelle gibt die fraktionale Masse bei U an, bezogen auf den tatsächlich benötigten Wert. Ein Profil ist ausgeschlossen, wenn die Masse unter dem Bedarf liegt.

| Knoten | fraktionale Masse | benötigt | ausgeschlossen? |
|---|---:|---:|:---:|
| unverankert | 17,49 | 17 | nein |
| 4 E1-Ecken fixiert (±0,02; ±1°) | 4 + 14,22 | 17 | nein |
| 10 E1-Rahmenquadrate fixiert, Innenraum frei | 10 + 7,77 | 17 | nein |
| Klasse k ≤ 5 (≥ 12 Quadrate mit Neigung ≤ 1°) | 12,29 + 5 | 17 | nein |
| Klasse k ≤ 5 nach 4 Feature-Runden | 12,283 + 5 | 17 | nein |
| alle Neigungen ≤ 15° (Winkelgitter) | 16,34 | 17 | ja (numerisch) |
| alle Neigungen ≤ 20° (Intervalle 1/300, exakt zertifiziert) | 16,84 | 17 | **ja (MT20)** |
| alle Neigungen ≤ 21° (Intervalle 1/300, exakt zertifiziert) | 16,97 | 17 | **ja (MT21)** |
| alle Neigungen ≤ 22° (Intervalle 1/1500, exakt zertifiziert) | 16,89 | 17 | **ja (MT22)** |
| alle Neigungen ≤ 23° (Intervalle 1/1500, exakt zertifiziert) | 16,98 | 17 | **ja (MT23)** |
| alle Neigungen ≤ 24° (Intervalle 1/1500, abgebrochen) | ≥ 17,07 | 17 | nein |
| alle Neigungen ≤ 25° (Winkelgitter) | 17,01 | 17 | nein |

**Befund F – Struktur der fraktionalen Optimallösung bei U (korrigiert).** Die unverankerte Optimallösung trägt 11,45 Masse mit Zentrum in Wandnähe (< 0,75) und 6,04 im Inneren; im Abstandsband 0,75–1,0 liegt keine Masse. Das Bild ähnelt einem verschmierten E1: Rahmen plus geneigter Innenkranz.

Eine frühere Fassung dieses Berichts vermutete, der Relaxation fehle die *Teilquadrat-Kapazität* (etwa s(5) > L − 2). Für die unverankerte Lösung ist das falsch; siehe Abschnitt 2b. Der Engpass ist die Innenraumkapazität bei gegebenem Rahmen, siehe Abschnitt 2c.

## 2a. Neues Ergebnis: maximale Neigung > 23° (MT23)

**Satz MT23.** Sei T = 4675530093604551/10¹⁵; es gilt T > U. Betrachte eine beliebige Packung von 17 abgeschlossenen Einheitsquadraten mit paarweise disjunktem Inneren in einem Quadrat der Seite L ≤ T (Randkontakt erlaubt, freie Drehungen). Dann besitzt mindestens ein Quadrat eine Neigung größer als 2·arctan(203453/10⁶) = 23,0000770…° > 23°. Neigung heißt dabei der Winkel zur nächstgelegenen Koordinatenachse.

**Beweis (computergestützt, exakte Arithmetik).** Das Argument ist ein Ladungs-/Zählbeweis mit dem vollständigen Site- und Regelsystem aus Kleddamags 4,66001-Zertifikat (SHA-256 `280af3d4…`, unverändert: 20856 Sites, 7048 Regelbilder). Neu sind nur die nichtnegativen ganzzahligen Gewichte und das Ziel T.

- **Skalierung:** Container 4613/1000, Elternquadrate der Seite A = (4613/1000)/T.
- **Winkel:** Der Halbwinkelbereich [0, 203453/10⁶] ist in 306 lückenlose rationale Intervalle zerlegt (Breite ≤ 1/1500 im Halbwinkel-Tangens).
- **Je Intervall wird exakt geprüft:**
  - Ein konzentrischer Kern der Seite B im Mittelpunktswinkel liegt strikt in jedem Elternquadrat des Intervalls; die Bedingung ist A − B·max(cos δ + |sin δ|) > 0.
  - Das Minimum der ganzzahligen Ladung über eine konservative Überdeckung aller legalen Zentren wird mit Kleddamags eigenem Integer-Sweep bestimmt (`geometry`/`accumulate`, Möbius-Rechteckzerlegung).
- **Ergebnis:** Γ = 999999934, Budget M = 16980827344, 17Γ − M = 19171534 > 0.

Angenommen, alle 17 Quadrate hätten Neigung ≤ 2·arctan(203453/10⁶). Durch die D4-Invarianz der Ladung reduzieren sich Winkel in [90° − α, 90°) auf [0, α]. Die Kerne wären paarweise disjunkt und trügen je Ladung ≥ Γ, zusammen also ≥ 17Γ > M. Das widerspricht der Budgetschranke, die für jede Menge disjunkter Kerne gilt. Eine Packung in [0, L]² mit L ≤ T ist auch eine Packung in [0, T]². ∎

**Schwächere Varianten mit größerer Marge** (gleiches Verfahren, gleicher Prüfer):

| Satz | Halbwinkel tmax | Neigung > | Intervalle | Γ | M | 17Γ − M | Zertifikat (SHA-256) |
|---|---|---|---:|---:|---:|---:|---|
| MT20 | 176327/10⁶ | 20,0000021° | 53 | 999999947 | 16839579308 | 160419791 | `cert_maxtilt20.json` (`244d694a…`) |
| MT21 | 9267/50000 | 21,0001058° | 56 | 999999961 | 16967259076 | 32740261 | `cert_maxtilt21.json` (`ad8c4e06…`) |
| MT22 | 194381/10⁶ | 22,0000763° | 292 | 999999946 | 16889217856 | 110781226 | `cert_maxtilt22.json` (`76067384…`) |
| MT23 | 203453/10⁶ | 23,0000771° | 306 | 999999934 | 16980827344 | 19171534 | `cert_maxtilt23.json` (`671604ae…`) |

**Belege.**

- Zertifikate und PASS-Protokolle liegen in `certificates/` (`cert_maxtilt{20,21,22,23}.json`, `verify_maxtilt{20,21,22,23}.json`).
- Eigenständiger Prüfer: `code/verify_maxtilt_cert.py`.
  - Er vergleicht Struktur und Hash mit dem Kleddamag-Basiszertifikat.
  - Er prüft Intervallkette, Kernstriktheit und Hülle.
  - Er berechnet das Budget neu und führt den Integer-Sweep aus.
  - Aufruf: `KLEDDAMAG_SRC=…/bounds/4.66001/global_src python3 code/verify_maxtilt_cert.py certificates/cert_maxtilt23.json $KLEDDAMAG_SRC/../certificate.json`, ohne `-O`.
- **Zweite, unabhängige Implementierung:** Kleddamags JavaScript-Prüfer `verify_global_variable.js` (BigInt-Rationalgeometrie plus eigener Integer-Sweep) liefert für alle vier Zertifikate identische Intervallminima und Budgets, Status `PASS_INDEPENDENT_INTERVAL_PARTITION`; Protokolle in `certificates/js_replay/`.
  - Das JS-Werkzeug verlangt eine Kette bis 45°. `code/to_js_cert.py` hängt daher Dummy-Intervalle an; nachgespielt werden nur die ersten n eigenen Intervalle (`from=0`, `count=n`, `audit`).
  - Laut AGENTS.md ist ein zweiter Rechenkern kein analytisches Audit, wohl aber eine unabhängige Nachrechnung.
- Alle vier gezielten Negativkontrollen (an MT21) verhalten sich wie erwartet:
  - Intervalllücke: abgelehnt;
  - falsches Budget: abgelehnt;
  - zu großer Kern: abgelehnt;
  - ausgedehnte Behauptung bis Halbwinkel 0,21 mit denselben Gewichten: FAIL, Überschuss −6,1·10⁹.
- Rechenzeit der exakten Prüfung: je 5–15 s.
- **Evidenzstufe:** Autor-Beweis mit exakter Rechnung. Unabhängige Nicht-Autor-Prüfung und Master-Zulassung stehen aus. Die Rechnung stützt sich auf Kleddamags exakten Sweep-Code; Astra hat ihn für 4,66001 vollständig nachgespielt und analytisch geprüft.

**Einordnung.**

- MT23 verschärft RDZB-WB95 (> 9,5°) und CM9 (> 9°) deutlich. Mit Kleddamags Feature-Familie ist 23° praktisch die Grenze: Bei 24° liegt schon die Intervall-LP über 17, bei 25° sogar das ideale Winkelgitter.
- Es bleibt ein *Einzelquadrat*-Satz. Die Mehrquadrat-Aussagen sind mit Level-1-Ladungen nicht beweisbar, auch nicht, wenn die übrigen Quadrate auf die hohe Klasse beschränkt werden (Abschnitt 2d).
- Für den Gesamtbeweis ist MT23 ein Baustein, etwa als Schnitt „alle Neigungen ≤ 23°“ in einem B&B, kein Durchbruch.

## 2a′. Neues Ergebnis: mindestens zwei Quadrate mit Neigung > 14° (TT14)

**Satz TT14.** Mit T wie oben: Jede Packung von 17 abgeschlossenen Einheitsquadraten mit paarweise disjunktem Inneren in einem Quadrat der Seite L ≤ T hat mindestens zwei Quadrate mit Neigung größer als 2·arctan(24557/200000) = 14,0000496…°.

**Beweis (computergestützt, exakte Arithmetik).** Gleiches Site-/Regelsystem wie MT23, neue ganzzahlige Gewichte. Es gibt zwei lückenlose Halbwinkelketten der Breite ≤ 1/1500:

- NIEDRIG deckt [0, t_lo] ab, mit t_lo = 24557/200000, in 185 Intervallen.
- HOCH deckt [t_lo, 20711/50000] ab, in 438 Intervallen. Es gilt 20711/50000 > tan(π/8), die Kette reicht also bis 45°.

Exakt berechnet wurden:

- Γ_niedrig = 999999928;
- Γ_hoch = 402882088;
- Budget M = 16397087136.

Hätte höchstens ein Quadrat eine Neigung > 14,00005°, dann gälte (je Quadrat per D4-Invarianz):

- mindestens 16 Kerne tragen je ≥ Γ_niedrig;
- der verbleibende Kern trägt ≥ min(Γ_niedrig, Γ_hoch).

Wegen 16·Γ_niedrig + min(Γ_niedrig, Γ_hoch) − M = 5793800 > 0 widerspricht das dem Budget disjunkter Kerne. ∎

| Satz | t_lo | Neigung > | Intervalle niedrig + hoch | Γ_niedrig | Γ_hoch | M | Überschuss | Zertifikat (SHA-256) |
|---|---|---|---|---:|---:|---:|---:|---|
| TT13 | 7121/62500 | 13,0000443° | 171 + 451 | 999999952 | 363948118 | 16308182880 | 55764470 | `cert_twotilt13.json` (`cf36b781…`) |
| TT14 | 24557/200000 | 14,0000496° | 185 + 438 | 999999928 | 402882088 | 16397087136 | 5793800 | `cert_twotilt14.json` (`e6ba0e99…`) |

**Belege und Kontrollen.**

- Zertifikate `certificates/cert_twotilt{13,14}.json` mit PASS-Protokollen `certificates/verify_twotilt{13,14}.json`.
- Prüfer: `code/verify_profile_cert.py` (baut auf `verify_maxtilt_cert.py` auf).
- JS-Nachrechnung beider Ketten für beide Zertifikate (`code/to_js_profile.py`, `certificates/js_replay/js_tt1{3,4}_*`): identische Minima und Budgets.
  - Der Status „FAILURES_IN_PARTITION“ der HOCH-Kette ist erwartet: Das Werkzeug vergleicht jede Kette mit einer einzigen Mindestzahl, hier Γ_niedrig.
- Negativkontrollen (an TT13):
  - Lücke in der HOCH-Kette: abgelehnt;
  - Budget −1: abgelehnt;
  - Kettenende 41421/10⁵ < tan(π/8): abgelehnt.
- Rechenzeit je ≈ 20 s.

**Einordnung.**

- 14° ist das beste der getesteten Niveaus:
  - Bei 10° und 12° fällt die Minimalladung der Hochklasse auf 0, die Relaxation bleibt bei genau 16.
  - Bei 15° liegt die Intervall-LP über 16.
- „≥ 3 Quadrate > 15°“ ist mit Level-1 nicht erreichbar (Abschnitt 2d).
- TT14 ergänzt MT23; zusammen gilt: ein Quadrat mit Neigung > 23° und ein zweites mit > 14°. Zum Vergleich: Die sechs Nah-Optima bis 4,6802 haben je 6–8 Quadrate mit Neigung 36–45°.

## 2b. Kapazitätsregeln aus bewiesenen kleinen Werten: wirkungslos bei U

**Idee.** Die Relaxation erhält zusätzliche, nichtlokale, gültige Regeln. Eine abgeschlossene Region innerhalb eines Quadrats der Seite σ < s(n+1) enthält höchstens n Einheitsquadrate. Verwendet wurden:

- s(2) = 2 (n = 1);
- s(5) = 2 + 1/√2 (n = 4, Göbel);
- s(6) = 3 (n = 5, Kearney–Shiu);
- s(10) = 3 + 1/√2 (n = 9, Stromquist).

Die Regionen sind achsenparallele Quadrate dieser Seitenlängen auf einem 0,1-Gitter, auf den Container geschnitten: 6572 D4-Bahnen. Sie gehen per Pricing als LP-Spalten ein; die Separation arbeitet mit innerer Treppenapproximation und exakter Nachbewertung (`code/capacity_lp.py`).

**Ergebnis.**

- Der Wert bei U bleibt 17,487608 → 17,487608 (`logs/log_caplp_U.txt`).
- Die fraktionale Optimallösung erfüllt alle Kapazitäten schon von selbst:
  - zentrales 2,6755-Quadrat: 1,66 bei Kapazität 4;
  - Eck-Quadrat 3,707: 7,36 bei Kapazität 9;
  - Eck-Quadrat 3: 3,51 bei Kapazität 5;
  - Eck-Quadrat 2: 0,89 bei Kapazität 1;
  - Randstreifen der Höhe 1,99: 3,17.
- Die Masse sitzt in Quadraten, die *nicht vollständig* in einer solchen Region liegen: Rahmenquadrate und Innenquadrate, die in den Rahmen hineinragen.

## 2c. Rahmenzählung: Atlas-Befund und Level-1-Test

**Atlas.** Gezählt werden Quadrate mit Zentrum im Wandabstand d = min(x, y, L−x, L−y) < 0,8, über alle 194 bekannten Becken mit L ≤ 4,75 (Astra `probe-structure/basins_all.json`).

| Rahmenzahl f | Becken | bestes L |
|---:|---:|---|
| 10 | 4 | 4,69455 |
| 11 | 160 | U (E1), dann Burns 4,67765, L3, M2, Cantrell … |
| 12 | 30 | 4,70711 = 4 + 1/√2 (7 Becken) |

- Alle Becken unter 4,69455 haben f = 11.
- Die beste 12er-Packung erreicht exakt die s(5)-Schranke: voller Rahmen, Innenraum L − 2 ≥ s(5).
- Bei den Nah-Optima (L < 4,69) liegt kein Zentrum im Band 0,75 ≤ d < 1,0.
- Über den ganzen Atlas ist die Trennung bei 0,8 knapp (0,7999 gegen 0,8015).

**Level-1-Test** (Klassen: Rahmen d ≤ D, Innen d ≥ D; maximiert wird die Innenmasse bei f Rahmenquadraten; `code/frame_count.py`, `code/capclass_lp.py`):

| Profil | D | max. Innenmasse | benötigt | Marge |
|---|---|---:|---:|---:|
| f = 12 | 0,72 / 0,75 / 0,8 | 358/71 = 5,04225 | 5 | +0,042 |
| f = 12 mit Kapazitätsspalten | 0,8 | 5,04225 | 5 | +0,042 |
| f = 10 | 0,8 | 7,4669 | 7 | +0,467 |

- **f ≥ 12** ist fast, aber nicht ausgeschlossen; der Wert ist unabhängig von D.
- Die fraktionale Innenlösung ist ein *gestauchtes s(5)-Muster*: vier Achsenquadrate an den inneren Rahmenecken und ein 45°-Quadrat im Zentrum. Es ragt in die Rahmenlücken hinein. Die Relaxation reproduziert in diesem Kontext also nicht einmal die s(5)-Aussage „5 Quadrate brauchen Seite 2 + 1/√2“. Kapazitätsspalten helfen nicht, weil die Lösung aus den Teilquadraten herausragt. Das gilt für die getestete Feature-Familie; ein Unmöglichkeitsbeweis für alle Level-1-Systeme ist es nicht.
- **f ≤ 10** liegt weit entfernt. Die Innenraumkapazität geneigter Quadrate wird um fast ein halbes Quadrat überschätzt. Das passt zum verankerten Test (10 E1-Rahmenquadrate fix, 7,77 statt 7).

## 2d. Warum Profil-Leitern stehen bleiben

Sei f(n) = n + V(n), wobei V(n) die maximale Masse der Niedrigklasse bei n Quadraten der Hochklasse ist.

- **Konkavität:** f ist als Wertfunktion eines parametrischen LP konkav in n.
- **Scheitel:** Ihr Scheitel ist der unverankerte Wert 17,49 bei der fraktionalen Hochmasse n*. Für die Grenze 23° ist n* ≈ 5.
- **Folge:** f(0) < 17 und der Scheitel über 17 lassen für kleine n nur einen flachen Anstieg zu. Bei der Grenze 23° bricht die Leiter „mindestens k geneigte Quadrate“ daher sofort ab. Bei 13–15° reicht sie genau eine Stufe weiter: ≥ 2 ist ausgeschlossen (bei 14° exakt, TT14), ≥ 3 nicht.

Gemessen am Winkelgitter:

| Aussage | Klassen | max. Niedrigmasse | benötigt | Marge |
|---|---|---:|---:|---:|
| ≥ 2 Quadrate > 23° | 16 × (≤ 23°) + 1 × (≥ 23°) | 16,247 | 16 | +0,247 |
| ≥ 2 Quadrate > 20° | 16 × (≤ 20°) + 1 × beliebig | 16,144 | 16 | +0,144 |
| ≥ 2 Quadrate > 15° | 16 × (≤ 15°) + 1 × (≥ 15°) | 15,965 (Gitter); ≥ 16,01 (Intervalle 1/1500) | 16 | −0,035 am Gitter, mit Intervallen nicht zertifizierbar |
| ≥ 2 Quadrate > 13° | 16 × (≤ 13°) + 1 × (≥ 13°), Intervalle 1/1500 | 15,944 | 16 | **−0,056 → exakt zertifiziert (TT13)** |
| ≥ 2 Quadrate > 14° | 16 × (≤ 14°) + 1 × (≥ 14°), Intervalle 1/1500 | 15,994 | 16 | **−0,006 → exakt zertifiziert (TT14)** |
| ≥ 3 Quadrate > 15° | 15 × (≤ 15°) + 2 × (≥ 15°) | 15,279 | 15 | +0,279 |
| ≥ 6 Quadrate > 1° | 12 × (≤ 1°) + 5 × beliebig | 12,29 | 12 | +0,29 |

Die Hochklasse hat eine *kleinere* Minimalladung (G ≈ 0,76–0,86) als die Niedrigklasse. Ein einzelnes geneigtes Quadrat ist in der Relaxation also „billig“ und öffnet sofort Platz.

## 2e. Öffentlicher Stand (Web-Recherche 28.09.2026)

- [Kleddamag/17-squares-certified-bound](https://github.com/Kleddamag/17-squares-certified-bound): zertifiziert s(17) > 4,66001 mit 2168 exakten Winkelintervallen. Nicht bewiesene „4.67 research“ wird ausdrücklich ausgeklammert.
- [jlevy/squares](https://github.com/jlevy/squares): „The Squares Project“; verifiziert dort s(17) > 4,62002 (Guzhou0806 R052).
- Weitere Quellen gewichteter Punktzertifikate unterhalb dieser Werte: [Guzhou0806](https://github.com/Guzhou0806/n17-square-packing), [gus-massa](http://gus-massa.blogspot.com/2026/08/another-better-lower-bound-for-n17.html), [Sam Burns](https://sam-burns.com/posts/proposing-better-lower-bound-for-n17-square-packing/).
- Öffentlich wurden **keine Winkel- oder Rahmen-Struktursätze für n = 17 und kein Optimalitätsansatz** jenseits gewichteter Punktzertifikate gefunden.
- Alle öffentlichen Arbeiten nutzen dieselbe Level-1-Methode. Nach den Abschnitten 2–2d endet sie strukturell vor U.

## 3. Konsequenz für „die fehlende globale Schranke“

1. **Keine der getesteten Level-1-Schranken schließt bis U.** Dafür müsste die Relaxation bei U *tight* sein. Gemessen sind die getesteten Feature-Familien das nicht (Lücke ≈ 0,49), auch nicht mit Kapazitätsregeln, Klassenprofilen oder Rahmenzählung. Ein Beweis für *alle* denkbaren Level-1-Familien liegt nicht vor; die Struktur der fraktionalen Lösungen (Abschnitt 2c) spricht aber klar dagegen. Ihre Obergrenze liegt nach Befund B knapp über 4,66, bestenfalls um 4,67.
2. Selbst eine beliebig nahe Schranke U − ε löst das Endpunktproblem nicht. Man muss dann immer noch alle Konfigurationen im Fenster [U − ε, U) klassifizieren.
3. Was die vorhandene lokale Arbeit tatsächlich als Eingabe braucht, steht exakt fest. Solo-S1.6 verlangt: E1s Wort mit 16 Nicht-Rattlern und 19 offenen Forcing-Zellen, θ ∈ [10°, 80°], 5° ≤ φ₇ ≤ θ − 5°, Relativwinkel und Rahmenneigungen ≤ W*. W* beträgt nahe E1 nur 1/50°, sonst bis 3°. Hinzu kommt die dort benannte Winkellücke zwischen W* und 0,03 rad.
4. **Die globale Aufgabe ist ein Einschlusssatz**, nicht eine weitere Dezimalstelle. Seine natürliche erste Stufe ist „genau 11 Rahmenquadrate“ (Abschnitt 2c). Sie verlangt Innenraumkapazitäten *bei gegebenem Rahmen*, also echte Fallunterscheidung.

## 4. Empfohlene Architektur (hierarchisch, parallelisierbar)

1. **Rahmenstufe (f = 11).**
   - **f ≥ 12:** Zu zeigen ist L ≥ 4 + 1/√2 − Marge. Das ist ein s(5)-Satz mit Rahmenlücken: fünf Quadrate im Innenquadrat L − 2 plus Kerben der Gesamtbreite L − 4 je Seite. Er ist klein genug für einen exakten Teil-B&B mit 5 Innenquadraten und parametrisierten Kerben. Die Level-1-Marge ist nur 0,042; MT23-artige Winkelschnitte und die bereits zugelassenen Linienlemmata (FOUR-LINE-CAPACITY, UNIT-CHORD-FENCE, SHORT-NEIGHBOUR) sollten den Rest tragen.
   - **f ≤ 10:** Das ist der schwere Teil (Level-1-Marge 0,467; bestes bekanntes Becken 4,69455, also 0,019 über U). Nötig ist ein Innenraum-B&B mit 7 Quadraten je Rahmenbox.
2. **Rahmentypen für f = 11.** Endliche Liste nach Wandverteilung, Ecken und Reihenfolge, mit Gleitparametern. Je Parameterbox bestimmt ein exakter Innenraum-B&B über 6 Quadrate die Innenraumkapazität. Charges dienen dort nur als Knotenschranke. MT23-artige Klassenschnitte helfen gegen den „Scheiben-Boden“.
3. **Typsätze im Stil von S1.6** für jede überlebende Rahmen-/Clusterklasse: Burns (U + 0,0021), L3 (U + 0,0030), M2 (U + 0,0034), Cantrell (U + 0,0046) …
   - Sie sind lokal, unabhängig voneinander und auf dem 80-Kern-Server parallel rechenbar; S1.6 selbst brauchte etwa 1,65·10⁴ CPU-s.
   - Die Kettenlemmata aus Phase 3 schränken die Cluster ein.
4. **Globale Ladungen nur als Vorfilter** (bis etwa 4,66–4,67) und als Knotenschranke im B&B, nicht als Abschluss.
5. **E1:** SEMI-/LOCAL-E1 zulassen und die in S1.6 benannte Winkellücke schließen.

Das Risiko liegt vollständig in Schritt 1 (f ≤ 10) und Schritt 2. Ein Innenraum-Kapazitätssatz für geneigte Quadrate bei *allen* Rahmen mit L ≤ U ist unbewiesen; Level-1 kann ihn nachweislich nicht liefern. Das ist der eigentliche nächste Forschungsschritt.

## 5. Artefakte

- `code/`:
  - Sweep-Engine: `sweep.py`;
  - Laden des Kleddamag-Zertifikats: `kload.py`;
  - Neugewichtung: `kopt.py`, `reopt_inc.py`;
  - verankerte, Klassen- und Profil-LPs: `anchor_lp.py`, `interval_lp.py`, `*_exp.py`, `prof_hi.py`, `frame_count.py`;
  - Kapazitäts-LPs: `capacity_lp.py`, `capclass_lp.py`;
  - Feature-Generierung: `genopt.py`, `genclass.py`;
  - Linienregeln: `linefeat.py`;
  - exakte Prüfung und Export: `exact_class_verify.py`, `run_exact_maxtilt.py`, `export_maxtilt_cert.py`, `verify_maxtilt_cert.py`;
  - Primal- und Analyseskripte.
- `certificates/`: MT20–MT23, TT13 und TT14 mit PASS-Protokollen; `certificates/js_replay/` enthält die JS-Nachrechnungen.
- `logs/`: Rohlogs der zitierten Läufe.
- **Eingaben:**
  - Kleddamag-Repository auf Commit `57519bb74085157cb7047ae94c599bce4a006430`; Pfad über `KLEDDAMAG_SRC`;
  - `e1_exact.json` aus dem Astra-Branch (`astra/20260927/extra-inputs/17squares-solo/phase1/shared/e1_exact.json`);
  - Nah-Optima und Atlas aus `.../probe-structure/basins_all.json`.
- **Evidenzstufe:**
  - Abschnitte 2 und 2b–2d sind numerische Exploration.
  - Die Abschnitte 2a und 2a′ sind exakt geprüfte Autor-Ergebnisse mit Zertifikaten und unabhängiger JS-Nachrechnung; das analytische Review steht aus.
  - Es gibt keine neue Skalarschranke für s₁₇.
