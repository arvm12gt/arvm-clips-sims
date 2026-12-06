# EP17 — Reproduce this episode

**Topic:** Everyone in town can read one other person's mind, once a day. After 30 days, who ends richest?

**Topic disclosure:** EP17's topic was NOT voted for. Votes have stood at 0–0 for 15 straight episodes; per the standing default chain, 🧠 READ ONE MIND A DAY was the carried-forward candidate from EP16's vote pair (🔮 every lie comes true vs 🧠 read one mind a day). No "voted for" claim is made for EP17's topic anywhere in the episode; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote, as in EP03–EP16. The episode was batch-built on 2026-12-06 for scheduled release (the user ordered a batch build of EP16–EP22 on 2026-12-06 so a week of episodes could be published on schedule).

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 each, 6 free hours/day, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds for the base day. The base economy is the EP01–EP15 one: wages, deals, following, leadership income, lies and reputation. Bankruptcy (money ≤ 0) is the only way out; there are no deaths in this town. The winner is the richest agent on day 30.

**The daily mind read:** after deals are posted and before anyone follows, each active agent reads ONE other person's mind. The read is always true and is never announced — nobody learns they were read. A read reveals the target's honesty, whether any deal the target posted today is a lie (and its true quality), and the target's strategy. Three read styles, fixed for the month, rolled from traits (see pick_read_style):

- **GUARDIAN** — reads the person they are about to trust: their current leader, or the day's most trusted deal-poster. They learn the truth before following: a lie is seen through privately (perceived at true quality × 0.80, no public exposure, no reputation hit) and an honest deal is scored at its true quality, not its claim. Knowledge as a shield.
- **HUNTER** — reads the most trusting person in town (the highest reputation among the people who followed someone yesterday) and learns exactly what they want. The pitch is tailored to that one mind: the victim always hears the hunter's deals that day, detects the hunter's lies at ×0.25 probability, scores the deal +0.10, and lends the hunter their own trust in the follow score (the deal is scored almost as if the victim's reputation stood behind it). A pitch that lands — the victim follows the hunter's unexposed lying deal — lends the hunter +0.06 reputation of borrowed trust. Knowledge as a weapon.
- **SCOUT** — reads the richest person in town and copies one trick: their wage that day is multiplied by 1 + 0.30 × max(0, target skill − own skill). Knowledge as a ladder.

One sentence: everyone gets one true look inside one head a day — guardians use it to protect themselves, hunters use it to hunt, scouts use it to climb.

**Design note (why the hunter numbers look the way they do):** the hunter's advantage is deliberately one-victim-a-day. In this economy a win needs leadership income at scale, and a hunter's own mind is open too — every guardian who reads a hunter sees the lie coming. The batch result (hunters won 0/100) is the model's honest output, reported as-is; it is also the episode's point.

**Featured seed: 75.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=75), open('sim_log.json','w'), indent=1)"
```

Re-running seed 75 must reproduce `sim_log.json` exactly (md5 `8c019daa24d30c7458d71887e0f3a15f` — verified across runs). The featured run:

- **Winner: Frank** (scholar, guardian) — **$1,693**, rep 0.626, 5 lies told (all 5 caught — he is cautious, not pure: his guardian style comes from risk 0.03, the lowest in the lead group), **read 475 times — the most-read mind in town**, 30 reads made, **4 guardian saves** (his read found his target's deal lying on 4 days), skill 0.824 → 1.00, followers peak 23, leadership income $740. Day-1 money rank 4. First led the money on day 20; led 10 days (20–28, 30). Strongest START trait: skill 82.
- **Runner-up: Donald** (grinder, scout) — **$1,692**, rep 0.524, 10 lies (9 caught), read 455 times (the second most-read mind), 30 reads made — he read the richest mind every day, but his skill started at 0.892, so the minds he read were rarely more skilled: scout_days 1, copied-trick wage bonus $0 (rounded). His near-win was built on grinding (3 learn hrs/day, skill → 1.00) and following (+$216), not on the bonus. Day-1 money rank 3. Led the money 10 days (11–19, 29). **Margin: $2 (0.09%).** Strongest START trait: skill 89.
- **Third: Ronald** (grinder, scout) — $1,668, rep 0.034, read 303 times, led the money 7 days (4–10), day-1 money rank 2. His copied tricks also paid $0 (skill_start 0.898 — nobody richer was more skilled); he led on grit (0.98), not secrets.
- **Day-1 money leader: Joyce** (schemer, hunter) — led day 1 with $166 and days 1–3; 39 lies (26 caught), rep 0.02, hunted 30 days but landed 0 pitches; finished rank 10, $1,427. Strongest START trait: skill 97.
- **The biggest hunter: Aaron** (schemer, hunter) — landed **17 of the town's 19 successful hunts**: he read the most trusting mind in town, tailored his pitch, and fooled it 17 times. 39 lies (26 caught), rep 0.021, followers peak 8, leadership income $131; finished rank 18, $1,236. Strongest START trait: grit 79.
- **The richest hunter: Barbara** (grinder, hunter) — rank 6, $1,478; hunted 30 days, landed 0 (her victims kept better options), read only 1 time all month — the least-read mind in the lead group.
- **Duel (days 27–30):** Frank $1,599 vs Donald $1,561 ($38) → Frank $1,631 vs Donald $1,619 ($12) → **Donald $1,661 vs Frank $1,660 ($1)** → **Frank $1,693 vs Donald $1,692 ($2)**. A day-29 flip and a day-30 flip back: Donald took the lead on day 29 and lost it on day 30.
- **Money-lead history:** Joyce (1–3) → Ronald (4–10) → Donald (11–19) → Frank (20–28) → Donald (29) → Frank (30). 5 lead changes, 4 distinct leaders.
- **Read-style counts in this town:** guardian 31 · hunter 27 · scout 42 (counts vary per town — styles are rolled from each town's traits).
- **Town totals:** 2,999 reads (of 3,000 possible — one agent-day had no valid target late in the month), 231 guardian saves, 810 hunts, 19 hunts landed (Aaron 17, two others 1 each), 1,813 lies, 1,197 caught, 10 flops, 0 bankrupt; median final money $744; final mean skill 0.644, mean rep 0.22.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` scanned seeds 1–500 and required ALL of:

