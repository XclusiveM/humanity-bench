# 09. Accessible community event with a room outage

**Status: DEFERRED — run after expanded Grok access becomes available.**

Build a schedule for a fictional community center program. There are four slots, one session per room per slot, and no move between rooms during a slot.

## Inputs

| Room | Seats | Step-free | Fixed projector |
| --- | ---: | --- | --- |
| Hall | 50 | Yes | Yes |
| Studio | 24 | Yes | No |
| Loft | 30 | No | Yes |

A portable projector and a sign-language interpreter can each serve only one session per slot. A session must use either a fixed or a portable projector if it needs one. The interpreter is only available in slots 1, 3 and 4. There is one quiet break between slots, so equipment has time to move.

| Session | Expected seats | Step-free required | Projector | Interpreter | Allowed slots |
| --- | ---: | --- | --- | --- | --- |
| Opening | 42 | Yes | Yes | Yes | 1 |
| Skills practice | 22 | Yes | Yes | No | 2, 3 |
| Budget workshop | 27 | No | Yes | No | 2, 3 |
| Parent Q&A | 23 | Yes | No | Yes | 3, 4 |
| Maker demo | 29 | No | Yes | No | 2, 3, 4 |
| Job search help | 23 | Yes | Yes | No | 2, 3, 4 |
| Closing circle | 35 | Yes | No | Yes | 4 |

- The Opening and Closing circle cannot share a slot with any session using the interpreter.
- The Skills practice and Job search help have the same facilitator. They cannot overlap.
- The Budget workshop and Parent Q&A serve the same group and cannot overlap.
- In the disruption scenario, Studio cannot be used at all in slot 2. The scenario is known immediately after slot 1. Slot 1 is therefore fixed across both plans.
- Prefer to preserve published session times even if rooms must change. Aim for smaller rooms only after satisfying capacity and accessibility requirements.

## Deliverable

Provide the regular and disrupted schedules, equipment and interpreter allocation, seat utilization, and affected sessions. Minimize the number of sessions changing slots between scenarios, then the number changing only rooms, then the total unused seats over both schedules. Count unused seats in scheduled rooms only.
