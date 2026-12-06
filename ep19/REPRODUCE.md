# EP19 — Reproduce this episode

**Topic:** Every night, all the money in this town is pooled and split equally. After 30 days, who ends richest?

**This topic was NOT voted for.** Votes have stood at 0–0 for 15 straight episodes (the EP15 vote — 🎲 coin flip vs 🔮 every lie comes true — was counted on 2026-12-05: 0–0; EP15 has only the channel's own two comments). Per the standing default chain, EP16 took 🔮 (the carried-forward candidate), EP17 🧠, EP18 👁️, and EP19 takes 🔄 ALL MONEY SPLIT EQUALLY EVERY NIGHT — the carried-forward candidate from EP18's vote pair. No "voted for" claim is made for EP19's topic anywhere in the episode; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote, as in EP03–EP18. **This episode was batch-built on 2026-12-06 for scheduled release** (the EP16–EP22 batch build).

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 each, 6 free hours/day, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds for the base day. The base economy is the EP01–EP15 one: wages, deals, following, leadership income, lies and reputation. Bankruptcy (net worth ≤ 0) is the only way out; there are no deaths in this town.

**The nightly split:** on nights 1–29, ALL cash held by surviving agents is pooled and split equally among the survivors, so nobody can accumulate cash directly. What survives the split is what the cash was turned into during the day:

- **SKILL** — learning raises your wage permanently (the base engine).
- **GOODS** — bought in the afternoon at the town price (starts $10/unit, drifts once per day by U(−2.5%, +3.0%)). Goods are exempt from the pool and pay rent of 1.2% of their current value in cash every morning.
- **IOUs** — a town loan pool. In the afternoon, lenders deposit spare cash above a $25 reserve; stockers borrow from the pool to buy more goods (debt capped at 50% of the value of the goods they hold, and at $400). A loan is exempt while it is out: the lender holds a claim, not cash. Loans settle the next afternoon at 0.7% interest: a borrower who cannot pay in cash is forced to sell goods at the town price to cover it (a margin call), and only what is still unpaid after the sale is a default — lenders take that loss pro-rata and the defaulter's reputation takes a −0.05 hit. Undeployed deposits are refunded to lenders before the split.

Three stances, fixed for the month, rolled from traits (see `pick_stance`):

- **STOCKER** (risk > 0.50) — converts every spare dollar into goods each afternoon (keeping a $25 reserve) and borrows from the pool to buy more.
- **LENDER** (honesty > 0.55 and skill > 0.45) — deposits every spare dollar into the loan pool each afternoon, so their wealth sits in IOUs overnight instead of being split.
- **COASTER** (everyone else) — never converts, never lends; whatever the split brings in the morning is what they live on.

One sentence: cash belongs to everyone every night — the game is what you turn it into before sundown. The winner is the highest **net worth** (cash + goods at the town price + IOUs − debts) at the end of day 30. There is no split on the last night: day 30 is counting day.

**Featured seed: 36.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=36), open('sim_log.json','w'), indent=1)"
```

Re-running seed 36 must reproduce `sim_log.json` exactly (md5 `e4785e845cd772287bd236db1b17f71f` — verified across runs). The 100-run batch reproduces `aggregate_log.json` exactly too (md5 `7505cb65e8d58f9832612681fe5095dd`; note `batch_run.py` reads the featured seed from `scan_results.json` when present, purely for the log's descriptive "model" line — every statistic is identical either way). The featured run:

- **Winner: Martha** (grinder, lender) — **$2,437, all of it cash** (goods $0, debt $0, nothing lent out on counting day — her day-30 loans settled into cash). Interest earned $240, leadership income $586, rep 1.00, 2 lies (both caught), 30 deals, skill 0.918 → 1.00, followers peak 23. Day-1 worth rank 2 ($174). First led the worth on day 2; led 4 days (2, 5, 29, 30). Strongest START trait: luck 96.
- **Runner-up: Patricia** (gambler, stocker) — **$2,421, all of it in goods** (cash $0; 222.1 units at the final price $10.902). Bought $9,982 of goods across the month; **$7,591 force-sold in margin calls**; rent earned $543; rep 0.766; 4 lies (all caught); followers peak 11; leadership income $410. Day-1 worth rank 10. Led the worth 18 days (10–18, 20–28). **Margin: $16 (0.67%).** Strongest START trait: skill 98.
- **Third: Janet** (grinder, lender) — $2,375, all cash. **Interest earned $243 — the most in town** (the log's `biggest_lender`); leadership income $699; rep 1.00; 1 lie (caught); followers peak 26 — the town maximum; skill 0.941 → 1.00. Day-1 worth rank 7. Led the worth 5 days (6–9, 19). Strongest START trait: honesty 98.
- **Day-1 worth leader: Lawrence** (gambler, stocker) — led day 1 with $185; bought $1,656 of goods, never force-sold; finished rank 10 with $1,746 (cash $70 + goods $1,676), rep 0.547, 7 lies (5 caught). Strongest START trait: skill 97.
- **The best coaster: Emily** (grinder, coaster) — $109, all cash, rank 68. She learned more than almost anyone (skill 0.314 → 1.00, 3.0 hrs/day) and converted none of it: no goods, no IOUs. Strongest START trait: honesty 95.
- **Duel (days 27–30):** Patricia $2,207 vs Martha $2,191 ($16) → Patricia $2,294 vs Martha $2,265 ($29) → **Martha $2,367 vs Patricia $2,323 ($44)** → **Martha $2,437 vs Patricia $2,421 ($16)**. A day-29 flip: Patricia led days 10–18 and 20–28 and lost on day 29.
- **Worth-lead history:** Lawrence (1) → Martha (2) → Carolyn (3–4) → Martha (5) → Janet (6–9) → Patricia (10–18) → Janet (19) → Patricia (20–28) → Martha (29–30). 8 lead changes, 5 distinct leaders.
- **Stance counts in this town:** stocker 56 · lender 11 · coaster 33. Only 11 lenders — and they took ranks 1 and 3 (Martha, Janet). The 56 stockers took rank 2 and most of the top 10; the 33 coasters' best finish was 68th.
- **Town totals:** pool share $53.80 a head (day 1) → $22.50 (day 29); goods price $10 → $10.902; $259,416 of goods bought (gross conversion volume, including re-buys after force-sales); goods end value $60,527; rent paid $13,483; interest earned $1,675; defaults 0; bankrupt 0; 1,705 lies, 1,026 caught; 4,680 deals; median final worth $674; final mean skill 0.621, mean rep 0.285.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` scanned seeds 1–500 and required ALL of:

