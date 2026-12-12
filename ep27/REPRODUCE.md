# EP27 — Reproduce this episode

**Topic:** All debts are wiped clean every Sunday. After 30 days, who ends richest?

**Batch note:** this episode was batch-built on 2026-12-12 (with EP26 and EP28–EP30) for scheduled release on 2026-12-17, on the user's instruction to pre-build the final batch.

**Model:** `sim.py` (Python stdlib only). 100 agents, $100 cash each, 6 free hours/day, 30 days. Day 1 is a Monday. Each agent is rolled from the same 5 traits (skill, grit, risk, honesty, luck) and picks one of 6 strategies (gambler / schemer / grinder / scholar / trader / worker) by fixed thresholds for the base day. The base economy is the EP01–EP25 one: wages, deals, following, leadership income, lies and reputation. Nobody goes bankrupt and there are no deaths in this town. The winner is the highest net worth (cash + goods − debt owed + loans outstanding) at the end of day 30.

**The Sunday wipe (exact rules):**

- Anyone may borrow from neighbours up to a **$200 outstanding-debt cap**.
- Lenders only lend on **Mondays and Tuesdays**, supplying cash above a **$50 reserve**; supply is matched to borrower demand proportionally. Borrowed cash is turned into goods the same evening.
- Loans charge **8% of the original principal in interest every evening after the loan day**, paid from the borrower's cash (cash may go negative). A Monday loan therefore pays five interest instalments (Tue–Sat, 40% of principal) before the wipe; a Tuesday loan pays four (32%).
- Every **Sunday night (days 7, 14, 21, 28)** all outstanding debts are forgiven: the borrower's debt becomes zero and they keep the goods; the lender's loan asset becomes zero — lenders eat the loss. There is no wipe after day 28; day 30 is counting day.
- **GOODS** are bought at par ($1 cash = $1 goods), kept at par, pay no rent, never change price. Skill is not counted directly, only through wages.

Four stances, fixed for the month, rolled from traits (see `pick_stance`):

- **BORROWER** (risk > 0.60 and honesty < 0.45) — borrows as much as the Mon/Tue market allows, converts cash above $15 to goods nightly.
- **LENDER** (honesty > 0.55 and grit > 0.40) — lends early-week surplus above $50, otherwise holds cash.
- **SPENDER** (risk > 0.55) — consumes cash above $15 nightly; it leaves the economy.
- **ABSTAINER** (everyone else) — never borrows or lends; converts cash above $15 to goods nightly.

Evening order: interest on earlier loans → Mon/Tue loan market → stance actions → Sunday wipe if applicable.

**Parameter tuning (disclosed):** debt cap and interest were probed before the scan. At cap $150 / interest 10%/day lenders won 31/40 and borrowers 0/40 — the wipe never paid. At cap $300 / interest 6% borrowers won 17/20. The shipped **cap $200 / interest 8% / lender reserve $50** gave borrower 8, abstainer 6, lender 6 over 20 probe seeds (median margin 4.69%), so all three loan-market stances stay live. The $15 reserve is one day's living cost, as in EP19/EP22/EP25.

**Featured seed: 378.** Re-run it:

```bash
python3 -c "import sim, json; json.dump(sim.run(seed=378), open('sim_log.json','w'), indent=1)"
```

Re-running seed 378 must reproduce `sim_log.json` exactly (md5 `c2916eabb78558b17f1175f333958122`). The featured run:

- **Winner: Charles** (grinder, lender) — **$1,643** net worth ($1,369 cash + $274 loans outstanding, no goods), rep 1.00, 0 lies told, lent $1,304 in all, interest earned $512, **wiped loss $1,030**, skill 0.875 → 1.00, leadership income $742. Day-1 rank 2 ($147). Led the town **17 days** (first day 8) — but never on a Sunday.
- **Runner-up: Linda** (schemer, borrower) — **$1,642** ($1,827 goods + $15 cash − $200 debt), rep 0.02, 43 lies told, borrowed $953, interest paid $374, **wiped gain $753**. Led 7 days — including **every Sunday night** (days 7, 14, 21, 28), when the wipe erased her debt and jumped her to first. **Margin: $1 (0.04%).**
- **Top abstainer: Carolyn** (scholar) — rank 4, **$1,506** ($1,491 goods), never borrowed or lent.
- **Biggest spender: Nicholas** (gambler, spender) — consumed **$853**, most in town; finished **rank 92, $15**.
- **Day-1 leader: Benjamin** (grinder, abstainer) — led day 1 with $148; finished **rank 11, $1,363**.
- **Duel (days 27–30, Charles vs Linda):** $1,668 vs $1,361 → $1,471 vs $1,586 → $1,533 vs $1,623 → **$1,643 vs $1,642**. The day-28 Sunday wipe flips the lead to Linda; Charles retakes it on counting day.
- **Money-lead history:** Benjamin (1) → Michelle (2–3, 5–6) → Kimberly (4) → Linda (7) → Charles (8–13) → Linda (14–15) → Charles (16–20) → Linda (21–22) → Charles (23–27) → Linda (28–29) → Charles (30). 11 lead changes, 5 distinct leaders. The sawtooth is the wipe: Linda leads after every Sunday, Charles claws back Mon–Sat on interest and leadership income.
- **Stance counts in this town:** borrower 21 · lender 33 · spender 10 · abstainer 36. The top 10 is 5 borrowers, 3 abstainers, 2 lenders.
- **Town totals:** 4 wipes; $20,019 borrowed, $7,856 interest paid, **$15,819 wiped clean** ($3,219 on day 7, then $4,200 — all 21 borrowers at the $200 cap — on days 14, 21, 28); $47,833 converted to goods, $3,745 consumed; 1,668 lies, 1,048 caught; 0 bankrupt; median final net worth $677.

## How the featured seed was chosen (scan criteria)

`scan_seeds.py` defines the criteria; the scan ran over **seeds 1–500** in five chunks (`scan_part_*.json`, merged into `scan_results.json`). Criteria (ALL must hold):

- (a) the day-1 net-worth leader finishes outside the top 5 (239/500);
- (b) money_lead_changes ≥ 3 and distinct_money_leaders ≥ 3 (423/500);
- (c) winner's margin < 5% and ≥ $1 (278/500);
- (d) the winner is not the day-1 leader and first led on day ≥ 5 (354/500);
- (e) the winner's stance is borrower, lender or abstainer (500/500 — spenders never win);
- (f) the biggest spender finishes in the bottom half, and the top lender finishes outside the top 3 unless the winner is that top lender (341/500);
- (g) ≤ 40 agents out (500/500 — nobody goes bankrupt).

Shortlist: **71 seeds**. Ranking: cross-stance finale first → smallest margin % → most lead changes → winner led fewest days → most distinct leaders. Winner: **seed 378** (Charles, lender, $1, 0.04%). Next: seed 482 (Stephen, borrower, $2), seed 31 (Ann, abstainer, $2).

## The 100-run batch

`batch_run.py` runs the identical model on seeds 1000–1099 (featured seed 378 excluded) and writes `aggregate_log.json` (md5 `dd1e2cc639ebae0c500c0d9046bf476c`). Headline results:

| Stat | Value |
|---|---|
| **Wins by stance** | **borrower 40 · lender 34 · abstainer 26 · spender 0** |
| Wins by strongest START trait | grit 47 · skill 34 · honesty 12 · risk 4 · luck 3 |
| Wins by strategy (raw) | grinder 57 · schemer 40 · scholar 2 · gambler 1 · trader 0 · worker 0 |
| Median best finisher's net worth, by stance | borrower $1,636 · lender $1,598 · abstainer $1,588 · spender $15 |
| Median best finisher's rank, by stance | borrower 2.0 · lender 3.0 · abstainer 3.0 · spender 85.0 |
| Median best finisher's rep, by stance | lender 1.00 · abstainer 0.248 · spender 0.055 · borrower 0.03 |
| Median town borrowed / interest / wiped | $16,782 / $6,592 / **$13,312** |
| Median town converted / consumed | $47,735 / $6,003 |
| Median winning margin | $80 (4.46%) |
| Median winner days led | 13.0 |
| Biggest borrower won | 2 / 100 |
| Biggest spender won | 0 / 100 |
| Median bankrupt per town | 0 |
| Mean lies per town | 1,647 |

