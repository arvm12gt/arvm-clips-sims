# EP13 — Reproduce this episode

**Topic:** Every morning, $1,000 rains on one random person. After 30 days, who ends richest?

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 each, 6 free hours/day, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds for the base day. The base economy is the EP01–EP12 one: wages, deals, following, leadership income, lies and reputation. Bankruptcy (money ≤ 0) is the only way out; there are no deaths in this town. The winner is the richest agent on day 30.

**The rain:** every morning, one uniform-random ACTIVE agent receives $1,000 (30 windfalls total; 28 distinct recipients in the featured town — some get rained on twice, most never). What they do with it is fixed by their traits, not a roll:

- **save** (grit > 0.60 and skill ≥ 0.45): the $1,000 is banked and compounds at 1% per night (SAVE_RATE = 0.01) — a day-11 rain is worth $1,220 by day 30.
- **gamble** (risk > 0.60 and luck > 0.40): double-or-nothing coin flip, win probability 0.4 + 0.2 × luck.
- **lend** (honesty > 0.68): lent to a random other active agent; 7-day term (LOAN_TERM = 7), 15% interest (LOAN_RATE = 0.15); repayment probability 0.3 + 0.7 × borrower's honesty. A default means the borrower keeps the money.
- **spend** (skill > 0.62): tools bought, skill +0.02, cash gone.
- **waste** (anything else): gone — parties, impulse buys, nothing to show.

Behaviour is checked in that order (gamble first, then save, lend, spend, waste), so a high-risk, high-grit agent gambles rather than saving. Non-recipients work normally. Loans made by a rain recipient are tracked in `loans` (day lent, due day, repaid / defaulted / open).

**Featured seed: 389.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=389), open('sim_log.json','w'), indent=1)"
```

Re-running seed 389 must reproduce `sim_log.json` exactly (md5 `a6cee3e5889ff302cf003c240596b7f6` — verified across runs). The featured run:

- **Winner: Ashley** (grinder, rain behaviour = save) — **$2,850**, rep 1.00, 0 lies, honesty 0.97, luck 0.97, grit 0.61, skill 0.55 → 1.00. Rained on day 11, banked the $1,000; saved balance $1,220 by day 30 (1000 × 1.01^20, $220 interest). Followers peak 27, leadership income $585; day-1 money rank 22 → 27 on day 7 → 7 on day 11 → 7 on day 14 → 2 on day 21. First led the money on day 22; led 3 days (22, 23, 30).
- **Runner-up: Melissa** (scholar, rain behaviour = lend) — **$2,835**, rep 0.922, skill 0.615 → 1.00, 2 lies. Rained on day 17, lent $1,000 to Ann; Ann repaid **$1,150 on day 24** — the day the loan came due, Melissa took the lead. Led the money 6 days (24–29). **Margin: $15 (0.54%).**
- **Third: Janet** (grinder, rain behaviour = save) — $2,798, saved balance $1,062, rep 1.00.
- **Day-1 money leader: Larry** (grinder, rain behaviour = save, 0 rains) — led day 1 with $160; 16 lies, rep 0.02, skill_start 0.987; finished rank 19, $1,550.
- **The gambler: Mark** (gambler, rain behaviour = gamble) — rained on day 14, doubled it (gamble net +$1,000), led the money days 14–21 (8 straight days); 13 lies, 9 caught, rep 0.04; finished rank 11, $2,350.
- **The waster: Barbara** (schemer, rain behaviour = waste) — rained on TWICE (days 7 and 19), wasted $2,000 on parties; 51 lies, 29 caught, rep 0.02; finished rank 69, $341. She is the town's most-rained-on agent.
- **Top saver: William** — saved balance $1,335, rank 10, $2,380. **Top lender: Margaret** — lent to Christine on day 21, defaulted on day 28; rank 77, $216.
- **Duel (days 27–30):** Melissa $2,687 vs Ashley $2,658 ($29) → $2,755 vs $2,718 ($37 — the gap widens) → $2,804 vs $2,788 ($16) → **Ashley $2,850 vs Melissa $2,835 ($15)**. A final-day flip: Melissa led every day from 24 to 29 and lost on day 30. (Janet was #3 on all four days: $2,594 / $2,664 / $2,735 / $2,798.)
- **Money-lead history:** Larry (day 1) → William (2–3) → Michelle (4–6) → Victoria (7–8) → Kevin (9–13) → Mark (14–21) → Ashley (22–23) → Melissa (24–29) → Ashley (30). 8 lead changes, 8 distinct leaders.
- **Rain behaviour counts in this town:** save 23 · spend 9 · gamble 23 · lend 20 · waste 25.
- **Loans town-wide:** 6 total — 2 repaid, 3 defaulted, 1 open (Tyler → Debra, day 24, due day 31, never resolves). Gloria (schemer, gamble, 0 rains) ranks 9th with $2,382 — including $1,000 borrowed from Gary on day 6 and defaulted on day 13; she kept it.
- **Town totals:** 1,633 lies, 1,020 caught, 3 bankrupt, median final money $556.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` scanned seeds 1–500 and required ALL of:

- (a) the day-1 money leader finishes outside the top 5 (Larry → rank 19);
- (b) money_lead_changes ≥ 4 and distinct_money_leaders ≥ 3 (8 and 8);
- (c) winner's margin < 5% **and ≥ $1** (0.54%, $15);
- (d) winner's rain behaviour differs from the runner-up's (save vs lend — a duel of philosophies) and the winner is not the day-1 money leader;
- (e) the winner was rained on at least once AND their rain behaviour is save or lend (an "investment" behaviour wins this town; the batch below reports every behaviour's record honestly either way);
- (f) the most-rained-on agent finishes outside the top 5 (Barbara → rank 69) AND a gamble-behaviour agent finishes in the top 10 (Gloria, rank 9 — her rain behaviour is gamble, though she was never rained on; she borrowed $1,000 from Gary instead);
- (g) ≤ 40 out (3).

Pass counts (of 500): a 351, b 238, c 125, d 264, e 288, f 316, g 500. Shortlist: **9 seeds**. Ranking: smallest margin → most money lead changes → winner led the money on the fewest days → most distinct money leaders. Full scan output: `scan_results.json`.

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 389 excluded) and writes `aggregate_log.json`. Headline results:

| Stat | Value |
|---|---|
| **Wins by rain behaviour** | **save 50 · gamble 46 · lend 4 · spend 0 · waste 0** |
| Wins by strongest START trait | skill 19 · grit 34 · risk 20 · honesty 12 · luck 15 |
| Wins by strategy (raw) | grinder 42 · gambler 31 · schemer 24 · scholar 2 · trader 0 · worker 1 |
| Median best finisher's money, by behaviour | save $3,456 · gamble $3,052 · lend $2,459 · spend $1,482 · waste $1,644 |
| Median best finisher's rank, by behaviour | save 1.5 · gamble 2.0 · lend 7 · waste 15 · spend 19 |
| Winner was rained on | 99 / 100 (median winner rain count 2, $2,000) |
| Most-rained-on agent won | 22 / 100 |
| Biggest gambler won | 29 / 100 (median biggest-gambler net +$1,000) |
| Median loans repaid / defaulted per town | 3 / 2 |
| Median winning margin | $663 (15.73%) |
| Median winner days led money | 12 |
| Median winner reputation | 0.064 (only 20 / 100 winners rep ≥ 0.9) |
| Median winner learn rate | 0.0 hrs/day |
| Median bankrupt per town | 3 |
| Mean lies per town | 1,630 |

## Atypicality disclosures (read before believing the episode)

1. **Ashley's finish is much tighter than usual.** Her $15 margin (0.54%) is far below the batch median ($663, 15.73%), and the final-day flip — Melissa leading days 24–29 and losing on day 30 — is this town's drama, not the typical finish. The narration presents the flip as what happened in THIS town; the aggregate card carries the batch (median margin $663).
2. **Ashley led the money on fewer days than a typical winner** — 3 days vs the batch median of 12, and she first led on day 22. What IS typical about her: her behaviour (save — the modal winner at 50/100) and that she was rained on (99/100 winners were).
3. **Ashley's reputation is unusual.** Her rep 1.00 and 0 lies stand out: the median winner's rep is 0.064, and only 20/100 winners had rep ≥ 0.9. In this batch, winning is mostly NOT about being trusted — savers and gamblers win by keeping or doubling the rain, not by being liked. The episode does not claim honesty wins; it claims saving (and, in Melissa's case, lending) beats wasting.
4. **Gamblers nearly tie savers.** Gamblers won 46/100 and their median best finisher ($3,052, rank 2.0) is close behind savers ($3,456, rank 1.5); the biggest gambler won 29/100 towns. The takeaway ("rain money feels free — it isn't") is a statement about the batch (save 50 + gamble 46 vs spend 0 + waste 0, and the median best finisher's money: $3,456/$3,052 vs $1,482/$1,644), not about this one finish. Mark's 8-day lead is the gamble upside; his rank-11 finish is its tail.
5. **Lending is real but rare as a winning play.** Lenders won only 4/100; the median best lender finished 7th at $2,459. Melissa's $1,150 repayment is a clean 15% return on a single loan — but the median town sees 2 defaults against 3 repayments, and Margaret's defaulted loan shows the downside. The narration does not claim lending always pays.
6. **Spenders and wasters never won.** 0/100 each, and their median best finishers ranked 19th and 15th. This is the sharpest result in the batch: the rain's value is decided by what you DO with it, and the two behaviours that consume it lose every time.
7. **There are no deaths in this town.** The only way out is bankruptcy (money ≤ 0); the winner is the richest agent on day 30, period. Seed 389 had 3 bankrupt.
8. **Trait grouping uses START traits.** Skill grows through the month (learning), so end-state skill is ~1.0 for every learner. `strongest_trait` uses `skill_start`.
9. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP12 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value.
10. **Day-30 money pin.** The renderer pins the day-30 snapshot to the log's own rounded top-5 values, so the final readouts match the narration exactly ($2,850 vs $2,835).

## Vote chain

- **EP13's topic was NOT voted for.** The EP12 comments' EP13 vote (🌧️ money rain vs 😴 nobody needs sleep) was counted on 2026-12-03 and came out **0–0** — the 13th straight scoreless vote; EP12 has only the channel's own two comments. Per the standing default rule, the topic is 🌧️ MONEY RAIN: it was the carried-forward candidate from the EP12 vote card, and EP12 itself took the ⏰ one-extra-hour topic by the same default. No "voted for" claim is made for EP13's topic anywhere in the episode; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote, as in EP03–EP12.
- **EP14 vote (end card + description):** 😴 NOBODY NEEDS SLEEP (nobody needs sleep anymore — everyone is awake 24 hours) vs 🎲 COIN FLIP (every decision in town is decided by a coin toss). 😴 is carried forward from the EP13 vote; 🎲 is a new candidate. Most-voted wins.

## Theory

Richard H. Thaler, "Mental Accounting and Consumer Choice", *Marketing Science* (1985) — people keep separate mental accounts for different kinds of money, and windfall money is treated as "play money" to be spent more freely than earned money. The episode says the simulation "shows" this pattern; it never says "proves".

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 389), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_results.json` — the featured-seed scan
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
