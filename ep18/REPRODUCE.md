# EP18 — Reproduce this episode

**Topic:** Everyone's money is public — the whole town can see exactly how much money everyone else has. After 30 days, who ends richest?

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 each, 6 free hours/day, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds for the base day. The base economy is the EP01–EP15 one: wages, deals, following, leadership income, lies and reputation. Bankruptcy (money ≤ 0) is the only way out; there are no deaths in this town. The winner is the richest agent on day 30 by TRUE money, hidden money included.

**The public board:** every morning, every agent's PUBLIC balance (true money minus anything sheltered) is posted, and the day bends around it:

- **THE REQUESTS.** The 5 publicly richest active agents each pay out 2% of their public balance (capped at $30, never taking them below $1); the pool is split equally among the 5 publicly poorest active agents. Being visibly rich bleeds a little every morning; being visibly poor is quietly subsidised.
- **DEALING UP.** Deal sampling weights scale with the speaker's perceived public percentile (×(1 + 0.6·pct)) and follow scores scale the same way (×(1 + 0.20·pct)): the visibly rich get heard more and followed more — envy and aspiration point the same way.
- **SCAM TARGETING.** A listener in the top public quartile spots 0.06 fewer lies: the rich are pitched the polished scams.
- **POSTURES** (fixed for the month, rolled from traits — see `pick_posture`):
  - **FLAUNTER** (risk > 0.60) — pays $3 every morning for display (only while money > $25) and is *perceived* at 1.25× their public balance when partners choose.
  - **HIDER** (grit > 0.60 and risk < 0.50) — shelters money out of sight every morning toward 70% of their total hidden (moving at most 25% of total per morning). Hidden money is invisible to the board, the requests, the envy bonus and scam targeting — but counts in full in the final money.
  - **OPEN BOOK** (everyone else) — the number is the number.

One sentence: when every balance is public, being seen rich is a cost and being seen poor is a subsidy — flaunters buy the spotlight, hiders buy invisibility, and everyone else just lives in the open.

**Featured seed: 251.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=251), open('sim_log.json','w'), indent=1)"
```

Re-running seed 251 must reproduce `sim_log.json` exactly (md5 `55bddb6c2cc330ad51584c9674841595` — verified across runs). The featured run:

- **Winner: Jeffrey** (grinder, hider) — **$1,925**, of which the board could see only **$616**; he hid **$1,309**. Rep 0.825, 5 lies (all caught), skill 0.724 → 1.00, followers peak 15, leadership income $404, 3.0 learn hrs/day. Day-1 TRUE money rank 4, day-1 PUBLIC rank 24; his public rank on day 30 was **25th**. He took the true money lead on **day 11** and held it for **20 days** — and was public #1 on **0 days**. He paid **$0** in requests all month. Strongest START trait: grit 91.
- **Runner-up: Brian** (grinder, hider) — **$1,924**, public $624, hidden $1,300. Rep 1.00, **0 lies**, followers peak 26, leadership income $620. Day-1 public rank **65th**; never led the true money. **Margin: $1 (0.04%).** Strongest START trait: honesty 89.
- **The public "winner": Hannah** (scholar, open book) — topped the PUBLIC board for **20 straight days** (days 11–30) and finished day 30 as the board's richest at $1,348 — but 10 people were truly richer; she finished **11th**. She paid the most requests of anyone in town: **$438**. Followers peak 28 (the town's biggest), leadership income $841, rep 1.00, 1 lie. Strongest START trait: skill 89.
- **Day-1 public leader: Kevin** (gambler, flaunter) — topped the board on day 1 with $152 and held public #1 for 7 days in total (days 1, 3, 4, 6–9). He paid $90 for display ($3 every morning) and **$246** in requests; his reputation crashed to 0.15 (9 lies, all caught); he finished **22nd** at $1,193. He is also the town's top flaunter. Strongest START trait: skill 94.
- **Day-1 TRUE money leader: Jacqueline** (grinder, hider) — led the real money days 1–10 ($154 on day 1), finished 5th at $1,600 (public $510, hidden $1,090), rep 0.038 (12 lies, 10 caught).
- **Duel (days 27–30, TRUE money):** Jeffrey $1,766 vs Brian $1,727 ($39) → $1,816 vs $1,795 ($21) → $1,870 vs $1,858 ($12) → **$1,925 vs $1,924 ($1)**. Jeffrey led all four days. On the public board, Hannah led all four days ($1,276 / $1,322 / $1,331 / $1,348) and neither duellist was in the public top 5 on any of those days.
- **Public-lead history:** Kevin (1) → Jacob (2) → Kevin (3–4) → Olivia (5) → Kevin (6–9) → Michelle (10) → Hannah (11–30). 6 public lead changes, 5 distinct public leaders. TRUE money lead changed hands exactly once: Jacqueline (1–10) → Jeffrey (11–30).
- **Posture counts in this town:** flaunter 44 · hider 22 · open 34. All ten of the top 10 finishers are hiders.
- **Town totals:** requests moved $2,112 from the publicly rich to the publicly poor; flaunters burned $3,960 on display; $19,386 sat hidden at the end; 1,717 lies, 1,063 caught, 4 flops; 0 bankrupt; median final money $519; final mean skill 0.634, mean rep 0.264.
- **The subsidy subplot (not in the narration):** Edward (gambler, flaunter) received the most help of anyone — $320 via the requests — and finished 92nd at $154. Being visibly poor pays a little every morning; it does not compound.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` scanned seeds 1–300 and required ALL of:

