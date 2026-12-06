# EP16 — Reproduce this episode

**Topic:** Every lie told in this town comes true the next morning. After 30 days, who ends richest?

**Batch-built:** 2026-12-06, as part of the EP16–EP22 batch the channel owner ordered that day for scheduled daily release. **Topic disclosure: EP16's topic was NOT voted for.** The EP15 comments' EP16 vote (🔮 every lie comes true vs 🧠 read one mind a day) stood at **0–0** when counted — the 16th straight scoreless vote in the series (every episode's vote so far has been 0–0; EP15's own vote card drew no audience votes). Per the standing default rule, the topic is 🔮 EVERY LIE COMES TRUE: it was the carried-forward candidate from the EP14/EP15 vote cards. No "voted for" claim is made for EP16's topic anywhere in the episode; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote, as in EP03–EP15.

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 each, 6 free hours/day, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds for the base day. The base economy is the EP01–EP15 one: wages, deals, following, leadership income, lies and reputation. Bankruptcy (money ≤ 0) is the only way out; there are no deaths in this town. The winner is the richest agent on day 30.

**Lies come true:** when an agent lies in a deal (claims q×(1+L) instead of the true quality q), listeners may spot and expose the lie during the day, exactly as in the base engine. A lie that survives the day unexposed **comes true the next morning**: the liar is paid the overstatement in cash — payout = L × q × **$400** — and the payout lands on the liar's personal **reality tab**. Every morning, before yesterday's lies are paid out, reality may collect on the tab: the chance is **2% per cashed lie on the tab, capped at 40%**; collecting takes **1.5× the whole tab** from the liar's money, wipes the tab, and costs 0.05 reputation. An exposed lie never comes true and costs reputation as usual (0.05 + 0.10×L). Lies told on day 30 never come true inside the month — there is no morning after. The lie pays its speaker cash; it does not make the project itself any better (flops still use the true quality).

Three stances toward lying, fixed for the month, rolled from traits (see `pick_stance`):

- **WISHER** — the habitual liar (honesty < 0.40, or risk > 0.55, and neither of the rows below): lies on **92%** of deals. In a town where lies come true, why would you ever stop?
- **SAVER** — the strategist (skill ≥ 0.55 and risk ≥ 0.35, and honesty < 0.60): lies only on big deals (true quality **q ≥ 0.78**), and then with probability **0.70** — few lies, big lies, small tab.
- **HONEST** — (honesty ≥ 0.60, plus everyone not matching the rows above): never lies, on principle, even though lies pay. Wins the old way: reputation, followers, leadership income.

One sentence: a lie that survives the day becomes money tomorrow — wishers cash them daily, savers save them for the big ones, the honest refuse on principle — and reality always, eventually, collects its tab, at one and a half times.

**Tuning note (disclosed):** the parameters above (payout $400 per unit of overstated quality, saver floor 0.78 / 70%, collection 2% per cashed lie at 1.5×) were tuned before the seed scan, using 30-seed probes on seeds 1000–1029, until all three stances won towns (at $80/unit the honest won 30/30 probes; at $200, 26/30; at $400 with the final saver settings the probes split wisher 6 / saver 12 / honest 12). The featured-seed scan and the 100-run batch were run only after the parameters were frozen.

