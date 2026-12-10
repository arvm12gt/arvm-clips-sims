# EP23 — reproduce

"Everything Costs Twice as Much Every Week — After 30 Days, Who Ends Richest?"

## Honesty disclosures

- **This topic was NOT voted for.** Comment votes have stood at 0–0 every
  episode. Per the standing default rule, EP23's topic (📈 prices double
  every week) is the carried-forward candidate from EP22's vote pair
  (📈 vs 📉 skills fade). The end card's "THE WORLD YOU VOTED FOR" is the
  series' standing teaser formula for the next episode's vote.
- **Batch-built 2026-12-10 for scheduled release 2026-12-13 20:00 (GMT+8).**

## Model (sim.py, stdlib only)

100 agents, $100 each, five start traits (skill, grit, risk, honesty,
luck), 6-free-hour day plans by strategy, deals/listening/following/
leadership machinery shared with EP01–EP22. EP23 mechanic:

- **Prices double every week**: price level P = 2^((day-1)//7) — days
  1–7 ×1, 8–14 ×2, 15–21 ×4, 22–28 ×8, 29–30 ×16. Living cost is
  $15/day × P.
- **Wages chase prices**: nominal wage × P^(0.25+0.75·skill). Chasers
  renegotiate (+0.15 exponent, capped at full indexation). Savers are
  paid a week late (indexed to last week's P).
- **Goods**: baskets at $10 × P; 1% of units spoil overnight. Evening
  market: negative cash force-sells goods at the current price; then
  stances act on surplus above one day's living cost — stockpilers
  convert 100% to goods, chasers 50%, savers hold cash, spenders
  consume 80%.
- **Stances** (deterministic from traits): spender if risk>0.62 and
  grit<0.50; else stockpiler if skill>0.55 and risk<0.60; else saver
  if honesty>0.60 and risk<0.40; else chaser if grit>0.55; else
  chaser if grit≥0.45 else saver.
- **Scoring is real**: final score = cash/16 + goods × $10 (day-1
  dollars). Daily ranking likewise uses real net worth cash/P + goods×$10.
  Bankruptcy when real net worth ≤ 0. No deaths.

## Featured seed

Seed **194**, chosen by a disclosed scan of seeds 1–500
(`scan_seeds.py`, criteria in its docstring: day-1 leader fades,
money race ≥4 lead changes / ≥3 leaders, margin <5% and ≥$1,
comeback winner first leading ≥day 5, stockpiler winner,
richest-cash saver outside top 20 + top spender outside top 20,
≤40 bankrupt; ranked by smallest margin first). 46/500 passed.
Featured: Gloria (scholar, stockpiler) $1,479 real beats Steven
(gambler, chaser) $1,476 by $3; Jacob (saver) held $4,658 nominal
cash = $291 real, rank 43; Frank day-1 leader finished 6th;
30 bankrupt. The $3 margin is far tighter than the batch median
($121, 6.88%) — disclosed in script.md.

## Aggregate

`batch_run.py`, seeds 1000–1099 (featured excluded). Winners grouped
by strongest START trait. Results: stance wins stockpiler 96 /
chaser 4 / saver 0 / spender 0; trait wins grit 45 / honesty 30 /
skill 21 / luck 4 / risk 0; median best finisher stockpiler $1,751,
chaser $1,188, saver $246 (rank 48), spender $19 (rank 62); median
biggest nominal cash pile $3,950 finishing rank 47; median margin
$121 (6.88%); median bankrupt 32/town.

## Reproduce

```
python3 sim.py        # writes sim_log.json (seed 194)
python3 batch_run.py  # writes aggregate_log.json (seeds 1000-1099)
python3 scan_seeds.py # writes scan_results.json (seeds 1-500)
```

Theory citation: Shafir, Diamond & Tversky (1997), "Money Illusion",
Quarterly Journal of Economics 112(2):341–374 — verified 2026-12-10.
The episode says the simulation "shows" the pattern via the named
concept; it does not claim proof.