- (a) the day-1 PUBLIC leader finishes outside the top 5 (Kevin → rank 22);
- (b) public_lead_changes ≥ 3 and distinct_public_leaders ≥ 3 (6 and 5);
- (c) winner's margin < 5% **and ≥ $1** (0.04%, $1);
- (d) the winner was barely watched: days_public_first ≤ 2 (Jeffrey: 0) and the winner is not the day-1 public leader;
- (e) the winner is a hider (in the batch the best hider won 97/100 towns, so the featured town shows the winning side of the visibility trade; the batch reports every posture's record honestly either way);
- (f) the biggest target (most requests paid) finishes outside the top 3 (Hannah → rank 11) AND the day-1 public leader paid ≥ $100 in requests (Kevin: $246);
- (g) ≤ 40 out (0).

Pass counts (of 300): a 275, b 132, c 121, d 296, e 296, f 195, g 300. Shortlist: **33 seeds**. Ranking: smallest margin → winner public #1 on the fewest days → most public lead changes → most distinct public leaders. Full scan output: `scan_results.json`. Top 5: seed 251 (Jeffrey, $1), 210 (Margaret, $2), 261 (Sandra, $8), 1 (Gregory, $11), 175 (Nicholas, $15).

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 251 excluded) and writes `aggregate_log.json`. Headline results:

| Stat | Value |
|---|---|
| **Wins by posture** | **hider 97 · flaunter 2 · open 1** |
| Wins by strongest START trait | skill 21 · grit 39 · risk 0 · honesty 35 · luck 5 |
| Wins by strategy (raw) | grinder 97 · gambler 2 · scholar 1 · schemer 0 · trader 0 · worker 0 |
| Median best finisher's money, by posture | hider $2,020 · open $1,382 · flaunter $1,186 |
| Median best finisher's rank, by posture | hider 1.0 · open 8.0 · flaunter 16.0 |
| Median best finisher's rep, by posture | hider 1.00 · open 1.00 · flaunter 0.095 |
| Best finisher won the town, by posture | hider 97 · open 1 · flaunter 2 |
| Top hider won | 97 / 100 |
| Top open book won | 1 / 100 |
| Top flaunter won | 2 / 100 |
| Biggest target (most requests paid) won | 2 / 100 |
| Day-1 public leader won | 1 / 100 |
| Day-1 public leader's median final rank | 20 |
| Day-1 public leader's median requests paid | $170 |
| Winner was the final day's public leader | 3 / 100 |
| Median winner days as public #1 | 0 |
| Median winner requests paid | $0 |
| Median winner hidden / public money | $1,371 / $652 |
| Median town requests moved | $2,081 |
| Median town display spend | $3,600 |
| Median winning margin | $148 (7.54%) |
| Median winner days led money (true) | 19.0 |
| Median winner learn per day | 3.0 hrs (town avg 1.12; winner learned more in 98/100) |
| Median winner reputation | 1.00 (96/100 winners rep ≥ 0.9) |
| Median bankrupt per town | 0 |
| Mean lies per town | 1,645 |

## Atypicality disclosures (read before believing the episode)

