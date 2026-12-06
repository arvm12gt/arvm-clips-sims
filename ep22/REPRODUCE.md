# EP22 — Reproduce this episode

**Topic:** Whatever you give away in this town comes back to you doubled the next morning. After 30 days, who ends richest?

**Batch note:** this episode was batch-built on 2026-12-06 (with EP16–EP21) for scheduled release, on the user's instruction to pre-build a week of episodes while the publish login was fresh.

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 each, 6 free hours/day, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds for the base day. The base economy is the EP01–EP15 one: wages, deals, following, leadership income, lies and reputation. Bankruptcy (money ≤ 0) is the only way out; there are no deaths in this town. The winner is the richest agent on day 30.

**The doubling gift:** every evening, after wages are settled, anyone may hand money to another person — a genuine gift, not a trade payment. The receiver keeps the gift. The next morning, before work, the town itself pays the giver back **twice** what they gave — subject to three anti-exploit rules, stated plainly in the video:

- **THE RETURN-GIFT RULE.** A gift only doubles if it is genuine: if the receiver has EVER given money to the giver before, the gift is a return gift, and return gifts never double. Two people cannot pass the same money back and forth and farm the doubling — the moment money flows back along a pair, that pair's lane is closed in both directions forever. (Implementation: each agent carries `received_from`, the set of everyone who has ever given to them; a gift A→B is eligible iff B ∉ A.received_from, checked before the gift is recorded.)
- **THE CAP.** The town doubles at most **$25** of gifts per person per day. No stance gives more than the cap, so the cap binds by construction (it is also enforced in the return computation).
- **THE TIMING.** The double lands the NEXT morning. The bankruptcy check runs after the evening gift phase, so giving away money you needed tonight can take you out before the town pays — and the bankrupt are paid nothing. Gifts made on day 30 never come back: there is no day 31.

Four stances, fixed for the month, rolled from traits (see `pick_stance`):

- **GIVER** — all-in: hands over everything above a $15 reserve (one day's living cost), up to the $25 cap, every day, to the poorest living person who has never given to them (ties: lowest id) — and compounds the doubles.
- **CAUTIOUS** — hands over $10 a day, keeping at least $40 back, same targeting.
- **HOARDER** — never gives.
- **CYCLER** — pairs up with another cycler (mutual pairs in id order) and hands everything above $15, up to the cap, to their partner every day — testing the return-gift rule. An odd cycler out gets NO partner (a one-way hose into an existing pair would stay eligible forever, because the pair never gives to the third person — the loophole must stay closed); an unpaired cycler, or one whose partner goes bankrupt, falls back to ordinary giver targeting.

**Featured seed: 49.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=49), open('sim_log.json','w'), indent=1)"
```

Re-running seed 49 must reproduce `sim_log.json` exactly (md5 `c22f7635580d461776c06463e1722a31` — verified across runs). The featured run:

- **Winner: Ashley** (grinder, giver) — **$2,714**, rep 1.00, 2 lies told, gave $750 (30 days × $25, all eligible), received **$0** in gifts, doubles received $1,450 (29 returns — the day-30 gift never comes back), skill 0.727 → 1.00, followers peak 18, leadership income $519. Day-1 money rank 48 ($113). First led the money on day 16; led 8 days (16, 22–25, 28–30). Strongest START trait: honesty 95.
- **Runner-up: Heather** (grinder, giver) — **$2,701**, rep 1.00, gave $750 (all eligible), received $0, doubles $1,450, skill 0.761 → 1.00, followers peak 16, leadership income $569. Day-1 money rank 50. Led the money 10 days (13–15, 17–21, 26–27). **Margin: $13 (0.48%).** Strongest START trait: honesty 90. Ashley and Heather have IDENTICAL giving records — the duel was decided by the base economy (wages, learning, leadership), not by the gift.
- **The loop: Mary** (schemer, cycler) — gave $750 to her partner Jennifer, of which exactly $25 was eligible (her day-1 gift: Jennifer had not yet given to her; from Jennifer's first return gift on, every Mary gift was a return gift). Doubles received: **$50, once**. She received $1,845 in gifts (Jennifer's $750 plus $1,095 from town givers targeting the poorest — her skill is 0.05 and her wages are minimal), told 42 lies, rep 0.02, finished **rank 99, $1,042**. Her partner Jennifer (schemer, cycler) gave $750, received $915, doubles **$0** (Mary, id 1, always gave first each evening), finished rank 67, $1,052. Combined, the pair passed $1,500 back and forth and the town paid them $50 total.
- **Day-1 money leader: Catherine** (grinder, hoarder) — led day 1 with $144; never gave a cent and never received one; slid to rank 29, $1,249, rep 0.034 (18 lies).
- **The unpaired cycler: Scott** (schemer, cycler) — 13 cyclers in this town is an odd count, so Scott got no partner and gave by ordinary targeting: $750 given, all eligible, $1,450 back, finished rank 21 ($1,462) — the best cycler finish in town, precisely because he could not cycle. His base economy is weak (48 lies, rep 0.04); the doubles alone carried him to 21st.
- **Top hoarder: Rebecca** (grinder) — rank 19, $1,551, gave $0, received $0 (she was never the poorest fresh target). **Top cautious: Dennis** (scholar) — rank 13, $1,811, gave $300, doubles $580.
- **Duel (days 27–30):** Heather $2,450 vs Ashley $2,440 ($10) → Ashley $2,535 vs Heather $2,520 ($15) → Ashley $2,629 vs Heather $2,594 ($35) → **Ashley $2,714 vs Heather $2,701 ($13)**.
- **Money-lead history:** Catherine (1) → Lisa (2) → Carolyn (3–12) → Heather (13–15) → Ashley (16) → Heather (17–21) → Ashley (22–25) → Heather (26–27) → Ashley (28–30). 8 lead changes, 5 distinct leaders. Carolyn (gambler, giver) led 10 days and finished 5th ($2,377).
- **Stance counts in this town:** giver 21 · cautious 41 · hoarder 25 · cycler 13. The entire top 10 is givers.
- **Town totals:** 2,250 gifts, $37,800 given, $55,980 returned by the town, $28,950 of gifts eligible, $8,850 ineligible (return gifts); 1,512 lies, 970 caught, 2 flops; 0 bankrupt; median final money $1,062; final mean skill 0.699, mean rep 0.303.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` defines the criteria; the scan actually ran over **seeds 1–180** in chunks (`scan_chunk.py`) because this VM's background processes are reaped after a few minutes — the range and the counts below are the real ones, in `scan_results.json`. Criteria (ALL must hold), adapted to this economy after two disclosed probes (40 seeds for the criteria pass rates, 20 seeds for the subplot ceilings):

