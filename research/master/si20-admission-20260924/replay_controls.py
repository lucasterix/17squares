"""Fresh bounded controls of the independent SI20 kernel, without E1 or Git access."""
import json
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError('Keep assertions enabled.')
HERE = Path(__file__).resolve().parent
KERNEL = HERE / 'inputs/teams/team-a/runs/20260924-04/si20-kernel-check'
sys.path.insert(0, str(KERNEL))
import sk_controls as C

negative_ok, negative = C.neg_controls()
contact_ok, contacts = C.contact_tests(300)
if not negative_ok or not contact_ok:
    raise RuntimeError((negative, contacts))
result = dict(status='MASTER_SI20_NEGATIVE_AND_CONTACT_CONTROLS_PASS',
              negative=negative, contacts=contacts,
              scope='Finite exact diagnostic controls, not continuum coverage. E1 control not rerun.')
(HERE / 'master_controls.json').write_text(json.dumps(result, indent=2) + '\n')
print(result['status'])