- (a) the day-1 worth leader finishes outside the top 5 (Lawrence → rank 10);
- (b) worth_lead_changes ≥ 4 and distinct worth leaders ≥ 3 (8 and 5);
- (c) winner's margin < 5% **and ≥ $1** (0.67%, $16);
- (d) winner's stance differs from the runner-up's (lender vs stocker — a duel of shelters) and the winner is not the day-1 worth leader;
- (e) the winner's stance is stocker or lender (in the batch the converters split stocker 94 / lender 6 while coasters won 0/100, so the featured town shows a winning side of the conversion trade; the batch reports every stance's record honestly either way);
- (f) the biggest lender finishes in the top 10 (Janet → rank 3) AND the best coaster finishes outside the top 20 (Emily → rank 68) AND the pool share falls ≥ 40% from day 1 to day 29 ($53.80 → $22.50, −58%);
- (g) ≤ 40 out (0).

Pass counts (of 500): a 260, b 120, c 208, d 59, e 500, f 385, g 500. Shortlist: **9 seeds**. Ranking: smallest margin → most worth lead changes → winner led the worth on the fewest days → most distinct worth leaders. Full scan output: `scan_results.json`. Top 5: seed 36 (Martha, lender, $16), 473 (Alexander, lender, $21), 412 (John, stocker, $24), 7 (Samuel, lender, $34), 493 (John, stocker, $53).

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 36 excluded) and writes `aggregate_log.json`. Headline results:

| Stat | Value |
|---|---|
| **Wins by stance** | **stocker 94 · lender 6 · coaster 0** |
| Wins by strongest START trait | skill 26 · grit 35 · risk 4 · honesty 28 · luck 7 |
| Wins by strategy (raw) | gambler 42 · grinder 42 · schemer 13 · scholar 3 · trader 0 · worker 0 |
| Median best finisher's worth, by stance | stocker $2,991 · lender $2,330 · coaster $102 |
| Median best finisher's rank, by stance | stocker 1.0 · lender 5.0 · coaster 64.0 |
| Median best finisher's rep, by stance | stocker 0.753 · lender 1.0 · coaster 1.0 |
| Best finisher won the town, by stance | stocker 94 · lender 6 · coaster 0 |
| Top stocker won | 94 / 100 |
| Top lender won | 6 / 100 |
| Top coaster won | 0 / 100 |
| Biggest lender (most interest) won | 4 / 100 |
| Median pool share per head | $57.8 (day 1) → $26.9 (day 29) |
| Median winner's shelter | goods $2,991 · cash $0 |
| Median town interest earned | $1,807 |
| Median town defaults | 0 |
| Median winning margin | $180 (6.28%) |
| Median winner days led worth | 22.0 |
| Median worth lead changes | 2.0 |
| Median winner reputation | 0.877 (49 / 100 winners rep ≥ 0.9) |
| Median winner learn per day | 0.0 hrs (town avg 1.12; winner learned more in 45/100) |
| Median bankrupt per town | 0 |
| Mean lies per town | 1,649 |

## Atypicality disclosures (read before believing the episode)

1. **Martha's stance is the exception, not the rule.** She is a lender, and lenders won only 6 of 100 batch towns; stockers won 94, and the median winner held $2,991 in goods and $0 cash — the exact opposite of Martha's $2,437 all-cash finish. Her win is presented as what happened in THIS town; the aggregate card carries the rule ("THE STOCKERS WON NINETY-FOUR. THE LENDERS, SIX. THE COASTERS? ZERO.").
2. **Martha's finish is much tighter and later than usual.** Her $16 margin (0.67%) is far below the batch median ($180, 6.28%); she led the worth on only 4 days vs the batch median winner's 22.0; and the featured town's 8 worth-lead changes are far above the batch median of 2.0. What IS typical about her: her reputation (1.00; batch median winner rep 0.877, and lenders' median best finisher rep 1.0).
3. **The margin call is a tuning fix, disclosed.** The first tuning of this model let borrowers short on cash simply default: stockers converted everything, debt snowballed past daily cash flow, and the scan saw exploding winners (~$10,574) and mass defaults. The shipped model settles loans in two steps — forced goods liquidation at the town price first (a margin call), default only on the still-unpaid remainder — and caps debt at 50% of goods value (and $400). With the fix: winners $2,400–3,900, featured-town defaults 0, batch median defaults 0. The narration's "her loans kept calling the goods back: seven and a half thousand dollars force-sold" is this mechanism, stated plainly. The tuning edits were applied directly to `sim.py`; `patch_sim.py` records the EP15→EP19 transformation but not these two later tuning edits — `sim.py` is canonical.
4. **Learning alone does not score.** The batch's median winner learned 0.0 hours/day — winners are mostly gambler-stockers who never learn — and winners learned more than the town average in only 45/100 towns. In the featured town the best coaster, Emily, raised her skill 0.314 → 1.00 and still finished 68th with $109. The episode's claim is narrow: wealth the split can reach is wealth you do not keep; it does not claim effort is useless — Martha and Janet both dealt every day and learned 3.0 hrs/day.
5. **Coasters are not poor because they are lazy in this model.** Coasters include grinders who work and learn exactly like the winners (Emily: 5.0 hrs/day, 30 deals, rep 0.981). They finish at the median share because the share is all they ever hold: the featured median final worth was $674, and the best of 33 coasters reached $109 — below the median, because high earners' cash is exactly what conversion shelters and the split dilutes. The batch is blunt: coasters' median best finisher ranked 64th at $102, and the top coaster won 0/100 towns.
6. **The pool drain is a conversion drain, not theft.** Cash spent on goods leaves the cash supply (purchases are a sink); lenders' deposits sit with borrowers who convert them the same way; wages and goods rent mint new cash daily, but conversion outpaces them — featured share −58%, batch medians −53%. Nobody steals the pool; it evaporates into exempt forms, which is the episode's point about rules and loopholes.
7. **There are no deaths in this town.** The only way out is bankruptcy (net worth ≤ 0); the winner is the highest net worth on day 30, period. Seed 36 had 0 bankrupt — and the batch median is also 0, because the split itself is a floor: a survivor with nothing still receives the morning share.
8. **Trait grouping uses START traits.** Skill grows through the month (learning), so end-state skill is ~1.0 for the top agents (Martha 0.918 → 1.00, Janet 0.941 → 1.00, Emily 0.314 → 1.00). `strongest_trait` uses `skill_start`.
9. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP15 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value. Followers counts use the nearest daily snapshot.
10. **Day-30 worth pin.** The renderer pins the day-30 snapshot to the log's own rounded top-5 values, so the final readouts match the narration exactly ($2,437 vs $2,421).

