"""Markdown-Detail für DEPTH_ALARM_F10_C2.md: Pfad des tiefsten c2-Knotens mit M, need, Dauer und Code-Stand."""
import json
R = "r.3.5.2.7.5.7.7.6.6.5.5.5.5.5.5.5.4.4.4.4.2.2.2.2.1.1.1.1.1.1.1.1.1.3.1.1.1.1.1.1.1.1.2.1.1.0"
CUT = 1150   # Anzahl Ergebnisse nach prune_it0 (Nachtrag 7); danach gerechnet = mit Fix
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
print("\nPfad des tiefsten Knotens (jede 3. Ebene ab Tiefe %d):\n" % n[".".join(d.split(".")[:max(2, k - 2)])])
print("| Tiefe | Status | M | need | Teilung | secs | LP-Iter. |")
print("|---:|---|---:|---:|---|---:|---:|")
p = d.split(".")
for j in range(max(2, k - 2), len(p) + 1, 3):
    i = ".".join(p[:j]); x = r.get(i, {})
    print("| %d | %s | %s | %s | %s | %d | %s |" % (n[i], x.get("status", "offen"), ("%.4f" % x["M"]) if "M" in x else "-",
          x.get("need", ""), str(x.get("split")), int(x.get("secs", 0)),
          x.get("lp_iters", "")))
print("\nLauf mit capped_lp-Fix (Nachtrag 7) und Satzblättern MT23/TT14/FT4 (Nachtrag 8/9, prune_thm zuletzt 29.09. 17:50 UTC).")
