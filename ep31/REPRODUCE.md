# EP31 — reproduce it yourself

**"The Same 100 People, but the Rule Changes Every Week — Who Ends Richest?"** (Season 2 opener)

100 people, five traits each (skill, grit, risk, honesty, luck), 30 days, $100 cash each. The town's rule changes every week. Richest net worth (cash + goods − debt) at the end of day 30 wins.

## The four weekly rules

| Week | Rule | Mechanics |
|---|---|---|
| 1 (days 1–7) | **Honesty pays** | Delivered honest deal +$5 bonus; caught lie −$20 fine. Adapters/steady don't lie; gamers lie more. |
| 2 (days 8–14) | **Debts wiped** | Borrow from the town bank up to a stance cap (adapter $120, gamer $220, steady $60, specialist $0) at 3% nightly interest; all debt forgiven on the night of day 14. Borrowed cash can be converted to goods (2% fee) which the wipe cannot touch. Gamers consume 25% of what they borrow. |
| 3 (days 15–21) | **Money expires** | Cash above $50 decays 5% nightly. Goods never expire and pay 0.3% rent every evening. |
| 4 (days 22–30) | **Gifts double** | Give up to $12 nightly (steady $6, specialist $0); the town pays back double next morning. |

Goods can be bought any evening (2% conversion fee) and pay 0.3% rent daily. Base economy (deals, lying/detection, following, wages, reputation, learning, helping, networking) is the shared EP01–EP30 engine. No bankruptcy, no deaths.

## Stances (fixed for the month, rolled from traits, no RNG consumed)

- **GAMER** — risk > 0.62. Pushes every rule to its loophole; consumes 25% of borrowed cash.
- **ADAPTER** — luck > 0.55 (and not gamer). Re-optimises for each week's rule; pays retooling on the first 2 days of each week (learning halved, wages ×0.85).
- **STEADY** — honesty > 0.50 (and neither above). Uses every rule at half strength.
- **SPECIALIST** — everyone else. Ignores the weekly rules; +1 learn hour/day and a +35% craft-mastery wage premium.

## Tuning probes (disclosed)

Balance was probed on seeds 2000–2039 before the featured scan:

1. Initial parameters: adapter won 39/40, steady 1/40 (median best: adapter $2,512, specialist $1,108). Too dominant.
2. Rule magnitudes reduced, specialist premium added: adapter still 39/40.
3. Adapter stance re-rolled from luck instead of honesty (so honesty/reputation advantages don't stack): adapter 20/40, steady 19/40, gamer 1/40, specialist 0/40.
4. Final: specialist premium +35%, gamer cap $220, gamer consumption 25% → adapter 21/40, steady 18/40, gamer 1/40, specialist 0/40; median margin 5.29%.

The shipped balance is a property of these parameters: adapting (fully or at half strength) usually wins, gaming rarely wins, and ignoring the rules won 1 of the 100 aggregate towns. That is stated in the episode, not tuned away.

## Featured seed — disclosed scan

Seeds **1–500** scanned (`scan_seeds.py`); criteria fixed before inspecting identities: day-1 leader finishes outside top 5; ≥3 money lead changes and ≥3 distinct leaders; winning margin <5% and ≥$1; winner is not the day-1 leader and first led on day ≥5; winner stance adapter or steady; top specialist outside top 10 and biggest giver inside top 10. **4/500 passed.** Ranked by cross-stance finale first, then smallest margin %, most lead changes, fewest winner days led, most distinct leaders. Winner: **seed 348** — Mark (steady) $2,198 beats Paul (gamer) $2,189 by $8 (0.38%), 6 lead changes, 4 distinct leaders. Runners-up: seed 455 (steady/steady, 1.3%), seed 137 (adapter/adapter, 1.34%), seed 84 (adapter/adapter, 1.68%).

## Aggregate

Same world run 100 times, seeds **1000–1099** (featured seed excluded), `batch_run.py` → `aggregate_log.json`. Winners grouped by **start-state strongest trait** (footnote on the aggregate card): grit 45, skill 27, honesty 24, luck 4, risk 0. By stance: adapter 51, steady 42, gamer 6, specialist 1. Median best finisher: steady $2,206, adapter $2,187, specialist $1,736, gamer $1,574. Median winning margin $121 (5.2%) — the featured $8 finish is atypically tight. Median town totals: borrowed $12,670, wiped $15,582, expired $3,491, given $7,195.

## Honesty disclosures

- Season 2 direction 🔁 was **not voted for**. Comment votes have been 0–0 every episode; 🔁 was taken by the standing default from EP30's Season 2 vote pair (🔁 rule changes weekly vs 🏙️ 1,000 people).
- Batch-built **2026-12-16** for scheduled release **2026-12-21**.
- Narration compresses two beats: Amanda's week-1 lead starts on day 3 (Betty led days 1–2), and Paul's first lead lands on day 14, the wipe night.
- Theory: hedonic treadmill — Brickman, P. & Campbell, D. T. (1971), "Hedonic relativism and planning the good society", in M. H. Appley (Ed.), *Adaptation-Level Theory* (pp. 287–302), Academic Press. The episode says the town "shows" it, not "proves".

## Run it

```bash
python3 sim.py         # featured run, seed 348 -> sim_log.json
python3 batch_run.py   # 100 towns, seeds 1000-1099 -> aggregate_log.json
```

Stdlib only. Video: 1080×1920, 169.46 s, −14.21 LUFS integrated, true peak −1.97 dBTP, caption max deviation 0.075 s, 5.082 s silent prediction pause, 5.0 s silent end card.
