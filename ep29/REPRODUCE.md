# EP29 — Memories Can Be Bought and Sold — reproduce it

Every number in the video comes from `sim.py` (featured run) and
`batch_run.py` (100-run aggregate). No number is scripted.

## Run it

```bash
python3 sim.py        # featured run, seed 446 -> sim_log.json
python3 batch_run.py  # seeds 1000-1099 -> aggregate_log.json
```

Python 3 standard library only. Both are deterministic: re-running
reproduces `sim_log.json` and `aggregate_log.json` byte for byte
(md5-verified at build time).

## The town (exact rules)

- 100 people, each rolled from five traits — skill, grit
  (work_ethic), risk, honesty, luck, each U(0,1) — plus $100 cash,
  2–8 happy memories and 2–8 painful memories.
- Every evening after wages, a **memory market** opens:
  - **Skill memories** trade in chunks of 0.05 skill, base price
    $40. Selling a chunk really lowers your skill; buying one
    really raises it (cap 1.0).
  - **Happy memories**, base price $20. Each one you hold adds
    +2% to your output. Happy memories are never created in this
    town — the stock you start with (plus what you buy) is all
    there is.
  - **Painful memories**, base price $10 (the market pays you).
    Each one you hold cuts your output by 2.5%. New ones arrive:
    a flopped project gives its leader +1, a caught lie gives the
    liar +1 (cap 15).
  - Prices drift daily: each price factor random-walks
    (log-normal step, sigma 6% skill / 8% happy / 8% pain,
    clamped to 0.55×–1.85× base).
- **Stances** (fixed for the month, rolled from risk and honesty
  only — see tuning note):
  - **Seller** (risk > 0.55, honesty < 0.50): every evening sells
    up to 2 skill chunks (down to a skill floor of 0.25 — you
    cannot sell your whole self), plus all happy and all painful
    memories.
  - **Buyer** (risk > 0.40, honesty ≥ 0.50): every evening buys
    up to 2 skill chunks while cash after buying stays ≥ $15,
    plus one happy memory if cash after that still exceeds $80
    after paying.
  - **Forgetter** (honesty > 0.55, cautious): sells all painful
    memories every evening, keeps skill and happy memories.
  - **Keeper** (everyone else): never trades.
- **Scoring**: net worth at the end of day 30 = cash + $800 ×
  skill + $20 × happy memories held. Painful memories count $0 in
  the score; they only drag wages. Nobody goes bankrupt; there
  are no deaths.
- The rest is the channel's base economy (same as EP01–EP25):
  6 free hours a day by strategy (learn / deals / network / help /
  waste), deals with lies and detection, emergent leadership
  (followers boost output, leaders take a crowd-thinned 10%
  share), reputation, wages
  `(12 + 30×skill) × (0.5 + 0.8×grit) × mood × U(0.85, 1.15)`
  minus $15 living cost, where
  `mood = clamp(1 + 0.02×happy − 0.025×pain, 0.70, 1.30)`.
  All parameters are named constants at the top of `sim.py`.

## Featured seed — disclosed scan

Seed **446** was chosen by scanning seeds **1–500**
(`scan_seeds.py`, criteria fixed before looking at any seed's
identity; 5 of 500 passed all criteria):

(a) day-1 net-worth leader finishes outside the top 5;
(b) ≥3 money-lead changes and ≥3 distinct money leaders;
(c) winning margin <5% and ≥$1;
(d) winner is not the day-1 leader and first led on day ≥5;
(e) winner's stance is buyer or forgetter;
(f) biggest seller finishes in the bottom half and top keeper
    outside the top 10;
(g) ≤40 agents out (always 0 here).

Ranking: cross-stance finale first, then smallest margin %, most
lead changes, winner led fewest days, most distinct leaders.
Seed 446 ranked first: Ashley (forgetter) $3,056 beat Gary
(buyer) $3,054 by $2, with Patrick (forgetter) 3rd at $3,051.

## Aggregate

`batch_run.py` runs seeds **1000–1099** (featured seed 446 not
included). Winners are grouped by **strongest start trait** (max
of the five start traits; the aggregate card carries the footnote
"WINNERS GROUPED BY STRONGEST TRAIT"). Result: forgetters won 60
towns, buyers 40, sellers 0, keepers 0; by strongest trait grit
40, honesty 38, skill 20, risk 1, luck 1; median winning margin
$128; median town sold $13,976 of memories including 714 painful
ones.

## Tuning note (disclosed)

The first stance draft rolled buyers from grit + skill — the two
wage traits — and buyers won 39 of 40 probe towns: the starting
hand, not the market behaviour, decided everything. Stances were
re-rolled from risk and honesty only, so behaviour decides; a
40-seed probe at the shipped parameters then showed forgetter 24 /
buyer 16 / seller 0 / keeper 0, median margin 5.4%. Prices and
mood coefficients were left at the clean base values ($40 / $20 /
$10; +2% / −2.5%).

## Theory citation

The moral cites the **extended mind**: Clark, A. & Chalmers, D.
(1998), "The Extended Mind", *Analysis* 58(1): 7–19. Verified
against the published record before use. The video says the town
"shows" it, not "proves" it.

## Honesty disclosures

- This topic was **not voted for**. Votes on the channel have been
  0–0 every episode; 🧠 memories came via the standing default
  chain from EP28's vote pair, not from an audience vote.
- The episode was **batch-built on 2026-12-12** for scheduled
  release on **2026-12-19** (EP26–EP30 batch).
