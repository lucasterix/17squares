# BEWIESEN / VERIFIZIERT-EXAKT: freie Acht-Quadrate-Tasche

Für T=4675530093604551/10^15 gibt es keine Packung von acht Einheitsquadraten mit den nachstehenden unabhängigen rationalen Zentrum- und Halbwinkelintervallen in [0,T]². Der Halbwinkel ist t=tan(θ/2), modulo π/2. Die geometrischen Polynombedingungen rekonstruieren cos θ=(1−t²)/(1+t²), sin θ=2t/(1+t²).

| Quadrat | Zentrum x | Zentrum y | Halbwinkel t |
|---|---|---|---|
| 0 | [4106194156104551/1000000000000000, 4175530093604551/1000000000000000] | [1/2, 583/1024] | [-53/6000, 53/6000] |
| 1 | [3466545718604551/1000000000000000, 3568108218604551/1000000000000000] | [751/512, 1605/1024] | [1111/3000, 20711/50000] |
| 2 | [2828850406104551/1000000000000000, 2930412906104551/1000000000000000] | [1145/512, 2393/1024] | [701/2000, 20711/50000] |
| 3 | [535/256, 2243/1024] | [2921623843604551/1000000000000000, 3023186343604551/1000000000000000] | [701/2000, 20711/50000] |
| 4 | [2507/1024, 2611/1024] | [4125725406104551/1000000000000000, 4175530093604551/1000000000000000] | [-53/6000, 53/6000] |
| 5 | [1/2, 583/1024] | [1/2, 583/1024] | [-53/6000, 53/6000] |
| 6 | [1/2, 563/1024] | [1448967593604551/1000000000000000, 1549553531104551/1000000000000000] | [-53/6000, 53/6000] |
| 7 | [709/512, 761/512] | [2205803531104551/1000000000000000, 2306389468604551/1000000000000000] | [701/2000, 20711/50000] |

**Beweis:** Jede Packung erfüllt die vier Wandbedingungen jedes Quadrats. Für jedes Paar disjunkter Quadratinneren existiert nach dem Separationsachsensatz eine der acht gerichteten Achsen der beiden Quadrate, die ihre Innenräume trennt. Nach Multiplikation mit positiven Winkelnennnern ergeben sich die notwendigen rationalen Polynome. Der Zertifikatsbaum verzweigt vollständig über alle noch möglichen Achsen und über vollständige Lage-/Winkelintervallteilungen. Jeder rationale Kontraktionsschritt entfernt nur nachgewiesen unmögliche Bereiche. Jedes der 2260 Blätter liefert einen rationalen Widerspruch: eine strikt negative Obergrenze notwendiger Polynome oder unvereinbare bewiesene Koordinatenschranken. Damit kann kein Blatt eine Packung enthalten. Die vollständige Teilung besitzt null offene Blätter.

Die Young-/Parabelobergrenze ist in `YOUNG_PARABEL_SCHRANKE_BEWEIS.md` bewiesen. Die allgemeinen Polynombedingungen und Teilungen sind in den bestehenden Polynomblatt-Beweisen definiert. Beide unabhängigen Prüfer erzeugen diese Bedingungen frisch; keiner liest vorgefertigte numerische Zeilen oder vertraut HiGHS.

Zertifikat: `data/focus_f10c4_pocket8_refine.json`, SHA-256 `a96cc05bb004eaceca6ca643bf4f3ff5b74b7e4a1a575db1324286824f89ae9a`. Python: `data/focus_f10c4_pocket8_refine_python_verify.json`. JavaScript: `data/focus_f10c4_pocket8_refine_js_verify.json`. Beide PASS_EXACT_CLOSED_LOCAL_CHART, n=8, 2260/0.

**Gültigkeitsbereich:** Diese freie geometrische Tasche setzt keine Wandkontakte, kein neuntes Innenquadrat und keine gemeinsame Blockneigung voraus. Jede gemeinsame D4-Isometrie des Behälters erhält ihren Ausschluss. Für eine Anwendung auf einen Klassenknoten muss jede ausgewählte physische Bildbox vollständig in einem solchen übertragenen Kasten liegen; die Quadratkopien müssen verschieden sein. Erst die vollständige endliche Bildüberdeckung schließt den ganzen Klassenknoten. Die bisherige Überdeckung des ursprünglichen f10_c4-Knotens ist OFFEN; das Taschenlemma allein ist kein Wurzelabschluss.