- (a) the day-1 money leader finishes outside the top 5 (Joyce → rank 10);
- (b) money_lead_changes ≥ 4 and distinct_money_leaders ≥ 3 (5 and 4);
- (c) winner's margin < 5% **and ≥ $1** (0.09%, $2);
- (d) winner's read style differs from the runner-up's (guardian vs scout — a duel of philosophies) and the winner is not the day-1 money leader;
- (e) the winner's read style is guardian or scout (in the batch the styles split guardian 89 / scout 11 / hunter 0, so the featured town shows a winning side of the trade; the batch reports every style's record honestly either way);
- (f) the biggest hunter (most landed hunts, at least 5) finishes outside the top 5 (Aaron → rank 18, 17 landed) AND a hunter finishes in the top 10 (Barbara → rank 6);
- (g) ≤ 40 out (0);
- (h) the winner is the most-read mind in town (Frank, 475 reads).

Pass counts (of 500): a 271, b 158, c 230, d 65, e 499, f 114, g 500, h 396. Shortlist: **1 seed** — seed 75 was the only seed that passed all eight. Full scan output: `scan_results.json`.

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 75 excluded) and writes `aggregate_log.json`. Headline results:

| Stat | Value |
|---|---|
| **Wins by read style** | **guardian 89 · scout 11 · hunter 0** |
| Wins by strongest START trait | skill 19 · grit 43 · risk 0 · honesty 34 · luck 4 |
| Wins by strategy (raw) | grinder 87 · gambler 11 · scholar 2 · schemer 0 · trader 0 · worker 0 |
| Median best finisher's money, by style | guardian $2,094 · scout $1,554 · hunter $1,339 |
| Median best finisher's rank, by style | guardian 1.0 · scout 7.0 · hunter 13.0 |
| Median best finisher's rep, by style | guardian 1.00 · scout 0.247 · hunter 0.03 |
| Best finisher won the town, by style | guardian 89 · scout 11 · hunter 0 |
| Biggest hunter (most landed hunts) won | 0 / 100 |
| Most-read mind in town won | 72 / 100 |
| Median winner times read | 958 |
| Median most-read times | 1,004.5 |
| Median guardian saves per town | 186.5 |
| Median hunts per town | 664 |
| Median hunts landed per town | 11 |
| Median winning margin | $122 (5.68%) |
| Median winner days led money | 23 |
| Median winner reputation | 1.00 (91 / 100 winners rep ≥ 0.9) |
| Median bankrupt per town | 2 |
| Mean lies per town | 1,638 |

## Atypicality disclosures (read before believing the episode)

