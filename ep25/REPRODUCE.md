# EP25 — Reproduce this episode

**Topic:** Everyone in this town swaps bank accounts every morning. After 30 days, who ends richest?

**Batch note:** this episode was batch-built on 2026-12-10 (with EP23–EP24) for scheduled release on 2026-12-15, on the user's instruction to pre-build the next batch while the publish login was fresh.

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 cash each, 6 free hours/day, 30 days. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds for the base day. The base economy is the EP01–EP15 one: wages, deals, following, leadership income, lies and reputation. Nobody goes bankrupt and there are no deaths in this town — an overdrawn account just keeps working. The winner is the highest net worth (cash + goods) at the end of day 30.

**The morning swap:** on mornings 2–30 (29 swaps), before work, all 100 cash balances are randomly permuted among the 100 people — you wake up with a stranger's balance, negative ones included. The swap preserves total cash; it only changes who holds it. There is no swap after day 30 (counting day). What the swap cannot touch:

- **GOODS** — bought at par in the evening ($1 cash = $1 goods), kept at par, pay no rent, never change price, never move. Deliberately plainer than EP19's drifting-price goods: here the only question is whether wealth sits in the account (swappable) or outside it (safe).
- **SKILL** — learning raises your wage permanently; skill itself is not counted in the final score, only what it earns.

**The debt twist:** the bank allows anyone a $15 daily overdraft, no questions asked. Borrow it, buy goods with it, and the account sits at −$15 overnight — then the morning swap deals that negative balance to a stranger. The debt lives in the account, not in the person. (Implementation note: a dumper buys goods worth all their cash PLUS the $15, ending at −$15 if they started non-negative, deeper if they woke in debt. An earlier draft borrowed then spent the cash, ending at $0 — that dumped nothing and was fixed before the seed scan; all results here are from the fixed model.)

Four stances, fixed for the month, rolled from traits (see `pick_stance`):

- **CONVERTER** (grit > 0.45 and honesty > 0.40) — every evening turns all cash above a $15 reserve into goods.
- **DUMPER** (risk > 0.60 and honesty < 0.45) — every evening borrows the full $15 overdraft, buys goods with everything, leaves a negative balance for a stranger.
- **SPENDER** (risk > 0.55) — every evening consumes all cash above $15; it leaves the economy.
- **HOARDER** (everyone else) — does nothing; keeps the cash and rides the lottery.

**Parameter tuning (disclosed):** the overdraft cap was probed at $20 and $15 over 40 seeds before the scan: at $20 dumpers won 32/40, at $15 dumpers won 23/40 and converters 17/40. $15 was shipped so both swap-beating stances stay live. The $15 reserve is one day's living cost, as in EP19/EP22.

**Featured seed: 77.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=77), open('sim_log.json','w'), indent=1)"
```

Re-running seed 77 must reproduce `sim_log.json` exactly (md5 `4c6613bd0578a7d4289c4d4891e484ee`). The featured run:

- **Winner: Donald** (grinder, converter) — **$2,038** net worth ($2,023 goods + $15 cash), rep 1.00, 2 lies told, converted $2,023, borrowed $0, skill 0.755 → 1.00, followers peak 20, leadership income $428. Day-1 rank 2 ($144). Woke in debt 10 mornings; richest balance ever dealt to him $147. **First led the town on day 30 — the only day he led.**
- **Runner-up: Susan** (schemer, dumper) — **$2,037** ($2,052 goods, cash **−$15**), rep 0.03, 41 lies told, borrowed $450 (30 × $15), converted $1,602 of her own cash. Led the town **26 days** (days 2–25 and 28–29). **Margin: $1 (0.05%).** She held more goods than Donald; the −$15 balance she was about to dump cost her the month.
- **Day-1 leader: William** (grinder, hoarder) — led day 1 with $150; kept the cash, woke in debt 10 mornings, richest wake $44; finished **rank 66, $63**.
- **Biggest spender: Melissa** (gambler, spender) — consumed **$814**, most in town; finished **rank 88, $15**.
- **Top hoarder: Robert** (grinder) — rank 61, $153, all cash, no goods.
- **Duel (days 27–30, Donald vs Susan):** $1,727 vs $1,824 → $1,791 vs $1,893 → $1,832 vs $1,968 → **$2,038 vs $2,037**. (Anthony, a converter, actually led days 26–27 and finished 3rd with $1,951; the duel plates crown the pair leader, and the narration's "Susan ahead" is ahead of Donald — both exact.)
- **Money-lead history:** William (1) → Susan (2–25) → Anthony (26–27) → Susan (28–29) → Donald (30). 4 lead changes, 4 distinct leaders.
- **Stance counts in this town:** converter 39 · dumper 21 · spender 8 · hoarder 32. The top 10 is 7 converters and 3 dumpers.
- **Town totals:** 29 swaps; $61,982 converted to goods, $9,450 borrowed, $3,917 consumed; final goods $71,432, final cash $1,294; 1,776 lies, 1,048 caught; 0 bankrupt; median final net worth $752.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` defines the criteria; the scan ran over **seeds 1–500** in five chunks (`scan_part_*.json`, merged into `scan_results.json`). Criteria (ALL must hold):

