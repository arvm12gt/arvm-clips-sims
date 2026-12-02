# EP12 — Reproduce this episode

**Topic:** 100 people each get one extra hour a day. After 30 days, who ends richest?

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 each, 6 free hours/day plus ONE extra hour, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck), picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds for the base day, and spends the extra hour ONE fixed way — their extra-hour style, also rolled from their traits: **learn** (skill += 0.008 × (0.5 + grit), the base learn rate), **work** (overtime at 2.0× the hourly wage rate), **sleep** (tomorrow's wage × 1.12 and +0.05 lie detection), **hustle** (U(0, $30) × (0.4 + 0.8 × luck) that day), or **leisure** (nothing). The base economy is the EP01–EP11 one: wages, deals, following, leadership income, lies and reputation. Bankruptcy (money ≤ 0) is the only way out; there are no deaths in this town. The winner is the richest agent on day 30.

**Featured seed: 210.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=210), open('sim_log.json','w'), indent=1)"
```

Re-running seed 210 must reproduce `sim_log.json` exactly (md5 `b9abb092b302f2aba1817c3a09d066ac` — verified across runs). The featured run:

- **Winner: Gloria** (grinder, extra hour = learn) — $2,079, rep 1.00, honesty 0.92, grit 1.00, skill 0.48 → 1.00 (4 hrs learning/day: 3 base + 1 extra). Day-1 money rank 35 → 17 on day 7 → 9 on day 14 → #1 on day 21. Led the money 8 days (21, 22, 25–30). Followers peak 25, leadership income $546; 1 lie, 1 caught.
- **Runner-up: Robert** (grinder, extra hour = work) — $2,069, rep 1.00, skill 0.283 → 1.00 (3 base learn hrs/day), overtime income $449. **Never led the money — not one day.** Margin: $10 (0.49%).
- **Third: Cheryl** (grinder, extra hour = work) — $2,061, the town's top overtime earner ($471); led the money 3 days (20, 23, 24). The top three finish within $18.
- **Day-1 money leader: George** (schemer, extra hour = hustle) — led day 1 with $164 of hustle money; 41 lies, 26 caught, rep 0.04, hustle income $448; finished rank 16, $1,464.
- **Biggest hustler: Debra** (schemer, extra hour = hustle) — hustle income $582 (best single day $34), 43 lies, 25 caught, rep 0.02; finished rank 30, $1,251.
- **Best sleeper: Kimberly** (scholar) — rank 13, $1,551. **Best leisure agent: Paul** (scholar) — rank 40, $1,076.
- **Duel (days 27–30):** Gloria $1,850 vs Robert $1,773 ($77) → $1,932 vs $1,874 ($58) → $2,004 vs $1,974 ($30) → $2,079 vs $2,069 ($10). A closing gap, not a flip: Robert gained on Gloria every single day and ran out of days. (Cheryl was actually #2 on days 27–28; Robert passed her on day 29.)
- **Money-lead history:** George (days 1–2) → Scott (3–10) → Dennis (11–14) → Margaret (15–16) → Dennis (17) → Margaret (18–19) → Cheryl (20) → Gloria (21–22) → Cheryl (23–24) → Gloria (25–30). 9 lead changes, 6 distinct leaders.
- **Style counts in this town:** learn 22 · work 14 · sleep 15 · hustle 26 · leisure 23.
- **Town totals:** 1,699 lies, 1,063 caught, 3 flops, 4 bankrupt, median final money $853.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` scanned seeds 1–500 and required ALL of:

- (a) the day-1 money leader finishes outside the top 5 (George → rank 16);
- (b) money_lead_changes ≥ 4 and distinct_money_leaders ≥ 3 (9 and 6);
- (c) winner's margin < 5% **and ≥ $1** (0.49%, $10);
- (d) winner's extra-hour style differs from the runner-up's (learn vs work — a duel of philosophies) and the winner is not the day-1 money leader;
- (e) the winner's extra-hour style is learn or sleep (an "investment" style wins this town; the batch below reports every style's record honestly either way);
- (f) a hustle-style agent finishes in the top 10 (Hannah, rank 6) and the best leisure-style agent finishes outside the top 20 (Paul, rank 40);
- (g) ≤ 40 out (4).

Pass counts (of 500): a 325, b 182, c 269, d 246, e 305, f 436, g 500. Shortlist: **23 seeds**. Ranking: smallest margin → most money lead changes → winner led the money on the fewest days → most distinct money leaders. Full scan output: `scan_results.json`.

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 210 excluded) and writes `aggregate_log.json`. Headline results:

| Stat | Value |
|---|---|
| Wins by strongest START trait | skill 16 · grit 36 · risk 0 · honesty 41 · luck 7 |
| Wins by strategy (raw) | grinder 77 · gambler 17 · scholar 5 · schemer 1 · trader 0 · worker 0 |
| **Wins by extra-hour style** | **learn 67 · work 20 · sleep 1 · hustle 12 · leisure 0** |
| Median best finisher's money, by style | learn $2,176 · work $1,912 · hustle $1,863 · sleep $1,781 · leisure $1,032 |
| Median best finisher's rank, by style | learn 1 · work 4 · hustle 5 · sleep 7 · leisure 41 |
| Winner learned more than town avg | 82 / 100 |
| Winner wasted less than town avg | 82 / 100 |
| Median winner learn rate | 4.0 hrs/day (town avg 1.27) |
| Median winner skill gain | 0.192 |
| Biggest hustler won | 0 / 100 (median biggest-hustler income $584) |
| Median top overtime income | $452 |
| Median winner days led money | 19 |
| Median winning margin | $110 (4.99%) |
| Median money lead changes | 3 |
| Winner rep ≥ 0.9 | 97 / 100 |
| Median bankrupt per town | 1 |
| Mean lies / caught per town | 1,639 / 1,049 |

## Atypicality disclosures (read before believing the episode)

1. **Gloria's finish is much tighter than usual.** Her $10 margin (0.49%) is far below the batch median ($110, 4.99%), and Robert closing $77 → $58 → $30 → $10 over the last four days is this town's drama, not the typical finish. The narration presents the chase as what happened in THIS town; the aggregate card carries the batch (median margin $110).
2. **Gloria led the money on fewer days than a typical winner** — 8 days vs the batch median of 19, and she first led on day 21. What IS typical about her: her style (learn — the modal winner at 67/100) and her 4.0 learn hrs/day (exactly the median winner's rate).
3. **Learning wins the batch, but it is not the whole story.** Learners won 67/100 and the winner learned more than the town average in 82/100 — but the base day plan also teaches (a grinder studies 3 hrs/day before the extra hour), so "learn" style is partly a marker for high-grit agents. Gloria's grit was 1.00 — the maximum. The episode's theory segment says the pattern *shows* deliberate practice at work; it never says "proves", and the sim's learn hour is steady daily practice, not Ericsson's full deliberate-practice protocol (which also requires a teacher, feedback and targeted weaknesses).
4. **Sleep looks weak in this model — say so.** Sleepers won only 1/100 and their best finisher's median rank was 7. The rest bonus (×1.12 next-day wage + detection) is real but small next to compounding skill; the model prices rest conservatively. The narration does not claim sleep wins.
5. **Robert's overtime nearly won.** The top overtime earner in a town banks a median $452 and workers won 20/100 towns; Robert's $449 and his $10 loss are typical of the style's ceiling in this batch, not a fluke. The takeaway ("invest the hour, don't sell it") is a statement about the batch (67 vs 20 wins, $2,176 vs $1,912 median best finishers), not about this one finish.
6. **There are no deaths in this town.** The only way out is bankruptcy (money ≤ 0); the winner is the richest agent on day 30, period. Seed 210 had 4 bankrupt.
7. **Trait grouping uses START traits.** Skill grows through the month (learning), so end-state skill is ~1.0 for every learner. `strongest_trait` uses `skill_start`.
8. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP11 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value.
9. **Day-30 money pin.** The renderer pins the day-30 snapshot to the log's own rounded top-5 values, so the final readouts match the narration exactly ($2,079 vs $2,069).

## Vote chain

- **EP12's topic was NOT voted for.** The EP11 comments' EP12 vote (⏰ one extra hour vs 🌧️ money rain) was counted on 2026-12-02 (after a login delay) and came out **0–0** — the 12th straight scoreless vote; EP11 has only the channel's own two comments. Per the standing default rule, the topic is ⏰ ONE EXTRA HOUR: it was the carried-forward candidate from the EP11 vote card, and EP11 itself took the shared-wallet topic by the mid-review data ranking. No "voted for" claim is made for EP12's topic anywhere in the episode; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote, as in EP03–EP11.
- **EP13 vote (end card + description):** 🌧️ MONEY RAIN (every morning, $1,000 rains on one random person — after 30 days, who ends richest?) vs 😴 NOBODY NEEDS SLEEP (nobody needs sleep anymore — everyone is awake 24 hours). 🌧️ is carried forward from the EP12 vote; 😴 is a new candidate. Most-voted wins.

## Theory

K. Anders Ericsson, Ralf Krampe & Clemens Tesch-Römer, "The Role of Deliberate Practice in the Acquisition of Expert Performance", *Psychological Review* (1993) — expert performance is built primarily through accumulated deliberate practice, not innate talent. The episode says the simulation "shows" this pattern; it never says "proves".

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 210), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_results.json` — the featured-seed scan
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
