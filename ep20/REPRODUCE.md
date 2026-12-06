# EP20 — Reproduce this episode

**Topic:** Unspent money vanishes at midnight. After 30 days, who ends richest?

**Batch build:** This episode was batch-built on 2026-12-06 for scheduled release (the EP16–EP22 batch), not built on its release day.

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 cash each, 6 free hours/day, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds for the base day. The base economy is the EP01–EP15 one: wages, deals, following, leadership income, lies and reputation. Bankruptcy (failing the evening living-cost check) is the only way out; there are no deaths in this town.

**The midnight rule:** cash cannot be saved — whatever cash an agent still holds at midnight evaporates. Every day runs: (1) MORNING — loans come due: one fifth of the loan book is due (5-day loans), repays at +10% interest, or defaults (12% chance per due slice) and is gone; repayments arrive as cash. (2) THE DAY — the base economy, all paid in cash. (3) EVENING — the $15 living cost comes out of cash; a shortfall force-sells goods at 80 cents on the dollar; if that still cannot cover it, the agent is bankrupt (score zero). (4) MIDNIGHT — leftover cash is converted by the agent's stance, then cash = 0.

**The score (exact):** at the end of day 30, after the last midnight conversion, score = durable assets + face value of loans still owed to the agent. Cash is worth zero. Skill and reputation are means, not score. The winner is the highest score on day 30.

**Four conversion stances**, fixed for the month, rolled from traits (see pick_stance):

- **LEARNER** (grit > 0.55 and skill > 0.35) — 35% of leftover cash into paid lessons (skill += 0.0026 × spend × (0.5 + grit), capped at 1.0), 65% into goods at 88% efficiency (the midnight-rush discount).
- **LENDER** (honesty > 0.50 and skill > 0.50) — 55% lent out (joins the loan book), 45% into goods at 88%.
- **HOARDER** (risk < 0.45) — 100% into goods at 100% efficiency (buys carefully, all day, no rush discount).
- **SPENDER** (everyone else) — 25% into goods at 88%, 75% consumed (gone by morning).

One sentence: in this town you cannot save money — you can only turn it into skill, IOUs, or goods before midnight, or watch it die.

**Featured seed: 316.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=316), open('sim_log.json','w'), indent=1)"
```

Re-running seed 316 must reproduce `sim_log.json` exactly (md5 `ebd875b9b2022ff3680d1abc1599a42b` — verified across runs). The featured run:

- **Winner: Kathryn** (grinder, learner) — **$1,324**, all of it goods (loans $0), rep 1.00, 0 lies, skill 0.871 → 1.00, $810 spent on paid lessons, $1,505 gross spent on goods, followers peak 27, leadership income $814. Day-1 score rank 46. Led the score 18 days (10–24, 28–30); first led on day 10. Strongest START trait: honesty 99.
- **Runner-up: Emily** (scholar, lender) — **$1,324** ($1,027 goods + $297 still owed to her), rep 0.959, 4 lies (all caught), skill 0.785 → 1.00, lent $1,427 in total, earned $95 interest, lost $178 to defaults, followers peak 18, leadership income $537. Day-1 score rank 11. Led the score 3 days (25–27). **Margin: $1 (0.06%)** — the rounded scores tie at $1,324; Kathryn's unrounded score is $1 higher. Strongest START trait: skill 78.
- **Day-1 score leader: Jacob** (scholar, hoarder) — led day 1 with $134; 13 lies, 12 caught, rep crashed to 0.024, followers peak only 4; finished rank 20, $859 (all goods — he converted everything, and it still wasn't enough without a name the town trusted).
- **The early chase: Ryan** (scholar, hoarder) — day-1 #2 with $132, led the score days 2–8 (7 days), finished rank 9, $1,022.
- **The biggest spender: Brandon** (schemer, spender) — consumed $689, 34 lies (21 caught), rep 0.03; finished rank 65, $202. He is also the town's BEST spender — every spender finished at rank 65 or worse in this town, and the batch's median best spender ranked 63rd.
- **Best hoarder: Alexander** (grinder, hoarder) — $1,160, rank 5; skill 0.289 → 1.00 on free day-plan learning alone, rep 0.02.
- **Third: Ann** (grinder, learner) — $1,260, rep 1.00, 0 lies, $771 of lessons, followers peak 25.
- **Duel (days 27–30):** Emily $1,238 vs Kathryn $1,191 ($47) → Kathryn $1,232 vs Emily $1,220 ($12) → Kathryn $1,280 vs Emily $1,264 ($16) → **Kathryn $1,324 vs Emily $1,324 ($1 unrounded)**. A late flip: Emily took the lead on day 25 and held it through day 27; Kathryn retook it on day 28 and never gave it back.
- **Score-lead history:** Jacob (1) → Ryan (2–8) → Charles (9) → Kathryn (10–24) → Emily (25–27) → Kathryn (28–30). 5 lead changes, 5 distinct leaders.
- **Stance counts in this town:** learner 27 · lender 15 · hoarder 27 · spender 31.
- **Town totals:** $8,567 consumed by spenders; $14,479 spent on lessons; $845 of interest actually paid; $1,166 of loan principal lost to defaults; $4,716 lost to the midnight-rush discount; 1,819 lies, 1,196 caught, 2 flops; 3 bankrupt; median final score $631; final mean skill 0.750, mean rep 0.244.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` scanned seeds 1–500 (run in chunks via `scan_chunk.py` + `merge_scan.py` after the first monolithic run was cut off by the environment at seed ~200; the chunked pass re-scanned from seed 1, so all 500 seeds were evaluated by the final criteria) and required ALL of:

- (a) the day-1 score leader finishes outside the top 5 (Jacob → rank 20);
- (b) money_lead_changes ≥ 4 and distinct_money_leaders ≥ 3 (5 and 5);
- (c) winner's margin < 5% **and ≥ $1** (0.06%, $1);
- (d) winner's stance differs from the runner-up's (learner vs lender — a duel of philosophies) and the winner is not the day-1 score leader;
- (e) the winner's stance is learner, lender or hoarder (a spender winning would undercut the premise itself — consumed cash is gone by morning; the batch reports every stance's record honestly either way);
- (f) the biggest spender finishes at rank 40 or worse (Brandon → rank 65);
- (g) ≤ 40 out (3).

Pass counts (of 500): a 403, b 226, c 216, d 276, e 500, f 500, g 500. Shortlist: **63 seeds**. Ranking: smallest margin → most score lead changes → winner led on the fewest days → most distinct score leaders. Full scan output: `scan_results.json`. Top 5: seed 316 (Kathryn, $1), 445 (Cheryl, $2), 155 (Karen, $2), 55 (Carolyn, $2), 364 (George, $3).

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 316 excluded) and writes `aggregate_log.json`. Headline results:

| Stat | Value |
|---|---|
| **Wins by stance** | **lender 57 · hoarder 24 · learner 19 · spender 0** |
| Wins by strongest START trait | skill 34 · grit 23 · risk 0 · honesty 34 · luck 9 |
| Wins by strategy (raw) | scholar 53 · grinder 37 · gambler 10 · schemer 0 · trader 0 · worker 0 |
| Median best finisher's score, by stance | lender $1,398 · learner $1,274 · hoarder $1,250 · spender $217 |
| Median best finisher's rank, by stance | lender 1.0 · learner 2.5 · hoarder 4.0 · spender 63.0 |
| Median best finisher's rep, by stance | learner 1.00 · lender 1.00 · hoarder 0.868 · spender 0.04 |
| Best-stance agent won the town | learner 19 · lender 57 · hoarder 24 · spender 0 |
| Biggest spender won | 0 / 100 |
| Median winner's score split | $1,254 goods + $282 loans |
| Median town consumed (spenders) | $8,198 |
| Median town interest earned | $770 |
| Median town defaults lost | $1,007 |
| Median town lessons bought | $14,936 |
| Median winning margin | $72 (5.01%) |
| Median winner days led score | 15.5 |
| Median winner learn per day | 2.0 hrs (town avg 1.11; winner learned more in 90/100) |
| Median winner reputation | 1.00 (93 / 100 winners rep ≥ 0.9) |
| Median bankrupt per town | 6 |
| Mean lies per town | 1,554 |

## Atypicality disclosures (read before believing the episode)