- (a) the day-1 net-worth leader finishes outside the top 5 (323/500);
- (b) money_lead_changes ≥ 3 and distinct_money_leaders ≥ 3 (434/500) — net worth accumulates, so the lead is stickier than a cash race and the bar is set accordingly;
- (c) winner's margin < 5% and ≥ $1 (240/500);
- (d) the winner is not the day-1 leader and first led on day ≥ 5 (274/500);
- (e) the winner's stance is converter or dumper (500/500 — spenders and hoarders never win);
- (f) the biggest spender finishes in the bottom half and the top hoarder outside the top 10 (500/500);
- (g) ≤ 40 agents out (500/500 — nobody goes bankrupt).

Shortlist: **107 seeds**. Ranking: cross-stance finale first → smallest margin % → most lead changes → winner led fewest days → most distinct leaders. Winner: **seed 77** (Donald, $1, 0.05%). Next: seed 107 (Brandon, $1), seed 18.

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 77 excluded) and writes `aggregate_log.json` (md5 `7d666c6ee2908bc071b624b9ed039a0a`). Headline results:

| Stat | Value |
|---|---|
| **Wins by stance** | **dumper 58 · converter 42 · spender 0 · hoarder 0** |
| Wins by strongest START trait | skill 32 · grit 33 · risk 14 · honesty 19 · luck 2 |
| Wins by strategy (raw) | schemer 58 · grinder 36 · gambler 5 · scholar 1 · trader 0 · worker 0 |
| Median best finisher's net worth, by stance | dumper $2,251 · converter $2,184 · hoarder $126 · spender $15 |
| Median best finisher's rank, by stance | dumper 1.0 · converter 2.0 · hoarder 52.0 · spender 80.0 |
| Median best finisher's rep, by stance | converter 1.00 · dumper 0.03 |
| Median winner goods / cash | $2,318 / **−$15** |
| Median winner converted / borrowed | $2,044 / $450 |
| Median town converted / borrowed / consumed | $53,308 / $7,650 / $7,114 |
| Median winning margin | $98 (4.30%) |
| Median winner days led | 17.0 |
| Biggest borrower won | 2 / 100 |
| Biggest spender won | 0 / 100 |
| Median bankrupt per town | 0 |
| Mean lies per town | 1,648 |

## Atypicality disclosures (read before believing the episode)

1. **Donald's finish is far tighter and later than usual.** His $1 margin (0.05%) vs the batch median $98 (4.30%); he led only on day 30 vs the batch median winner's 17 days. What IS typical: his stance is one of the two that ever win, and converters win 42/100 towns — Susan's side (dumpers) wins more often, which the aggregate card states plainly.
2. **Susan's −$15 is structural, not bad luck.** Every dumper ends every night at −$15 or deeper by construction; on counting day there is no swap to dump it into. The median batch winner also finishes with cash −$15. The narration's "it came home" is the rule working as stated, not a freak draw.
3. **Spenders and hoarders never win — 0/100 each.** Their best finishers median rank 80 and 52. Cash left in the account is dealt away every morning; there is no version of this town where riding the lottery beats converting. That is the honest headline, shown on the aggregate card.
4. **Nobody goes bankrupt.** Negative balances are dealt around and worked off; the bottom of the table can finish below zero net worth. The featured town's median net worth is $752 — most wealth sits in converters'/dumpers' goods.
5. **Trait grouping uses START traits.** Skill grows through the month (Donald 0.755 → 1.00); `strongest_trait` uses `skill_start`. Aggregate card: skill 32 / grit 33 / risk 14 / honesty 19 / luck 2.
6. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP22 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value.
7. **Day-30 pin.** The renderer pins the day-30 snapshot to the log's rounded top-5 values, so final readouts match the narration ($2,038 vs $2,037).

## Vote chain

- **EP25's topic was NOT voted for.** Comment votes have stood at **0–0 for 15 straight episodes** (counted through EP15's build on 2026-12-05) and the batch episodes since were built on the standing default chain. Per that rule, the topic is 🎲 EVERYONE SWAPS BANK ACCOUNTS EVERY MORNING: it was the carried-forward candidate from EP24's vote pair. No "voted for" claim is made for EP25's own topic anywhere in the episode; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote. This episode was batch-built on 2026-12-10 for scheduled release on 2026-12-15.
- **EP26 vote (end card + description):** ⏳ SEE THE DAY YOU DIE (everyone can see the exact day they will die) vs ⚖️ DEBTS WIPED EVERY SUNDAY (all debts are wiped clean every Sunday). Most-voted wins.

## Theory

John Rawls, *A Theory of Justice* (Harvard University Press, 1971) — the original position and its **veil of ignorance**: principles are chosen by parties who do not know their place in society, their class, or their fortune in the distribution of natural assets (citation verified against Stanford Encyclopedia of Philosophy / Wikipedia before use). The episode uses the plain-language reading: choose the rules without knowing which person you will wake up as. The sim's town — which literally deals everyone a stranger's balance each morning — is a stylised, literal veil, not a test of the theory. The narration says the results "show" the pattern in this town; it never says "proves".

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 77), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_part_*.json`, `scan_results.json` — the featured-seed scan (seeds 1–500, chunked)
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