1. **Jeffrey's finish is much tighter than usual.** His $1 margin (0.04%) is far below the batch median ($148, 7.54%). The tightening duel ($39 → $21 → $12 → $1) is this town's drama, not the typical finish. The narration presents it as what happened in THIS town; the aggregate card carries the batch (median margin $148).
2. **What IS typical about Jeffrey:** his posture (hider — the modal winner at 97/100), never being public #1 (batch median winner: 0 days), paying $0 in requests (batch median winner: $0), and hiding a four-figure sum (batch median winner hid $1,371; Jeffrey hid $1,309). His day-30 public rank of 25th is unremarkable among batch winners (median winner showed $652 in public; Jeffrey showed $616).
3. **Hiders dominate this model — 97/100 — and the episode says so on the aggregate card.** Two structural reasons, both disclosed: (i) the hider gate (grit > 0.60) overlaps the grinder gate (work ethic > 0.60), so hiders are disproportionately grinders, the base economy's strongest strategy (grinder won 97/100 too); (ii) sheltering 70% of your money shrinks the requests tax base to almost nothing while open leaders bleed 2% of a large public balance every morning (the day-1 public leader's median bill is $170 and their median final rank is 20). The episode does not claim hiding is a free win in general — it reports what this model does.
4. **The board's day-30 "richest" was not the winner — by $577.** Hannah's public $1,348 topped the board on day 30 while Jeffrey's true $1,925 sat at public rank 25. In the batch the winner was the final day's public leader in only 3/100 towns. The narration's "ranked twenty-fifth — on the board" is Jeffrey's exact day-30 public rank from the log.
5. **The requests are a real tax, not a rounding error — and the subsidy is real but small.** $2,112 moved in the featured town (batch median $2,081). The biggest payer (Hannah, $438) finished 11th; the biggest receiver (Edward, $320) finished 92nd. Visibility taxes the top a little every day and tops up the bottom a little every day; neither decides the winner — the hidden compounding does.
6. **Flaunting buys attention, not wins.** Flaunters are perceived at 1.25× and heard more, and the best flaunter's median finish is rank 16 at $1,186; the top flaunter won 2/100 towns. Kevin — the featured town's top flaunter and its day-1 public leader — paid $90 for display and $246 in requests and finished 22nd. His reputation crash (0.15, 9 lies all caught) is his own doing, not the board's; the board's cost to him was the requests and the spotlight.
7. **There are no deaths in this town.** The only way out is bankruptcy (money ≤ 0); the winner is the richest agent on day 30 by true money, period. Seed 251 had 0 bankrupt.
8. **Trait grouping uses START traits.** Skill grows through the month (learning), so end-state skill is ~1.0 for the top agents (Jeffrey 0.724 → 1.00, Brian 0.775 → 1.00, Hannah 0.892 → 1.00). `strongest_trait` uses `skill_start`.
9. **Public money is a morning snapshot concept with an end-of-day log.** The daily `public_money` array is end-of-day (true money minus hidden at day's end); the morning board (shelter/display/requests) is computed at the start of each day inside `morning_visibility`. Stated public figures in the narration (Kevin's $152 on day 1, Hannah's day-30 $1,348, Jeffrey's $616 and public rank 25) are the log's end-of-day values for those days.
10. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP15 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value. Followers counts in the spotlight use the nearest daily snapshot (step function, not interpolated).
11. **Day-30 money pin.** The renderer pins the day-30 snapshot to the log's own rounded top-5 values, so the final readouts match the narration exactly ($1,925 vs $1,924).
12. **EP18's topic was NOT voted for.** The channel's comment votes have stood at **0–0 for 15 straight episodes** (EP01–EP15); per the standing default chain, EP18's topic is 👁️ EVERYONE'S MONEY IS PUBLIC — it was the carried-forward candidate from EP17's vote pair (🔮 lies come true → 🧠 read one mind → 👁️ money is public). No "voted for" claim is made for EP18's own topic anywhere in the episode; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote, as in EP03–EP17. EP18 was batch-built on 2026-12-06 for scheduled release (the EP16–EP22 batch the user ordered that day).

## Vote chain

- **EP18's topic was NOT voted for** — see disclosure 12 above. 👁️ was the carried-forward candidate from EP17's vote pair, under the standing default chain after 15 straight 0–0 votes.
- **EP19 vote (end card + description):** 🔄 ALL MONEY SPLIT EQUALLY EVERY NIGHT (every night, all the money in town is pooled and split equally among everyone) vs 🔥 UNSPENT MONEY VANISHES AT MIDNIGHT (any money you have not spent by midnight disappears). Most-voted wins. Neither topic repeats a used one ($10,000 each; desert island; honest vs liars; 10 sentences/day; smartphones; max luck; town forgets; rich from zero; resources −10%/day; lying costs lifespan; shared wallet; extra hour; money rain; nobody needs sleep; coin flip; lies come true; read one mind; money is public).

## Theory

James S. Duesenberry, *Income, Saving and the Theory of Consumer Behavior*, Harvard University Press, 1949 — the **relative income hypothesis**: an individual's attitude to consumption and saving is dictated more by their income *in relation to others* than by any absolute standard of living; how much of your income you consume depends on your percentile position in the income distribution, and the "demonstration effect" of wealthier neighbours pulls spending upward. The episode uses the plain-language reading: we never judge our money on its own — we judge it against everyone else's. The sim's public board is a stylised, extreme version of that comparison (balances literally posted), not a test of the theory. The narration says Duesenberry "called it" the relative income hypothesis and that the results "show" the pattern; it never says "proves". Citation verified against the published record (Wikipedia's relative income hypothesis article and the 2018 *Journal of Behavioral Economics for Policy* retrospective, both citing Duesenberry 1949, Harvard University Press).

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 251), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_results.json` — the featured-seed scan (seeds 1–300, run in chunks; `scan_progress.json` is the chunk log)
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
