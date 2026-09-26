"""Sum CPU seconds: /usr/bin/time files (user+sys) + recorded extras (atlas_collect, atlas_words, interactive small runs)."""
import glob, json, re
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
tot = 0.0; parts = {}
for f in glob.glob(ME + '/runs/*.time'):
    s = open(f).read()
    u = sum(float(x) for x in re.findall(r'^user\s+([0-9.]+)', s, re.M)); y = sum(float(x) for x in re.findall(r'^sys\s+([0-9.]+)', s, re.M))
    parts[f.split('/')[-1]] = u + y; tot += u + y
extras = dict(atlas_collect=46.0, atlas_words=1694.0, interactive_small_runs=150.0)
tot += sum(extras.values())
json.dump(dict(cpu_s=tot, cpu_h=tot / 3600.0, parts=parts, extras=extras), open(ME + '/runs/cpu_total.json', 'w'), indent=1)
print('CPU total %.0f s = %.3f CPU-h' % (tot, tot / 3600.0))
