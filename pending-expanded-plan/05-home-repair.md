# 05. Apartment repairs with vendor and access dependencies

**Status: DEFERRED — run after expanded Grok access becomes available.**

Schedule a cosmetic repair and furniture refresh in a fictional apartment. Prices are fixed puzzle credits. AM and PM are separate half-day slots, followed by Late where listed. All noisy work must happen in allowed slots and requires the resident to be present.

## Inputs

The resident can give entry in D1 PM, D2 AM, D2 PM, D3 PM, D4 AM, D4 PM, D5 AM, D5 PM, and D5 Late. The building allows noisy work D2 AM, D2 PM, D4 AM, and D5 AM only. Unused access slots have no cost. Every visit requires entry. At most one job can occupy a slot.

| Job | Choices | Rule |
| --- | --- | --- |
| Inspect surfaces | V1 D1 PM for 20, V2 D2 AM for 12 | Must precede preparation |
| Prepare walls | V1 D2 AM or D4 AM for 75, V3 D2 PM or D4 AM for 62 | Noisy work |
| Paint walls | V1 D2 PM or D4 PM for 85, V3 D3 PM or D4 PM for 70 | After preparation |
| Install shelves | V2 D4 AM or D5 AM for 53, V3 D4 AM or D5 AM for 44 | Noisy; paint must have dried |
| Reassemble desk | V1 D4 PM or D5 PM for 41, V2 D4 PM or D5 PM for 35 | After shelves |
| Final inspection | V2 D5 AM or D5 PM for 16, V2 D5 Late for 25, V3 D5 PM or D5 Late for 18 | After desk |

- Painting must finish before one **whole calendar day** with no work in the apartment. Shelf installation can start no earlier than the day after that full idle day.
- A combined prep-and-paint visit is allowed with V1 in D2 AM and D2 PM. Otherwise assign each job to its own visit. Observe a full idle day after painting in either case.
- V1 discounts the total by 12 if awarded at least three jobs. V2 discounts by 6 if awarded at least two. V3 has a 9-credit travel charge per day it sends anyone, regardless of how many jobs it does that day.
- Final sign-off by the end of D5 is mandatory. In the disruption scenario, access on D2 PM is cancelled. Assume the scenario is revealed before booking any visits. Prices and discounts otherwise stay the same.

## Deliverable

Give a feasible booking plan for each scenario, with jobs, vendors, resident access, and drying-day audit. If a scenario is infeasible, identify the shortest dependency conflict. Prefer feasible schedules, minimize all-in cost independently, then minimize the total number of vendor-days in each scenario.
