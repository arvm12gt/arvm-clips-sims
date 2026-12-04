# EP14 — Reproduce this episode

**Topic:** Nobody needs sleep anymore — everyone is awake 24 hours a day. After 30 days, who ends richest?

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 each, 6 free hours/day, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds for the base day. The base economy is the EP01–EP13 one: wages, deals, following, leadership income, lies and reputation. Bankruptcy (money ≤ 0) is the only way out; there are no deaths in this town. The winner is the richest agent on day 30.

**The night shift:** nobody sleeps, so every night brings 8 extra waking hours (NIGHT_HOURS = 8). What an agent does with them is fixed for the month and is rolled from their traits (see pick_night_behavior): the skilled-and-driven learn, the driven work, the bold play, and the rest rest.

- **work** (grit > 0.62, unless learn applies): overtime — extra wages at the day wage formula × (8/6) × alertness.
- **learn** (skill > 0.55 and grit > 0.50): study through the night — skill gain at LEARN_RATE × 8 × (0.5+grit) × alertness, capped at 1.0.
- **rest** (anything else): no money, alertness recovers +0.07/hour.
- **play** (risk > 0.55, unless work/learn applies): no money, $1/hour of fun money spent, alertness recovers +0.02/hour.

Behaviour is checked in that order (learn first, then work, then play, then rest).

**Alertness** starts at 1.00 and is clamped to [0.30, 1.00]. Every night hour spent working or learning costs 0.05 alertness; rest restores 0.07/hour, play 0.02/hour. Alertness scales the next day's wages (×0.80–1.00) and the night's own output. Below 0.70, each night has p = (0.70 − alertness) × 0.35 of a costly mistake ($20–$80 lost, logged as an event).

**Featured seed: 88.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=88), open('sim_log.json','w'), indent=1)"
```

Re-running seed 88 must reproduce `sim_log.json` exactly (md5 `7fe80546316fe298236adb06986e3680` — verified across runs). The featured run:

- **Winner: Amanda** (grinder, night = work) — **$1,728**, rep 0.965, 3 lies (all caught), 4 mistakes ($164), alertness 0.30, night income $604, skill 0.434 → 1.00. Day-1 money rank 2 ($171, behind Ryan's $179). First led the money on day 29; led 2 days (29, 30). Followers peak 12, leadership income $239.
- **Runner-up: Debra** (grinder, night = learn) — **$1,721**, rep 1.00, 0 lies, 1 mistake ($53), skill 0.679 → 1.00. Day-1 money rank 37. Led the money 9 days (19–24, 26–28). Followers peak 21, leadership income $568. **Margin: $7 (0.39%).**
- **Third: Kelly** (grinder, night = learn) — $1,663, rep 1.00, 0 lies, 4 mistakes ($200), skill 0.901 → 1.00. Led the money 16 days (4–18 straight, plus day 25). Followers peak 24, leadership income $550.
- **Day-1 money leader: Ryan** (grinder, night = work) — led days 1–2 with $179; top night worker in town ($622 night income); 7 mistakes ($383), 11 lies (10 caught), rep 0.052; finished rank 7, $1,464.
- **The exhaustion case: Richard** (gambler, night = work) — 8 mistakes, $486 lost, the most in town; alertness 1.00 → 0.60 after night 1 → 0.30 after night 2, at the floor from day 3; skill 0.476 (never learned); finished rank 69, $316.
- **Duel (days 27–30):** Debra $1,552 vs Amanda $1,529 ($23) → $1,602 vs $1,595 ($7) → **Amanda $1,664 vs Debra $1,658 ($6)** → **Amanda $1,728 vs Debra $1,721 ($7)**. A final-day flip: Debra led every day from 19 to 28 (except day 25) and lost on day 29. (Kelly was #3 on all four days: $1,527 / $1,585 / $1,640 / $1,663.)
- **Money-lead history:** Ryan (days 1–2) → Jennifer (3) → Kelly (4–18) → Debra (19–24) → Kelly (25) → Debra (26–28) → Amanda (29–30). 6 lead changes, 5 distinct leaders.
- **Night behaviour counts in this town:** work 24 · learn 19 · rest 36 · play 21.
- **Town totals:** 198 mistakes costing $9,852; total night income $10,092; 6 bankrupt; 1,528 lies, 973 caught, 6 flops; median final money $536; final mean skill 0.73, mean rep 0.348, mean alertness at day 30: 0.699.
- **Best rester in town:** Jacob (scholar, rest) — $1,184. **Best player in town:** Heather (schemer, play) — $583.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` scanned seeds 1–500 and required ALL of:

