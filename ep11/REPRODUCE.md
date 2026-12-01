# EP11 — Reproduce this episode

**Topic:** 100 people share one wallet — every dollar spent is everyone's. After 30 days, who ends richest?

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 each, one shared wallet of $12,000, 6 free hours/day, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds. Anyone can take from the wallet any day; anyone can give 10% of their wage back. Taking above the $5/day fair share costs 0.002 reputation per $1, and a big take can get called out in public (−0.03 rep). When the wallet is down to its last $200 it is functionally dry — takes become a trickle matched by gives. Bankruptcy (money ≤ 0) is the only way out; there are no deaths in this town. The winner is the richest agent on day 30.

**Featured seed: 306.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=306), open('sim_log.json','w'), indent=1)"
```

Re-running seed 306 must reproduce `sim_log.json` exactly (md5 `101e11c7c81adfc581f1893c0bf0b59a` — verified across runs). The featured run:

- **Winner: Gregory** (grinder) — $1,883, rep 1.00, honesty 0.89, skill 0.771 → 1.00 (3 hrs learning/day), grit 0.91. Rank 10 on day 1 → 5 day 7 → 2 day 14 → #1 on day 30, and only on day 30. Took $66, gave $149 (the top contributor); 2 lies, 2 caught; followers peak 18, leadership income $507.
- **Runner-up: Benjamin** (grinder) — $1,882, rep 1.00, honesty 0.90, skill 0.959 → 1.00, grit 0.82. Money #1 on 23 days. Took $75, gave $143; 2 lies, 2 caught; followers peak 21, leadership income $627. Margin: $1 (0.06%).
- **Biggest taker: Dorothy** (schemer) — took $346, rank 27, $982, rep 0.02, honesty 0.02, risk 0.97, skill 0.97. 56 lies, 18 caught; 0 learn hours/day; followers peak 2, leadership income $5. Took $192 by day 10, $282 by day 15.
- **Top contributor: Gregory himself** ($149).
- **Day-1 money leader: Brian** (grinder) — $149, skill 0.757. Finished rank 6, $1,601, took $168, gave $0, rep 0.02, 12 lies, 10 caught.
- **Third: Sarah** (grinder) — $1,787, took $62, gave $144, honesty 0.97, 0 lies, rep 1.00.
- **Duel (days 27–30):** $1,727 vs $1,718 ($9) → $1,770 vs $1,748 ($22) → $1,817 vs $1,810 ($7) → $1,883 vs $1,882 ($1). A narrowing gap with a last-day flip — Benjamin led the money for 23 days and lost it on the final day.
- **The wallet:** $12,000 → $235 day 16 → $127.8 day 17 (functionally dry); ~$850/day taken until day 16, then ~$130/day (gives only). Total taken $15,628, total given $3,762.
- **Town totals:** 1,701 lies, 983 caught, 2 flops, 0 bankrupt, 27 lead changes, 12 distinct leaders, median final money $626.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` scanned seeds 1–500 and required ALL of:

- (a) the day-1 money leader finishes outside the top 5 (Brian → rank 6);
- (b) lead_changes ≥ 2 and distinct_leaders ≥ 3 (27 and 12);
- (c) winner's margin < 5% **and ≥ $1** (0.06%, $1);
- (d) winner final_rep ≥ 0.52 and winner is not the day-1 crowd leader, and is alive on day 30 (Gregory rep 1.00; day-1 crowd leader was Benjamin);
- (e) the pot runs functionally dry on day 12–28 (day 17), the biggest taker finishes outside the top 5 (Dorothy rank 27), the winner took less than the biggest taker and ≤ 1.5× the town median taken (66 < 346; 66 ≤ 1.5 × 143);
- (f) ≤ 40 out, dead + bankrupt (0).

Pass counts (of 500): a 307, b 500, c 202, d 466, e 497, f 500. Shortlist: **122 seeds**. Ranking: winner gave back first → smallest margin → most lead changes → fewest out. Full scan output: `scan_results.json`.

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 306 excluded) and writes `aggregate_log.json`. Headline results:

| Stat | Value |
|---|---|
| Wins by strongest START trait | skill 22 · grit 44 · risk 0 · honesty 33 · luck 1 |
| Wins by strategy (raw) | grinder 91 · gambler 5 · scholar 4 · schemer 0 · trader 0 · worker 0 |
| Wallet ran dry | 100 / 100 (median day 17) |
| Biggest taker won | 0 / 100 |
| Winner took less than the biggest taker | 100 / 100 |
| Winner took less than the median taken | 100 / 100 |
| Winner gave back | 92 / 100 |
| Top contributor won | 50 / 100 |
| Median biggest taker took | $323 |
| Median winner took / gave | $72.50 / $149.50 |
| Median winner lies | 1 |
| Winner learned more than town avg | 95 / 100 |
| Winner wasted less than town avg | 95 / 100 |
| Median winner skill gain | 0.164 |
| Winner rep ≥ 0.9 | 93 / 100 |
| Median winning margin | $100 (4.87%) |
| Winner = final crowd leader | 7 / 100 |
| Median lead changes | 26 |
| Median winner followers peak | 22 |
| Median bankrupt per town | 3 |
| Mean lies / caught per town | 1,631 / 1,004 |
| Mean flops per town | 5.8 |

## Atypicality disclosures (read before believing the episode)

1. **Gregory's win is close, not typical.** His $1 margin (0.06%) is far tighter than the batch median ($100, 4.87%), and his first money lead on day 30 is the exception (winner = final leader only 7/100). What IS typical about him: he took $66 (median winner $72.50) and gave $149 (median winner $149.50) — almost exactly the median winner on both ledgers.
2. **The duel is a last-day flip; the batch's usual finish is not.** Benjamin led the money for 23 days and lost on day 30. The median town's winner is decided earlier and by more — the narration presents the flip as what happened in THIS town, and the aggregate card carries the batch.
3. **Giving wins, but learning wins with it.** The headline contest is taking vs giving, but the batch's co-dominant fact is that the winner learned more than the town average in 95 of 100 runs and wasted less in 95/100. Gregory did both (3 hrs/day learning, 0 waste).
4. **"The biggest taker never won" is exact.** The batch stat `biggest_taker_won_runs` counts runs where the winner IS the biggest taker — 0 of 100. The winner took less than the biggest taker in 100/100 and less than the town median taken in 100/100. The narration says "the biggest taker never won", and the exact thresholds are here.
5. **"Dry" means under $200 left, not $0.** The pot never hits exactly $0 — takes scale down as it empties and gives refill it slightly, so it settles near $130. "Dry" is the first day the end-of-day pot falls under $200, when takes become a trickle (a few dollars a day across the whole town, matched by gives). Day 17 in the featured run, median day 17 in the batch. The narration says "down to its last hundred twenty-eight dollars" (day 17 = $127.8) — the exact figure, not "empty".
6. **There are no deaths in this town.** The only way out is bankruptcy (money ≤ 0); the winner is the richest agent on day 30, period. Seed 306 had 0 bankrupt, so winner and richest overall are the same agent.
7. **Trait grouping uses START traits.** Skill grows through the month (learning), so end-state skill is ~1.0 for every learner. `strongest_trait` uses `skill_start`.
8. **Deal lies still exist in the economy.** The base economy (EP01–EP10) still lets agents inflate deal claims; Dorothy told 56 lies and Brian 12. Those lies cost reputation, not days — the wallet is the price in this episode, not lifespan. The narration only mentions lies as character facts, never as the mechanism.
9. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP11 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value.
10. **Day-30 money pin (new in EP11).** The log's 1-decimal daily money array can double-round across a .5 boundary (seed 306's winner is $1,883.49 → array 1883.5 → $1,884). The renderer pins the day-30 snapshot to the log's own rounded top-5 values, so the final readouts match the narration exactly ($1,883 vs $1,882).

## Vote chain

- **EP11's topic was NOT voted for.** The EP10 comments' EP11 vote (⏰ one extra hour vs 💸 one shared wallet) was 0–0 — the 10th straight 0–0. Per the mid-review (2026-12-01), the topic follows the data ranking, not the vote: 💸 ONE SHARED WALLET — the trust/morality-conflict lane (EP03, the engagement leader: 405 views, 11 likes, 2 subs) crossed with the money theme (EP01). ⏰ ONE EXTRA HOUR is carried forward as an EP12 candidate.
- **EP12 vote (end card + description):** ⏰ ONE EXTRA HOUR (100 people each get one extra hour a day — after 30 days, who wins?) vs 🌧️ MONEY RAIN (every morning, $1,000 rains on one random person — after 30 days, who ends richest?). ⏰ is carried forward from the EP11 vote; 🌧️ is a new candidate. Most-voted wins.

## Theory

Mancur Olson, *The Logic of Collective Action* (1965) — the free-rider problem: when everyone can take from a common pool and nobody has to give, the takers drain it dry; the group survives only if someone bears the cost of holding it together. The episode says the simulation "shows" this pattern; it never says "proves".

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 306), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_results.json` — the featured-seed scan
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