- (a) the day-1 money leader finishes outside the top 5 (180/180);
- (b) money_lead_changes ≥ 4 and distinct_money_leaders ≥ 3 (76/180);
- (c) winner's margin < 5% and ≥ $1 (98/180);
- (d) the winner is not the day-1 money leader and first led the money on day ≥ 5 (113/180). NOTE: the EP15-style cross-stance finale does not exist in this economy — in the 40-seed probe the winner AND the runner-up were both givers in 40/40 towns — so the duel here is giver vs giver, and the cross-stance texture is carried by criterion (f);
- (e) the winner's stance is giver (180/180 — givers win every town in this economy; see the batch);
- (f) the top cycler finishes outside the top 5 AND the top hoarder finishes in the top 20 (78/180). In the 20-seed probe, hoarders' ceiling was ranks 13–43 — they collect gifts while poor but never crack the top 10 — so the hoarder bar is top 20, not EP15's top 10;
- (g) ≤ 40 agents out (180/180 — this economy bankrupts almost nobody; 0 in the featured town).

Shortlist: **17 seeds**. Ranking: smallest margin → most money lead changes → winner led the money on the fewest days → most distinct money leaders. Winner: **seed 49** (Ashley, $13, 0.48%). Next: seed 90 (Patricia, $17), seed 9 (Raymond, $25), seed 31 (Donald, $27), seed 55 (Melissa, $35).

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 49 excluded) and writes `aggregate_log.json`. Headline results:

| Stat | Value |
|---|---|
| **Wins by stance** | **giver 100 · cautious 0 · hoarder 0 · cycler 0** |
| Wins by strongest START trait | skill 22 · grit 38 · risk 0 · honesty 37 · luck 3 |
| Wins by strategy (raw) | grinder 90 · gambler 8 · scholar 2 · schemer 0 · trader 0 · worker 0 |
| Median best finisher's money, by stance | giver $2,828 · cautious $1,868 · hoarder $1,486 · cycler $1,333 |
| Median best finisher's rank, by stance | giver 1.0 · cautious 10.0 · hoarder 22.0 · cycler 27.0 |
| Median best finisher's rep, by stance | giver 1.000 · cautious 0.935 · hoarder 0.046 · cycler 0.030 |
| Best finisher won the town, by stance | giver 100 · others 0 |
| Biggest giver (most given) won | 3 / 100 |
| Biggest receiver (most received) won | 0 / 100 |
| Median winner gave / received / doubles | $750 / **$0** / $1,450 |
| Median town gave / returned | $42,975 / $57,075 |
| Median town eligible / ineligible gifts | $29,512 / $11,800 |
| Median winning margin | $122 (4.49%) |
| Median winner days led money | 23.0 |
| Median winner learn per day | 3.0 hrs (town avg 1.12; winner learned more in 92/100) |
| Median winner reputation | 1.00 (94/100 winners rep ≥ 0.9) |
| Median bankrupt per town | 0 |
| Mean lies per town | 1,647 |

## Atypicality disclosures (read before believing the episode)

