# EP37 — reproduce every number

"The Town Votes on Its Own Rule Every Week — After 30 Days, Who Ends Richest?"

Honesty note: this topic was not voted for by viewers (every counted vote so
far was 0–0); it came via the channel's standing default chain from EP36's
vote pair. Batch-built 2026-12-16 for scheduled release 2026-12-27.

## Run it

```
python3 sim.py        # featured run, seed 143 -> sim_log.json
python3 batch_run.py  # 100 towns, seeds 1000-1099 -> aggregate_log.json
```

No dependencies beyond the Python 3 standard library. Both logs reproduce
byte-identically.

## The world

100 people, five traits each (skill, grit, risk, honesty, luck), $100 start,
30 days, ranking by money. Daily economy (6 free hours by strategy, wages,
deal lies/detection, reputation, emergent leadership with follower shares) is
the channel's standard town; see sim.py.

Every Monday morning (days 1, 8, 15, 22) the town votes on the rule for the
coming week. Plurality wins; ties break by ballot order (tax, market,
school, leader, casino). The day-22 winner governs days 22–30.

Ballot:
- TAX THE RICH — top 20 by money pay 3% of positive cash every evening;
  pool split equally among the bottom 50.
- FREE MARKET — wages +12%, living cost $20 instead of $15.
- SCHOOL WEEK — learning 2.2× faster, wages −5%.
- STRONG LEADERS — leader share 18% instead of 10%, follower coordination
  bonus 0.45 instead of 0.30.
- CASINO WEEK — wage multiplier U(0.45, 1.75) instead of U(0.85, 1.15).

Preference scores (rf = money-rank fraction, 0 richest … 1 poorest; day 1
all tied at 0.5):
- tax: 1.6·rf + 0.2·honesty − 0.55
- market: 1.6·skill·grit + 0.6·(1−rf) − 0.55
- school: 1.1·(1−skill) + 0.4·grit − 0.45
- leader: 0.9·rep + 0.7·(had followers) + 0.3·risk + 0.3·(1−honesty)
  + 0.35·(schemer or gambler) − 0.45
- casino: 1.5·risk + 0.5·rf − 0.75

Stances, from traits only:
- CAMPAIGNER (risk > 0.55, honesty < 0.50): campaigns 2 h/day on days 1–21
  for their currently most-favoured rule; pressure builds weekly, resets
  after each vote; +0.015 reputation/day for visibility; campaign hours
  replace waste hours.
- SWING (risk < 0.40): votes argmax(score + U(−0.08, 0.08) − 0.18 incumbent
  fatigue + 0.004 × campaign pressure).
- BUILDER (everyone else): votes fixed day-1 trait preference every week;
  +1 learning hour/day, no waste hours.

## Featured seed — disclosed scan

Seeds 1–500 scanned (scan_seeds.py, five chunks of 100). Criteria fixed
before inspecting candidate identities:
(a) day-1 money leader finishes outside the top 5;
(b) ≥3 money lead changes and ≥3 distinct money leaders;
(c) winning margin <5% and ≥$1;
(d) winner is not the day-1 leader and first led on day ≥5;
(e) rule changed ≥2 times across the four votes;
(f) top campaigner finishes in the top 15;
(g) total bankrupt/dead ≤40 (always 0 in this town).
Pass counts of 500: a 328, b 266, c 238, d 326, e 287, f 149, g 500.
22 seeds passed all seven. Ranking: cross-stance finale first, then
smallest margin %, most rule changes, most money lead changes, winner led
fewest days. Top candidate: seed 143 — Ronald (swing) $1,837 beat Richard
(builder) $1,835 by $2 (0.11%), first led day 30; rule sequence leader →
market → market → tax.

## Aggregate — 100 towns

Seeds 1000–1099, featured seed excluded. Winners grouped by strongest
start-state trait (the card footnote states this): honesty 42, grit 41,
skill 14, luck 2, risk 1. Wins by stance: swing 61, builder 39,
campaigner 0. Rules elected of 400 votes: market 194, tax 71, leader 60,
school 48, casino 27. Median rule changes 2; 37 towns changed rule at
every vote; 0 towns never changed. Median winning margin $92.

## Tuning disclosure

Before the featured scan, the vote mechanics were balanced on probe towns
(seeds 2000–2039, 40 towns per probe; probes are not part of the aggregate):
1. First parameters: free market elected 152/160 votes; swing stance won
   39/40. Market preference too strong, swing stance too broad.
2. Rebalanced preferences, added incumbent fatigue (0.18): market 71,
   casino 36, tax 29, school 24, leader 0; swing still won 39/40.
3. Swing stance re-rolled from honesty-based to risk < 0.40, leader-rule
   preference raised: swing 29, builder 11, campaigner 0; all five rules
   elected; median rule changes 2.5.
4. Final shipped parameters (campaigners keep their deal slot, campaign
   reputation +0.015/day): probe stance wins swing 27, builder 13,
   campaigner 0 of 40; median best campaigner rank 17.5. Accepted as-is:
   campaigning is loud, visible, and — in this town — never quite wins.
   The 100-town aggregate confirmed it: campaigners won 0.

## Theory cited

Condorcet paradox: Marquis de Condorcet, 1785, *Essai sur l'application de
l'analyse à la probabilité des décisions rendues à la pluralité des voix*.
Majority preferences can cycle (A>B, B>C, C>A) even when every individual's
preferences are rational. The episode says the town "shows" this, not
"proves" it.