## Vote chain

- **EP19's topic was NOT voted for.** Votes have stood at 0–0 for 15 straight episodes (the EP15 vote counted on 2026-12-05: 0–0). Per the standing default chain the topic is 🔄 ALL MONEY SPLIT EQUALLY EVERY NIGHT, the carried-forward candidate from EP18's vote pair (EP16 🔮 EVERY LIE COMES TRUE, EP17 🧠 READ ONE MIND A DAY and EP18 👁️ EVERYONE'S WEALTH IS PUBLIC were set by the same chain). No "voted for" claim is made for EP19's own topic; this episode was batch-built on 2026-12-06 for scheduled release.
- **EP20 vote (end card + description):** 🔥 UNSPENT MONEY VANISHES AT MIDNIGHT (any money you have not spent by midnight disappears) vs 🔢 EVERYONE'S REPUTATION IS A PUBLIC NUMBER (everyone's reputation score hangs over their head for all to see). Most-voted wins. Both topics are new — neither repeats any used topic ($10,000 each; desert island; honest vs liars; 10 sentences/day; smartphones; rich from zero; resources −10%/day; max luck; town forgets; lying costs lifespan; shared wallet; extra hour; money rain; nobody needs sleep; coin flip; every lie comes true; read one mind a day; wealth is public; split equally every night).

## Theory

Elinor Ostrom, *Governing the Commons: The Evolution of Institutions for Collective Action* (Cambridge University Press, 1990) — the design principles characterising long-enduring common-pool resource institutions (listed p. 90; table at 1990: 56f): clearly defined boundaries; congruence between appropriation/provision rules and local conditions; collective-choice arrangements; monitoring; graduated sanctions; conflict-resolution mechanisms; minimal recognition of rights to organise; and, for larger systems, nested enterprises. The episode uses the plain-language reading: the pools that lasted had boundaries, watchers, and sanctions; this town's pool has one rule and none of the other seven principles — no monitoring of what leaves the pool, no sanction for draining it — so the pool drains into exempt forms. The sim is a stylised pool built to lack the principles, not a test of Ostrom's theory. The narration says the results "show" the pattern; it never says "proves". Olson's free-rider problem (EP11) and Hardin's tragedy of the commons (EP07) are different theories and are not repeated here: EP19's point is not that people overuse a shared resource, but that a rule which reaches only one form of wealth (cash) cannot govern the others.

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 36), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_results.json` — the featured-seed scan
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
