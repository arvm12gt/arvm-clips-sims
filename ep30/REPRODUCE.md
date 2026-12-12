# EP30 — Reproduce

"The Winners of Thirty Worlds Move Into One Town — After 30 Days, Who Ends Richest?"
Season finale of arvm clips. Batch-built 2026-12-12 for scheduled release 2026-12-20 20:00 GMT+8.

## Honesty disclosures

- This topic was NOT voted for (votes have been 0–0 every episode). 🏆 came via the standing default chain from EP29's vote pair and was chosen as the season finale.
- Featured seed 29 was picked by a disclosed scan of seeds 1–200 with criteria fixed before inspecting identities (see scan_seeds.py): margin $1–25, ≥4 money-lead changes, ≥4 distinct money leaders, comeback winner (first led day ≥15 or led ≤5 days), day-1 leader fades to rank ≥20, ≥2 returning champions in top 10; ranked by (30 − margin) + 5×lead changes + 10 if returning winner + 2×returning in top 10. 3 of 200 seeds passed; seed 29 scored highest (74).
- Playbook balance probe: before the scan, 40 seeds (1000–1039) were run with first-draft parameters. Lenders (3%/day interest) and givers (36 per town) dominated and specialists/hiders never won, so parameters were tuned once: loan interest 3%→2%, default recovery 60%→70%, giver reputation gain 0.015→0.010/day, giver trait threshold honesty >0.72→>0.85, specialists gained a 25% wage mastery premium, hider hearing penalty 0.5→0.75, requests tax $4→$6. After tuning, all seven playbooks won at least once in the probe and none exceeded 30%. The aggregate (seeds 1000–1099) overlaps the probe range; probe seeds were not excluded.
- The 21 returning champions are the actual named winners of EP01–EP25 (duplicates merged), keeping their winning playbook; traits re-rolled fresh. EP26–EP29 winners were not yet built when EP30 was made, so they do not return.

## Run it

```
python3 sim.py        # featured run, seed 29 -> sim_log.json (byte-identical on rerun)
python3 batch_run.py  # 100 runs, seeds 1000-1099 -> aggregate_log.json
python3 scan_seeds.py # disclosed featured-seed scan, seeds 1-200
```

## Model summary

100 champions, $100 cash each, 30 days, ranked by net worth (cash + goods + loans out). No bankruptcy. Each trait (skill, grit, risk, honesty, luck) = better of two uniform rolls. Returning champions keep their playbook; other champions roll theirs from traits (see pick_stance in sim.py). Playbooks: stockpiler converts cash above $15 to goods nightly (goods pay 0.3%/day rent each morning); lender lends cash above $15 nightly (+2% next morning, 5% default → 70% back); giver gives $12/day to four random neighbours while cash > $50 (+0.010 reputation/day); guardian detects every lie and follows true deal quality; hider exempt from the requests tax, hearing weight ×0.75, help reputation ×0.5; specialist learns ×2.2, wages ×1.25, posts no deals; builder help reputation ×1.5. Requests tax: each morning from day 2, five richest non-hiders pay $6 each to five poorest. Base economy (wages, deals, lies/detection, following, leadership share, rallying, flops, reputation) is the season's standard model — full parameters in sim.py.

## Featured run (seed 29) — fact check

| Claim | sim_log.json |
|---|---|
| Winner Ann (builder, returning EP01), $2,026 | winner.final_money 2026, stance builder, returning true |
| Runner-up Rebecca (stockpiler, returning EP07), $2,007, margin $19 | runner_up.final_money 2007, winning_margin 19 |
| Ann 48th on day 1; first led day 28; led 3 days | winner.money_rank_day1 48, winner_first_led_day 28, days_led_money 3 |
| Ann skill 55 → 100 | winner.skill_start 0.548, skill_end 1.0 |
| Rebecca $1,992 goods, $90 rent, led 4 days | runner_up.final_goods 1992, rent_total 90, days_led_money 4 |
| Daniel gave $360, led 17 days, 6th, $1,979 | agents[Daniel].given_total 360, days_led_money 17, final_rank 6, final_money 1979 |
| Kevin (EP09 winner) skill rolled 19, 91st, $556 | agents[Kevin].skill_start 0.193, final_rank 91, final_money 556 |
| Matthew led day 1 with $171, finished 29th | daily[0].top5[0] Matthew 171; agents[Matthew].final_rank 29 |
| Duel: d27 Rebecca $1,840 vs Ann $1,834; d28 Ann $1,884 vs Rebecca $1,878; d29 Ann $1,977; d30 $2,026 vs $2,007 | daily[26..29].top5 |
| 4 returning champions in top 10; median returning finish 54th | returning_in_top10 4; returning_ranks median 54 |
| Money-lead changes 9, distinct leaders 5 | money_lead_changes 9, distinct_money_leaders 5 |

Atypicality note: Ann winning is the story the scan selected for (returning winner + comeback + close margin); in the aggregate, returning champions win 25/100 and builders only 8/100, so the featured outcome is a tail event, disclosed as such in the narration ("Was Ann a fluke?").

## Aggregate (seeds 1000–1099)

- Playbook wins: guardian 28, specialist 22, giver 20, lender 14, builder 8, stockpiler 7, hider 1.
- Wins by start-state strongest trait: grit 54, skill 25, honesty 14, luck 7, risk 0. (Aggregate card footnote: "WINNERS GROUPED BY STRONGEST TRAIT".)
- Returning champions: won 25/100 (21% of town), mean rank 46.7, median rank 46, mean 2.35 in top 10, median best returning rank 2.
- Winner money median $2,107 (min $1,917, max $2,878); median winning margin $78.

## Theory

Regression to the mean — Francis Galton, "Regression towards mediocrity in hereditary stature," The Journal of the Anthropological Institute of Great Britain and Ireland 15 (1886): 246–263. Citation verified by web search 2026-12-12. Narration wording: "shows", not "proves".