## Atypicality disclosures (read before believing the episode)

1. **Charles's finish is far tighter than usual.** His $1 margin (0.04%) vs the batch median $80 (4.46%). What IS typical: lenders win 34/100 towns, and the three loan-market stances split the wins 40/34/26 — the aggregate card states plainly that borrowers, Linda's side, win most often.
2. **The sawtooth is structural.** Borrowers' net worth jumps every Sunday when debt is erased and goods remain; lenders drop by exactly what was wiped. Linda leading after all four Sundays and Charles never leading on one is the rule working as stated, not a freak draw — though the $1 final margin is.
3. **Spenders never win — 0/100.** Their best finisher's median rank is 85 and median net worth $15 (the nightly reserve). Consuming cash above $15 leaves nothing for goods, loans or interest.
4. **Nobody goes bankrupt.** Interest can push cash negative; it is worked off through wages. The featured town's median net worth is $677.
5. **Trait grouping uses START traits.** Skill grows through the month (Charles 0.875 → 1.00); `strongest_trait` uses `skill_start`. Aggregate card: grit 47 / skill 34 / honesty 12 / risk 4 / luck 3.
6. **Spotlight readouts are linearly interpolated between daily snapshots** (EP03–EP25 behaviour). Every number *stated* in the narration, duel cards, and aggregate card is an exact log value.
7. **Day-30 pin.** The renderer pins the day-30 snapshot to the log's rounded top-5 values, so final readouts match the narration ($1,643 vs $1,642).

## Vote chain

- **EP27's topic was NOT voted for.** Comment votes have stood at **0–0 every episode** and the batch episodes have been built on the standing default chain. Per that rule, the topic is ⚖️ ALL DEBTS ARE WIPED CLEAN EVERY SUNDAY: it was the carried-forward candidate from EP26's vote pair. No "voted for" claim is made for EP27's own topic anywhere in the episode; the end card's "THE WORLD YOU VOTED FOR" is the series' standing teaser formula for the NEXT episode's vote. This episode was batch-built on 2026-12-12 for scheduled release on 2026-12-17.
- **EP28 vote (end card + description):** 🌡️ ALL PAIN IS SHARED EQUALLY (every pain in town is shared equally by everyone) vs 🧠 MEMORIES CAN BE BOUGHT AND SOLD (memories can be bought and sold). Most-voted wins.

## Theory

Bengt Holmström, "Moral Hazard and Observability," *Bell Journal of Economics* 10(1), 1979, pp. 74–91 (citation verified by web search before use). Moral hazard: when one party is insulated from a loss, their behaviour changes — they take risks they would not take bearing the loss themselves. The sim's Sunday wipe is a stylised, scheduled version: borrowers borrow because Sunday absorbs the debt, lenders price that in with 8%-a-day interest and Mon/Tue-only lending. The narration says Holmström "showed" the pattern; it never says "proves", and the sim is an illustration, not a test of the theory.

## Files

- `sim.py` — the model (stdlib only)
- `batch_run.py` — the 100-run batch (seeds 1000–1099)
- `sim_log.json` — featured run (seed 378), exact reproduction target
- `aggregate_log.json` — batch results
- `scan_seeds.py`, `scan_part_*.json`, `scan_results.json` — the featured-seed scan (seeds 1–500, chunked)
- `segments.txt`, `script.md` — narration + fact-check
- `build_audio.py`, `render.py` — TTS/mastering and the v9 frame renderer
- `description.txt` — the publish description