1. **Kathryn's finish is much tighter than usual.** Her $1 margin (0.06%) is far below the batch median ($72, 5.01%). The rounded day-30 scores tie at $1,324 — the $1 gap exists only in the unrounded values, which is exactly what the log's `winning_margin` records. The narration presents the $1 finish as what happened in THIS town; the aggregate card carries the batch.
2. **Kathryn's stance is NOT the modal winner.** Learners won 19/100 towns; lenders won 57/100 — across towns, IOUs are the strongest thing cash can become here, and Emily (the featured lender) losing by $1 is the near-miss, not the norm. What IS typical about Kathryn: her reputation (1.00; batch median winner rep 1.00, 93/100 winners rep ≥ 0.9), her days led (18 vs median 15.5), and her learning (she learned more than the town average, as winners did in 90/100 towns).
3. **Spenders never win — by construction of the premise, and the batch says how badly.** Spenders won 0/100 towns; their median best finisher scored $217 and ranked 63rd. In the featured town the best spender (Brandon, $202) ranked 65th. The episode does not claim spending is ruinous for everyone — it claims that, across 100 towns, consuming three quarters of your cash never once produced the winner.
4. **Emily's loan book was real, and defaults were real.** She lent $1,427, was repaid with $95 of interest, and lost $178 of principal to defaults — the batch medians ($770 interest earned per town, $1,007 defaulted per town) say her experience was ordinary for a lender. Her final $297 of loans counts at face value in her score, per the stated scoring rule; had any of it defaulted on day 31 she would have lost by more. The rule is stated in the video and here, before the result.
5. **Jacob converted perfectly and still faded.** As a hoarder he turned 100% of his cash into goods at full value — the most efficient conversion in town — and finished 20th, because 12 caught lies destroyed his reputation (0.024) and with it his following (peak 4) and leadership income ($46). Conversion efficiency is not the binding constraint in this model; being followed is.
6. **There are no deaths in this town.** The only way out is bankruptcy at the evening living-cost check (cash + forced goods sales at 80¢ cannot cover $15). Seed 316 had 3 bankrupt.
7. **Trait grouping uses START traits.** Skill grows through the month (paid lessons and day-plan learning), so end-state skill is 1.0 for most top agents (Kathryn 0.871 → 1.00, Emily 0.785 → 1.00, Jacob 0.848 → 1.00). `strongest_trait` uses `skill_start`; the aggregate card reads skill 34 / grit 23 / risk 0 / honesty 34 / luck 9.
8. **Loans are owed by "the town", not by named agents.** The loan book is a pool: repayments and defaults are drawn per lender each morning, not traced to specific borrowers. This is a stylisation, disclosed here; the interest/default rates are the model's, stated above.
9. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP15 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value.
10. **Day-30 score pin.** The renderer pins the day-30 snapshot to the log's own rounded top-5 values, so the final readouts match the narration exactly ($1,324 vs $1,324, with the $1 margin in the unrounded log values).
11. **EP20's topic was NOT voted for.** Votes have stood at 0–0 for 15 straight episodes; per the standing default chain, the topic is 🔥 UNSPENT MONEY VANISHES AT MIDNIGHT, the carried-forward candidate from EP19's vote pair (🔄 nightly redistribution vs 🔥). No "voted for" claim is made for EP20's topic anywhere in the episode; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote, as in EP03–EP19. The episode was batch-built on 2026-12-06 for scheduled release.

## Vote chain

- **EP21 vote (end card + description):** 🔢 EVERYONE'S REPUTATION IS A PUBLIC NUMBER (everyone's reputation score hangs over their head for all to see) vs 🎁 WHAT YOU GIVE COMES BACK DOUBLED (whatever you give away comes back to you doubled the next morning). Most-voted wins. Neither repeats a used topic ($10,000 each; desert island; honest vs liars; 10 sentences/day; smartphones; max luck; town forgets; rich from zero; resources −10%/day; lying costs lifespan; shared wallet; extra hour; money rain; nobody needs sleep; coin flip; lies come true; mind reading; wealth is public; nightly redistribution; cash vanishes at midnight).

## Theory

John Maynard Keynes, *The General Theory of Employment, Interest and Money* (1936), Chapter 10 — the paradox of thrift: "Every such attempt to save more by reducing consumption will so affect incomes that the attempt necessarily defeats itself." What is prudent for one household — spending less and saving more — defeats itself when everyone does it at once, because one person's spending is another's income. The episode uses the plain-language reading, sharpened by the town's rule: here, cash held past midnight doesn't just fail to multiply — it vanishes outright, so value survives only where money is put to work (lessons, loans, goods). The sim's midnight evaporation is a stylised extreme of Keynes's point, not a test of the theory. The narration says the results "show" the pattern; it never says "proves".

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 316), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_chunk.py`, `merge_scan.py`, `scan_results.json` — the featured-seed scan
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