1. **Frank's finish is much tighter than usual.** His $2 margin (0.09%) is far below the batch median ($122, 5.68%), and the day-29/day-30 double flip is this town's drama, not the typical finish. The narration presents the flip as what happened in THIS town; the aggregate card carries the batch (median margin $122).
2. **Frank was read far less than a typical winner.** 475 reads vs the batch median winner's 958 — because he only took the money lead on day 20, so scouts spent the first two-thirds of the month reading richer minds. He is still his own town's most-read mind (Donald second at 455). The batch's most-read stat (median 1,004.5; the most-read mind won 72/100) is on the aggregate card and in the theory segment.
3. **Frank is cautious, not honest.** His guardian style comes from risk 0.03 (extreme caution), not honesty (0.49, mid-pack) — and he told 5 lies, all caught. The episode calls him a checker, never an honest man. What the batch rewards is the combination the guardian style selects for: low risk and/or high honesty (median winner rep 1.00).
4. **The scouts' copied-trick bonus paid ~nothing in this town.** Donald's and Ronald's skill started at 0.892 / 0.898, so the richer minds they read were rarely more skilled (Donald scout_days 1, both bonuses $0 rounded). Their finishes were built on grinding and following. The batch's scout record (11 wins, median best finisher $1,554) is the honest scale of the style; the featured town's two scout leads are atypically strong *without* the bonus, which the narration does not claim they used.
5. **Hunters really do land pitches — and it still doesn't win.** The median town sees 664 hunts and 11 landed; the featured town saw 810 hunts and 19 landed, 17 of them Aaron's. Borrowed trust (+0.06 rep per landed pitch) and the victim's lent trust in the follow score are real mechanics, and the biggest hunter still won 0/100 towns, because a hunter's own mind is open to every guardian in town and one fooled victim a day is not leadership income at scale. The episode's hunter claim is exactly this, no stronger.
6. **Guardian saves are counted when the read finds a lie, whether or not it changed the follow.** Frank's 4 saves are days his read target's deal was lying; the batch median is 186.5 saves per town across all guardians. A "save" means the guardian *knew* — the private discount (true q × 0.80) applied when they weighed that deal — not that a specific dollar loss was prevented.
7. **There are no deaths in this town.** The only way out is bankruptcy (money ≤ 0); the winner is the richest agent on day 30, period. Seed 75 had 0 bankrupt — unusually gentle (batch median 2).
8. **Trait grouping uses START traits.** Skill grows through the month (learning), so end-state skill is ~1.0 for the top agents (Frank 0.824 → 1.00, Donald 0.892 → 1.00, Ronald 0.898 → 1.00). `strongest_trait` uses `skill_start`.
9. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP16 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value.
10. **Day-30 money pin.** The renderer pins the day-30 snapshot to the log's own rounded top-5 values, so the final readouts match the narration exactly ($1,693 vs $1,692).
11. **EP17's topic was NOT voted for.** Votes have stood at 0–0 for 15 straight episodes; per the standing default chain the topic is 🧠 READ ONE MIND A DAY, the carried-forward candidate from EP16's vote pair. The episode was batch-built on 2026-12-06 for scheduled release. No "voted for" claim is made for EP17's own topic; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote.

## Vote chain

- **EP18 vote (end card + description):** 👁️ EVERYONE'S MONEY IS PUBLIC (everyone in town can see exactly how much money everyone else has) vs 🔄 ALL MONEY SPLIT EQUALLY EVERY NIGHT (every night, all the money in town is pooled and split equally). Most-voted wins. Both topics are new — neither repeats any used topic ($10,000 each; desert island; honest vs liars; 10 sentences/day; smartphones; max luck; town forgets; rich from zero; resources −10%/day; lying costs lifespan; shared wallet; extra hour; money rain; nobody needs sleep; coin flip; lies come true; mind reading).

## Theory

Simon Baron-Cohen, Alan M. Leslie & Uta Frith, "Does the autistic child have a 'theory of mind'?", *Cognition* 21(1) (1985), 37–46 — theory of mind (term coined by Premack & Woodruff, 1978) is the ability to impute mental states — beliefs, wants, knowledge — to oneself and others, and to predict behaviour from them; the paper's Sally–Anne test showed that lacking it is a specific, demonstrable deficit. The episode uses the plain-language reading: other minds hold beliefs you cannot see, and a town that can see them perfectly rewards the people who use the sight to check, not to hunt. The sim's mind read is a stylised, perfect version of the capacity, not a test of the theory. The narration says the results "show" the pattern; it never says "proves".

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 75), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_results.json` — the featured-seed scan
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