- (a) the day-1 money leader finishes outside the top 5 (Ryan → rank 7);
- (b) money_lead_changes ≥ 4 and distinct_money_leaders ≥ 3 (6 and 5);
- (c) winner's margin < 5% **and ≥ $1** (0.39%, $7);
- (d) winner's night behaviour differs from the runner-up's (work vs learn — a duel of philosophies) and the winner is not the day-1 money leader;
- (e) the winner's night behaviour is work or learn (in the batch the extra hours pay: work 49 / learn 48 wins; rest 3, play 0 — the featured town shows the paying side of the trade; the batch below reports every behaviour's record honestly either way);
- (f) the most-mistakes agent finishes outside the top 5 (Richard → rank 69) AND a work-behaviour agent finishes in the top 10 (Amanda 1st, Ryan 7th, Lawrence 5th, Donald 8th);
- (g) ≤ 40 out (6).

Pass counts (of 500): a 283, b 314, c 211, d 236, e 479, f 473, g 500. Shortlist: **34 seeds**. Ranking: smallest margin → most money lead changes → winner led the money on the fewest days → most distinct money leaders. Full scan output: `scan_results.json`. Top 5: seed 88 (Amanda, $7), 178 (Joseph, $7), 5 (Richard, $12), 375 (Jonathan, $12), 401 (Nancy, $17 — first led day 30, the only shortlist winner later than Amanda's day 29).

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 88 excluded) and writes `aggregate_log.json`. Headline results:

| Stat | Value |
|---|---|
| **Wins by night behaviour** | **work 49 · learn 48 · rest 3 · play 0** |
| Wins by strongest START trait | skill 10 · grit 46 · risk 0 · honesty 43 · luck 1 |
| Wins by strategy (raw) | grinder 85 · gambler 12 · scholar 3 · schemer 0 · trader 0 · worker 0 |
| Median best finisher's money, by behaviour | work $1,739 · learn $1,764 · rest $1,446 · play $654 |
| Median best finisher's rank, by behaviour | work 2.0 · learn 2.0 · rest 6.0 · play 44.0 |
| Median best finisher's alertness, by behaviour | work 0.3 · learn 0.3 · rest 1.0 · play 1.0 |
| Top night worker won | 24 / 100 |
| Top learner won | 0 / 100 |
| Most-mistakes agent won | 0 / 100 |
| Median winner alertness | 0.30 |
| Median winner mistakes | 3 |
| Median winner night income | $0 (half the winners are learners, who earn no night income) |
| Median mistakes per town | 172.5, costing $8,712 |
| Median night income per town | $8,575 |
| Median winning margin | $126 (6.78%) |
| Median winner days led money | 19.5 |
| Median winner learn per day | 3.0 hrs (town avg 1.11; winner learned more in 88/100) |
| Median winner reputation | 1.00 (93 / 100 winners rep ≥ 0.9) |
| Median bankrupt per town | 11 |
| Mean lies per town | 1,499 |

## Atypicality disclosures (read before believing the episode)