**Featured seed: 6.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=6), open('sim_log.json','w'), indent=1)"
```

Re-running seed 6 must reproduce `sim_log.json` exactly (md5 `374b8054b0ef98ab5502141efb849545` — verified across runs). The featured run:

- **Winner: Donald** (grinder, saver) — **$2,196**, rep 0.024, 19 lies told (11 caught), **7 came true for $906**, reality collected **0 times**, tab still open at $906 (7 lies) when the month ended, 1 day-30 lie never paid. Skill 0.782 → 1.00, followers peak 4, leadership income $19. Day-1 money rank 13. First led the money on day 30; led 1 day (30). Strongest START trait: grit 81.
- **Runner-up: Susan** (grinder, wisher) — **$2,189**, rep 0.028, 28 lies told (16 caught), 11 came true for $1,070, collected 0 times. Day-1 money rank 20. Never led the money. **Margin: $7 (0.32%).** Strongest START trait: skill 90.
- **Third: Carolyn** (grinder, honest) — $2,077, rep 1.00, 0 lies, followers peak 17, leadership income $464. The best honest finish in town — two liars still beat her.
- **The fallen queen: Martha** (schemer, saver) — cashed **$2,358 from 13 true lies, the most in town**; led the money 7 straight days (23–29); peaked at **$3,138** on day 29. On the morning of day 30, reality collected **$2,898** (1.5× her tab of $1,932 — 11 cashed lies). She finished **rank 48 with $699**. Strongest START trait: grit 99.
- **The cursed crown:** every money leader before Martha was also destroyed by a single collection. Gregory (schemer, saver) led 8 days, cashed $1,205 — collected **$1,807 on day 13**, finished rank 95, $0. Joshua (schemer, saver) led 5 days, cashed $2,260 — collected **$3,390 on day 17** (the largest single collection in town), finished rank 84, $0. Andrew (schemer, saver) led 8 days, cashed $2,265 — collected **$3,020 on day 23**, finished rank 83, $0. All three ended bankrupt.
- **Day-1 money leader: Lisa** (grinder, honest) — led day 1 with $163; never told a lie; rep 1.00; followers peak 16; leadership income $455; finished rank 6, $1,970.
- **Duel (days 27–30):** Martha $2,886 vs Donald $1,978 ($908) → Martha $2,917 vs Donald $2,106 ($811) → Martha $3,138 vs Donald $2,147 ($991) → the day-30 morning collection removes Martha → **Donald $2,196 vs Susan $2,189 ($7)**.
- **Money-lead history:** Lisa (1) → Andrew (2) → Gregory (3) → Andrew (4) → Gregory (5–11) → Joshua (12–16) → Andrew (17–22) → Martha (23–29) → Donald (30). 8 lead changes, 6 distinct leaders — and four of the six leaders (Gregory, Joshua, Andrew, Martha) were savers destroyed by their own tabs.
- **Stance counts in this town:** wisher 31 · saver 22 · honest 47.
- **Town totals:** 1,117 lies told, 589 caught, 496 came true; **$46,575** paid out by lies coming true; **$51,026 collected back in 55 collections** — reality took back more than the lies ever paid; $12,558 of tab still open at the end; 32 day-30 lies never came true; 25 bankrupt; median final money $521; final mean skill 0.752, mean rep 0.658.
- **The biggest liar (most told): Benjamin** (wisher) — 42 lies told, finished rank 93, $0. Telling the most lies and cashing the most lies are both losing strategies in this town; the winner told 19 and cashed 7.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` scanned seeds 1–500 and required ALL of:

- (a) the day-1 money leader finishes outside the top 5 (Lisa → rank 6);
- (b) money_lead_changes ≥ 4 and distinct_money_leaders ≥ 3 (8 and 6);
- (c) winner's margin < 5% **and ≥ $1** (0.32%, $7);
- (d) winner's stance differs from the runner-up's (saver vs wisher — a duel of philosophies) and the winner is not the day-1 money leader;
- (e) the winner's stance is wisher or saver (in the batch, liars win 65/100 towns, so the featured town shows the town's winning side of the trade; the batch reports every stance's record honestly either way);
- (f) the biggest casher (most cash from lies coming true) finishes outside the top 5 (Martha → rank 48) AND an honest agent finishes in the top 10 (Carolyn → rank 3, Lisa → rank 6);
- (g) ≤ 40 out (25).

Pass counts (of 500): a 237, b 500, c 197, d 266, e 347, f 432, g 500. Shortlist: **24 seeds**. Ranking: smallest margin → most money lead changes → winner led the money on the fewest days → most distinct money leaders. Full scan output: `scan_results.json`. Top 5: seed 6 (Donald, $7), 486 (Jeffrey, $11), 394 (Kimberly, $18), 217 (Frank, $18), 340 (Paul, $42).

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 6 excluded) and writes `aggregate_log.json`. Headline results:

| Stat | Value |
|---|---|
| **Wins by stance** | **saver 51 · honest 35 · wisher 14** (liars won 65 / 100) |
| Wins by strongest START trait | skill 32 · grit 48 · risk 11 · honesty 4 · luck 5 |
| Wins by strategy (raw) | grinder 58 · schemer 26 · gambler 14 · scholar 2 · trader 0 · worker 0 |
| Median best finisher's money, by stance | saver $2,086 · honest $2,043 · wisher $1,887 |
| Median best finisher's rank, by stance | saver 1.0 · honest 2.0 · wisher 5.0 |
| Median best finisher's rep, by stance | saver 0.034 · honest 1.00 · wisher 0.02 |
| Best finisher won the town, by stance | saver 51 · honest 35 · wisher 14 |
| Top saver won | 51 / 100 |
| Top honest won | 35 / 100 |
| Top wisher won | 14 / 100 |
| Biggest casher (most lie income) won | 11 / 100 |
| Median winner lie income | $994 (median 8 lies came true) |
| Median winner collections suffered | 0 |
| Median winner days led money | 4.0 |
| Median winner reputation | 0.056 (35 / 100 winners rep ≥ 0.9 — the honest winners) |
| Median town lie income | $47,989 |
| Median town collected back | $55,502 in a median 59 collections |
| Median winning margin | $146 (6.68%) |
| Median bankrupt per town | 22 |
| Mean lies per town | 1,152 (646 caught) |

## Atypicality disclosures (read before believing the episode)

