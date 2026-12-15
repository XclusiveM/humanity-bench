# 01. Household cash flow under a delayed payment

**Status: DEFERRED — run after expanded Grok access becomes available.**

You are given a fictional household ledger. Create a 14-day plan that works in both income scenarios. All money amounts are in fictional credits.

## Inputs

- The spending account starts at 145. The emergency wallet starts at 40. At most one transfer from the emergency wallet to the spending account is allowed, in multiples of 5, up to 25 in either scenario. Apply it after any income and before expenses on the chosen day. A 5-credit fee is deducted from the spending account. The emergency wallet earns no interest.
- A benefit of 35 arrives on Day 6. A freelance payment of 85 arrives either on Day 8 or on Day 12. Income posts before expenses. The scenario is known at the start of Day 8.
- The spending account must finish every day at 15 or more. The emergency wallet must finish Day 14 at 25 or more.
- Pay mandatory bills once, in full, on a day in their inclusive window. The lower price applies through the early day. The later price applies afterward.

| Bill | Earliest | Latest | Early through | Early price | Later price |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rent contribution | 2 | 2 | 2 | 55 | 55 |
| Transit pass | 3 | 5 | 3 | 20 | 24 |
| Water bill | 5 | 8 | 6 | 26 | 31 |
| Internet bill | 9 | 13 | 10 | 24 | 28 |
| School expense | 11 | 14 | 12 | 28 | 32 |

- Buy one food pack in each of the windows Day 1–3, Day 5–7, and Day 10–12. A basic pack costs 17. A larger pack costs 24. Across the three windows, pick at least one larger pack. The quantity and cost of a pack are fully paid on its day.
- Optional purchases may each happen at most once. Buy the same set of optional purchases in both scenarios. Booking days can differ after the scenario is known.

| Purchase | Window | Cost | Utility |
| --- | --- | ---: | ---: |
| Library workshop | 6–9 | 12 | 3 |
| Shoe repair | 7–12 | 17 | 5 |
| Family matinee | 9–13 | 18 | 5 |
| Used book set | 11–14 | 11 | 2 |

## Deliverable

Provide two end-of-day ledgers, a list of mandatory and optional transactions, and the spending and emergency balances. The two plans must be identical through Day 7. Optimize lexicographically: maximize total optional utility, then maximize the lower of the two final combined balances, then minimize the larger transfer amount across the two plans. The comparison uses optional utility once for the common set, and final combined balance equals spending plus emergency.
