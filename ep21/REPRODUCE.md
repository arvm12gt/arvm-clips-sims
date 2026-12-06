# EP21 — Reproduce this episode

**Topic:** Everyone's reputation is a public number. After 30 days, who ends richest?

**Topic disclosure:** EP21's topic was NOT voted for. The channel's episode votes have stood at **0–0 for 15 straight episodes** (EP14's comments counted 2026-12-05: 0–0, the 15th scoreless vote in a row; every episode carries only the channel's own two comments). Per the standing default rule, topics follow the carried-forward default chain, and 🔢 EVERYONE'S REPUTATION IS A PUBLIC NUMBER was the carried-forward candidate from EP20's vote pair. No "voted for" claim is made for EP21's topic anywhere in the episode; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote, as in EP03–EP20. This episode was **batch-built on 2026-12-06** (with EP16–EP22) for scheduled release.

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 each, 6 free hours/day, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds for the base day. The base economy is the EP01–EP15 one: wages, deals, following, leadership income, lies and reputation. Bankruptcy (money ≤ 0) is the only way out; there are no deaths in this town. The winner is the richest agent on day 30.

**The public score:** reputation (0.02–1.0) is displayed as a score of 0–100 over every head, starting at 50, and it is mechanical:

- **The gate.** Partners check the score before dealing. Below 25 (rep < 0.25), a speaker's deals are sampled at ×0.10 weight and their follow score is ×0.15 — almost nobody hears you and almost nobody follows you.
- **The price.** High scores get better prices: deal quality gains +0.10 × max(0, rep − 0.5) (up to +0.05 at 100), and a leader's share of followers' output is scaled by (0.8 + 0.4 × rep).
- **The ledger.** An honest deal delivered (q ≥ 0.5) adds +0.01 (builders: ×1.5); an hour of help adds +0.012 (from a liar it is cheap talk: +0.004, 15% chance of being read as flattery, −0.02); a good coordination day adds up to +0.01; a flop costs −0.02. A caught lie cuts −(0.08 + 0.15 × lie size).

Three stances, fixed for the month, rolled from traits (see pick_stance):

- **BUILDER** — honesty > 0.60 (plus the quiet default for everyone not a gamer or a cash-in artist). Almost never lies (lie probability ×0.10) and builds the score 1.5× as fast via delivered honest deals.
- **GAMER** — risk > 0.45. Performs the score: converts every wasted hour into a visible good deed (help), and help raises their score ×1.5 as fast — but performing costs production (deal quality −0.04) and they still shade the truth (lie probability ×0.30).
- **CASH-IN ARTIST** — skill > 0.55, honesty < 0.45, risk > 0.50. Protects the score while it climbs (lie probability ×0.15). On the first day from day 25 with a score of 78+, they spend it on ONE giant scam: every deal that day is a maximal lie (L = 0.90). The claim is broadcast (every listener hears it) and believed at face value, above the honest cap, and that day the artist skims the full leader share from the whole crowd with no crowd thinning. The claim is too polished to spot the day it lands — but the town checks overnight (exposure probability 0.30 + 0.015 per follower pulled in, cap 0.90); if caught, the fall lands the next morning: the full caught-lie hit plus an extra −0.30. A scam fired on day 30 is never checked inside the month.

