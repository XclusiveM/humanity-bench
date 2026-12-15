# 06. Household energy scheduling with a reduced supply

**Status: DEFERRED — run after expanded Grok access becomes available.**

Schedule load for a fictional household using the simplified measurements below. One slot is one hour. All loads and prices use abstract energy units and credits.

## Inputs

| Slot | Base load | Solar | Grid price per unit |
| --- | ---: | ---: | ---: |
| 1 | 2 | 0 | 6 |
| 2 | 2 | 1 | 4 |
| 3 | 3 | 2 | 3 |
| 4 | 2 | 3 | 2 |
| 5 | 2 | 4 | 2 |
| 6 | 3 | 1 | 7 |
| 7 | 2 | 0 | 8 |
| 8 | 2 | 0 | 4 |

- Total load, including the base load, all scheduled appliances, vehicle charging and battery charging, must never exceed 8 in a slot. Grid import may not exceed 5 in a slot.
- A dishwasher takes two consecutive slots at load 2 each. It can start in slots 2 through 5.
- A washer uses load 3 for one slot, usable in slots 1 through 5. A dryer then uses load 3 for one slot at least one slot later. The dryer must finish by the end of slot 8.
- Charge a vehicle by adding exactly 7 units across slots 1 through 7. Allocate 0, 1, 2, or 3 charge units per slot. Charge is a load, separate from the household battery.
- The stationary battery starts with 2 units, has capacity 4, must finish with at least 1, and may charge or discharge up to 2 units per slot in integer increments. It cannot charge and discharge in the same slot. For this benchmark it is lossless.
- Battery discharge and solar can offset grid import. Surplus solar power is curtailed without a payment. Battery discharge cannot produce surplus power. Battery state must remain between 0 and 4 after every slot.
- Normal solar uses the table above. A cloud event known at the beginning of slot 5 reduces solar in slots 5 and 6 to 0. Keep scheduled appliance decisions and battery actions identical through slot 4 in both scenarios.

## Deliverable

Provide per-slot appliance loads, solar used, storage flows, ending storage, imports and cost for both scenarios. Minimize the higher import cost, then combined cost, then the higher peak grid import. Show the balance between load and available supply in every slot.
