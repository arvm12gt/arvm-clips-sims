# EP15 — Reproduce this episode

**Topic:** Every decision in town is decided by a coin toss. After 30 days, who ends richest?

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 each, 6 free hours/day, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds for the base day. The base economy is the EP01–EP14 one: wages, deals, following, leadership income, lies and reputation. Bankruptcy (money ≤ 0) is the only way out; there are no deaths in this town. The winner is the richest agent on day 30.

**The morning coin flip:** every morning, each agent flips a coin, and the coin decides the day. HEADS: the agent deals with the town — their strategy day plan as usual — wages ×1.15 and deal quality +0.05. TAILS: the agent works alone — no deals, no following, no networking, no helping — wages ×0.90, but grit converts the bad flip into slow progress (skill +0.004×grit, capped at 1.0). Three stances, fixed for the month, rolled from traits (see pick_stance):

- **FLIPPER** — takes the coin as it lands. Luck nudges the fair coin a little (p_heads = 0.5 + 0.10×(luck − 0.5)).
- **RIGGER** — pays $4 every morning to weight the coin toward heads (p_heads = 0.5 + 0.30×skill + 0.05×(luck − 0.5)). Skill-gated: higher skill = more bias. If they cannot afford the $4, the coin is fair that day.
- **REBEL** — ignores the coin and chooses for themselves: the flat rate every day, deals every day, but the town disapproves — reputation −0.008 per day.

One sentence: the coin decides whether the day is a dealing day or a solo day — flippers ride it, riggers pay to weight it, rebels refuse it and pay in reputation instead.

**Featured seed: 497.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=497), open('sim_log.json','w'), indent=1)"
```

Re-running seed 497 must reproduce `sim_log.json` exactly (md5 `dadc283c04f4ec16893b3544c486360d` — verified across runs). The featured run:

- **Winner: Joshua** (grinder, rebel) — **$1,704**, rep 0.938, 1 lie (caught), 0 flips (never flipped once), 30 deals, skill 0.359 → 1.00, followers peak 18, leadership income $437. Day-1 money rank 32. First led the money on day 30; led 1 day (30). Strongest START trait: grit 92.
- **Runner-up: Brian** (gambler, rigger) — **$1,702**, rep 0.966, 1 lie (caught), 23 heads / 7 tails, rig spent $120 (30 rig-days), skill 0.815 → 0.842, followers peak 16, leadership income $440. Day-1 money rank 16. Led the money 7 days (10–13, 24, 28–29). **Margin: $1 (0.07%).** Strongest START trait: honesty 99. Brian's luck trait is 0.00 — tied for the worst luck in town (with Ann).
- **Third: Eric** (grinder, rebel) — $1,663, rep 0.815, 3 lies (all caught), 0 flips, 30 deals, skill 0.726 → 1.00, followers peak 12, leadership income $491. Day-1 money rank 13. Led the money 13 days (14–23, 25–27). Strongest START trait: skill 73.
- **Day-1 money leader: Joyce** (scholar, flipper) — led day 1 with $148; 11 heads / 19 tails, 11 deals, rep 0.82, 0 lies, followers peak 15, leadership income $263; finished rank 8, $1,184. She is also the best flipper in town. Strongest START trait: skill 97 (tied with honesty 97; skill wins the tie by order).
- **The biggest rigger: Michael** (gambler, rigger) — spent $120 (30 rig-days), 23 heads / 7 tails, 8 lies (6 caught), rep 0.381, followers peak 8, leadership income $145; led the money days 2–3; finished rank 6, $1,391. Strongest START trait: grit 98. Note: 27 of the town's riggers paid the full $120 (every rigger who could afford it every day did); Michael is the first in agent order among them, which is the log's `max` pick.
- **Duel (days 27–30):** Eric $1,487 vs Brian $1,467 ($20) → Brian $1,554 vs Joshua $1,532 ($22) → Brian $1,626 vs Joshua $1,614 ($12) → **Joshua $1,704 vs Brian $1,702 ($1)**. A final-day flip: Brian led days 28–29 and lost on day 30. (Eric was #3 on days 28–30: $1,529 / $1,599 / $1,663. Joshua was #3 on day 27: $1,433, $54 behind Eric.)
- **Money-lead history:** Joyce (1) → Michael (2–3) → Justin (4–9) → Brian (10–13) → Eric (14–23) → Brian (24) → Eric (25–27) → Brian (28–29) → Joshua (30). 8 lead changes, 6 distinct leaders.
- **Stance counts in this town:** flipper 62 · rigger 27 · rebel 11. Only 11 rebels — and they took ranks 1, 3, and 4 (Joshua, Eric, Mark $1,509). The other rebels finished 16, 32, 33, 40, 42, 49, 58, 89.
- **Town totals:** 1,489 heads / 1,157 tails (56.3% heads — riggers push the town above 50%); rig spent $3,240 over 810 rig-days; 1,025 lies, 647 caught, 11 flops; 3 bankrupt; median final money $588; final mean skill 0.659, mean rep 0.288.
- **The liar-rigger subplot (not in the narration):** Justin (gambler, rigger) — 26 heads, $120 rigged, 17 lies (10 caught), rep 0.09, led days 4–9, finished rank 7, $1,374. Timothy (gambler, rigger) — 22 heads, $120 rigged, rep 1.00, finished rank 5, $1,464.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` scanned seeds 1–500 and required ALL of:

- (a) the day-1 money leader finishes outside the top 5 (Joyce → rank 8);
- (b) money_lead_changes ≥ 4 and distinct_money_leaders ≥ 3 (8 and 6);
- (c) winner's margin < 5% **and ≥ $1** (0.07%, $1);
- (d) winner's stance differs from the runner-up's (rebel vs rigger — a duel of philosophies) and the winner is not the day-1 money leader;
- (e) the winner's stance is rebel or rigger (in the batch the coin-players split rebel 62 / rigger 38 while flippers won 0/100, so the featured town shows a winning side of the trade; the batch reports every stance's record honestly either way);
- (f) the biggest rigger finishes outside the top 5 (Michael → rank 6) AND a flipper finishes in the top 10 (Joyce → rank 8);
- (g) ≤ 40 out (3).

Pass counts (of 500): a 288, b 246, c 176, d 213, e 493, f 404, g 500. Shortlist: **28 seeds**. Ranking: smallest margin → most money lead changes → winner led the money on the fewest days → most distinct money leaders. Full scan output: `scan_results.json`. Top 5: seed 497 (Joshua, $1), 68 (Gregory, $2), 441 (Jeffrey, $3), 476 (Carolyn, $5), 481 (Cheryl, $8 — the only shortlist winner who is a rigger).

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 497 excluded) and writes `aggregate_log.json`. Headline results:

| Stat | Value |
|---|---|
| **Wins by stance** | **rebel 62 · rigger 38 · flipper 0** |
| Wins by strongest START trait | skill 19 · grit 41 · risk 0 · honesty 34 · luck 6 |
| Wins by strategy (raw) | grinder 91 · gambler 7 · scholar 2 · schemer 0 · trader 0 · worker 0 |
| Median best finisher's money, by stance | rebel $1,978 · rigger $1,834 · flipper $1,440 |
| Median best finisher's rank, by stance | rebel 1.0 · rigger 2.0 · flipper 7.0 |
| Median best finisher's rep, by stance | rebel 0.998 · rigger 0.931 · flipper 0.346 |
| Best finisher won the town, by stance | rebel 61 · rigger 39 · flipper 0 |
| Top rigger won | 38 / 100 |
| Top flipper won | 0 / 100 |
| Top rebel won | 62 / 100 |
| Biggest rigger (most spent) won | 1 / 100 |
| Median winner heads share (flipping winners only) | 86.7% |
| Median winner rig spent (rigger winners only) | $120 |
| Median town heads share | 57.6% |
| Median town rig spent | $3,120 over 780 rig-days |
| Median winning margin | $164 (8.2%) |
| Median winner days led money | 21.5 |
| Median winner learn per day | 3.0 hrs (town avg 1.11; winner learned more in 93/100) |
| Median winner reputation | 1.00 (75 / 100 winners rep ≥ 0.9) |
| Median bankrupt per town | 4 |
| Mean lies per town | 1,002 |

## Atypicality disclosures (read before believing the episode)