**Featured seed: 434.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=434), open('sim_log.json','w'), indent=1)"
```

Re-running seed 434 must reproduce `sim_log.json` exactly (md5 `adcb32191fd901e8bcaf1932029b5dfe` — verified across runs). The featured run:

- **Winner: Gary** (grinder, builder) — **$1,723**, score 100 (reached 100 on day 16 and never left it), **0 lies told all month**, 30 helps, skill 0.692 → 1.00, followers peak 14, leadership income $375. Day-1 money rank 9. Led the money 12 days (17–26, 29–30). Strongest START trait: luck 97.
- **Runner-up: Jerry** (schemer, cash-in artist) — **$1,718**, score peak 83 (day 13), final score **3**. 9 lies, 5 caught. Led the money 8 days (2–3, 6–9, 27–28). **Margin: $5 (0.29%).** Strongest START trait: skill 93.
- **Jerry's scam (day 27):** he fired the giant claim at a score of 78 (start of day 27; his score had touched 83 on day 13, dipped to 70 and 61 after caught lies on days 14 and 17, and been rebuilt to 78). The claim pulled **95 followers** — the whole town — and paid him **$306** in one day, jumping him from money rank 12 to #1 ($1,630 vs Gary's $1,595). The overnight check caught it: the fall landed on the morning of day 28 (score 79 → 13 by end of day 28, 2 by end of day 29), he spent the last 3 days below the 25 gate, and still finished 2nd — the $306 was already banked.
- **Third: Martha** (grinder, builder) — $1,662, score 77 (peak 87), 2 lies, both caught; led the money 7 straight days (10–16). Strongest START trait: grit 97.
- **Day-1 money leader: Margaret** (grinder, builder) — led day 1 with $154, led again days 4–5; finished rank 11, $1,428, score 96.
- **The performer: Jacob** (grinder, gamer) — the town's best gamer: helped in public every day (30 helps), but 4 lies, all 4 caught; his score peaked at 58 and ended at **29**; finished rank 10, $1,429.
- **The other falls:** Ashley (schemer, cash-in) fired at a score of 96 on day 25, took $319 from 95 followers, was caught on day 26 and finished #23 ($1,125, score 24). Dennis fired day 25 at 79 and was not caught (finished #19, score 41). Brian fired on day 30 at 79 — never checked inside the month (finished #48, $522, score 77). 4 scams in town, 2 caught.
- **Duel (days 27–30):** Jerry $1,630 vs Gary $1,595 ($35) → Jerry $1,666 vs Gary $1,659 ($7) → Gary $1,704 vs Jerry $1,701 ($3) → **Gary $1,723 vs Jerry $1,718 ($5)**. The lead changed hands inside the duel: the scam took it, the fall gave it back.
- **Money-lead history:** Margaret (1) → Jerry (2–3) → Margaret (4–5) → Jerry (6–9) → Martha (10–16) → Gary (17–26) → Jerry (27–28) → Gary (29–30). 7 lead changes, 4 distinct leaders.
- **Stance counts in this town:** builder 57 · gamer 29 · cashin 14.
- **Town totals:** 380 lies, 199 caught, 5 flops, 6 bankrupt; median final money $494; final mean score 67.4, mean skill 0.685 (batch means).

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` scanned seeds 1–500 and required ALL of:

- (a) the day-1 money leader finishes outside the top 5 (Margaret → rank 11);
- (b) money_lead_changes ≥ 4 and distinct_money_leaders ≥ 3 (7 and 4);
- (c) winner's margin < 5% **and ≥ $1** (0.29%, $5);
- (d) the winner differs from the runner-up in strategy or stance (builder/grinder vs cashin/schemer — both differ);
- (e) a cash-in scam fired (day ≥ 25) with a dramatic arc — the winner, a top-5 finish, a caught fall to score ≤ 35 with days below the gate, or an uncaught haul ≥ $250 (Jerry: scammed day 27, $306, finished #2 — three of the four variants at once);
- (f) the winner is a builder or a cash-in artist (builder);
- (g) ≤ 40 bankrupt (6).

Pass counts (of 500): a 209, b 169, c 262, d 186, e 359, f 496, g 500. Shortlist: **7 seeds**. Ranking: smallest margin → most money lead changes → winner led the money on the fewest days → most distinct money leaders. Full scan output: `scan_results.json`. Top 5: seed 434 (Gary, $5), 472 (Nicholas, $2), 200 (Amanda, $4), 403 (Timothy, $9), 171 (Raymond, $13). Seed 434 was picked over the smaller-margin 472 and 200 because its duel is the premise itself: the runner-up IS the cash-in artist, the scam lands on day 27 inside the finale window, and the fall — not just the money — decides the ending. (Ranking note: the sort puts 472 and 200 first on margin alone; the pick is disclosed here, not hidden.)

**Disclosure on criteria (d) and (e):** EP15's scan required the winner's stance to differ from the runner-up's and a stance-arc subplot. In this model builders are ~57–71% of every town and take both top spots in most towns, so (d) was relaxed to strategy-or-stance and (e)'s fall variant is defined on the SCORE crash (peak ≥ 78 → final ≤ 35 with days below the gate), not on a money-rank fall — the score fall is this episode's story. Seed 434 satisfies the strict EP15 form of (d) anyway (builder vs cashin).

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 434 excluded) and writes `aggregate_log.json`. Headline results:

| Stat | Value |
|---|---|
| **Wins by stance** | **builder 90 · gamer 3 · cashin 7** |
| Wins by strongest START trait | skill 36 · grit 42 · risk 1 · honesty 15 · luck 6 |
| Wins by strategy (raw) | grinder 79 · gambler 15 · schemer 6 · scholar 0 · trader 0 · worker 0 |
| Median best finisher's money, by stance | builder $2,042 · gamer $1,360 · cashin $1,418 |
| Median best finisher's rank, by stance | builder 1.0 · gamer 15.0 · cashin 12.0 |
| Median best finisher's score, by stance | builder 100 · gamer 62 · cashin 40 |
| Towns with at least one scam | 72 / 100 |
| Total scams fired | 125 (80 caught by morning) |
| Scammer won the town | 7 / 100 |
| Biggest scammer won | 6 / 100 |
| Caught scammer still finished top 3 | 7 / 100 |
| Median winner score | 100 (92 / 100 winners ended ≥ 90; 7 / 100 ended < 50) |
| Median winning margin | $117 (5.72%) |
| Median winner days led money | 22.5 |
| Median winner learn per day | 3.0 hrs (town avg 1.11; winner learned more in 79/100) |
| Median bankrupt per town | 3 |
| Mean lies per town | 324 |