1. **Ashley's finish is much tighter than usual.** Her $13 margin (0.48%) is far below the batch median ($122, 4.49%), and she led the money on only 8 days vs the batch median winner's 23, first leading on day 16. What IS typical about her: her stance (giver — 100/100), her giving record ($750 given, $1,450 back, $0 received — all exactly the batch medians), and her reputation (1.00; batch median 1.00). The narration presents the $13 duel as what happened in THIS town; the aggregate card carries the batch.
2. **Givers win every town — the doubling dominates this economy.** That is the honest headline, not a defect to hide: with the cap at $25/day the doubling is worth up to +$725 over a month, more than any wage or leadership edge, and the stance is rolled from honesty + grit, so the town's best base-economy players (grinders) are disproportionately givers. The texture is in the head-to-head: the best cautious finisher medians rank 10 ($1,868), the best hoarder rank 22 ($1,486), the best cycler rank 27 ($1,333). A $50 cap and a $20 cap were probed before settling on $25 (30-seed probes): givers won 30/30 at both — the sweep is not a cap artefact.
3. **The winner received nothing — and that is typical.** The median winner across 100 towns received $0 in gifts: givers target the poorest fresh receiver, so money rains on the bottom of the table, not the top. Winning here is giving + earning, never collecting.
4. **The loop paid exactly once, and only to the first mover.** In a mutual cycler pair, the lower-id partner's day-1 gift is eligible (the other has not given yet); every gift after that, in both directions, is a return gift. Mary (id 1) collected $50; Jennifer collected $0. Across towns the biggest receiver is essentially always a cycler — money passes through the pairs and out again (in the featured town Mary received the most in town, $1,845, and finished 99th).
5. **The biggest giver is a many-way tie.** Every all-in giver and cycler who stayed solvent gave the maximum $750 (30 × $25); Mary is first in agent order among them, which is the log's `max` pick. The batch stat that matters — the biggest giver won only 3/100 towns — is computed the same way in every run, so it is consistent, not cherry-picked.
6. **Day-30 gifts never come back.** Both finalists' doubles read $1,450 = 29 returns, not 30. The rule is symmetric — it costs every giver exactly one day's double, including on day 30 of the duel — and it is stated in the model docstring and here.
7. **The unpaired cycler is effectively a giver.** With an odd cycler count, the last cycler has no partner and gives by ordinary targeting (all eligible). Scott's $1,450 in doubles and rank 21 are real, and the reason is disclosed in the model: he could not cycle. Closing this differently (e.g. a 3-person ring) would reopen the loophole — in a ring nobody gives back to their own giver, so every ring gift would double forever.
8. **There are no deaths in this town, and almost no bankruptcies.** The only way out is bankruptcy (money ≤ 0); the featured town had 0, and the batch median is 0 per town. The doubling economy inflates everyone (featured median final money $1,062 on a $100 start).
9. **Trait grouping uses START traits.** Skill grows through the month (learning), so end-state skill is ~1.0 for the top agents (Ashley 0.727 → 1.00, Heather 0.761 → 1.00). `strongest_trait` uses `skill_start`; the aggregate card reads skill 22 / grit 38 / risk 0 / honesty 37 / luck 3.
10. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP15 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value.
11. **Day-30 money pin.** The renderer pins the day-30 snapshot to the log's own rounded top-5 values, so the final readouts match the narration exactly ($2,714 vs $2,701).

## Vote chain

- **EP22's topic was NOT voted for.** Comment votes have stood at **0–0 for 15 straight episodes** (counted through EP15's build on 2026-12-05). Per the standing default rule, the topic is 🎁 WHAT YOU GIVE COMES BACK DOUBLED: it was the carried-forward candidate from EP21's vote pair (EP21 itself took 🔢 by the same default chain). No "voted for" claim is made for EP22's own topic anywhere in the episode; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote, as in EP03–EP21. This episode was batch-built on 2026-12-06 for scheduled release.
- **EP23 vote (end card + description):** 📈 PRICES DOUBLE EVERY WEEK (everything in town costs twice as much every week — new) vs 📉 SKILLS YOU DON'T USE FADE AWAY (any skill you stop using slowly fades — new). Most-voted wins. Neither repeats a used topic ($10,000 each; desert island; honest vs liars; 10 sentences/day; smartphones; max luck; town forgets; rich from zero; resources −10%/day; lying costs lifespan; shared wallet; extra hour; money rain; nobody needs sleep; coin flip; lies come true; mind reading; wealth is public; pool split nightly; money burns overnight; reputation is a number; gift doubling).

## Theory

Martin A. Nowak & Karl Sigmund, "Evolution of indirect reciprocity by image scoring", *Nature* 393(6685) (11 June 1998), 573–577, doi:10.1038/31225 (citation verified against PubMed / Nature / EconPapers before use) — individuals who are seen helping others gain a good "image score", and help flows toward good images: you help someone who has helped others, not because they will repay you, but because third parties are watching and keeping score. The episode uses the plain-language reading: we help people we've seen helping others — not because they'll repay us, but because everyone is watching. The sim's town — which watches every gift and pays double only for gifts that travel forward — is a stylised, literal version of the watching scorekeeper, not a test of the theory. The narration says the results "show" the pattern; it never says "proves".

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 49), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_chunk.py`, `scan_results.json` — the featured-seed scan (seeds 1–180, chunked)
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
