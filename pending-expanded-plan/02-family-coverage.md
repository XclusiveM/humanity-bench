# 02. Family care coverage with a late cancellation

**Status: DEFERRED — run after expanded Grok access becomes available.**

Build a weekend coverage plan for a fictional household. Adults can accept only times shown in the availability table.

## Inputs

Each row is one three-hour slot. A child needs exactly one adult on care duty throughout each slot. A person assigned to any task in a slot is occupied for the entire slot.

| Slot | Time | Available adults |
| --- | --- | --- |
| S1 | Saturday 09:00–12:00 | Ana, Bo, Cy |
| S2 | Saturday 12:00–15:00 | Ana, Bo, Cy, Dee |
| S3 | Saturday 15:00–18:00 | Ana, Cy, Dee |
| S4 | Saturday 18:00–21:00 | Bo, Cy, Dee |
| U1 | Sunday 09:00–12:00 | Ana, Bo, Dee |
| U2 | Sunday 12:00–15:00 | Ana, Bo, Cy, Dee |
| U3 | Sunday 15:00–18:00 | Ana, Cy, Dee |
| U4 | Sunday 18:00–21:00 | Bo, Cy, Dee |

In each scenario, schedule the following tasks in addition to eight care assignments.

| Task | Eligible slots | Eligible adults | Notes |
| --- | --- | --- | --- |
| Collect groceries | S1, S2 | Ana, Bo | Once, before batch cooking |
| Make a repair appointment | S2, S3, U1 | Cy, Dee | Once |
| Batch cooking | S3, S4, U1, U2 | Ana, Dee | Once |
| Collect a borrowed kit | U1, U2 | Bo, Cy | Once |
| Return the kit | U3, U4 | Bo, Cy | Same adult as collection |
| Quiet homework session | U2, U3 | Ana, Cy | The assigned adult cannot also be on care |

- Cy may perform at most three assignments per weekend. Each other adult may perform at most five. No adult may perform more than two care slots on one day.
- Optional paid backup is available only in U2 and U3. Each backup slot costs 22. Backup can cover care duty only, counts as the same caregiver across those slots, and replaces one adult care assignment.
- Plan for both regular availability and a Sunday disruption, announced after U1. In the disrupted scenario, Dee is unavailable for U2 and U3. All Saturday assignments and U1 must be identical in both plans.
- For caregiver changes, compare adjacent slots only within a day. Saturday night to Sunday morning counts as no handoff.

## Deliverable

Produce a table of care and other assigned tasks in both scenarios. Minimize backup spend in the more expensive scenario, then the total number of caregiver changes over both scenarios, then the total number of Sunday slot/task assignments whose named adult differs between the two plans. Count one change per duty reassigned.