1. **Amanda's finish is much tighter than usual.** Her $7 margin (0.39%) is far below the batch median ($126, 6.78%), and the flip on day 29 — Debra leading days 19–24 and 26–28 and losing on day 29 — is this town's drama, not the typical finish. The narration presents the flip as what happened in THIS town; the aggregate card carries the batch (median margin $126).
2. **Amanda led the money on far fewer days than a typical winner** — 2 days vs the batch median of 19.5, and she first led on day 29. What IS typical about her: her behaviour (work — the modal winner at 49/100) and her exhaustion (median winner alertness 0.30 — she is exactly at the batch median).
3. **Amanda's reputation is typical for a winner here, unlike EP13.** Her rep 0.965 sits with the batch (median winner rep 1.00; 93/100 winners rep ≥ 0.9). In this town, winning runs through leadership and trusted deals, and the night shift raises everyone's skill (final mean skill 0.73), so honest deals deliver and reputations climb.
4. **Work and learn nearly tie.** Workers won 49/100 and learners 48/100; their median best finishers ($1,739 / $1,764, rank 2.0 each) are indistinguishable. The takeaway ("the night shift pays — exhaustion collects") is a statement about the batch (work 49 + learn 48 vs rest 3 + play 0, and the town-wide bill: median 172.5 mistakes costing $8,712 against $8,575 of night income), not about this one finish. Ryan's 7 mistakes and rank-7 finish are the work upside's tail; Richard's 8 mistakes and rank 69 are its floor.
5. **The hardest night worker usually does NOT win.** The top night worker won only 24/100 towns, and the top learner (by skill gain) won 0/100. Grinding the night hardest is not the winning play — the winners are grinders/learners who kept their alertness bill payable. The most mistake-prone agent never won (0/100).
6. **Rest is safe and nearly always loses.** Resters won 3/100; their median best finisher ranked 6th at $1,446. Players won 0/100 with a median best finisher of $654 at rank 44. The episode does not claim rest is wrong — it claims the extra hours, spent working or learning, pay in this model, and rest forfeits them.
7. **There are no deaths in this town.** The only way out is bankruptcy (money ≤ 0); the winner is the richest agent on day 30, period. Seed 88 had 6 bankrupt.
8. **Trait grouping uses START traits.** Skill grows through the month (learning), so end-state skill is ~1.0 for the top agents (Amanda 0.434 → 1.00, Debra 0.679 → 1.00, Kelly 0.901 → 1.00). `strongest_trait` uses `skill_start`.
9. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP13 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value.
10. **Day-30 money pin.** The renderer pins the day-30 snapshot to the log's own rounded top-5 values, so the final readouts match the narration exactly ($1,728 vs $1,721).

## Vote chain

- **EP14's topic was NOT voted for.** The EP13 comments' EP14 vote (😴 nobody needs sleep vs 🎲 coin flip) was counted on 2026-12-04 and came out **0–0** — the 14th straight scoreless vote; EP13 has only the channel's own two comments. Per the standing default rule, the topic is 😴 NOBODY NEEDS SLEEP: it was the carried-forward candidate from the EP13 vote card, and EP13 itself took the 🌧️ money-rain topic by the same default. No "voted for" claim is made for EP14's topic anywhere in the episode; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote, as in EP03–EP13.
- **EP15 vote (end card + description):** 🎲 COIN FLIP (every decision in town is decided by a coin toss — carried forward from the EP13/EP14 vote) vs 🔮 EVERY LIE COMES TRUE (every lie told in town becomes true the next morning — new). Most-voted wins.

## Theory

Robert M. Yerkes & John D. Dodson, "The relation of strength of stimulus to rapidity of habit-formation", *Journal of Comparative Neurology and Psychology* 18(5) (1908) — the inverted-U: performance rises with arousal (or pressure) up to a point, then falls as arousal keeps rising. The episode uses the popular inverted-U reading of the law; the sim's alertness mechanic is a stylised version of it (extra hours raise output, exhaustion drags it back through wage penalties and mistakes), not a test of the law. The narration says the results "show" the pattern; it never says "proves".

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 88), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_results.json` — the featured-seed scan
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
