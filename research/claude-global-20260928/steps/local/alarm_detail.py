"""Markdown-Detail für DEPTH_ALARM_F10_C2.md: Pfad des tiefsten c2-Knotens mit M, need, Dauer und Code-Stand."""
import json
R = "r.3.5.2.7.5.7.7.6.6.5.5.5.5.5.5.5.4.4.4.4.2.2.2.2.1.1.1.1.1.1.1.1.1.3.1.1.1.1.1.1.1.1.2.1.1.0"
CUT = 1088   # Anzahl Ergebnisse direkt nach dem Prune; danach gerechnet = EARLY_SPLIT=0.25
n = {}; r = {}; ridx = {}
for l in open("tbnb_f10_c2/events.jsonl"):
    e = json.loads(l)
    if e["kind"] == "node": n[e["node"]["id"]] = e["node"]["depth"]
    else:
        i = e["res"]["id"]
        if i not in ridx: ridx[i] = len(ridx)
        r[i] = e["res"]
d = max(n, key=n.get)
a, b = d.split("."), R.split(".")
k = 0
while k < min(len(a), len(b)) and a[k] == b[k]: k += 1
sub = [i for i in n if i == R or i.startswith(R + ".")]
print("- Tiefster Knoten: Tiefe %d, zweigt in Tiefe %d vom am 16:10 UTC verworfenen Teilbaum ab (Nachbarast, nicht mitverworfen)." % (n[d], k - 1))
print("- Verworfener Teilbaum (Wurzel d=46) neu gerechnet: %d Knoten, max. Tiefe %d." % (len(sub), max(n[i] for i in sub)))
new = [i for i in r if ridx[i] >= CUT]
deep_new = [i for i in new if n[i] >= 62]
print("- Ergebnisse seit Neustart (EARLY_SPLIT=0.25): %d, davon in Tiefe ≥ 62: %d." % (len(new), len(deep_new)))
print("\nPfad des tiefsten Knotens (jede 3. Ebene ab Tiefe %d):\n" % n[".".join(d.split(".")[:max(2, k - 2)])])
print("| Tiefe | Status | M | need | Teilung | secs | gerechnet |")
print("|---:|---|---:|---:|---|---:|---|")
p = d.split(".")
for j in range(max(2, k - 2), len(p) + 1, 3):
    i = ".".join(p[:j]); x = r.get(i, {})
    print("| %d | %s | %s | %s | %s | %d | %s |" % (n[i], x.get("status", "offen"), ("%.4f" % x["M"]) if "M" in x else "-",
          x.get("need", ""), str(x.get("split")), int(x.get("secs", 0)),
          "EARLY_SPLIT=0.25" if ridx.get(i, -1) >= CUT else ("vor Neustart" if i in ridx else "")))
print("\n**Befund:** Auch mit EARLY_SPLIT=0.25 springt M ab Tiefe ≈ 62 auf glatte Werte weit über need (z. B. 5,0 / 8,0 bei need 3), "
      "Knoten in ≈ 10 s geteilt. Da M ≫ need + 0,25, greift der frühe Abbruch trotzdem sofort. Das stützt Nachtrag 5, Möglichkeit (b): "
      "Relaxation in dieser Region zu schwach, sobald die Knoten in Einzelklassen zerfallen; V1 war eher Beschleuniger als Ursache.")
print("\n**Achtung:** Mit tbnb_names (Nachtrag 5) stoppt kein Dateinamen-Fehler mehr den Ast – er kann unbegrenzt weiter abtauchen und "
      "bindet zunehmend Worker von c2. Entscheidung nötig: weiterlaufen lassen, Teilbaum erneut verwerfen, c2 pausieren oder andere Behandlung der Region.")
