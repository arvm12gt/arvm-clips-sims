# EP36 — Everyone's Thoughts Are Broadcast Aloud — reproduction

## Honesty disclosure

This topic was **not voted for**. Audience votes have been 0–0; 📢
"everyone's thoughts are broadcast aloud" arrived via the standing default
chain from EP35's vote pair. Batch-built 2026-12-16 for scheduled release
2026-12-26.

## Model (sim.py)

100 agents, $100 cash each, 30 days, winner is richest by cash on day 30.
No bankruptcy, no deaths. Five traits per agent (skill/grit/risk/honesty/
luck, rolled at birth) and a strategy from the shared base economy
(gambler/schemer/grinder/scholar/trader/worker). Daily: agents split 10
hours between work/learn/deals by strategy; deals post with quality
q = 0.20 + 0.60·skill + 0.20·U(0,1) (scholar floor 0.55); a speaker may
lie (claim above q) with probability (1−honesty)·(0.4+0.6·risk), modified
by stance below; listeners sample six deals weighted by reputation ×
loudness; detection probability grows with listener skill, unspent hours,
lie size, and the speaker's leak; caught lies cut reputation (×1.5 for
performers); honest deals and help raise it. Agents follow the best
score (reputation × stance follow multiplier + quality + luck noise);
leaders earn a share of followers' deal gains and give a coordination
bonus scaled by how private their plan stays. Wages
(12 + 30·skill)·(0.5 + 0.8·grit)·stance wage factor·U(0.85,1.15) minus
$15 living cost.

The broadcast — every thought is heard by everyone. What leaks is the gap
between claim and thought: true deal quality and the leader's real plan.
No private plans, no secret deals. Stances, rolled from risk/honesty only:

- **Open book** (honesty > 0.60): never lies; heard 1.0×, followed 1.0×.
- **Performer** (risk > 0.50, not open): heard 3.5×, followed 1.18×,
  wages 102%, lies at 30% of base rate (they hear themselves think it),
  detection against them +0.50, caught-lie reputation hit ×1.5, leaked
  plan dilutes follower coordination bonus to ×0.95.
- **Coder** (risk > 0.25, not above): heard 1.3×, followed 1.08×, lies at
  60% of base rate, detection against them only +0.08, half-private plan
  raises coordination bonus to ×1.50.
- **Hermit** (everyone else): posts no deals, follows nobody, +2 learning
  hours/day, wages 130%, no leadership income.

## Balance tuning (disclosed)

Probes on seeds 2000–2039 (40 towns each) before the featured scan:
first parameters (open honesty > 0.55 with a daily trust dividend) gave
open books 40/40 wins. After weakening open books and strengthening
performers/coders/hermits across four probe rounds, the shipped
parameters gave open 30, performer 7, coder 3, hermit 0 of 40. The
featured scan and aggregate were run only at the shipped parameters.
One speed-only change after tuning (bisect-based weighted sampling)
was verified to produce a byte-identical log for seed 7.

## Featured seed scan (scan_seeds.py, seeds 1–500)

Criteria (all must hold), fixed before inspecting identities:
(a) day-1 money leader finishes outside top 5;
(b) money lead changes ≥ 3 and distinct money leaders ≥ 3;
(c) winner margin < 5% and ≥ $1;
(d) winner is not the day-1 leader and first led on day ≥ 5;
(e) biggest liar finishes in the bottom half and top hermit outside
    the top 10;
(f) ≤ 40 agents out (always 0 here).
Ranking: cross-stance finale first → smallest margin % → most lead
changes → winner led fewest days → most distinct leaders.

Pass counts of 500: (a) 302, (b) 240, (c) 256, (d) 371, (e) 57, (f) 500.
Shortlist: 15 seeds. Winner: **seed 347** — Jonathan (coder) $1,843 beats
Jeffrey (open) $1,827 by $16 (0.86%), 3 money lead changes, 4 distinct
leaders, winner first led day 25, day-1 leader Raymond finished 8th,
biggest liar William 67th, top hermit Sandra 12th.

## Aggregate (batch_run.py, seeds 1000–1099)

Same model, 100 towns, featured seed 347 excluded. Winners grouped by
start-state strongest trait (max of five; ties skill, grit, risk,
honesty, luck): grit 51, skill 31, honesty 13, luck 5, risk 0.
By stance: open 76, performer 19, coder 5, hermit 0 — the featured
coder win is a tail outcome, disclosed in the narration. Median town:
428 lies, 384 heard; median winning margin $94; median winner cash
$2,008; biggest liar won 0/100, top hermit won 0/100.

## Reproduce

```
python3 sim.py         # featured run, seed 347 -> sim_log.json
python3 batch_run.py   # 100 towns, seeds 1000-1099 -> aggregate_log.json
python3 scan_seeds.py 1 100   # featured-seed scan, in 100-seed chunks
python3 scan_seeds.py merge   # -> scan_results.json
```

Theory: spotlight effect, Gilovich, Medvec & Savitsky (2000), *Journal of
Personality and Social Psychology*, 78(2), 211–222 (verified against the
APA PsycNet record, 2026-12-16).
