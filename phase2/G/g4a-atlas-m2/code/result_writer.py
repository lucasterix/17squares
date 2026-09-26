"""Write RESULT.md (and runs/result.json) from the structured result defined in runs/result_input.json."""
import json
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
R = json.load(open(ME + '/runs/result_input.json'))
L = ['# Result: ' + R['label'], '', '## label', R['label'], '', '## dir', R['dir'], '', '## gate_report', R['gate_report'], '',
     '## summary', R['summary'], '', '## milestones']
for m in R['milestones']:
    L.append('- ' + json.dumps(m, ensure_ascii=False))
L += ['', '## claims']
for c in R['claims']:
    L.append('- ' + json.dumps(c, ensure_ascii=False))
L += ['', '## key_numbers'] + ['- ' + k for k in R.get('key_numbers', [])]
L += ['', '## open_issues'] + ['- ' + k for k in R['open_issues']]
L += ['', '## cpu_hours_used', '```', str(R['cpu_hours_used']), '```', '', '## next_steps'] + ['- ' + k for k in R.get('next_steps', [])]
L += ['', '## corrections_to_prior_work'] + ['- ' + k for k in R.get('corrections_to_prior_work', [])]
open(ME + '/RESULT.md', 'w').write('\n'.join(L) + '\n')
json.dump(R, open(ME + '/runs/result.json', 'w'), indent=1, ensure_ascii=False)
print('RESULT.md written', len('\n'.join(L)), 'chars; summary words:', len(R['summary'].split()))
