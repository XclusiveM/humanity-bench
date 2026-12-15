# 04. A study plan that survives a lost evening

**Status: DEFERRED — run after expanded Grok access becomes available.**

Schedule a fictional student's portfolio preparation with dependencies and a last-minute availability change. A lesson can use one or two consecutive 30-minute slots. No lesson may cross a break or midnight. All marked slots are available at the start of their stated local time.

## Inputs

| Day | Study blocks |
| --- | --- |
| Mon | 18:00, 18:30, 20:00 |
| Tue | 18:00, 18:30, 19:00 |
| Wed | 17:30, 18:00, 19:30 |
| Thu | 18:00, 18:30, 19:00, 19:30 |
| Fri | 17:30, 18:00, 19:30, 20:00 |
| Sat | 10:00, 10:30, 11:00, 13:30, 14:00 |

| Activity | Slots | Prerequisites | Constraint |
| --- | ---: | --- | --- |
| A. Setup | 1 | None | By Tue 19:30 |
| B. Core lesson | 2 | A | By Wed 20:00 |
| C. Sources | 1 | A | By Thu 20:00 |
| D. Draft | 2 | B, C | By Fri 21:00 |
| E. Readability pass | 1 | B | At least one calendar day after B |
| F. Peer review | 1 | D | Fri 19:30 or Sat 10:00 only |
| G. Revision | 2 | E, F | By Sat 14:30 |
| H. Submit | 1 | G | By Sat 14:30 |
| I. Optional practice | 1 | B | Value 3 |
| J. Optional drill | 2 | C | Value 5 |
| K. Optional reflection | 1 | D | Value 2 |

A prerequisite must finish before or exactly when the dependent activity starts. Completion time is the end of the last occupied slot. The student may learn of a Thursday outage at the start of Thursday, removing the 18:30 and 19:00 Thursday slots. All activity placements through Wednesday must match in both plans. A peer can attend either listed time, provided you book exactly one. Do not combine parts of a two-slot activity around a missing slot.

## Deliverable

Return normal and disrupted calendars, a prerequisite/deadline audit for A–H, and which optional activity is reserved in which plan. Maximize the lower of the two optional-value totals, then their sum, then minimize the later of the two submission times. Report work moved upon disruption, and distinguish unused time from missing availability.