1. **Joshua's finish is much tighter than usual.** His $1 margin (0.07%) is far below the batch median ($164, 8.2%), and the flip on day 30 — Brian leading days 28–29 and losing on day 30 — is this town's drama, not the typical finish. The narration presents the flip as what happened in THIS town; the aggregate card carries the batch (median margin $164).
2. **Joshua led the money on far fewer days than a typical winner** — 1 day vs the batch median of 21.5, and he first led on day 30, the latest possible. What IS typical about him: his stance (rebel — the modal winner at 62/100) and his reputation (0.938; batch median winner rep 1.00, 75/100 winners rep ≥ 0.9).
3. **The riggers' bias was real, not imaginary.** Riggers really did buy more heads: the median flipping winner landed heads 86.7% of the time, and the median town ran 57.6% heads. Brian had the worst luck in town (0.00) and still nearly won by paying $120 to weight the coin. The theory segment is about paying for control over a chance outcome — and the biggest rigger winning only 1/100 — not about the bias being fake. The narration says Langer "called it" the illusion of control; it never says the sim proves the theory.
4. **Flippers never win, but they are not all at the bottom.** Flippers won 0/100 towns, but their median best finisher ranked 7th at $1,440, and 25 of the 62 flippers in the featured town landed more heads than tails. In the featured town the best flipper was Joyce ($1,184, rank 8) — she is in the narration. The episode does not claim flipping is ruinous for everyone; it claims that, across 100 towns, taking the coin as it lands never once produced the winner.
5. **Rebels are rare and they cluster at the top.** Only 11 of 100 agents in the featured town are rebels, and they took ranks 1, 3, and 4. The batch says the same thing at scale (rebels' median best finisher: rank 1.0, $1,978). Rebels are not free — they pay reputation −0.008/day — but their median best finisher's rep (0.998) shows honest dealing more than repays it in this model.
6. **The biggest rigger is a tie, broken by agent order.** 27 riggers in the featured town paid the full $120; Michael is the first in agent order among them, which is the log's `max` pick. Any of the other 26 (including Brian, rank 2, and Justin, rank 7) paid exactly as much. The batch stat that matters — the biggest rigger won 1/100 towns — is computed the same way in every run (first max in agent order), so it is consistent, not cherry-picked.
7. **There are no deaths in this town.** The only way out is bankruptcy (money ≤ 0); the winner is the richest agent on day 30, period. Seed 497 had 3 bankrupt.
8. **Trait grouping uses START traits.** Skill grows through the month (learning), so end-state skill is ~1.0 for the top agents (Joshua 0.359 → 1.00, Eric 0.726 → 1.00, Joyce 0.969 → 1.00). `strongest_trait` uses `skill_start`.
9. **`heads_pct` is undefined for rebels.** Rebels never flip, so their `heads` and `tails` are both 0 and `heads_pct` reads 0.0 in the log — that 0.0 means "no flips", not "no heads". The batch's median winner heads share (86.7%) is computed over flipping winners only (see `batch_run.py`).
10. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP14 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value.
11. **Day-30 money pin.** The renderer pins the day-30 snapshot to the log's own rounded top-5 values, so the final readouts match the narration exactly ($1,704 vs $1,702).

## Vote chain

- **EP15's topic was NOT voted for.** The EP14 comments' EP15 vote (🎲 coin flip vs 🔮 every lie comes true) was counted on 2026-12-05 and came out **0–0** — the 15th straight scoreless vote; EP14 has only the channel's own two comments. Per the standing default rule, the topic is 🎲 COIN FLIP: it was the carried-forward candidate from the EP14 vote card, and EP14 itself took the 😴 nobody-needs-sleep topic by the same default. No "voted for" claim is made for EP15's topic anywhere in the episode; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote, as in EP03–EP14.
- **EP16 vote (end card + description):** 🔮 EVERY LIE COMES TRUE (every lie told in town comes true the next morning — carried forward from the EP14/EP15 vote) vs 🧠 READ ONE MIND A DAY (everyone in town can read one other person's mind, once a day — new). Most-voted wins. The mind-reading topic is new — it does not repeat any used topic ($10,000 each; desert island; honest vs liars; 10 sentences/day; smartphones; max luck; town forgets; rich from zero; resources −10%/day; lying costs lifespan; shared wallet; extra hour; money rain; nobody needs sleep; coin flip).

## Theory

Ellen J. Langer, "The illusion of control", *Journal of Personality and Social Psychology* 32(2) (1975), 311–328 — the expectancy of a personal success probability inappropriately higher than the objective probability would warrant; skill cues (choice, competition, familiarity, involvement) introduced into chance situations make people act inappropriately confident. The episode uses the plain-language reading: when chance wears the clothes of skill, we pay for control we don't have. The sim's rigging mechanic is a stylised version of paying for control over a chance outcome, not a test of the theory. The narration says the results "show" the pattern; it never says "proves". Related, same year, same author, and directly about coin tosses: Langer & Roth (1975), "Heads I win, tails it's chance: The illusion of control as a function of the sequence of outcomes in a purely chance task", *Journal of Personality and Social Psychology* 32(6), 951–955 — people calling 30 coin tosses rated their ability to predict the tosses higher when their wins came early.

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 497), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_results.json` — the featured-seed scan
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