1. **Donald's finish is much tighter than usual.** His $7 margin (0.32%) is far below the batch median ($146, 6.68%), and he led the money on only 1 day (day 30) vs the batch median winner's 4. The narration presents the finish as what happened in THIS town; the aggregate card carries the batch.
2. **What IS typical about Donald:** his stance (saver — the modal winner at 51/100), his lie income ($906 vs the batch median winner's $994), his 7 true lies (batch median 8), and — most importantly — his zero collections: the median batch winner was also never collected. The winning profile in this model is not "never lie"; it is "lie carefully enough that the tab never comes due."
3. **Martha's arc is the town's drama, not the typical saver story.** The median saver's best finisher WINS the town (rank 1.0, $2,086). Martha cashed more than anyone ($2,358) and was destroyed by the month's most narratively convenient collection — on the final morning. The batch's honest version of her story: the biggest casher won only 11/100 towns, and reality's median take-back ($55,502) exceeds the median lie payout ($47,989) in every town.
4. **Every pre-Martha leader in the featured town was bankrupted by one collection.** That is this town's pattern (Gregory, Joshua, Andrew — all savers, all collected exactly once, all $0), not a batch law: the batch median is 59 collections per town spread across many agents, and 22 bankrupt per town.
5. **Reputation did not protect the honest — it just paid less.** Carolyn (rep 1.00, 17 followers, $464 leadership income) finished 3rd and Lisa (rep 1.00) 6th, behind two liars whose reputations were destroyed (0.024 and 0.028). Winners' median reputation across the batch is 0.056 — in this model, once lies print cash, a ruined name is a cost the winners simply absorb. That is the episode's Gresham point, and it is a property of the model's parameters (disclosed above), not a law of the world.
6. **The honest are nearly half the town (47) and won 35/100 batch towns.** "Bad money drives out good" is a tendency in this model, not a sweep: the honest win about a third of towns, and their median best finisher ($2,043, rank 2.0) is close behind the savers'. The narration says liars won 65 — it never says the honest never win.
7. **Day-30 lies never come true.** 32 lies told on day 30 in the featured town (including 1 of Donald's and 1 of Susan's) were still pending when the month ended; they are counted in lies told, never in lie income. The premise's "next morning" has no morning after day 30 — disclosed here and in the model docstring.
8. **Trait grouping uses START traits.** Skill grows through the month (learning), so end-state skill is ~1.0 for the top agents (Donald 0.782 → 1.00, Susan 0.904 → 1.00). `strongest_trait` uses `skill_start`.
9. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP15 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value.
10. **Day-30 money pin.** The renderer pins the day-30 snapshot to the log's own rounded top-5 values, so the final readouts match the narration exactly ($2,196 vs $2,189).

## Vote chain

- **EP16's topic was NOT voted for.** The EP15 comments' EP16 vote (🔮 every lie comes true vs 🧠 read one mind a day) stood at **0–0** — the 16th straight scoreless vote. Per the standing default rule, the topic is 🔮 EVERY LIE COMES TRUE, the carried-forward candidate from the EP14/EP15 vote cards. No "voted for" claim is made for EP16's own topic; REPRODUCE.md (this file) states this plainly. The episode was batch-built on 2026-12-06 for scheduled release.
- **EP17 vote (end card + description):** 🧠 READ ONE MIND A DAY (everyone in town can read one other person's mind, once a day — carried forward from the EP15/EP16 vote) vs 👁️ EVERYONE'S MONEY IS PUBLIC (everyone in town can see exactly how much money everyone else has — new). Most-voted wins. Neither repeats a used topic ($10,000 each; desert island; honest vs liars; 10 sentences/day; smartphones; max luck; town forgets; rich from zero; resources −10%/day; lying costs lifespan; shared wallet; extra hour; money rain; nobody needs sleep; coin flip; lies come true).

## Theory

**Gresham's law** — "bad money drives out good": when two forms of money circulate at the same face value, the one with less real value is spent and the better one disappears from circulation (hoarded or exported). The principle is named for **Sir Thomas Gresham** (1519–1579), English financier to Queen Elizabeth I, who wrote to her in 1558 that good and bad coin cannot circulate together; the name "Gresham's law" itself was coined by the Scottish economist **Henry Dunning Macleod** in his *Elements of Political Economy* (1858), pp. 476–478. The observation is older than both — Copernicus stated it in 1519, and Aristophanes joked about it in *The Frogs* (405 BC). The episode uses the plain-language reading: in this town a lie spends exactly like the truth (it becomes the overstated value, in cash), so truth-telling is driven out of the winning positions — liars won 65/100 towns, the winners' median reputation was 0.056, and honesty-strongest agents won only 4/100 — while reality's tab plays the role of the melting pot: the bad money is eventually, expensively, called in. The narration says the results "show" the pattern; it never says "proves". The model's parameters were tuned so all three stances could win (see the tuning note) — the 65/35 split is an outcome of those stated parameters, not a measurement of the real world.

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 6), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_results.json` — the featured-seed scan
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
