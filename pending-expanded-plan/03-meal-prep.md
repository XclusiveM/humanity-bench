# 03. Four dinners with dietary choices and leftovers

**Status: DEFERRED — run after expanded Grok access becomes available.**

Plan four fictional dinners. The recipe labels and storage rules below are assumptions for the puzzle. Use these assumptions as written.

## Inputs

Dinner demand is 3 portions on Day 1, 4 on Day 2, 3 on Day 3, and 5 on Day 4. At least one Day 2 portion and two Day 4 portions must be plant-only. Day 1 must include at least two high-protein portions. Day 4 must offer two different recipes. Any other dinner can mix recipes.

Each batch makes exactly three servings. Cook whole batches only. You may store unserved servings and use them the next day only. Unserved food after that is waste. Dinner may use a mix of fresh and leftover servings. Beginning inventory has no cooked food.

| Recipe | Ingredients per batch | Plant-only | High-protein |
| --- | --- | --- | --- |
| Lentil rice | 2 rice, 2 lentils, 1 veg | Yes | Yes |
| Chickpea bowls | 1 rice, 2 chickpeas, 2 veg | Yes | Yes |
| Roast vegetables | 1 potato, 3 veg, 1 oil | Yes | No |
| Chicken rice | 2 rice, 2 chicken, 1 veg | No | Yes |
| Pasta bake | 2 pasta, 1 cheese, 1 veg | No | No |
| Potato and chickpea stew | 2 potato, 1 chickpeas, 1 veg | Yes | No |

| Ingredient | In pantry | Pack size | Pack price |
| --- | ---: | ---: | ---: |
| Rice | 3 | 3 | 5 |
| Lentils | 2 | 2 | 6 |
| Chickpeas | 1 | 2 | 5 |
| Veg | 5 | 3 | 4 |
| Potato | 2 | 3 | 4 |
| Oil | 1 | 2 | 3 |
| Chicken | 2 | 2 | 8 |
| Pasta | 2 | 3 | 4 |
| Cheese | 1 | 2 | 7 |

- Place at most one order before dinner on Day 1 and one on Day 3. Each nonempty order adds 3 credits. Purchases arrive immediately.
- Pantry vegetables and any Day 1 vegetables expire at the end of Day 2. Day 3 vegetables expire at the end of Day 4. Pantry chicken expires at the end of Day 1; purchased chicken expires at the end of its arrival day. Every other ingredient lasts beyond Day 4.
- The kitchen can cook at most one batch on Day 1, two on Day 2, one on Day 3, and two on Day 4. Use portions by age as appropriate, and never count cooked leftovers as raw ingredients.

## Deliverable

Give pack purchases by day, batch counts by recipe and day, which dinner servings came from each batch, and waste. Minimize order spend, then discarded cooked servings, then discarded vegetable and chicken units. Count any cooked serving left after Day 4 as waste for this exercise.
