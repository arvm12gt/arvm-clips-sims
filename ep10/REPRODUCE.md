# EP10 — Reproduce this episode

**Topic:** A town where every lie costs you a day of your life. After 30 days, who is still alive — and richest?

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 each, 30 days of life each, 6 free hours/day, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds. Every lie told costs exactly 1 day of life, charged at once. Every day with zero lies earns half a day back (capped at 45). Run out of days and you die: out of the economy, money frozen at the death-day value. Bankruptcy (money ≤ 0) is a separate way out. Reputation persists across days (unlike EP09's amnesiac town) — a caught liar's name stays bad. The winner is the richest agent still alive on day 30. A dead agent may hold more money than the winner — their estate is frozen, not spendable; both figures are recorded (`winner` is the richest ALIVE agent; `richest_overall` may be dead).

**Featured seed: 64.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=64), open('sim_log.json','w'), indent=1)"
```

Re-running seed 64 must reproduce `sim_log.json` exactly (same winner, same margins, same daily series). The featured run:

- **Winner: Eric** (grinder) — $2,087, rep 1.00, honesty 1.00, skill 0.522 → 1.00 (3 hrs learning/day), grit 0.97. Rank 25 on day 1 → 21 day 7 → 2 day 22 → #1 on day 30, and only on day 30. 0 lies told, 0 caught; 30 honest days; lifespan 30 → 45 (the cap); crowd leader 2 days, followers peak 24, leadership income $574.
- **Runner-up: Hannah** (grinder) — $2,079, rep 1.00, honesty 0.96, skill 0.936 → 1.00, grit 0.71. Money #1 on days 7–29 — 23 straight days. 0 lies, 0 caught; lifespan 30 → 45; crowd leader 5 days, followers peak 23, leadership income $641. Margin: $8 (0.37%).
- **Biggest liar: Carolyn** (gambler) — 33 lies, 19 caught, rank 56, $533, rep 0.04. Died day 28 (lifespan hit 0.0); money frozen at $533.
- **Top schemer: Lawrence** (schemer) — 33 lies, 13 caught, rank 38, $861, rep 0.03. Died day 25 (lifespan −1.5); money frozen at $861.
- **Day-1 money leader: Mary** (gambler) — $157, skill 0.99. Finished rank 16, $1,312, 11 lies, 9 caught, lifespan 28.5 (survived).
- **Third: Kevin** (scholar) — $1,954, 0 lies, honesty 0.90, skill 0.971 → 1.00, leadership income $790, crowd leader 8 days.
- **Duel (days 27–30):** $1,901 vs $1,847 ($54) → $1,958 vs $1,935 ($23) → $2,014 vs $1,996 ($18) → $2,087 vs $2,079 ($8). A narrowing gap with a last-day flip — Hannah led the money for 23 days and lost it on the final day.
- **Town totals:** 1,375 lies, 925 caught, 4 flops, 4 bankrupt, 14 deaths (first death day 16), 26 lead changes, 11 distinct leaders, median final money $608.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` scanned seeds 1–500 and required ALL of:

- (a) the day-1 money leader finishes outside the top 5 (Mary → rank 16);
- (b) lead_changes ≥ 2 and distinct_leaders ≥ 3 (26 and 11);
- (c) winner's margin < 5% **and ≥ $1** (0.37%, $8);
- (d) winner final_rep ≥ 0.52 and winner is not the day-1 crowd leader, and is alive on day 30 (Eric rep 1.00; day-1 crowd leader was Mary);
- (e) the biggest liar died before day 30, the winner told ≤ 5 lies, and ≥ 5 deaths in town (Carolyn died day 28; Eric 0 lies; 14 deaths);
- (f) ≤ 40 out, dead + bankrupt (18);
- (g) winner told 0 lies (Eric).

Pass counts (of 500): a 276, b 500, c 213, d 466, e 345, f 500, g 346. Shortlist: **59 seeds**. Ranking: winner told 0 lies first → smallest margin → most lead changes → fewest out. Full scan output: `scan_results.json`.

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 64 excluded) and writes `aggregate_log.json`. Headline results:

| Stat | Value |
|---|---|
| Wins by strongest START trait | skill 21 · grit 36 · risk 0 · honesty 37 · luck 6 |
| Wins by strategy (raw) | grinder 90 · gambler 7 · scholar 3 · schemer 0 · trader 0 · worker 0 |
| Biggest liar died | 95 / 100 (median death day 28; median lies 33.5) |
| Median deaths / first death day per town | 16 / day 16 |
| A liar (winner told > 10 lies) won | **0 / 100** |
| Schemer won | 0 / 100 |
| Winner told 0 lies | 34 / 100 |
| Winner told ≤ 3 lies | 85 / 100 |
| Median winner lies / lifespan end / honest days | 1 / 43.5 / 29 |
| Winner learned more than town avg | 93 / 100 |
| Winner wasted less than town avg | 93 / 100 |
| Median winner skill gain | 0.171 |
| Winner rep ≥ 0.9 | 94 / 100 |
| Median winning margin | $108 (4.98%) |
| Winner = final crowd leader | 10 / 100 |
| Median lead changes | 24 |
| Median winner followers peak | 23 |
| Median bankrupt per town | 3 |
| Mean lies / caught per town | 1,437 / 932 |
| Mean flops per town | 5.3 |
| Median biggest-liar lies | 33.5 |

## Atypicality disclosures (read before believing the episode)

1. **Eric's win is close, not typical.** His $8 margin (0.37%) is far tighter than the batch median ($108, 4.98%), and his 0 lies are cleaner than the median winner (1 lie). What IS typical about him: he learned 3 hrs/day (winner learned more than town in 93/100) and told 0 lies (34/100 winners did the same).
2. **The duel is a last-day flip; the batch's usual finish is not.** Hannah led the money for 23 straight days and lost on day 30. The median town's winner is decided earlier and by more — the narration presents the flip as what happened in THIS town, and the aggregate card carries the batch.
3. **Honesty wins, but learning wins with it.** The headline contest is lies vs lifespan, but the batch's co-dominant fact is that the winner learned more than the town average in 93 of 100 runs and wasted less in 93/100. Eric did both. The aggregate card shows this.
4. **"A liar never won" means a winner who told more than 10 lies.** The batch stat `liar_won_runs` counts winners with lies_told > 10 — 0 of 100. Winners with 1–10 lies exist (median winner lies = 1); the honest-conditional is "≤ 3 lies: 85/100". The narration says "a liar never won", and the exact thresholds are here.
5. **The dead may be richer than the winner.** In this model a dead agent's money freezes at the death-day value, and the winner is the richest agent still alive. In seed 64 the richest overall is Eric himself ($2,087, alive), so no conflict arises — but in other towns the richest corpse can outrank the living winner. The log records both (`winner` vs `richest_overall`).
6. **Trait grouping uses START traits.** Skill grows through the month (learning), so end-state skill is ~1.0 for every learner. `strongest_trait` uses `skill_start`.
7. **"He traded days for dollars — and the days ran out first" (Lawrence) is exact in the ledger sense.** Lawrence died day 25 with $861 frozen; his money never moved again. His lifespan at death was −1.5 (he told his 33rd lie on day 25 and the charge took him below zero).
8. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP10 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value.

## Vote chain

- **EP10's topic was NOT voted for.** The EP09 comments' EP10 vote (⏳ lying costs lifespan vs ⏰ one extra hour) was 0–0, so the default rule applied: next unused topic in PLAN.md order — #10, lying costs lifespan. **This is the LAST of the original 10 topics.**
- **EP11 vote (end card + description):** ⏰ ONE EXTRA HOUR (100 people each get one extra hour a day — after 30 days, who wins?) vs 💸 ONE SHARED WALLET (100 people share one wallet — every dollar spent is everyone's — after 30 days, who ends richest?). **This is the first vote pair made entirely of new topics beyond the original 10.** Most-voted wins.

## Theory

George Akerlof, "The Market for 'Lemons': Quality Uncertainty and the Market Mechanism" (1970) — when buyers can't tell a good car from a lemon, the good cars leave the market and only lemons remain. The episode says the simulation "shows" this pattern; it never says "proves".

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 64), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_results.json` — the featured-seed scan
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
