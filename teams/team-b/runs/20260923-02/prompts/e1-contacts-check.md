# Worker prompt: e1-contacts-check (non-author check of the reconciled contact list)

Second pipeline stage after `e1-contacts`; the producer's final reply is passed in
the workflow prompt. To resume, relaunch with this text, the producer reply and
the RESUME NOTE.

---

You are Team B checker `e1-contacts-check`. You did NOT author the object. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-02\e1-contacts-check\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md and teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md. No git mutations; stdlib Python; newline='\n'; checkpoint.json; 1 process. Full check text in the final reply.

Object: teams/team-b/runs/20260923-02/e1-contacts/ (E1_CONTACTS.json, e1_contacts_exact.py, report). Without importing the producer's code: recompute from the same data every pair's separating gap with your own rigorous method (a different precision / enclosure technique), the closed-contact set, near-contacts, wall contacts and active faces; check the stated index mappings against cons-e1local's e1_contacts.py output and rti's inventory; check that the explanation of 22 vs 24 is exact (reproduce both counts from their definitions); check the multiplier/stress statements and whether they are labelled exact or numerical. Verdict per item: SOUND / SOUND-WITH-REPAIR / FALSE (exact discrepancy) / INCOMPLETE. Final reply under ~400 words plus the check text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
