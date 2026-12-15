# 07. Small-shop order and inventory reconciliation

**Status: DEFERRED — run after expanded Grok access becomes available.**

Reconcile the inventory and cash postings for a fictional online shop. The table is an unordered export. Use the embedded event time, then the numeric suffix of event ID for ties.

## Inputs

Initial on-hand inventory is 9 units of SKU A and 7 units of SKU B. Held inventory is initially zero. Initial cash balance is zero. SKU A is priced at 13 credits per unit and SKU B at 8. Inventory and cash are independent.

| Arrival row | Event ID | Event time | Type | Order | SKU | Quantity |
| ---: | --- | --- | --- | --- | --- | ---: |
| 1 | E07 | 09:11 | capture | O1 | A | 3 |
| 2 | E01 | 09:00 | reserve | O1 | A | 3 |
| 3 | E09 | 09:15 | cancel | O3 | A | 0 |
| 4 | E05 | 09:07 | reserve | O3 | A | 6 |
| 5 | E03 | 09:05 | reserve | O2 | B | 4 |
| 6 | E07 | 09:11 | capture | O1 | A | 3 |
| 7 | E04 | 09:06 | reserve | O4 | A | 2 |
| 8 | E06 | 09:09 | adjust | O2 | B | 3 |
| 9 | E08 | 09:13 | capture | O2 | B | 3 |
| 10 | E10 | 09:17 | capture | O3 | A | 6 |
| 11 | E11 | 09:18 | cancel | O4 | A | 0 |
| 12 | E12 | 09:20 | reserve | O5 | A | 5 |
| 13 | E13 | 09:21 | restock | — | A | 2 |
| 14 | E14 | 09:22 | reserve | O6 | A | 5 |
| 15 | E16 | 09:28 | refund | O1 | A | 2 |
| 16 | E15 | 09:25 | capture | O6 | A | 5 |
| 17 | E17 | 09:29 | refund | O1 | A | 2 |
| 18 | E18 | 09:31 | return-restock | O1 | A | 1 |
| 19 | E18 | 09:31 | return-restock | O1 | A | 1 |
| 20 | E19 | 09:32 | reserve | O7 | B | 4 |
| 21 | E20 | 09:35 | capture | O7 | B | 3 |
| 22 | E21 | 09:37 | capture | O7 | B | 4 |
| 23 | E22 | 09:39 | refund | O2 | B | 1 |

- An exact duplicate event ID with identical data is processed once. A declined event leaves the ledger and order unchanged.
- `reserve` succeeds only for a new order and if available stock covers the entire request. Available equals on-hand minus held. A rejected reserve does not open an order.
- `adjust` sets the quantity of an existing open reservation for that SKU, provided the new hold fits. `cancel` releases an open reservation and closes that order.
- `capture` requires an open reservation and exact SKU and quantity. It reduces on-hand and held by the captured quantity and closes the reservation. It credits the order value minus a fixed processing fee of 2 credits per capture.
- `restock` adds directly to on-hand. `refund` requires a captured order and cannot exceed its remaining unrefunded quantity. A refund deducts unit price times quantity from cash. The processing fee is retained. A refund adds no stock.
- `return-restock` is allowed only up to the number refunded on the order minus any quantity already restocked. It adds stock without changing cash.

## Deliverable

Classify every arrival row as applied, declined, or duplicate. Give on-hand, held, available, and cash as of just after 09:18 and after the final event. List recovered stock per return and every declined event's first violated rule. Show a short inventory-to-cash reconciliation.