## Atypicality disclosures (read before believing the episode)

1. **Gary's finish is much tighter than usual.** His $5 margin (0.29%) is far below the batch median ($117, 5.72%). The narration presents the duel as what happened in THIS town; the aggregate card carries the batch (median margin $117).
2. **Gary led the money on fewer days than a typical winner** — 12 vs the batch median of 22.5 — because Jerry's scam took the lead for two days inside the final week. What IS typical about Gary: his stance (builder — the modal winner at 90/100), his score (100; the batch median winner score is also 100), and his zero lies.
3. **The score saturates at the top.** Honest agents who survive reach 100 and stay there (92/100 batch winners ended at 90+). The score's bite in this model is not at the top — it is the gate at the bottom: liars and caught scammers fall below 25 and are frozen out of dealing, and the median best gamer/cash-in finishers end at scores of 62/40. The episode does not claim the number separates the best from the good; it shows what the number does to the fallen and to the one man who spent it.
4. **Jerry's scam nearly worked — and in the batch it usually doesn't.** His $306 haul was the biggest single-day score-spend in this town, and he lost by $5 anyway. Across the batch, a scammer won only 7/100 towns and the biggest scammer 6/100; 80 of 125 scams were caught by morning. The episode's claim is the narrow one: spending the score buys one enormous day, and it bought Jerry the lead for exactly two days.
5. **Jerry was already rich before the scam.** He stood at money rank 12 on the morning of day 27 — a strong earner (skill 0.93) whose ordinary lies (9 told, 5 caught) had twice knocked his score down (83 → 70 on day 14, 74 → 61 on day 17). The scam was his third act, not his only one.
6. **Builders dominate the batch — partly by construction.** Builders are the majority stance (57 of 100 in the featured town; honesty > 0.60 plus the quiet default) and the stance's lie suppression compounds with the score mechanics. The batch reports this honestly (90/100), and the featured town's duel is builder-vs-cashin precisely because that is the contested version of the story.
7. **Gamers almost never win (3/100), and the featured town shows why.** Jacob did everything the score visibly rewards — a public good deed every day — and his 4 caught lies (gamers still lie at ×0.30) plus the −0.04 production cost of performing left him at score 29, rank 10. The theory segment is about performing for the number, and Jacob is its evidence, not its exception.
8. **There are no deaths in this town.** The only way out is bankruptcy (money ≤ 0); the winner is the richest agent on day 30, period. Seed 434 had 6 bankrupt.
9. **Trait grouping uses START traits.** Skill grows through the month (learning), so end-state skill is ~1.0 for the top agents (Gary 0.692 → 1.00, Martha 0.705 → 1.00). `strongest_trait` uses `skill_start` — which is why the winner Gary, whose END skill is 1.00, is grouped under luck (his start luck, 0.97, was his highest start trait).
10. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP15 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value. The spotlight SCORE bar interpolates the rep snapshots the same way.
11. **Day-30 money pin.** The renderer pins the day-30 snapshot to the log's own rounded top-5 values, so the final readouts match the narration exactly ($1,723 vs $1,718).
12. **EP21's topic was NOT voted for** — see the topic disclosure at the top of this file. The EP22 vote on the end card and in the description is 🎁 WHAT YOU GIVE COMES BACK DOUBLED (whatever you give away comes back to you doubled the next morning — new) vs 📈 PRICES DOUBLE EVERY WEEK (everything in town costs twice as much every week — new). Neither repeats a used topic ($10,000 each; desert island; honest vs liars; 10 sentences/day; smartphones; max luck; town forgets; rich from zero; resources −10%/day; lying costs lifespan; shared wallet; extra hour; money rain; nobody needs sleep; coin flip; lies come true; mind reading; wealth public; nightly redistribution; money burns overnight; reputation public number).

## Theory

Erving Goffman, *The Presentation of Self in Everyday Life* — first published in Scotland in 1956 (University of Edinburgh, Social Sciences Research Centre) and in the United States in 1959 (Doubleday Anchor) — the founding text of Goffman's dramaturgical approach, which introduced **impression management**: in social interaction, individuals present a "front" and work — consciously or not — to control the impression they give off, because that impression is what others act on. The episode uses the plain-language reading: social life is a performance, and we manage the impression we give off; give that impression a public number, and the performance starts serving the number instead of the work. The sim's score is a stylised, mechanical version of an impression — visible, priced, and gameable — not a test of Goffman's theory. The narration says the results "show" the pattern; it never says "proves".

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 434), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_results.json` — the featured-seed scan
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
